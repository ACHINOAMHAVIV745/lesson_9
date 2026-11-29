from database import SessionLocal
import models
from security import hash_password

db = SessionLocal()
email = "admin@example.com"

user = db.query(models.User).filter(models.User.email == email).first()
if user:
    user.role = "admin"
    print("המשתמש כבר קיים - עודכן למנהל")
else:
    db.add(models.User(
        name="Admin",
        email=email,
        userName="admin",
        password=hash_password("Admin123!"),
        role="admin",
    ))
    print("נוצר מנהל: admin@example.com / Admin123!")

db.commit()
db.close()