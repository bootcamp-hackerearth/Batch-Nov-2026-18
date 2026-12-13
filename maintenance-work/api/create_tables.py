from api.database import Base, engine
from api import models


def create_tables():
    Base.metadata.create_all(bind=engine)
    print("MySQL tables created successfully.")


if __name__ == "__main__":
    create_tables()