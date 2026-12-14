
def add_numbers(a: int, b: int) -> int:
    return a + b


def calculate_average(scores: list[int]) -> float:
    if len(scores) == 0:
        return 0.0

    return sum(scores) / len(scores)


def display_student(name: str, score: int) -> None:
    print("Student:", name)
    print("Score:", score)


result = add_numbers(10, 20)
print("Addition:", result)

scores = [80, 90, 75, 85]
average = calculate_average(scores)
print("Average:", average)

display_student("Giri", 85)
