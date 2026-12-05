import os


def _env_value(key, default):
    """Read an environment variable when set, falling back to default."""
    raw = os.environ.get(key)
    return raw if raw else default


# Configurable database connection URL
DATABASE_URL = _env_value(
    "DATABASE_URL", "postgresql://localhost/maintenance"
)

# SLA targets by priority tier (R-02)
P1_RESPONSE_MIN = 30
P2_RESPONSE_HOURS = 2
P3_RESPONSE_HOURS = 8
P4_RESPONSE_WORKDAYS = 3

# Window in days for detecting repeat asset/cause failures (R-07)
REPEAT_WINDOW_DAYS = 30

# Webhook target for P1 supervisor SLA notifications
SLA_ALERT_URL = _env_value(
    "SLA_ALERT_URL", "https://jsonplaceholder.typicode.com/posts"
)