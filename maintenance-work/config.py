# config.py: Environment configuration (database URL, secret key, SLA targets, repeat window, CORS).
import os

from dotenv import load_dotenv

load_dotenv()

# Database connection URL (set mysql+pymysql://... in .env for MySQL 8.4)
DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///maintenance.db')
SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-only-insecure-key')

# SLA response targets (TDD Section 19 / Business Rule R-02)
P1_RESPONSE_MIN = int(os.environ.get('P1_RESPONSE_MIN', '30'))
P2_RESPONSE_HOURS = int(os.environ.get('P2_RESPONSE_HOURS', '2'))
P3_RESPONSE_HOURS = int(os.environ.get('P3_RESPONSE_HOURS', '8'))
P4_RESPONSE_WORKDAYS = int(os.environ.get('P4_RESPONSE_WORKDAYS', '3'))

# Repeat failure lookback window in days (Business Rule R-07)
REPEAT_WINDOW_DAYS = int(os.environ.get('REPEAT_WINDOW_DAYS', '30'))

# Optional webhook endpoint for P1 supervisor SLA alerts
SLA_ALERT_URL = os.environ.get('SLA_ALERT_URL', 'https://jsonplaceholder.typicode.com/posts')

# Allowed CORS origin(s) for browser client requests
_raw_origins = os.environ.get(
    'CORS_ORIGINS',
    'http://localhost:5001,http://127.0.0.1:5001,http://localhost:5500,http://127.0.0.1:5500',
)
CORS_ORIGINS = []
for origin in _raw_origins.split(','):
    clean_origin = origin.strip()
    if clean_origin:
        CORS_ORIGINS.append(clean_origin)
