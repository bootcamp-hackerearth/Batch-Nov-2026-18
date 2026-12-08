"""Day 11 Assignment 1: Inheritance, super() & Mixins."""


class Vehicle:
    def __init__(self, make: str, model: str) -> None:
        self.make, self.model = make, model

    def describe(self) -> str:
        return f'{self.make} {self.model}'

    def __repr__(self) -> str:
        return f'Vehicle({self.make!r}, {self.model!r})'


class TagMixin:
    def add_tag(self, tag: str) -> None:
        self.__dict__.setdefault('_tags', []).append(tag)

    def tags(self) -> list[str]:
        return list(getattr(self, '_tags', []))

    def __repr__(self) -> str:
        return f'TagMixin(tags={self.tags()!r})'


class ElectricVehicle(TagMixin, Vehicle):
    def __init__(self, make: str, model: str, battery_kwh: int) -> None:
        super().__init__(make, model)
        self.battery_kwh = battery_kwh

    def describe(self) -> str:
        return f'{super().describe()} | {self.battery_kwh} kWh battery'

    def __repr__(self) -> str:
        return f'ElectricVehicle({self.make!r}, {self.model!r}, {self.battery_kwh})'


class ElectricScooter(ElectricVehicle):
    def __init__(self, make: str, model: str, battery_kwh: int, max_speed: int) -> None:
        super().__init__(make, model, battery_kwh)
        self.max_speed = max_speed

    def describe(self) -> str:
        return f'{super().describe()} | max {self.max_speed} km/h'

    def __repr__(self) -> str:
        return f'ElectricScooter({self.make!r}, {self.model!r}, {self.battery_kwh}, {self.max_speed})'


class BrokenEV(Vehicle):  # Stretch: skipping super().__init__ fails later in describe(), far from __init__
    def __init__(self, make: str, model: str, battery_kwh: int) -> None:
        self.battery_kwh = battery_kwh

    def __repr__(self) -> str:
        return f'BrokenEV({self.battery_kwh})'


if __name__ == '__main__':
    sc = ElectricScooter('Ather', '450X', 3, 90)
    print(sc.describe(), '| isinstance:', isinstance(sc, ElectricScooter), isinstance(sc, ElectricVehicle), isinstance(sc, Vehicle))
    print('Scooter MRO:', [c.__name__ for c in ElectricScooter.__mro__])

    ev = ElectricVehicle('Tata', 'Nexon EV', 40)
    ev.add_tag('city'); ev.add_tag('fast-charge')
    print('EV tags:', ev.tags(), '| Vehicle has add_tag?:', hasattr(Vehicle('Honda', 'City'), 'add_tag'))
    # Lookup order for ev.add_tag: ElectricVehicle -> TagMixin (found) -> Vehicle -> object

    try:
        BrokenEV('Ola', 'S1', 4).describe()
    except AttributeError as e:  # AttributeError: 'BrokenEV' object has no attribute 'make'
        print('Stretch missing super error:', e)

# Reflection: In `class Child(Left, Right)`, `Left` inherits only from `object`, yet
# `super().ping()` inside `Left` resolves to `Right.ping()` via `Child.__mro__` (next in MRO).
