
class Vehicle:
    """Base vehicle class holding make and model."""

    def __init__(self, make: str, model: str) -> None:
        """Initialise Vehicle with make and model."""
        self.make = make
        self.model = model

    def describe(self) -> str:
        """Return formatted vehicle description."""
        return f"{self.make} {self.model}"

    def __repr__(self) -> str:
        """Return constructor-style representation."""
        return f"Vehicle(make={self.make!r}, model={self.model!r})"


class TagMixin:
    """Mixin adding lightweight string tag support without defining __init__."""

    def add_tag(self, tag: str) -> None:
        """Add a tag to internal tag list lazily."""
        tags = self.__dict__.setdefault("_tags", [])
        if tag not in tags:
            tags.append(tag)

    def tags(self) -> list[str]:
        """Return list of tags stored on this object."""
        return list(self.__dict__.get("_tags", []))


class ElectricVehicle(TagMixin, Vehicle):
    """Vehicle subclass adding battery capacity and TagMixin capability."""

    def __init__(self, make: str, model: str, battery_kwh: int) -> None:
        """Initialise ElectricVehicle and delegate base setup via super()."""
        super().__init__(make, model)
        self.battery_kwh = battery_kwh

    def describe(self) -> str:
        """Extend parent description with battery size."""
        base = super().describe()
        return f"{base} | {self.battery_kwh} kWh battery"

    def __repr__(self) -> str:
        """Return constructor-style representation."""
        return (
            f"ElectricVehicle(make={self.make!r}, model={self.model!r}, "
            f"battery_kwh={self.battery_kwh})"
        )


class ElectricScooter(ElectricVehicle):
    """ElectricVehicle subclass adding top speed."""

    def __init__(
        self, make: str, model: str, battery_kwh: int, max_speed: int
    ) -> None:
        """Initialise ElectricScooter across the full inheritance chain."""
        super().__init__(make, model, battery_kwh)
        self.max_speed = max_speed

    def describe(self) -> str:
        """Extend ElectricVehicle description with max speed."""
        base = super().describe()
        return f"{base} | max {self.max_speed} km/h"

    def __repr__(self) -> str:
        """Return constructor-style representation."""
        return (
            f"ElectricScooter(make={self.make!r}, model={self.model!r}, "
            f"battery_kwh={self.battery_kwh}, max_speed={self.max_speed})"
        )


# Stretch error note (if super().__init__(make, model) is removed in ElectricVehicle):
# AttributeError: 'ElectricVehicle' object has no attribute 'make'
# Notice how the error appears when describe() accesses self.make, distant from
# ElectricVehicle.__init__ where initialization was skipped.
#
# Lookup order for add_tag on ElectricVehicle:
# ElectricVehicle.__mro__ searches ElectricVehicle -> TagMixin -> Vehicle -> object,
# finding add_tag on TagMixin, while plain Vehicle does not inherit TagMixin so
# Vehicle('Honda', 'City').add_tag('x') raises AttributeError.
#
# Reflection: Because super() follows the class's MRO rather than always meaning
# 'my single direct parent', in a multiple-inheritance diamond or mixin chain
# class Child(Left, Right) where Left calls super().action(), super() resolves to
# the next class in Child.__mro__ (such as Right or a sibling), giving a
# different target than assuming a single direct parent.


if __name__ == "__main__":
    scooter = ElectricScooter("Ather", "450X", 3, 90)
    print(scooter.describe())
    print("isinstance Vehicle:", isinstance(scooter, Vehicle))
    print("isinstance ElectricVehicle:", isinstance(scooter, ElectricVehicle))
    print("isinstance ElectricScooter:", isinstance(scooter, ElectricScooter))
    print("MRO:", ElectricScooter.__mro__)

    ev = ElectricVehicle("Tata", "Nexon", 40)
    ev.add_tag("ev")
    print("EV tags:", ev.tags())
    print("ElectricVehicle MRO:", ElectricVehicle.__mro__)