
def is_palindrome(text):
    cleaned_text = text.lower().replace(" ", "")
    return cleaned_text == cleaned_text[::-1]


def count_words(text):
    words = text.split()
    return len(words)


def title_case(text):
    return text.title()


# Get input from the user
user_text = input("Enter a sentence: ")

# Palindrome check
if is_palindrome(user_text):
    print("The text is a palindrome.")
else:
    print("The text is not a palindrome.")

# Word count
print("Word count:", count_words(user_text))

# Title case
print("Title case:", title_case(user_text))
