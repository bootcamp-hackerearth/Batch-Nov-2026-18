
from collections import Counter

text = input("Enter a sentence: ")

character_count = Counter(text)

print("\nCharacter Count:")

for character, count in character_count.items():
    if character == " ":
        print("Space:", count)
    else:
        print(character, ":", count)
