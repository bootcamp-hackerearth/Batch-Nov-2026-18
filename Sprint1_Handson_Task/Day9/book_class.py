
class Book:
    total_books = 0

    def __init__(self, title, author, year):
        self.title = title
        self.author = author
        self.year = year

        Book.total_books += 1

    @classmethod
    def from_string(cls, book_data):
        title, author, year = book_data.split(",")

        return cls(title, author, int(year))

    @staticmethod
    def is_valid_year(year):
        return 0 < year <= 2026

    def display(self):
        print("Title:", self.title)
        print("Author:", self.author)
        print("Year:", self.year)
        print()


# Creating objects
book1 = Book("Python Basics", "John", 2022)

book2 = Book.from_string("Java Basics,David,2020")

book3 = Book("Learning SQL", "Peter", 2024)

book1.display()
book2.display()
book3.display()

print("Total books:", Book.total_books)

print("Is 2025 valid?", Book.is_valid_year(2025))
print("Is 2030 valid?", Book.is_valid_year(2030))
