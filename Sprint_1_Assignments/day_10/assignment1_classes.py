class Book:
    """A book with a title, author, and page count."""

    def __init__(self, title: str, author: str, pages: int) -> None:
        """Store the title, author, and page count."""
        self.title = title
        self.author = author
        self.pages = pages

    def describe(self) -> str:
        """Return a one-line description of the book."""
        return f"'{self.title}' by {self.author}, {self.pages} pages"


class BrokenGreeter:
    """Deliberately forgets ``self`` to reproduce the classic TypeError."""

    def greet(name: str) -> str:
        """Greet ``name`` -- but the missing ``self`` breaks instance calls."""
        return f"Hello, {name}!"


class Greeter:
    """Fixed version that declares ``self`` explicitly."""

    def greet(self, name: str) -> str:
        """Greet ``name``."""
        return f"Hello, {name}!"


def main() -> None:
    fluent = Book("Fluent Python", "Ramalho", 792)
    crash = Book("Python Crash Course", "Matthes", 544)
    autom = Book("Automate the Boring Stuff", "Sweigart", 592)
    books = [fluent, crash, autom]

    print(fluent.__dict__)
    # Output: {'title': 'Fluent Python', 'author': 'Ramalho', 'pages': 792}
    for book in books[1:]:
        print(book.__dict__)

    print()
    fluent.pages = 800
    print("after fluent.pages = 800:")
    for book in books:
        print(f"  {book.title}: {book.pages} pages")
    # crash.pages and autom.pages are untouched: each instance owns its
    # own attributes.

    print()
    print(fluent.describe())
    print(Book.describe(fluent))
    # Both calls printed the identical line: b.describe() is just sugar for
    # Book.describe(b), which passes b as self.

    print()
    try:
        BrokenGreeter().greet("Alice")
    except TypeError as exc:
        print(f"BrokenGreeter().greet('Alice') -> TypeError: {exc}")
    # Full exception message from the broken version:
    # TypeError: BrokenGreeter.greet() takes 1 positional argument but 2 were given
    #
    # Attribute lookup passes the instance as the first argument automatically,
    # so greet("Alice") hands the method two values while only one was declared.

    print(Greeter().greet("Alice"))


if __name__ == "__main__":
    main()
