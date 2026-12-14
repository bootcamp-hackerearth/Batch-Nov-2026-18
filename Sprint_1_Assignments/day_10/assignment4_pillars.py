import math


class Thermostat:
    """Target temperature with a private history of every change."""

    def __init__(self) -> None:
        self._target = 20.0
        self.__history: list[float] = []

    def set_target(self, celsius: float) -> None:
        if not 5 <= celsius <= 30:
            raise ValueError(f"target must be between 5 and 30, got {celsius}")
        self._target = celsius
        self.__history.append(celsius)

    def status(self) -> str:
        return f"Target: {self._target}°C ({len(self.__history)} changes recorded)"


class Circle:
    def __init__(self, radius: float) -> None:
        if radius <= 0:
            raise ValueError(f"radius must be > 0, got {radius}")
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius**2

    def describe(self) -> str:
        return f"Circle(radius={self.radius})"


class Rectangle:
    def __init__(self, w: float, h: float) -> None:
        if w <= 0 or h <= 0:
            raise ValueError(f"dimensions must be > 0, got w={w}, h={h}")
        self.w = w
        self.h = h

    def area(self) -> float:
        return float(self.w * self.h)

    def describe(self) -> str:
        return f"Rectangle(w={self.w}, h={self.h})"


class Triangle:
    def __init__(self, base: float, height: float) -> None:
        if base <= 0 or height <= 0:
            raise ValueError(
                f"dimensions must be > 0, got base={base}, height={height}"
            )
        self.base = base
        self.height = height

    def area(self) -> float:
        return 0.5 * self.base * self.height

    def describe(self) -> str:
        return f"Triangle(base={self.base}, height={self.height})"


def total_area(shapes: list) -> float:
    return round(sum(shape.area() for shape in shapes), 2)


def main() -> None:
    t = Thermostat()
    for temp in (20.0, 21.0, 22.5):
        t.set_target(temp)
    print(t.status())

    try:
        t.set_target(35.0)
    except ValueError as exc:
        print(f"t.set_target(35.0) -> ValueError: {exc}")

    try:
        t.__history
    except AttributeError as exc:
        print(f"t.__history -> AttributeError: {exc}")

    # Mangled name is _Thermostat__history, found via dir(t).
    # Protection against accidents, not security.
    mangled = next(name for name in dir(t) if name.endswith("__history"))
    print(f"{mangled} -> {getattr(t, mangled)}")

    print()
    shapes = [Circle(2), Rectangle(3, 4), Triangle(6, 2)]
    for shape in shapes:
        print(shape.describe())
    print(f"total_area(shapes) -> {total_area(shapes)}")


if __name__ == "__main__":
    main()
