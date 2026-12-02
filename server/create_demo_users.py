"""יוצר משתמשי הדגמה (secretary, user) ומשימות לדוגמה.

בטוח להרצה חוזרת: משתמש קיים לא נוצר שוב (רק התפקיד שלו מתעדכן, הסיסמה לא משתנה),
ופרויקט או משימה שכבר קיימים לא נוצרים שוב.
מומלץ להריץ אחרי create_admin.py, כדי שגם למנהל תהיה משימה לדוגמה.
"""
from datetime import date, timedelta

from database import SessionLocal
import models
from security import hash_password

DEMO_USERS = [
    {
        "name": "Secretary",
        "email": "secretary@example.com",
        "userName": "secretary",
        "password": "Secretary123!",
        "role": "secretary",
    },
    {
        "name": "User",
        "email": "user@example.com",
        "userName": "user",
        "password": "User123!",
        "role": "user",
    },
]

ADMIN_EMAIL = "admin@example.com"
PROJECT_NAME = "פרויקט הדגמה"

# (owner email, title, description, status, priority, days until due, estimated hours)
DEMO_TASKS = [
    ("user@example.com", "הכנת מצגת לפגישת צוות", "סיכום ההתקדמות של השבוע", "todo", "high", 3, 2),
    ("user@example.com", "בדיקת קוד של מודול ההתחברות", "סקירת הקוד לפני מיזוג", "in_progress", "medium", 7, 4),
    ("user@example.com", "עדכון תיעוד ה-API", "הוספת הדוגמאות החדשות", "done", "low", -2, 1),
    (ADMIN_EMAIL, "סקירת הרשאות משתמשים", "בדיקה שלכל תפקיד יש את ההרשאות הנכונות", "todo", "medium", 5, 3),
]


def get_user(db, email):
    return db.query(models.User).filter(models.User.email == email).first()


db = SessionLocal()

# ---------- משתמשים ----------
for data in DEMO_USERS:
    user = get_user(db, data["email"])
    if user:
        user.role = data["role"]
        print(f"{data['email']} כבר קיים - התפקיד עודכן ל-{data['role']} (הסיסמה לא שונתה)")
    else:
        db.add(models.User(
            name=data["name"],
            email=data["email"],
            userName=data["userName"],
            password=hash_password(data["password"]),
            role=data["role"],
        ))
        print(f"נוצר {data['role']}: {data['email']} / {data['password']}")
db.commit()

# ---------- פרויקט ומשימות ----------
demo_user = get_user(db, "user@example.com")
project = (
    db.query(models.Project)
    .filter(models.Project.name == PROJECT_NAME, models.Project.owner_id == demo_user.id)
    .first()
)
if project is None:
    project = models.Project(
        name=PROJECT_NAME,
        description="פרויקט לדוגמה להצגת משימות והרשאות",
        owner_id=demo_user.id,
    )
    db.add(project)
    db.commit()
    print(f"נוצר פרויקט: {PROJECT_NAME}")

created = 0
for owner_email, title, description, status, priority, days, hours in DEMO_TASKS:
    owner = get_user(db, owner_email)
    if owner is None:
        print(f"דילוג על '{title}': המשתמש {owner_email} לא קיים (הריצו create_admin.py)")
        continue
    exists = (
        db.query(models.Task)
        .filter(models.Task.title == title, models.Task.user_id == owner.id)
        .first()
    )
    if exists:
        continue
    db.add(models.Task(
        title=title,
        description=description,
        status=status,
        priority=priority,
        user_id=owner.id,
        # משימות של המשתמש משויכות לפרויקט ההדגמה שלו
        project_id=project.id if owner.id == demo_user.id else None,
        due_date=date.today() + timedelta(days=days),
        estimated_hours=hours,
    ))
    created += 1

db.commit()
print(f"נוצרו {created} משימות לדוגמה")
db.close()
