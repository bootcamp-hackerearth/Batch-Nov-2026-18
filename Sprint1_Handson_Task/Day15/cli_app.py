
def calculate_total(marks: list[int]) -> int:
    return sum(marks)


def calculate_average(marks: list[int]) -> float:
    if not marks:
        raise ValueError("Marks list cannot be empty.")

    return sum(marks) / len(marks)


def get_result(average: float) -> str:
    if average >= 60:
        return "Pass"
    return "Fail"


def main() -> None:
    marks = [80, 75, 90]

    total = calculate_total(marks)
    average = calculate_average(marks)
    result = get_result(average)

    print("Total:", total)
    print("Average:", average)
    print("Result:", result)


if __name__ == "__main__":
    main()
