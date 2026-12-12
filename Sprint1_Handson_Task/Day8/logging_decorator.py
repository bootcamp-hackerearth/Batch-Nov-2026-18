
from functools import wraps


def log_execution(func):
    """Log when a function starts and finishes."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Starting function: {func.__name__}")

        result = func(*args, **kwargs)

        print(f"Finished function: {func.__name__}")

        return result

    return wrapper


@log_execution
def greet(name):
    print(f"Hello, {name}!")


@log_execution
def add(a, b):
    return a + b


greet("Giritharan")

result = add(10, 20)
print("Addition result:", result)
