class Vehicle:
    def __init__(self, make: str, model: str) -> None:
        self.make = make
        self.model = model

    def describe(self) -> str:
        return f"{self.make} {self.model}"


class TagMixin:
    def add_tag(self, tag: str) -> None:
        self._tags = getattr(self, "_tags", [])
        self._tags.append(tag)

    def tags(self) -> list[str]:
        return list(getattr(self, "_tags", []))


class ElectricVehicle(TagMixin, Vehicle):
    def __init__(self, make: str, model: str, battery_kwh: int) -> None:
        super().__init__(make, model)
        self.battery_kwh = battery_kwh

    def describe(self) -> str:
        return f"{super().describe()} | {self.battery_kwh} kWh battery"


class ElectricScooter(ElectricVehicle):
    def __init__(self, make: str, model: str, battery_kwh: int, max_speed: int) -> None:
        super().__init__(make, model, battery_kwh)
        self.max_speed = max_speed

    def describe(self) -> str:
        return f"{super().describe()} | max {self.max_speed} km/h"


def main() -> None:
    scooter = ElectricScooter("Ather", "450X", 3, 90)
    print(scooter.describe())
    print(
        f"isinstance(scooter, ElectricScooter) -> {isinstance(scooter, ElectricScooter)}"
    )
    print(
        f"isinstance(scooter, ElectricVehicle) -> {isinstance(scooter, ElectricVehicle)}"
    )
    print(f"isinstance(scooter, Vehicle) -> {isinstance(scooter, Vehicle)}")
    print(ElectricScooter.__mro__)

    print()
    ev = ElectricVehicle("Tesla", "Model 3", 75)
    ev.add_tag("fast")
    ev.add_tag("eco")
    print(ev.tags())
    print(f"hasattr(Vehicle, 'add_tag') -> {hasattr(Vehicle, 'add_tag')}")
    # add_tag lookup follows the MRO: ElectricVehicle -> TagMixin -> Vehicle.
    # EVs inherit TagMixin.add_tag; plain Vehicle has no add_tag to find.
    print(ElectricVehicle.__mro__)


if __name__ == "__main__":
    main()
