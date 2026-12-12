
from collections import Counter
import re

# Read the text file
with open("sample_text.txt", "r") as file:
    text = file.read()

# Convert text to lowercase
text = text.lower()

# Extract words
words = re.findall(r"\b[a-z]+\b", text)

# Count word frequency
word_count = Counter(words)

# Display top 10 words
print("Top 10 Most Frequent Words:")

for word, count in word_count.most_common(10):
    print(word, ":", count)
