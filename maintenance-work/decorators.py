import logging
import time
from functools import wraps

logger = logging.getLogger(__name__)


def logged(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        logger.info("calling %s", func.__name__)
        result = func(*args, **kwargs)
        logger.info("%s returned", func.__name__)
        return result

    return wrapper


def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        started = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - started) * 1000
            logger.debug("%s took %.3f ms", func.__name__, elapsed_ms)

    return wrapper
