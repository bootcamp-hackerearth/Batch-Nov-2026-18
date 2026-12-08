class Thermometer:
    """Thermometer storing _celsius behind a validated @property."""

    def __init__(self, celsius: float = 0.0) -> None:
        self._celsius: float = 0.0
        self.celsius = celsius  # routes through setter validation

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError('below absolute zero')
        self._celsius = float(value)

    # Stretch: deleter resets reading to 0.0
    @celsius.deleter
    def celsius(self) -> None:
        self._celsius = 0.0
        print('reading cleared')

    @property
    def fahrenheit(self) -> float:
        return round((self._celsius * 9 / 5) + 32, 2)

    @classmethod
    def from_fahrenheit(cls, value: float) -> 'Thermometer':
        """Alternative constructor using cls so subclasses return their own type."""
        celsius = (value - 32) * 5 / 9
        return cls(celsius)

    @staticmethod
    def is_freezing(celsius: float) -> bool:
        """Pure helper checking whether Celsius temperature is at or below 0 C."""
        return celsius <= 0.0

    def __repr__(self) -> str:
        return f'{type(self).__name__}(celsius={self._celsius:.2f})'


class LabThermometer(Thermometer):
    """Subclass inheriting Thermometer properties and from_fahrenheit."""

    def __init__(self, celsius: float = 0.0) -> None:
        super().__init__(celsius)

    def __repr__(self) -> str:
        return f'LabThermometer(celsius={self._celsius:.2f})'


def main() -> None:
    # Caller code written for a plain .celsius attribute works unchanged
    t = Thermometer(37.0)
    print('t.celsius ->', t.celsius, '| t.fahrenheit ->', t.fahrenheit)

    try:
        t.celsius = -300
    except ValueError as exc:
        print('Invalid celsius rejected ->', exc)

    try:
        t.fahrenheit = 100.0  # type: ignore[misc]
    except AttributeError as exc:
        print('Read-only fahrenheit rejected ->', exc)

    # Task 2: classmethod & staticmethod
    print('Thermometer.is_freezing(-2) ->', Thermometer.is_freezing(-2))
    print('t.is_freezing(5) ->', t.is_freezing(5))

    lab = LabThermometer.from_fahrenheit(212)
    print('from_fahrenheit(212) type ->', type(lab), '| repr ->', repr(lab))

    # Stretch: deleter in action
    del t.celsius
    print('After del t.celsius ->', t.celsius)


if __name__ == '__main__':
    main()

# Reflection:
# 1. Upgrade a plain attribute to a @property when you suddenly need range validation
#    or a computed read-only twin without forcing existing callers to rewrite `.celsius`.
# 2. Convert a property into an ordinary method when computing it becomes expensive (e.g.
#    network/DB calls) or requires arguments, so callers expect work to happen via `()`.
