
def even_numbers(limit):
    for number in range(1, limit + 1):
        if number % 2 == 0:
            yield number


print("Even Numbers:")

for number in even_numbers(20):
    print(number)
