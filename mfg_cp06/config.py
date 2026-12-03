from __future__ import annotations

import os
from pathlib import Path


def _load_dotenv(dotenv_path: Path = Path(".env")) -> None:
    """Load simple KEY=VALUE entries from .env into os.environ if not already set."""
    if not dotenv_path.exists():
        return
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def _get_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return int(raw.strip())


_load_dotenv()

DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///mfg_cp06.db")
P1_RESPONSE_MIN: int = _get_int("P1_RESPONSE_MIN", 30)
P2_RESPONSE_HOURS: int = _get_int("P2_RESPONSE_HOURS", 2)
P3_RESPONSE_HOURS: int = _get_int("P3_RESPONSE_HOURS", 8)
P4_RESPONSE_WORKDAYS: int = _get_int("P4_RESPONSE_WORKDAYS", 3)
REPEAT_WINDOW_DAYS: int = _get_int("REPEAT_WINDOW_DAYS", 30)