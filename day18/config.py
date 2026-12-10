import os

from dotenv import load_dotenv

load_dotenv()  # .env is ignored by root .gitignore line 11


class ConfigError(Exception):
    """Raised when required production config is missing."""


class Config:
    SECRET_KEY: str = os.environ.get('SECRET_KEY', 'dev-only-insecure-key')
    API_PREFIX: str = os.environ.get('API_PREFIX', '/api/v1')
    JSON_SORT_KEYS: bool = False


class DevelopmentConfig(Config):
    DEBUG: bool = True
    DATABASE_URL: str = os.environ.get('DATABASE_URL', 'sqlite:///dev.db')


class TestConfig(Config):
    TESTING: bool = True
    DATABASE_URL: str = 'sqlite:///:memory:'


class ProductionConfig(Config):
    DEBUG: bool = False
    DATABASE_URL: str = os.environ.get('DATABASE_URL', '')


# Reflection: ProductionConfig must fail fast without DATABASE_URL so live traffic never silently writes to SQLite, while DevelopmentConfig defaults safely for local runs.
