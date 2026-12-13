import os
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()

url = URL.create(
    "mysql+pymysql",
    username="root",
    password=os.getenv("DB_PASSWORD"),
    host="localhost",
    port=3306,
    database="maintenance_db",
)

engine = create_engine(url)
SessionLocal = sessionmaker(bind=engine)

class Base(DeclarativeBase):
    pass