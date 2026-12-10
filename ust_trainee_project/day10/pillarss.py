import math


class Thermostat:
    """Thermostat encapsulating target temperature and change history."""

    def __init__(self, initial: float = 20.0) -> None:
        """Initialise thermostat with validated target and history log."""
        self._target: float = 20.0
        self.__history: list[float] = []
        self.set_target(initial)

    def set_target(self, celsius: float) -> None:
        """Validate and update target temperature (5-30°C) and record history."""
        if not 5.0 <= celsius <= 30.0:
            raise ValueError(f"celsius must be between 5 and 30, got {celsius}")
        self._target = celsius
        self.__history.append(celsius)

    def status(self) -> str:
        """Return current target temperature and count of recorded changes."""
        return f"Target: {self._target}°C ({len(self.__history)} changes recorded)"


# Mangled attribute name found in dir(t): '_Thermostat__history'
# t.__history raises AttributeError; name mangling prevents accidental collisions,
# not intentional access ('consenting adults').


class Circle:
    """Circle shape with positive radius."""

    def __init__(self, radius: float) -> None:
        """Initialise Circle validating radius > 0."""
        if radius <= 0:
            raise ValueError(f"radius must be > 0, got {radius}")
        self.radius = radius

    def area(self) -> float:
        """Return circle area."""
        return math.pi * (self.radius**2)

    def describe(self) -> str:
        """Return human-readable description."""
        return f"Circle(radius={self.radius})"


class Rectangle:
    """Rectangle shape with positive width and height."""

    def __init__(self, width: float, height: float) -> None:
        """Initialise Rectangle validating dimensions > 0."""
        if width <= 0 or height <= 0:
            raise ValueError("width and height must be > 0")
        self.width = width
        self.height = height

    def area(self) -> float:
        """Return rectangle area."""
        return self.width * self.height

    def describe(self) -> str:
        """Return human-readable description."""
        return f"Rectangle({self.width}x{self.height})"


class Triangle:
    """Triangle shape with positive base and height."""

    def __init__(self, base: float, height: float) -> None:
        """Initialise Triangle validating dimensions > 0."""
        if base <= 0 or height <= 0:
            raise ValueError("base and height must be > 0")
        self.base = base
        self.height = height

    def area(self) -> float:
        """Return triangle area."""
        return 0.5 * self.base * self.height

    def describe(self) -> str:
        """Return human-readable description."""
        return f"Triangle(base={self.base}, height={self.height})"


# Stretch: Square added without inheritance; works seamlessly with duck typing
class Square:
    """Square shape with positive side length."""

    def __init__(self, side: float) -> None:
        """Initialise Square validating side > 0."""
        if side <= 0:
            raise ValueError(f"side must be > 0, got {side}")
        self.side = side

    def area(self) -> float:
        """Return square area."""
        return self.side**2

    def describe(self) -> str:
        """Return human-readable description."""
        return f"Square(side={self.side})"


def total_area(shapes: list[object]) -> float:
    """Sum area() across any duck-typed shape objects without type checks."""
    return round(sum(shape.area() for shape in shapes), 2)  # type: ignore[attr-defined]


# Reflection: 'Consenting adults' encapsulation avoids getter/setter boilerplate
# and keeps objects easy to inspect and debug, though on a large team developers
# must exercise discipline not to depend on _protected or mangled internals.


if __name__ == "__main__":
    t = Thermostat(18.0)
    t.set_target(21.0)
    t.set_target(22.5)
    print(t.status())
    print("Mangled in dir(t):", [attr for attr in dir(t) if "history" in attr])

    shapes = [Circle(2), Rectangle(3, 4), Triangle(6, 2)]
    for s in shapes:
        print(s.describe())
    print("total_area:", total_area(shapes))
    print("with Square:", total_area([*shapes, Square(3)]))