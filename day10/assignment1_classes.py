"""Day 10 Assignment 1: Classes, Instances, __dict__ & self."""


class Book:
    def __init__(self, title: str, author: str, pages: int) -> None:
        self.title = title
        self.author = author
        self.pages = pages

    def describe(self) -> str:
        return f'{self.title} by {self.author} ({self.pages} pages)'

    def page_time(self, wpm: int = 250) -> float:  # Stretch: 300 words per page
        return round((self.pages * 300) / (wpm * 60), 2)


class BrokenNote:
    def __init__(self, text: str) -> None:
        self.text = text

    def show() -> str:  # type: ignore[misc]
        return 'broken'


class FixedNote:
    def __init__(self, text: str) -> None:
        self.text = text

    def show(self) -> str:
        return self.text


# Python passes the instance automatically as the first argument (`self`), so `show()` with
# 0 params raises TypeError: BrokenNote.show() takes 0 positional arguments but 1 was given.

if __name__ == '__main__':
    b1, b2, b3 = Book('Fluent Python', 'Ramalho', 792), Book('Clean Code', 'Martin', 464), Book('ATBS', 'Sweigart', 592)
    print(b1.__dict__, b2.__dict__, b3.__dict__)
    b1.pages = 810
    print('Independence -> b1:', b1.pages, '| b2:', b2.pages, '| b3:', b3.pages)
    assert b1.describe() == Book.describe(b1)  # Confirmed identical output
    print(b1.describe(), '| reading hrs:', b1.page_time())

    try:
        BrokenNote('hi').show()  # type: ignore[misc]
    except TypeError as e:
        print('Captured error:', e)
    print('Fixed:', FixedNote('hi').show())

# Reflection: A class binds methods (`describe()`, `page_time()`) directly to the data and
# guarantees a consistent schema/validation in `__init__`, unlike a plain dictionary.
