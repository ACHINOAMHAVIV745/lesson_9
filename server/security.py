import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from dotenv import load_dotenv
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# bcrypt מגביל סיסמה ל-72 בייטים. חותכים במקום לזרוק ValueError.
BCRYPT_MAX_BYTES = 72


def hash_password(password: str) -> str:
    """מקבלת סיסמה גלויה ומחזירה hash לשמירה ב-DB."""
    raw = password.encode("utf-8")[:BCRYPT_MAX_BYTES]
    return bcrypt.hashpw(raw, bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """משווה סיסמה ל-hash. מחזירה False ולא זורקת חריגה על קלט פסול."""
    if not plain or not hashed:
        return False
    try:
        raw = plain.encode("utf-8")[:BCRYPT_MAX_BYTES]
        return bcrypt.checkpw(raw, hashed.encode("utf-8"))
    except (ValueError, TypeError):
        # hash פגום או בפורמט לא נתמך — לא מאשרים התחברות
        return False


def create_access_token(user_id: int, role: str) -> str:
    """ה-role בטוקן הוא להצגה בצד הלקוח בלבד; השרת בודק הרשאות מה-DB."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        return None

