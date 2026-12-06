import os
from pathlib import Path


ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


def load_environment() -> None:

    if not ENV_FILE.exists():
        return

    with open(ENV_FILE, "r", encoding="utf-8") as file:

        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if "=" in line:
                key, value = line.split("=", 1)

                key = key.strip()
                value = value.strip().strip('"').strip("'")

                if key not in os.environ:
                    os.environ[key] = value


def get_int_setting(name: str, default: int) -> int:

    value = os.getenv(name, str(default))

    try:
        return int(value)
    except ValueError:
        raise ValueError(
            f"{name} must contain a valid integer. Received: {value}"
        )


load_environment()


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://localhost/maintenance"
)

P1_RESPONSE_MIN = get_int_setting("P1_RESPONSE_MIN", 30)
P2_RESPONSE_HOURS = get_int_setting("P2_RESPONSE_HOURS", 2)
P3_RESPONSE_HOURS = get_int_setting("P3_RESPONSE_HOURS", 8)
P4_RESPONSE_WORKDAYS = get_int_setting("P4_RESPONSE_WORKDAYS", 3)

REPEAT_WINDOW_DAYS = get_int_setting("REPEAT_WINDOW_DAYS", 30)