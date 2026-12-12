
from collections import defaultdict

employees = [
    ("Arun", "IT"),
    ("Bala", "HR"),
    ("Kumar", "IT"),
    ("David", "Finance"),
    ("Ravi", "HR"),
    ("John", "Finance")
]

grouped_employees = defaultdict(list)

# Group employees by department
for name, department in employees:
    grouped_employees[department].append(name)

# Display grouped records
print("Employees Grouped by Department:")

for department, names in grouped_employees.items():
    print(department, ":", names)
