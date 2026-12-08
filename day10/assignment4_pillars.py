import math
from typing import Any


class Thermostat:
    """Demonstrate encapsulation and abstraction with a validated temperature target."""

    def __init__(self, initial: float = 20.0) -> None:
        self._target: float = initial  # _protected convention
        self.__history: list[float] = []  # __private name-mangled list
        self.set_target(initial)

    def set_target(self, celsius: float) -> None:
        """Validate range 5-30 C, update _target, and record change history."""
        if not 5 <= celsius <= 30:
            raise ValueError(f'target must be 5-30 C, got {celsius}')
        self._target = celsius
        self.__history.append(celsius)

    def status(self) -> str:
        """Return the public status string."""
        return f'Target: {self._target}°C ({len(self.__history)} changes recorded)'


class Circle:
    """Circle shape without shared inheritance parent."""

    def __init__(self, radius: float) -> None:
        if radius <= 0:
            raise ValueError(f'radius must be > 0, got {radius}')
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius * self.radius

    def describe(self) -> str:
        return f'Circle(r={self.radius}) -> area {self.area():.2f}'


class Rectangle:
    """Rectangle shape without shared inheritance parent."""

    def __init__(self, w: float, h: float) -> None:
        if w <= 0 or h <= 0:
            raise ValueError(f'dimensions must be > 0, got w={w}, h={h}')
        self.w = w
        self.h = h

    def area(self) -> float:
        return self.w * self.h

    def describe(self) -> str:
        return f'Rectangle({self.w}x{self.h}) -> area {self.area():.2f}'


class Triangle:
    """Triangle shape without shared inheritance parent."""

    def __init__(self, base: float, height: float) -> None:
        if base <= 0 or height <= 0:
            raise ValueError(f'dimensions must be > 0, got base={base}, height={height}')
        self.base = base
        self.height = height

    def area(self) -> float:
        return 0.5 * self.base * self.height

    def describe(self) -> str:
        return f'Triangle(b={self.base}, h={self.height}) -> area {self.area():.2f}'


# Stretch: Square without inheriting from Rectangle
class Square:
    """Standalone Square class demonstrating duck typing with total_area()."""

    def __init__(self, side: float) -> None:
        if side <= 0:
            raise ValueError(f'side must be > 0, got {side}')
        self.side = side

    def area(self) -> float:
        return self.side * self.side

    def describe(self) -> str:
        return f'Square(side={self.side}) -> area {self.area():.2f}'


def total_area(shapes: list[Any]) -> float:
    """Sum areas using duck typing (no isinstance or type checks)."""
    return round(sum(shape.area() for shape in shapes), 2)


def main() -> None:
    t = Thermostat(20.0)
    t.set_target(21.5)
    t.set_target(22.5)
    print(t.status())

    try:
        _ = t.__history  # type: ignore[attr-defined]
    except AttributeError as exc:
        print('Direct t.__history fails ->', exc)

    mangled_names = [name for name in dir(t) if 'history' in name]
    # Located via dir(t): '_Thermostat__history' — Python mangles `__history` to
    # prevent accidental collisions in subclasses, not to provide cryptographic security.
    print('Mangled name in dir(t) ->', mangled_names)

    shapes: list[Any] = [Circle(2), Rectangle(3, 4), Triangle(6, 2)]
    for shape in shapes:
        print(shape.describe())
    print('total_area (3 shapes) ->', total_area(shapes))

    shapes_with_square = shapes + [Square(5)]
    print('total_area (+ Square) ->', total_area(shapes_with_square))


if __name__ == '__main__':
    main()

# Reflection:
# 1. Why 'consenting adults' works: Python developers follow `_` / `__` naming conventions
#    and avoid poking private state in normal code, while tests and debugging still remain easy.
# 2. Risk on a large team: without compiler enforcement, a hurried caller can still mutate
#    `_target` directly and bypass validation unless a code review or @property catches it.
