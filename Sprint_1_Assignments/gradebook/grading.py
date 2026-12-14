from .parsing import PASS_MARK


def grade(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= PASS_MARK:
        return "C"
    return "F"


if __name__ == "__main__":
    print(f"Demo grade(75) gives grade as {grade(75)}")
