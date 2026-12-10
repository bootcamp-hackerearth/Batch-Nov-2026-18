class Book:
    """Represent a book with title, author, and page count."""

    def __init__(self, title: str, author: str, pages: int) -> None:
        """Initialise a Book instance."""
        self.title = title
        self.author = author
        self.pages = pages

    def describe(self) -> str:
        """Return a formatted description of the book."""
        return f"'{self.title}' by {self.author} ({self.pages} pages)"

    # Stretch: estimate reading hours assuming 300 words per page
    def page_time(self, wpm: int = 250) -> float:
        """Estimate reading time in hours for this book."""
        if wpm <= 0:
            raise ValueError("wpm must be positive")
        total_words = self.pages * 300
        return round(total_words / (wpm * 60), 2)


class BrokenGreeter:
    """Class with a deliberately missing self parameter for demonstration."""

    def say_hi():  # type: ignore[misc]
        """Missing self parameter."""
        return "Hi!"


# TypeError captured when calling BrokenGreeter().say_hi():
# TypeError: BrokenGreeter.say_hi() takes 0 positional arguments but 1 was given


class FixedGreeter:
    """Class with self properly included in method signature."""

    def say_hi(self) -> str:
        """Return greeting string."""
        return "Hi!"


# Who passes self & why broken version miscounted:
# Python automatically passes the receiver instance (the object before the dot)
# as the first positional argument, so say_hi() received 1 argument when 0 were defined.


# Reflection: Unlike a plain dict, the Book class enforces a consistent schema
# via __init__ at creation time and binds domain behaviour (describe, page_time)
# directly to the object's state.


if __name__ == "__main__":
    b1 = Book("Fluent Python", "Ramalho", 792)
    b2 = Book("Clean Code", "Martin", 464)
    b3 = Book("Python Crash Course", "Matthes", 544)

    print("b1.__dict__:", b1.__dict__)
    print("b2.__dict__:", b2.__dict__)
    print("b3.__dict__:", b3.__dict__)

    b1.pages = 800
    print("After changing b1.pages -> b2.pages:", b2.pages, "b3.pages:", b3.pages)

    # Both call forms produce identical output:
    print("b1.describe():", b1.describe())
    print("Book.describe(b1):", Book.describe(b1))
    print("Estimated reading hours:", b1.page_time())
    print("FixedGreeter:", FixedGreeter().say_hi())