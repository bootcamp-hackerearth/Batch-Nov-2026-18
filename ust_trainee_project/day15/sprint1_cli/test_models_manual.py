from gradebook.models import TraineeRecord
from gradebook.errors import ScoreRangeError

alice = TraineeRecord("Alice", 92)
bob = TraineeRecord("Bob", 55)

print(alice)
print(bob)

print("Alice grade:", alice.grade)
print("Bob grade:", bob.grade)

# Test independent tags
alice.tags.append("Python")

print("Alice tags:", alice.tags)
print("Bob tags:", bob.tags)

# Test invalid score
try:
    student = TraineeRecord("Eve", 150)
except ScoreRangeError as error:
    print("Error:", error)
    print("Invalid score:", error.payload)