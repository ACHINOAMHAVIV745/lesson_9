from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from security import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)

app = FastAPI(title="מערכת ניהול משימות")

# מאפשר ל-frontend שרץ ב-Vite (פורט 5173) לגשת ל-API מהדפדפן
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# כפתור Authorize ב-Swagger: מדביקים שם את הטוקן שמקבלים מ-/auth/login
bearer_scheme = HTTPBearer(auto_error=False)


# =====================================================================
# אימות (401) והרשאות (403)
# =====================================================================
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    """בודקת את ה-JWT ומחזירה את המשתמש. בלי טוקן / טוקן לא תקין -> 401."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="נדרש טוקן תקף",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized

    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise unauthorized

    try:
        user_id = int(payload["sub"])
    except (KeyError, ValueError, TypeError):
        raise unauthorized

    user = db.get(models.User, user_id)
    if user is None:
        raise unauthorized
    if not user.is_active:
        raise HTTPException(status_code=403, detail="המשתמש לא פעיל")
    return user


def sees_all(user: models.User) -> bool:
    """מנהל ומזכיר רואים את כל הנתונים. כל שאר התפקידים - רק את שלהם."""
    return user.role in ("admin", "secretary")


def require_admin(user: models.User) -> None:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="פעולה למנהל בלבד")


def require_write(user: models.User) -> None:
    """מזכיר יכול רק לקרוא."""
    if user.role == "secretary":
        raise HTTPException(status_code=403, detail="למזכיר יש הרשאת קריאה בלבד")


def check_access(user: models.User, owner_id) -> None:
    """משתמש רגיל ניגש רק לנתונים שהוא הבעלים שלהם."""
    if sees_all(user):
        return
    if owner_id != user.id:
        raise HTTPException(status_code=403, detail="אין לך הרשאה לנתון הזה")


# =====================================================================
# הרשמה וכניסה (פתוחים בלי טוקן)
# =====================================================================
@app.post("/register", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def register(data: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == data.email).first():
        raise HTTPException(status_code=400, detail="האימייל כבר קיים")
    new_user = models.User(
        name=data.name,
        email=data.email,
        userName=data.userName,
        password=hash_password(data.password),
        role="user",  # הרשמה נותנת הרשאת משתמש בלבד
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.post("/auth/login", response_model=schemas.Token)
def login(credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == credentials.email).first()

    # הודעה זהה לשני המקרים - לא לחשוף אם האימייל קיים
    if user is None or not user.password or not verify_password(credentials.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="פרטי התחברות שגויים",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return schemas.Token(
        access_token=create_access_token(user.id, user.role),
        refresh_token=create_refresh_token(user.id),
    )


@app.post("/auth/refresh", response_model=schemas.AccessToken)
def refresh(data: schemas.RefreshRequest, db: Session = Depends(get_db)):
    """מקבלת refresh token תקף ומחזירה access token חדש. access token לא מתקבל כאן."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="refresh token לא תקף",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_refresh_token(data.refresh_token)
    if payload is None:
        raise unauthorized
    try:
        user_id = int(payload["sub"])
    except (KeyError, ValueError, TypeError):
        raise unauthorized

    user = db.get(models.User, user_id)
    if user is None:
        raise unauthorized
    if not user.is_active:
        raise HTTPException(status_code=403, detail="המשתמש לא פעיל")
    return schemas.AccessToken(access_token=create_access_token(user.id, user.role))


# =====================================================================
# Users
# =====================================================================
@app.post("/users", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    data: schemas.AdminUserCreate,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    require_admin(current)
    if db.query(models.User).filter(models.User.email == data.email).first():
        raise HTTPException(status_code=400, detail="האימייל כבר קיים")
    new_user = models.User(
        name=data.name,
        email=data.email,
        role=data.role,
        is_active=data.is_active,
        userName=data.userName,
        password=hash_password(data.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@app.get("/users", response_model=list[schemas.UserOut])
def get_users(
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    if sees_all(current):
        return db.query(models.User).all()
    return [current]


@app.get("/users/{user_id}", response_model=schemas.UserOut)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    check_access(current, user_id)
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="המשתמש לא נמצא")
    return user

@app.put("/users/{user_id}/role", response_model=schemas.UserOut)
def change_user_role(
    user_id: int,
    data: schemas.RoleUpdate,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    require_admin(current)
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="המשתמש לא נמצא")
    if user.id == current.id and data.role != "admin":
        raise HTTPException(status_code=400, detail="מנהל לא יכול להוריד את התפקיד של עצמו")
    user.role = data.role
    db.commit()
    db.refresh(user)
    return user

@app.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    require_admin(current)
    user = db.get(models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="המשתמש לא נמצא")
    # ניקוי קשרים כדי שהמחיקה לא תיכשל על מפתח זר
    db.query(models.Task).filter(models.Task.user_id == user_id).update({"user_id": None})
    db.query(models.Project).filter(models.Project.owner_id == user_id).update({"owner_id": None})
    db.query(models.Comment).filter(models.Comment.user_id == user_id).delete()
    db.delete(user)
    db.commit()
    return {"message": "המשתמש נמחק"}


# =====================================================================
# Projects
# =====================================================================
@app.post("/projects", response_model=schemas.ProjectOut, status_code=status.HTTP_201_CREATED)
def create_project(
    data: schemas.ProjectCreate,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    require_write(current)
    owner_id = current.id
    if current.role == "admin" and data.owner_id is not None:
        if not db.get(models.User, data.owner_id):
            raise HTTPException(status_code=404, detail="המשתמש לא נמצא")
        owner_id = data.owner_id

    project = models.Project(name=data.name, description=data.description, owner_id=owner_id)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@app.get("/projects", response_model=list[schemas.ProjectOut])
def get_projects(
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    query = db.query(models.Project)
    if not sees_all(current):
        query = query.filter(models.Project.owner_id == current.id)
    return query.all()


@app.get("/projects/{project_id}", response_model=schemas.ProjectOut)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    project = db.get(models.Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="הפרויקט לא נמצא")
    check_access(current, project.owner_id)
    return project


# =====================================================================
# Tasks
# =====================================================================
@app.post("/tasks", response_model=schemas.TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(
    data: schemas.TaskCreate,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    require_write(current)

    # משתמש רגיל יוצר משימה רק לעצמו. מנהל יכול לשייך לכל משתמש.
    if current.role == "admin":
        user_id = data.user_id
        if user_id is not None and not db.get(models.User, user_id):
            raise HTTPException(status_code=404, detail="המשתמש לא נמצא")
    else:
        user_id = current.id

    if data.project_id is not None:
        project = db.get(models.Project, data.project_id)
        if not project:
            raise HTTPException(status_code=404, detail="הפרויקט לא נמצא")
        check_access(current, project.owner_id)

    task = models.Task(
        title=data.title,
        description=data.description,
        status=data.status,
        priority=data.priority,
        user_id=user_id,
        project_id=data.project_id,
        due_date=data.due_date,
        estimated_hours=data.estimated_hours,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.get("/tasks", response_model=list[schemas.TaskOut])
def get_tasks(
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    query = db.query(models.Task)
    if not sees_all(current):
        query = query.filter(models.Task.user_id == current.id)
    return query.all()


@app.get("/tasks/{task_id}", response_model=schemas.TaskOut)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    task = db.get(models.Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="המשימה לא נמצאה")
    check_access(current, task.user_id)
    return task


@app.put("/tasks/{task_id}", response_model=schemas.TaskOut)
def update_task(
    task_id: int,
    data: schemas.TaskUpdate,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    require_write(current)
    task = db.get(models.Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="המשימה לא נמצאה")
    check_access(current, task.user_id)

    updates = data.model_dump(exclude_unset=True)

    if "user_id" in updates:
        if current.role != "admin":
            if updates["user_id"] != current.id:
                raise HTTPException(status_code=403, detail="אין הרשאה לשייך משימה למשתמש אחר")
        elif updates["user_id"] is not None and not db.get(models.User, updates["user_id"]):
            raise HTTPException(status_code=404, detail="המשתמש לא נמצא")

    if updates.get("project_id") is not None:
        project = db.get(models.Project, updates["project_id"])
        if not project:
            raise HTTPException(status_code=404, detail="הפרויקט לא נמצא")
        check_access(current, project.owner_id)

    for field, value in updates.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    require_write(current)
    task = db.get(models.Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="המשימה לא נמצאה")
    check_access(current, task.user_id)
    db.query(models.Comment).filter(models.Comment.task_id == task_id).delete()
    db.delete(task)
    db.commit()
    return {"message": "המשימה נמחקה"}


# =====================================================================
# Comments (הערות)
# =====================================================================
@app.post("/comments", response_model=schemas.CommentOut, status_code=status.HTTP_201_CREATED)
def create_comment(
    data: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    require_write(current)
    task = db.get(models.Task, data.task_id)
    if not task:
        raise HTTPException(status_code=404, detail="המשימה לא נמצאה")
    check_access(current, task.user_id)

    comment = models.Comment(content=data.content, task_id=data.task_id, user_id=current.id)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


@app.get("/comments", response_model=list[schemas.CommentOut])
def get_comments(
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    query = db.query(models.Comment)
    if not sees_all(current):
        query = query.filter(models.Comment.user_id == current.id)
    return query.all()


@app.get("/comments/{comment_id}", response_model=schemas.CommentOut)
def get_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    comment = db.get(models.Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="ההערה לא נמצאה")
    check_access(current, comment.user_id)
    return comment


@app.delete("/comments/{comment_id}")
def delete_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current: models.User = Depends(get_current_user),
):
    require_write(current)
    comment = db.get(models.Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="ההערה לא נמצאה")
    check_access(current, comment.user_id)
    db.delete(comment)
    db.commit()
    return {"message": "ההערה נמחקה"}