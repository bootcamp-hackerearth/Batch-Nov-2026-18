"""Configuration for the S2-T26 / S2-T29 library Flask-SQLAlchemy API."""

import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SQLALCHEMY_DATABASE_URI: str = os.environ.get('DATABASE_URL', 'sqlite:///library_api.db')
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    SECRET_KEY: str = os.environ.get('SECRET_KEY', 'dev-library-secret')
