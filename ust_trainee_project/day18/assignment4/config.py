import os

from dotenv import load_dotenv

load_dotenv()          # Day 13: copy values from .env into os.environ


class Config:
    """Base settings shared by every environment."""
    # Safe-to-lose DEV default; real value comes from .env
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-only-insecure-key')


class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///dev.db')


class TestConfig(Config):
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'     # separate, in-memory - never touches real data


class ProductionConfig(Config):
    DEBUG = False
    # REQUIRED: os.environ[...] has no default, so a missing value raises
    # KeyError immediately (fail fast, Day 12 style) instead of silently
    # running production against the wrong database.
    DATABASE_URL = os.environ['DATABASE_URL']


