import logging
import os
import re

from dotenv import load_dotenv

VALID_ID_PATTERN = re.compile(r"^T-\d{4}$")
ID_PATTERN = re.compile(r"T-\d{4}")
REDACT_PATTERN = re.compile(r"(T)-\d{4}")


def is_valid_id(tid: str) -> bool:
    return bool(VALID_ID_PATTERN.match(tid))


def extract_ids(text: str) -> list[str]:
    return ID_PATTERN.findall(text)


def redact(text: str) -> str:
    return REDACT_PATTERN.sub(r"\1-****", text)


# .env is matched by line 1 of .gitignore (".env" in the repo root).
load_dotenv()
data_dir = os.getenv("DATA_DIR")
log_level = os.getenv("LOG_LEVEL", "INFO")

for tid in ["T-1041", "T-9", "XT-1041", "T-10411"]:
    print(f"is_valid_id({tid}) -> {is_valid_id(tid)}")

text = "T-1041 passed, T-2210 failed"
print(f"extract_ids({text!r}) -> {extract_ids(text)}")
print(f"redact({text!r}) -> {redact(text)!r}")
print(f"DATA_DIR={data_dir}, LOG_LEVEL={log_level}")


# Task 2: real logging
log = logging.getLogger("assignment3")
log.setLevel(log_level)

formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s")

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

file_handler = logging.FileHandler("run.log")
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)

log.addHandler(console_handler)
log.addHandler(file_handler)

score = 1041
log.debug("debug message, score=%s", score)
log.info("info message, score=%s", score)
log.warning("warning message, score=%s", score)
log.error("error message, score=%s", score)
log.critical("critical message, score=%s", score)

try:
    int("not-a-number")
except ValueError as exc:
    log.exception("planted parsing failure: %s", exc)

log.info("program continued after the planted failure")

# 2026-12-01 16:49:28,572 INFO assignment3 info message, score=1041
# 2026-12-01 16:49:28,572 WARNING assignment3 warning message, score=1041
# 2026-12-01 16:49:28,572 ERROR assignment3 error message, score=1041
# 2026-12-01 16:49:28,573 CRITICAL assignment3 critical message, score=1041
# 2026-12-01 16:49:28,573 ERROR assignment3 planted parsing failure: invalid literal for int() with base 10: 'not-a-number'
# Traceback (most recent call last):
#   File "c:\Users\wisecat\Documents\CLIProject\assignment3_config_logging.py", line 63, in <module>
#     int("not-a-number")
#     ~~~^^^^^^^^^^^^^^^^
# ValueError: invalid literal for int() with base 10: 'not-a-number'
# 2026-12-01 16:49:28,574 INFO assignment3 program continued after the planted failure

# 2026-12-01 16:49:48,338 DEBUG assignment3 debug message, score=1041
# 2026-12-01 16:49:48,338 INFO assignment3 info message, score=1041
# 2026-12-01 16:49:48,338 WARNING assignment3 warning message, score=1041
# 2026-12-01 16:49:48,338 ERROR assignment3 error message, score=1041
# 2026-12-01 16:49:48,338 CRITICAL assignment3 critical message, score=1041
# 2026-12-01 16:49:48,338 ERROR assignment3 planted parsing failure: invalid literal for int() with base 10: 'not-a-number'
# Traceback (most recent call last):
#   File "c:\Users\wisecat\Documents\CLIProject\assignment3_config_logging.py", line 63, in <module>
#     int("not-a-number")
#     ~~~^^^^^^^^^^^^^^^^
# ValueError: invalid literal for int() with base 10: 'not-a-number'
# 2026-12-01 16:49:48,339 INFO assignment3 program continued after the planted failure

