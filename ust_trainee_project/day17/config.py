import os
from dotenv import load_dotenv

load_dotenv()

# .gitignore verification (Assignment 2):
# Matching line in repo root .gitignore: .env


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-only-insecure-key')
    JSON_SORT_KEYS = False
    API_PREFIX = '/api/v1'  # Stretch (Assignment 4): shared version prefix


class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///dev.db')


class TestConfig(Config):
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'


class ProductionConfig(Config):
    DEBUG = False
    # Fail fast: raises KeyError immediately if DATABASE_URL is missing
    DATABASE_URL = os.environ['DATABASE_URL']

# DevelopmentConfig uses os.environ.get(..., default) so developers can run the app
# locally right away without setup friction. ProductionConfig uses os.environ['DATABASE_URL']
# so the server fails fast at startup rather than silently falling back to a local SQLite
# database or weak default in production.