"""Day 11 Assignment 4: Abstract Base Classes & Enforced Contracts."""

from abc import ABC, abstractmethod
from typing import Any


class Notifier(ABC):
    registry: list[type['Notifier']] = []  # Stretch: auto-tracks defined subclasses

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        Notifier.registry.append(cls)

    @abstractmethod
    def send(self, message: str) -> bool: ...

    @abstractmethod
    def channel_name(self) -> str: ...

    def deliver(self, message: str) -> bool:
        print(f'via {self.channel_name()}: {message}')
        return self.send(message)

    def __repr__(self) -> str:
        return f'{type(self).__name__}()'


class EmailNotifier(Notifier):
    def send(self, message: str) -> bool:
        print(f'[EMAIL] {message}')
        return True

    def channel_name(self) -> str:
        return 'email'

    def __repr__(self) -> str:
        return 'EmailNotifier()'


class SMSNotifier(Notifier):
    def send(self, message: str) -> bool:
        print(f'[SMS] {message}')
        return True

    def channel_name(self) -> str:
        return 'sms'

    def __repr__(self) -> str:
        return 'SMSNotifier()'


class PushNotifier(Notifier):
    def channel_name(self) -> str:
        return 'push'

    def __repr__(self) -> str:
        return 'PushNotifier()'


def broadcast(notifiers: list[Notifier], message: str) -> int:
    """Deliver message across contract-verified Notifiers (unlike Day 10 unguarded duck typing)."""
    return sum(1 for n in notifiers if n.deliver(message))


if __name__ == '__main__':
    try:
        PushNotifier()  # type: ignore[abstract]
    except TypeError as e:
        # TypeError: Can't instantiate abstract class PushNotifier without an implementation for abstract method 'send'
        print('Blocked incomplete ABC:', e)

    print('Delivered:', broadcast([EmailNotifier(), SMSNotifier()], 'Sprint review at 3pm'))
    print('Registry:', [cls.__name__ for cls in Notifier.registry])

# Reflection: In a production plugin system (e.g. payment/alert backends), ABCs fail at
# startup/instantiation if a rare method like `refund()` is missing, preventing late crashes.
