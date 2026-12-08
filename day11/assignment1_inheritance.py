class Vehicle:
    """Base vehicle with make and model."""

    def __init__(self, make: str, model: str) -> None:
        self.make = make
        self.model = model

    def describe(self) -> str:
        return f'{self.make} {self.model}'

    def __repr__(self) -> str:
        return f'Vehicle(make={self.make!r}, model={self.model!r})'


class TagMixin:
    """Mixin adding lazy tag storage without defining __init__."""

    def add_tag(self, tag: str) -> None:
        tags: list[str] = getattr(self, '_tags', [])
        if '_tags' not in self.__dict__:
            self._tags = tags
        self._tags.append(tag)

    def tags(self) -> list[str]:
        return list(getattr(self, '_tags', []))

    def __repr__(self) -> str:
        return f'TagMixin(tags={self.tags()!r})'


class ElectricVehicle(TagMixin, Vehicle):
    """Electric vehicle extending Vehicle and mixing in TagMixin."""

    def __init__(self, make: str, model: str, battery_kwh: int) -> None:
        super().__init__(make, model)
        self.battery_kwh = battery_kwh

    def describe(self) -> str:
        return f'{super().describe()} | {self.battery_kwh} kWh battery'

    def __repr__(self) -> str:
        return (
            f'ElectricVehicle(make={self.make!r}, model={self.model!r}, '
            f'battery_kwh={self.battery_kwh})'
        )


class ElectricScooter(ElectricVehicle):
    """Three-level subclass extending ElectricVehicle with max_speed."""

    def __init__(self, make: str, model: str, battery_kwh: int, max_speed: int) -> None:
        super().__init__(make, model, battery_kwh)
        self.max_speed = max_speed

    def describe(self) -> str:
        return f'{super().describe()} | max {self.max_speed} km/h'

    def __repr__(self) -> str:
        return (
            f'ElectricScooter(make={self.make!r}, model={self.model!r}, '
            f'battery_kwh={self.battery_kwh}, max_speed={self.max_speed})'
        )


# Stretch: deliberately omitting super().__init__ in a child class
class BrokenEV(Vehicle):
    """Demonstrates what breaks when super().__init__ is skipped."""

    def __init__(self, make: str, model: str, battery_kwh: int) -> None:
        # super().__init__(make, model) intentionally omitted
        self.battery_kwh = battery_kwh

    def __repr__(self) -> str:
        return f'BrokenEV(battery_kwh={self.battery_kwh})'


# Captured Stretch error when calling BrokenEV('Ola', 'S1', 4).describe():
# AttributeError: 'BrokenEV' object has no attribute 'make'
# Notice the error fires inside describe(), far away from __init__ where super() was skipped.


def main() -> None:
    scooter = ElectricScooter('Ather', '450X', 3, 90)
    print('Scooter describe ->', scooter.describe())
    print(
        'isinstance checks ->',
        isinstance(scooter, ElectricScooter),
        isinstance(scooter, ElectricVehicle),
        isinstance(scooter, Vehicle),
    )
    print('ElectricScooter.__mro__ ->', [cls.__name__ for cls in ElectricScooter.__mro__])

    # Task 2: TagMixin on ElectricVehicle vs plain Vehicle
    ev = ElectricVehicle('Tata', 'Nexon EV', 40)
    ev.add_tag('fast-charge')
    ev.add_tag('city')
    print('EV tags ->', ev.tags())
    plain = Vehicle('Honda', 'City')
    print('Plain Vehicle has add_tag? ->', hasattr(plain, 'add_tag'))
    print('ElectricVehicle.__mro__ ->', [cls.__name__ for cls in ElectricVehicle.__mro__])
    # Lookup order for ev.add_tag: Python checks ElectricVehicle -> TagMixin (FOUND)
    # -> Vehicle -> object.

    # Stretch error demo
    broken = BrokenEV('Ola', 'S1', 4)
    try:
        broken.describe()
    except AttributeError as exc:
        print('BrokenEV AttributeError ->', exc)


if __name__ == '__main__':
    main()

# Reflection (super() means 'next in MRO', not 'my parent'):
# Consider:
#   class Left:
#       def ping(self) -> str:
#           return 'Left -> ' + super().ping()   # Left inherits only from object!
#   class Right:
#       def ping(self) -> str:
#           return 'Right'
#   class Child(Left, Right):
#       pass
# Left does NOT inherit from Right ('my parent' for Left is object, which has no ping).
# Yet `Child().ping()` returns 'Left -> Right' because Child.__mro__ is
# (Child, Left, Right, object), so `super()` inside Left resolves to Right!
