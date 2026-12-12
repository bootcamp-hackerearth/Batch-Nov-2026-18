
products = [
    ("Notebook", 45.50),
    ("Pen", 10.00),
    ("Pencil", 5.50),
    ("Eraser", 8.00)
]

print("-" * 40)
print(f"{'Product':<20}{'Price (Rs.)':>15}")
print("-" * 40)

for product, price in products:
    print(f"{product:<20}{price:>15.2f}")

print("-" * 40)
