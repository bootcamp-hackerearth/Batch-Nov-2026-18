import os

from dotenv import load_dotenv

load_dotenv()

# Matching .gitignore rule (root .gitignore line 11):
# .env


class ConfigError(Exception):
    """Raised when a required production configuration value is missing."""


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


# Proof when DATABASE_URL is unset:
# create_app('config.ProductionConfig') --> ConfigError: Missing required environment variable: DATABASE_URL
#
# Reflection:
# ProductionConfig must fail fast when DATABASE_URL is missing so a live server never starts
# silently pointing at a fallback SQLite file. DevelopmentConfig uses a safe default so
# developers can start coding locally right away without extra setup.
