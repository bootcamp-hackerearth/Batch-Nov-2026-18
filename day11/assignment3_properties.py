"""Day 11 Assignment 3: Properties, classmethod & staticmethod."""


class Thermometer:
    def __init__(self, celsius: float = 0.0) -> None:
        self._celsius: float = 0.0
        self.celsius = celsius  # Upgrade path: callers using .celsius still hit validation

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError('below absolute zero')
        self._celsius = float(value)

    @celsius.deleter
    def celsius(self) -> None:  # Stretch: del t.celsius clears reading
        self._celsius = 0.0
        print('reading cleared')

    @property
    def fahrenheit(self) -> float:
        return round(self._celsius * 9 / 5 + 32, 2)

    @classmethod
    def from_fahrenheit(cls, value: float) -> 'Thermometer':
        return cls((value - 32) * 5 / 9)

    @staticmethod
    def is_freezing(celsius: float) -> bool:
        return celsius <= 0.0

    def __repr__(self) -> str:
        return f'{type(self).__name__}({self._celsius:.2f})'


class LabThermometer(Thermometer):
    def __init__(self, celsius: float = 0.0) -> None:
        super().__init__(celsius)

    def __repr__(self) -> str:
        return f'LabThermometer({self._celsius:.2f})'


if __name__ == '__main__':
    t = Thermometer(37.0)
    print('C:', t.celsius, '| F:', t.fahrenheit, '| Freezing?:', Thermometer.is_freezing(-2), t.is_freezing(5))

    for action in (lambda: setattr(t, 'celsius', -300), lambda: setattr(t, 'fahrenheit', 100.0)):
        try:
            action()
        except (ValueError, AttributeError) as e:
            print('Rejected:', type(e).__name__, e)

    print('Subclass cls:', type(LabThermometer.from_fahrenheit(212)))
    del t.celsius
    print('After del:', t.celsius)

# Reflection: Upgrade an attribute to `@property` when validation or derived read-only output
# is needed without breaking `.celsius` callers; switch to a method if it does I/O or takes args.
