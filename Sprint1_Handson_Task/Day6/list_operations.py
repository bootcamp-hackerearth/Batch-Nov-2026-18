


numbers = [10, 20, 30, 40, 50]

print("Original list:", numbers)

numbers.append(60)
print("After append:", numbers)

numbers.insert(1, 15)
print("After insert:", numbers)


numbers.remove(30)
print("After remove:", numbers)

numbers[0] = 5
print("After update:", numbers)


print("First element:", numbers[0])



original = [1, 2, 3]

reference_list = original
reference_list.append(4)

print("\nOriginal after reference change:", original)
print("Reference list:", reference_list)


copied_list = original.copy()
copied_list.append(5)

print("\nOriginal after copy change:", original)
print("Copied list:", copied_list)
