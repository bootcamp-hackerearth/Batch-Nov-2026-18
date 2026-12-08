"""Day 10 Assignment 4: Encapsulation, Abstraction & Duck-Typed Polymorphism."""

import math
from typing import Any


class Thermostat:
    def __init__(self, initial: float = 20.0) -> None:
        self._target: float = initial
        self.__history: list[float] = []
        self.set_target(initial)

    def set_target(self, celsius: float) -> None:
        if not 5 <= celsius <= 30:
            raise ValueError(f'target must be 5-30 C, got {celsius}')
        self._target = celsius
        self.__history.append(celsius)

    def status(self) -> str:
        return f'Target: {self._target}°C ({len(self.__history)} changes recorded)'


class Circle:
    def __init__(self, radius: float) -> None:
        if radius <= 0: raise ValueError('radius must be > 0')
        self.radius = radius

    def area(self) -> float: return math.pi * self.radius**2
    def describe(self) -> str: return f'Circle(r={self.radius}) -> {self.area():.2f}'


class Rectangle:
    def __init__(self, w: float, h: float) -> None:
        if w <= 0 or h <= 0: raise ValueError('dimensions must be > 0')
        self.w, self.h = w, h

    def area(self) -> float: return self.w * self.h
    def describe(self) -> str: return f'Rectangle({self.w}x{self.h}) -> {self.area():.2f}'


class Triangle:
    def __init__(self, base: float, height: float) -> None:
        if base <= 0 or height <= 0: raise ValueError('dimensions must be > 0')
        self.base, self.height = base, height

    def area(self) -> float: return 0.5 * self.base * self.height
    def describe(self) -> str: return f'Triangle({self.base}x{self.height}) -> {self.area():.2f}'


class Square:  # Stretch: standalone class (no inheritance), plugs straight into total_area()
    def __init__(self, side: float) -> None:
        if side <= 0: raise ValueError('side must be > 0')
        self.side = side

    def area(self) -> float: return self.side**2
    def describe(self) -> str: return f'Square({self.side}) -> {self.area():.2f}'


def total_area(shapes: list[Any]) -> float:
    return round(sum(s.area() for s in shapes), 2)


if __name__ == '__main__':
    t = Thermostat(20.0); t.set_target(21.5); t.set_target(22.5)
    print(t.status())
    try:
        _ = t.__history  # type: ignore[attr-defined]
    except AttributeError as e:
        print('t.__history failed:', e, '| dir mangled:', [n for n in dir(t) if 'history' in n])

    shapes: list[Any] = [Circle(2), Rectangle(3, 4), Triangle(6, 2)]
    for s in shapes:
        print(s.describe())
    print('total_area:', total_area(shapes), '| +Square:', total_area(shapes + [Square(5)]))

# Reflection: 'Consenting adults' keeps code uncluttered and easy to test, though on large teams a
# hurried caller can still mutate `_target` directly unless reviews or properties guard it.
