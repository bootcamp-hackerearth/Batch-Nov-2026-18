# config.py: Loads environment configuration (DB_PATH, SLA hours, repeat window, API URL).
# Exports module-level constants used across the application.
import os

from dotenv import load_dotenv

load_dotenv()

# Database connection URL (set mysql+pymysql://... in .env for MySQL 8.4)
DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///maintenance.db')

# SLA response targets (TDD Section 19 / Business Rule R-02)
P1_RESPONSE_MIN = 30
P2_RESPONSE_HOURS = 2
P3_RESPONSE_HOURS = 8
P4_RESPONSE_WORKDAYS = 3

# Repeat failure lookback window in days (Business Rule R-07)
REPEAT_WINDOW_DAYS = 30

# Optional webhook endpoint for P1 supervisor SLA alerts
SLA_ALERT_URL = os.environ.get('SLA_ALERT_URL', 'https://jsonplaceholder.typicode.com/posts')

# End of config.py: Exports SLA_HOURS, REPEAT_WINDOW_DAYS, REPEAT_THRESHOLD, API_BASE_URL, DB_PATH.
