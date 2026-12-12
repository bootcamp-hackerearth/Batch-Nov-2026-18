

students_a = {101, 102, 103, 104, 105}
students_b = {104, 105, 106, 107, 108}

print("Students in Group A:", students_a)
print("Students in Group B:", students_b)

# Union: all unique student IDs
print("\nUnion:", students_a.union(students_b))

# Intersection: common student IDs
print("Intersection:", students_a.intersection(students_b))

# Difference: students only in Group A
print("Difference (A - B):", students_a.difference(students_b))

# Symmetric difference: students in either group, but not both
print("Symmetric Difference:", students_a.symmetric_difference(students_b))
