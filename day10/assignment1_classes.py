class Book:
    """Represent a book with title, author, and page count."""

    def __init__(self, title: str, author: str, pages: int) -> None:
        self.title = title
        self.author = author
        self.pages = pages

    def describe(self) -> str:
        """Return a short human-readable description of the book."""
        return f'{self.title} by {self.author} ({self.pages} pages)'

    # Stretch: estimate reading hours assuming 300 words per page
    def page_time(self, wpm: int = 250) -> float:
        """Estimate reading time in hours at a given words-per-minute pace."""
        total_words = self.pages * 300
        return round(total_words / (wpm * 60), 2)


class BrokenNote:
    """Deliberately omits `self` on show() to demonstrate the missing-self TypeError."""

    def __init__(self, text: str) -> None:
        self.text = text

    def show() -> str:  # type: ignore[misc]
        return 'broken'


class FixedNote:
    """Fixed version that accepts `self` as its first parameter."""

    def __init__(self, text: str) -> None:
        self.text = text

    def show(self) -> str:
        return self.text


# Why it broke and how it works:
# 1. Python automatically passes the instance (`self`) as the first positional argument
#    whenever you call `obj.method()`.
# 2. `BrokenNote.show()` declared 0 parameters, so receiving the hidden `self` caused
#    TypeError: BrokenNote.show() takes 0 positional arguments but 1 was given.


def main() -> None:
    b1 = Book('Fluent Python', 'Ramalho', 792)
    b2 = Book('Clean Code', 'Martin', 464)
    b3 = Book('Automate the Boring Stuff', 'Sweigart', 592)

    print('b1.__dict__ ->', b1.__dict__)
    print('b2.__dict__ ->', b2.__dict__)
    print('b3.__dict__ ->', b3.__dict__)

    # Instance independence: modifying b1 leaves b2 and b3 untouched
    b1.pages = 810
    print('After b1.pages = 810 -> b1:', b1.pages, '| b2:', b2.pages, '| b3:', b3.pages)

    # Identical call forms: instance dot-syntax vs explicit Class.method(instance)
    dot_call = b1.describe()
    cls_call = Book.describe(b1)
    assert dot_call == cls_call
    # Confirmed: b1.describe() and Book.describe(b1) return the exact same string.
    print('describe() ->', dot_call)
    print('reading time (hours) ->', b1.page_time())

    broken = BrokenNote('hello')
    try:
        broken.show()  # type: ignore[misc]
    except TypeError as exc:
        # Captured TypeError: BrokenNote.show() takes 0 positional arguments but 1 was given
        print('Captured missing-self error ->', exc)

    fixed = FixedNote('hello')
    print('FixedNote.show() ->', fixed.show())


if __name__ == '__main__':
    main()

# Reflection:
# 1. Bound behaviour: `Book` packages methods like `describe()` and `page_time()` right
#    alongside the data so operations stay attached to each book object.
# 2. Consistent blueprint & validation: `Book(...)` guarantees every instance starts with
#    the same attribute names (and can validate inputs in `__init__`), unlike a plain dict.
