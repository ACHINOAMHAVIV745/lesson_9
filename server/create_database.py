import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

load_dotenv()

url = make_url(os.getenv("DATABASE_URL"))
db_name = url.database

# מתחברים למסד "postgres" (קיים תמיד), כי אי אפשר להתחבר למסד שעוד לא קיים
admin_engine = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")

with admin_engine.connect() as conn:
    exists = conn.execute(
        text("SELECT 1 FROM pg_database WHERE datname = :name"),
        {"name": db_name},
    ).scalar()

    if exists:
        print(f"המסד '{db_name}' כבר קיים")
    else:
        conn.execute(text(f'CREATE DATABASE "{db_name}"'))
        print(f"המסד '{db_name}' נוצר בהצלחה")