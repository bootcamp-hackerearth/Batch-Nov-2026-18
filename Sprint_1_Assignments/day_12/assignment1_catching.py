from pathlib import Path


def safe_load(path: str) -> list[int]:
    f = None
    try:
        f = open(path, encoding="utf-8")
        scores = [int(line) for line in f]
    except ValueError:
        print(f"corrupt file: {path}")
        return []
    else:
        print(f"{len(scores)} scores loaded")
        return scores
    finally:
        if f:
            f.close()
            print("closed")


def main() -> None:
    try:
        int("abc")
    except ValueError as e:
        print(f"ValueError: {e}")

    try:
        len(42)
    except TypeError as e:
        print(f"TypeError: {e}")

    try:
        {"name": "Alice"}["missing"]
    except KeyError as e:
        print(f"KeyError: {e}")

    try:
        [1, 2, 3][10]
    except IndexError as e:
        print(f"IndexError: {e}")

    try:
        "hello".length
    except AttributeError as e:
        print(f"AttributeError: {e}")

    try:
        open("missing.txt")
    except FileNotFoundError as e:
        print(f"FileNotFoundError: {e}")

    # KeyError and IndexError both inherit from LookupError (Day 10),
    # so one parent-class handler catches either child exception.
    try:
        {"name": "Alice"}["missing"]
    except LookupError:
        print("LookupError caught both — parent catches children")

    try:
        [1, 2, 3][10]
    except LookupError:
        print("LookupError caught both — parent catches children")

    # Test fixtures, written in code so the demo is self-contained.
    Path("good.txt").write_text("92\n55\n78\n", encoding="utf-8")
    Path("corrupt.txt").write_text("92\nabc\n78\n", encoding="utf-8")

    print()
    # else prints the count, then finally prints 'closed' before the return
    # value reaches the caller -- 'closed' appears on the success path too.
    print(f"safe_load('good.txt') -> {safe_load('good.txt')}")
    print(f"safe_load('corrupt.txt') -> {safe_load('corrupt.txt')}")

    # A missing file is the caller's path problem, not corrupt content, so
    # safe_load does NOT catch FileNotFoundError -- it propagates and names
    # the real cause instead of silently returning [].
    try:
        safe_load("does_not_exist.txt")
    except FileNotFoundError as e:
        print(f"safe_load('does_not_exist.txt') -> FileNotFoundError: {e}")


if __name__ == "__main__":
    main()
