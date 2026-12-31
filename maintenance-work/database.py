import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from models import Base

load_dotenv()

database_url = make_url(os.environ["DATABASE_URL"])

engine = create_engine(database_url, echo=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

if __name__ == "__main__":
    Base.metadata.create_all(engine)
    print("Tables created successfully!")