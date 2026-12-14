from types import SimpleNamespace


class Thermometer:
    def __init__(self, celsius: float = 20.0) -> None:
        self.celsius = celsius

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError("below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:
        return self._celsius * 9 / 5 + 32

    @classmethod
    def from_fahrenheit(cls, value: float) -> "Thermometer":
        return cls((value - 32) * 5 / 9)

    @staticmethod
    def is_freezing(celsius: float) -> bool:
        return celsius <= 0


class LabThermometer(Thermometer):
    pass


def report(device) -> None:
    print(device.celsius)


def main() -> None:
    t = Thermometer(37)
    print(t.fahrenheit)

    try:
        t.celsius = -300
    except ValueError as exc:
        print(f"t.celsius = -300 --> ValueError: {exc}")

    try:
        t.fahrenheit = 100
    except AttributeError as exc:
        print(f"t.fahrenheit = 100 --> AttributeError: {exc}")
    print(f"celsius unchanged -> {t.celsius}")

    # Same caller works unchanged for a plain attribute and the property.
    report(SimpleNamespace(celsius=37))
    report(t)

    print()
    lab = LabThermometer.from_fahrenheit(212)
    print(lab.celsius)
    print(Thermometer.is_freezing(0))
    print(t.is_freezing(-1))
    print(type(lab))


if __name__ == "__main__":
    main()
