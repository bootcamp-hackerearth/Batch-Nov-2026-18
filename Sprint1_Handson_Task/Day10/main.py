
from bank_account import BankAccount
from shapes import Circle, Rectangle, Triangle
from geometry import square_area, rectangle_area, triangle_area

account = BankAccount("Giri", 5000)
account.deposit(1000)

print("Bank Balance:", account.balance)

circle = Circle(5)
rectangle = Rectangle(10, 5)
triangle = Triangle(8, 6)

print("\nUsing Shape Classes:")
print("Circle:", round(circle.area(), 2))
print("Rectangle:", rectangle.area())
print("Triangle:", triangle.area())

print("\nUsing Geometry Package:")
print("Square:", square_area(5))
print("Rectangle:", rectangle_area(10, 5))
print("Triangle:", triangle_area(8, 6))
