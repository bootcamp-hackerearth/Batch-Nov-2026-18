"""Environment configs with an isolated TestConfig database (Day 24)."""

import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    SECRET_KEY: str = os.environ.get('SECRET_KEY', 'dev-day24-secret')
    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.environ.get('CORS_ORIGINS', 'http://localhost:5001').split(',')
        if origin.strip()
    ]


class DevelopmentConfig(Config):
    SQLALCHEMY_DATABASE_URI: str = os.environ.get('DATABASE_URL', 'sqlite:///day24_dev.db')


class TestConfig(Config):
    TESTING: bool = True
    # Separate disposable test database — never shares data with DevelopmentConfig.
    SQLALCHEMY_DATABASE_URI: str = os.environ.get('TEST_DATABASE_URL', 'sqlite:///:memory:')
