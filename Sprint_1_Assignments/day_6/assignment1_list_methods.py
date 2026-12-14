def demonstrate_methods() -> None:
    """Demonstrate the major list methods, all of which mutate in place."""
    scores = [85, 42, 91, 67, 78, 55, 96]
    print(f"start              -> {scores}")

    scores.append(88)
    print(f"append(88)         -> {scores}  # adds one item to the end")

    scores.insert(0, 100)
    print(f"insert(0, 100)     -> {scores}  # inserts at index 0")

    scores.extend([72, 65])
    print(f"extend([72, 65])   -> {scores}  # adds each item from the iterable")

    scores.remove(42)
    print(f"remove(42)         -> {scores}  # removes the first matching value")

    removed = scores.pop()
    print(f"pop()              -> {scores}  # removed {removed} from the end")

    removed = scores.pop(0)
    print(f"pop(0)             -> {scores}  # removed {removed} from the front")

    position = scores.index(88)
    print(f"index(88)          -> {position}  # first position of 88")

    occurrences = scores.count(88)
    print(f"count(88)          -> {occurrences}  # number of 88s in the list")

    copied = scores.copy()
    copied.clear()
    print(f"copy.clear()       -> copy={copied}, original={scores}")
    print("                      # clear() emptied the copy, not the original")


def demonstrate_mutation_fixes() -> None:
    """Show why in-place list methods return None, and how to fix each case."""
    # Bug A: sort() sorts in place and returns None, so sorted_names is None.
    names = ["Charlie", "Alice", "Bob"]
    print(f"Bug A  -> {names.sort()!r}  # sort() returns None, not the list")

    # Fix A1: call sort() for its side effect, then use the mutated list.
    names = ["Charlie", "Alice", "Bob"]
    names.sort()
    sorted_names = names
    print(f"Fix A1 -> {sorted_names}  # sort in place, then assign")

    # Fix A2: sorted() returns a new list and leaves names untouched.
    names = ["Charlie", "Alice", "Bob"]
    sorted_names = sorted(names)
    print(f"Fix A2 -> {sorted_names}  # sorted() returns a new list")

    # Bug B: append() also mutates in place and returns None.
    data = [1, 2, 3]
    print(f"Bug B  -> {data.append(4)!r}  # append() returns None, not the list")

    # Fix B1: append for the side effect, then assign the same list.
    data = [1, 2, 3]
    data.append(4)
    new_data = data
    print(f"Fix B1 -> {new_data}  # append in place, then assign")

    # Fix B2: concatenation builds a new list without mutating data.
    data = [1, 2, 3]
    new_data = data + [4]
    print(f"Fix B2 -> {new_data}  # original stays {data}")

    # Bug C: reverse() mutates in place and returns None too.
    items = [5, 3, 1, 4, 2]
    print(f"Bug C  -> {items.reverse()!r}  # reverse() returns None, not the list")

    # Fix C1: reverse for the side effect, then assign the mutated list.
    items = [5, 3, 1, 4, 2]
    items.reverse()
    result = items
    print(f"Fix C1 -> {result}  # reverse in place, then assign")

    # Fix C2: reversed() returns an iterator; list() materialises it.
    items = [5, 3, 1, 4, 2]
    result = list(reversed(items))
    print(f"Fix C2 -> {result}  # original stays {items}")


if __name__ == "__main__":
    demonstrate_methods()
    print()
    demonstrate_mutation_fixes()
