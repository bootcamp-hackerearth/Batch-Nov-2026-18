
from itertools import islice


def fibonacci():
    first = 0
    second = 1

    while True:
        yield first

        first, second = second, first + second


print("First 10 Fibonacci Numbers:")

for number in islice(fibonacci(), 10):
    print(number)
