import os


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/maintenance"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    P1_RESPONSE_MIN = int(os.getenv("P1_RESPONSE_MIN", "30"))
    P2_RESPONSE_HOURS = int(os.getenv("P2_RESPONSE_HOURS", "2"))
    P3_RESPONSE_HOURS = int(os.getenv("P3_RESPONSE_HOURS", "8"))
    P4_RESPONSE_WORKDAYS = int(os.getenv("P4_RESPONSE_WORKDAYS", "3"))
    REPEAT_WINDOW_DAYS = int(os.getenv("REPEAT_WINDOW_DAYS", "30"))
