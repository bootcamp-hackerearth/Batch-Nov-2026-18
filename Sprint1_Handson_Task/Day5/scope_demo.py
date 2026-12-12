
# Global variable
count = 10


def show_local():
    """Demonstrate a local variable."""
    number = 5
    print("Local variable:", number)


def update_global():
    """Modify the global variable."""
    global count
    count = count + 5
    print("Global variable inside function:", count)


def outer_function():
    """Demonstrate nonlocal scope."""
    number = 20

    def inner_function():
        nonlocal number
        number = number + 10
        print("Nonlocal variable inside function:", number)

    inner_function()
    print("Value in outer function:", number)


show_local()

print("Global variable before update:", count)
update_global()
print("Global variable after update:", count)

outer_function()
