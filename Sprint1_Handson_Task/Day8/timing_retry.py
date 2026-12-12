
from functools import wraps
from time import perf_counter


def timed(func):
    """Measure and display function execution time."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = perf_counter()

        result = func(*args, **kwargs)

        end_time = perf_counter()

        print(
            f"Execution time: {end_time - start_time:.4f} seconds"
        )

        return result

    return wrapper


def retry(max_attempts):
    """Retry a function when it raises an exception."""

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    print(f"Attempt {attempt}")
                    return func(*args, **kwargs)

                except Exception as error:
                    print("Error:", error)

                    if attempt == max_attempts:
                        raise

            return None

        return wrapper

    return decorator


# Test timed decorator
@timed
def calculate_sum():
    total = sum(range(1, 1000001))
    return total


# Test retry decorator
@retry(max_attempts=3)
def divide_numbers(a, b):
    return a / b


print("Sum:", calculate_sum())

try:
    print("Division result:", divide_numbers(10, 0))
except ZeroDivisionError:
    print("All retry attempts failed.")
