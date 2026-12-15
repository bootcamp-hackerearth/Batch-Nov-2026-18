import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from models import Base

load_dotenv()

database_url = URL.create(
    drivername="mysql+pymysql",
    username="root",
    password=os.getenv("DB_PASSWORD"),
    host="localhost",
    port=3306,
    database="maintenance_work"
)

engine = create_engine(database_url, echo=True)


if __name__ == "__main__":
    Base.metadata.create_all(engine)
    print("Tables created successfully!")