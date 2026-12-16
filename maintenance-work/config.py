import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

P1_RESPONSE_MIN = int(os.getenv("P1_RESPONSE_MIN", "30"))
P2_RESPONSE_HOURS = int(os.getenv("P2_RESPONSE_HOURS", "2"))
P3_RESPONSE_HOURS = int(os.getenv("P3_RESPONSE_HOURS", "8"))
P4_RESPONSE_WORKDAYS = int(os.getenv("P4_RESPONSE_WORKDAYS", "3"))
REPEAT_WINDOW_DAYS = int(os.getenv("REPEAT_WINDOW_DAYS", "30"))
