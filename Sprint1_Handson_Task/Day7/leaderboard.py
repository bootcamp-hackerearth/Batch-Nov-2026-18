
from collections import namedtuple

# Create a namedtuple
Student = namedtuple("Student", ["name", "score"])

students = [
    Student("Arun", 85),
    Student("Bala", 92),
    Student("Kumar", 78),
    Student("David", 95),
    Student("Ravi", 88)
]

# Sort students by score in descending order
leaderboard = sorted(
    students,
    key=lambda student: student.score,
    reverse=True
)

# Display leaderboard
print("STUDENT LEADERBOARD")
print("-------------------")

for rank, student in enumerate(leaderboard, start=1):
    print(
        f"{rank}. {student.name} - {student.score}"
    )
