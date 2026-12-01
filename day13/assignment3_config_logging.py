import logging
import os
from pathlib import Path
import re

from dotenv import load_dotenv

from gradebook import parse_line

# .gitignore ignores .env and .env.* (lines 8-9) and keeps .env.example (line 10).
load_dotenv(Path(__file__).parent / '.env')

ID_PATTERN = re.compile(r'^T-\d{4}$')


def is_valid_id(tid: str) -> bool:
    """Return True if tid matches T-####."""
    return ID_PATTERN.match(tid) is not None


def extract_ids(text: str) -> list[str]:
    """Return all T-#### IDs found in text."""
    return re.findall(r'\bT-\d{4}\b', text)


def redact(text: str) -> str:
    """Replace every T-#### ID in text with 'T-****'."""
    return re.sub(r'\b(T-)\d{4}\b', r'\1****', text)


def setup_logger(level_name: str) -> logging.Logger:
    """Set up a logger writing to console (from .env) and run.log (DEBUG)."""
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.DEBUG)

    console = logging.StreamHandler()
    console.setLevel(getattr(logging, level_name.upper(), logging.INFO))
    console.setFormatter(
        logging.Formatter('%(asctime)s %(levelname)-8s %(name)s: %(message)s')
    )

    file_handler = logging.FileHandler(Path(__file__).parent / 'run.log')
    file_handler.setLevel(logging.DEBUG)
    # Stretch: include %(funcName)s and %(lineno)d in the file format.
    file_handler.setFormatter(
        logging.Formatter('%(asctime)s %(levelname)-8s %(name)s [%(funcName)s:%(lineno)d]: %(message)s')
    )

    logger.addHandler(console)
    logger.addHandler(file_handler)
    return logger


def main() -> None:
    data_dir = Path(os.environ.get('DATA_DIR', 'data'))
    log = setup_logger(os.environ.get('LOG_LEVEL', 'INFO'))

    for tid in ['T-1041', 'T-9', 'XT-1041', 'T-10411']:
        log.debug('id check %s -> %s', tid, is_valid_id(tid))

    sample = 'T-1041 passed, T-2210 failed'
    ids = extract_ids(sample)
    masked = redact(sample)

    # All five log levels
    log.debug('data dir: %s', data_dir)
    log.info('extracted=%s | redacted=%s', ids, masked)
    log.warning('invalid IDs were skipped')
    log.error('sample error message')
    log.critical('sample critical message')

    # Planted parsing error logged with traceback
    try:
        parse_line('alice-92')
    except ValueError:
        log.exception('could not parse record')

    log.info('program kept running after error')


if __name__ == '__main__':
    main()


# Console outputs (run twice with no code changes, only LOG_LEVEL in .env):
#
# Run 1 (LOG_LEVEL=INFO):
# 2026-12-01 11:13:18,688 INFO     __main__: extracted=['T-1041', 'T-2210'] | redacted=T-**** passed, T-**** failed
# 2026-12-01 11:13:18,688 WARNING  __main__: invalid IDs were skipped
# 2026-12-01 11:13:18,688 ERROR    __main__: sample error message
# 2026-12-01 11:13:18,688 CRITICAL __main__: sample critical message
# 2026-12-01 11:13:18,689 ERROR    __main__: could not parse record
# Traceback (most recent call last):
#   ...
# ValueError: expected name:score, got alice-92
# 2026-12-01 11:13:18,696 INFO     __main__: program kept running after error
#
# Run 2 (LOG_LEVEL=DEBUG):
# 2026-12-01 11:13:18,853 DEBUG    __main__: id check T-1041 -> True
# 2026-12-01 11:13:18,853 DEBUG    __main__: id check T-9 -> False
# 2026-12-01 11:13:18,853 DEBUG    __main__: id check XT-1041 -> False
# 2026-12-01 11:13:18,853 DEBUG    __main__: id check T-10411 -> False
# 2026-12-01 11:13:18,853 DEBUG    __main__: data dir: data
# 2026-12-01 11:13:18,853 INFO     __main__: extracted=['T-1041', 'T-2210'] | redacted=T-**** passed, T-**** failed
# 2026-12-01 11:13:18,853 WARNING  __main__: invalid IDs were skipped
# 2026-12-01 11:13:18,853 ERROR    __main__: sample error message
# 2026-12-01 11:13:18,853 CRITICAL __main__: sample critical message
# 2026-12-01 11:13:18,854 ERROR    __main__: could not parse record
# Traceback (most recent call last):
#   ...
# ValueError: expected name:score, got alice-92
# 2026-12-01 11:13:18,859 INFO     __main__: program kept running after error
#
# Checked run.log: DEBUG lines (with [main:59], [main:66]) and the full ValueError
# traceback from log.exception() are saved there while the script kept running.
#
# Stretch:
# log.debug('x %s', v) only formats the string if DEBUG is actually enabled.
# f-strings evaluate before log.debug() is even called, wasting work when muted.
#
# Reflection:
# Because FileHandler writes DEBUG messages and full log.exception() tracebacks
# to run.log even when nobody is watching the console, we can open run.log after
# an issue at a client site and see the exact inputs and traceback right away.
