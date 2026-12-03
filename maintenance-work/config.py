import os

# Database connection URL (kept configurable via environment variable)
DATABASE_URL: str = os.environ.get('DATABASE_URL', 'postgresql://localhost/maintenance')

# SLA response targets (TDD Section 19 / Business Rule R-02)
P1_RESPONSE_MIN: int = 30
P2_RESPONSE_HOURS: int = 2
P3_RESPONSE_HOURS: int = 8
P4_RESPONSE_WORKDAYS: int = 3

# Repeat failure lookback window in days (Business Rule R-07)
REPEAT_WINDOW_DAYS: int = 30

# Optional webhook endpoint for P1 supervisor SLA alerts
SLA_ALERT_URL: str = os.environ.get('SLA_ALERT_URL', 'https://jsonplaceholder.typicode.com/posts')
