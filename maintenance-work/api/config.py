import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ["SECRET_KEY"]
    P1_RESPONSE_MIN = int(os.getenv("P1_RESPONSE_MIN", "30"))
    P2_RESPONSE_HOURS = int(os.getenv("P2_RESPONSE_HOURS", "2"))
    P3_RESPONSE_HOURS = int(os.getenv("P3_RESPONSE_HOURS", "8"))
    P4_RESPONSE_WORKDAYS = int(os.getenv("P4_RESPONSE_WORKDAYS", "3"))
    REPEAT_WINDOW_DAYS = int(os.getenv("REPEAT_WINDOW_DAYS", "30"))
