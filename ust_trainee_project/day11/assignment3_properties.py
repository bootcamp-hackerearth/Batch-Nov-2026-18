
class Thermometer:
    """Temperature model with validated celsius property and derived fahrenheit."""

    def __init__(self, celsius: float = 0.0) -> None:
        """Initialise Thermometer using the validating celsius setter."""
        self.celsius = celsius

    def __repr__(self) -> str:
        """Return constructor-shaped representation."""
        return f"Thermometer(celsius={self._celsius!r})"

    @property
    def celsius(self) -> float:
        """Return temperature in Celsius."""
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        """Set Celsius temperature, rejecting values below absolute zero."""
        if value < -273.15:
            raise ValueError("below absolute zero")
        self._celsius = float(value)

    @celsius.deleter
    def celsius(self) -> None:
        """Reset Celsius reading to 0.0 and log clearance."""
        self._celsius = 0.0
        print("reading cleared")

    @property
    def fahrenheit(self) -> float:
        """Return read-only temperature converted to Fahrenheit."""
        return round((self._celsius * 9.0 / 5.0) + 32.0, 1)

    @classmethod
    def from_fahrenheit(cls, value: float) -> "Thermometer":
        """Construct an instance of cls from a Fahrenheit temperature."""
        celsius_val = (value - 32.0) * 5.0 / 9.0
        return cls(celsius_val)

    @staticmethod
    def is_freezing(celsius: float) -> bool:
        """Return True if Celsius temperature is at or below freezing (0.0°C)."""
        return celsius <= 0.0


class LabThermometer(Thermometer):
    """Subclass of Thermometer inheriting from_fahrenheit and is_freezing."""

    def __repr__(self) -> str:
        """Return constructor-shaped representation."""
        return f"LabThermometer(celsius={self._celsius!r})"


# Reflection: Upgrade an attribute to a @property when you need input validation
# or computed values while keeping attribute access syntax intact for existing
# callers. Keep it as an ordinary method instead when the operation performs I/O,
# takes arguments, or represents an action/command rather than state.


if __name__ == "__main__":
    t = Thermometer(37.0)
    print("fahrenheit:", t.fahrenheit)
    print("is_freezing (class):", Thermometer.is_freezing(0.0))
    print("is_freezing (instance):", t.is_freezing(25.0))

    lab = LabThermometer.from_fahrenheit(212)
    print("LabThermometer from 212F type:", type(lab))

    del t.celsius
    print("After del t.celsius:", t.celsius)

    try:
        t.fahrenheit = 100.0  # type: ignore[misc]
    except AttributeError as exc:
        print("Read-only fahrenheit error:", exc)

    try:
        t.celsius = -300
    except ValueError as exc:
        print("Invalid celsius error:", exc)