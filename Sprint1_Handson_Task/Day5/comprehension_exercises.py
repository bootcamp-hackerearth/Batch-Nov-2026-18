
# 1. Create a list of numbers from 1 to 10
numbers = [x for x in range(1, 11)]
print("1. Numbers:", numbers)


# 2. Create a list of even numbers
even_numbers = [x for x in range(1, 21) if x % 2 == 0]
print("2. Even numbers:", even_numbers)


# 3. Create a list of odd numbers
odd_numbers = [x for x in range(1, 21) if x % 2 != 0]
print("3. Odd numbers:", odd_numbers)


# 4. Find the squares of numbers
squares = [x ** 2 for x in range(1, 6)]
print("4. Squares:", squares)


# 5. Convert words to uppercase
words = ["python", "java", "sql"]
uppercase_words = [word.upper() for word in words]
print("5. Uppercase:", uppercase_words)


# 6. Find words with more than four characters
names = ["Ram", "Arun", "Kumar", "David"]
long_names = [name for name in names if len(name) > 4]
print("6. Long names:", long_names)


# 7. Create a list of numbers divisible by 5
multiples = [x for x in range(1, 51) if x % 5 == 0]
print("7. Multiples of 5:", multiples)


# 8. Convert temperatures from Celsius to Fahrenheit
celsius = [0, 10, 20, 30]
fahrenheit = [(temp * 9/5) + 32 for temp in celsius]
print("8. Fahrenheit:", fahrenheit)


# 9. Create a set of unique numbers
values = [1, 2, 2, 3, 4, 4, 5]
unique_values = {x for x in values}
print("9. Unique values:", unique_values)


# 10. Create a dictionary of numbers and their squares
square_dict = {x: x ** 2 for x in range(1, 6)}
print("10. Square dictionary:", square_dict)
