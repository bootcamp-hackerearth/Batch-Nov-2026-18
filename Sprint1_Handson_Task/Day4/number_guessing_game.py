
import random

secret_number = random.randint(1, 10)
attempts = 0

print("Welcome to the Number Guessing Game!")
print("Guess a number between 1 and 10.")

while True:
    guess = int(input("Enter your guess: "))
    attempts += 1

    if guess == secret_number:
        print("Congratulations! You guessed correctly.")
        print(f"Number of attempts: {attempts}")
        break
    elif guess < secret_number:
        print("Your guess is too low. Try again.")
    else:
        print("Your guess is too high. Try again.")
