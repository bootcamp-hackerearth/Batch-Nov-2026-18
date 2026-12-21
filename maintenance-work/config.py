import os


class BaseConfig:
  SQLALCHEMY_TRACK_MODIFICATIONS = False
  SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-insecure-key")
  P1_RESPONSE_MIN = int(os.getenv("P1_RESPONSE_MIN", "30"))
  P2_RESPONSE_HOURS = int(os.getenv("P2_RESPONSE_HOURS", "2"))
  P3_RESPONSE_HOURS = int(os.getenv("P3_RESPONSE_HOURS", "8"))
  P4_RESPONSE_WORKDAYS = int(os.getenv("P4_RESPONSE_WORKDAYS", "3"))
  REPEAT_WINDOW_DAYS = int(os.getenv("REPEAT_WINDOW_DAYS", "30"))
  SLA_ALERT_URL = os.getenv(
      "SLA_ALERT_URL", "https://jsonplaceholder.typicode.com/posts"
  )


class DevelopmentConfig(BaseConfig):
  SQLALCHEMY_DATABASE_URI = os.getenv(
      "DATABASE_URL",
      "mysql+pymysql://root@127.0.0.1:3306/mfg_cp06_db",
  )


class TestingConfig(BaseConfig):
  TESTING = True
  SQLALCHEMY_DATABASE_URI = os.getenv(
      "TEST_DATABASE_URL",
      "mysql+pymysql://root@127.0.0.1:3306/mfg_cp06_test_db",
  )


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "test": TestingConfig,
}