import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from dotenv import load_dotenv
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7

ACCESS_TYPE = "access"
REFRESH_TYPE = "refresh"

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
        "type": ACCESS_TYPE,
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "type": REFRESH_TYPE,
        "iat": now,
        "exp": now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def _decode_token(token: str, expected_type: str) -> dict | None:
    """מפענחת טוקן ומחזירה את ה-payload רק אם ה-type שלו תואם למצופה."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        return None
    if payload.get("type") != expected_type:
        return None
    return payload


def decode_access_token(token: str) -> dict | None:
    return _decode_token(token, ACCESS_TYPE)


def decode_refresh_token(token: str) -> dict | None:
    return _decode_token(token, REFRESH_TYPE)
