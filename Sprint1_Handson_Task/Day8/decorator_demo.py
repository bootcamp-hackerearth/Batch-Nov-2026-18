
from logging_decorator import log_execution
from timing_retry import timed, retry


@log_execution
@timed
def calculate_total(price, quantity):
    """Calculate the total price."""
    return price * quantity


@log_execution
@retry(max_attempts=3)
def get_stock_quantity():
    """Simulate a stock lookup that may fail."""
    return 50


print("Testing calculate_total:")

total = calculate_total(250, 4)
print("Total amount:", total)


print("\nTesting get_stock_quantity:")

try:
    quantity = get_stock_quantity()
    print("Available stock:", quantity)
except Exception as error:
    print("Stock lookup failed:", error)
