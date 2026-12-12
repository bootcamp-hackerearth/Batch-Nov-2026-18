
def multiplier(factor):
    """Return a function that multiplies by the given factor."""

    def multiply(number):
        return number * factor

    return multiply


# Create multiplier functions
double = multiplier(2)
triple = multiplier(3)
five_times = multiplier(5)

# Test the functions
print("Double of 10:", double(10))
print("Triple of 10:", triple(10))
print("Five times 10:", five_times(10))
