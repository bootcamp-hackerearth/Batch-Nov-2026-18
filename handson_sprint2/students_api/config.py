"""Environment-backed configuration classes (S2-T05)."""

import os


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')
    CORS_ORIGINS = [os.environ.get('CORS_ORIGIN', 'http://localhost:5001')]
    TESTING = False
    DEBUG = False


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True


class ProductionConfig(Config):
    DEBUG = False
