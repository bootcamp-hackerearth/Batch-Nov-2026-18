import os
from urllib.parse import quote_plus


def _build_mysql_uri(db_env_var: str, default_db: str) -> str:
  user = os.getenv("MYSQL_USER", "root")
  password = quote_plus(os.getenv("MYSQL_PASSWORD", ""))
  host = os.getenv("MYSQL_HOST", "127.0.0.1")
  port = os.getenv("MYSQL_PORT", "3306")
  database = os.getenv(db_env_var, default_db)
  return f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"


class BaseConfig:
  SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
  SQLALCHEMY_TRACK_MODIFICATIONS = False
  DB_ENV_VAR = "MYSQL_DB"
  DEFAULT_DB = "mfg_cp06_db"

  @classmethod
  def init_app_config(cls, app) -> None:
    app.config["SQLALCHEMY_DATABASE_URI"] = _build_mysql_uri(
        cls.DB_ENV_VAR, cls.DEFAULT_DB
    )


class DevConfig(BaseConfig):
  DEBUG = True
  DB_ENV_VAR = "MYSQL_DB"
  DEFAULT_DB = "mfg_cp06_db"


class TestConfig(BaseConfig):
  TESTING = True
  DEBUG = False
  DB_ENV_VAR = "TEST_MYSQL_DB"
  DEFAULT_DB = "mfg_cp06_test_db"


class ProdConfig(BaseConfig):
  DEBUG = False
  TESTING = False
  DB_ENV_VAR = "MYSQL_DB"
  DEFAULT_DB = "mfg_cp06_db"


CONFIG_MAP = {
    "dev": DevConfig,
    "development": DevConfig,
    "test": TestConfig,
    "testing": TestConfig,
    "prod": ProdConfig,
    "production": ProdConfig,
}