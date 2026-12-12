
questions = [
    ("Which keyword is used to define a function?",
     ["A. function", "B. def", "C. fun", "D. define"], "B"),

    ("What does return do?",
     ["A. Prints a value", "B. Stops Python", "C. Sends a value back", "D. Creates a loop"], "C"),

    ("Which function gives the type of a variable?",
     ["A. type()", "B. print()", "C. input()", "D. len()"], "A"),

    ("What is the output of range(5)?",
     ["A. 1 to 5", "B. 0 to 4", "C. 0 to 5", "D. 1 to 4"], "B"),

    ("Which keyword is used for a global variable?",
     ["A. local", "B. outer", "C. global", "D. public"], "C"),

    ("Which keyword modifies an enclosing function variable?",
     ["A. global", "B. nonlocal", "C. local", "D. return"], "B"),

    ("What is a local variable?",
     ["A. A variable inside a function", "B. A global variable",
      "C. A constant", "D. A list"], "A"),

    ("Which symbol is used for exponentiation?",
     ["A. ^", "B. //", "C. **", "D. %"], "C"),

    ("Which method converts text to uppercase?",
     ["A. lower()", "B. upper()", "C. title()", "D. split()"], "B"),

    ("Which loop runs while a condition is true?",
     ["A. for", "B. if", "C. while", "D. def"], "C"),

    ("What does len() return?",
     ["A. Type", "B. Length", "C. Value", "D. Index"], "B"),

    ("What is a list comprehension?",
     ["A. A short way to create a list",
      "B. A function", "C. A loop only", "D. A class"], "A"),

    ("Which brackets are used in a list comprehension?",
     ["A. {}", "B. ()", "C. []", "D. <>"], "C"),

    ("What is the output of 10 % 3?",
     ["A. 3", "B. 1", "C. 0", "D. 2"], "B"),

    ("Which keyword is used to exit a loop?",
     ["A. stop", "B. exit", "C. break", "D. return"], "C"),

    ("Which keyword skips the current loop iteration?",
     ["A. continue", "B. pass", "C. break", "D. skip"], "A"),

    ("What does a function docstring describe?",
     ["A. Variable value", "B. Function purpose",
      "C. Loop count", "D. File name"], "B"),

    ("Which comprehension creates a set?",
     ["A. [x for x in values]",
      "B. {x: x for x in values}",
      "C. {x for x in values}",
      "D. (x for x in values)"], "C"),

    ("What is the result of 2 ** 3?",
     ["A. 5", "B. 6", "C. 8", "D. 9"], "C"),

    ("Which function reads user input?",
     ["A. read()", "B. input()", "C. scan()", "D. get()"], "B")
]

score = 0

print("WEEK 1 PYTHON QUIZ")
print("------------------")

for number, question in enumerate(questions, start=1):
    print(f"\nQuestion {number}: {question[0]}")

    for option in question[1]:
        print(option)

    answer = input("Enter your answer (A/B/C/D): ").upper()

    if answer == question[2]:
        print("Correct!")
        score += 1
    else:
        print("Wrong! Correct answer:", question[2])

print("\nQUIZ RESULT")
print("Total questions:", len(questions))
print("Correct answers:", score)
print("Wrong answers:", len(questions) - score)
print("Your score:", f"{score}/{len(questions)}")
