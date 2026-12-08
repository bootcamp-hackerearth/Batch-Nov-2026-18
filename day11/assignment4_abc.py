from abc import ABC, abstractmethod
from typing import Any


class Notifier(ABC):
    """Abstract contract for notification channels."""

    # Stretch: automatic subclass registry via __init_subclass__
    registry: list[type['Notifier']] = []

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        Notifier.registry.append(cls)

    @abstractmethod
    def send(self, message: str) -> bool:
        """Deliver a message and return True on success."""

    @abstractmethod
    def channel_name(self) -> str:
        """Return the short channel label (e.g. 'email', 'sms')."""

    def deliver(self, message: str) -> bool:
        """Concrete template method shared by every Notifier."""
        print(f'via {self.channel_name()}: {message}')
        return self.send(message)

    def __repr__(self) -> str:
        return f'{type(self).__name__}()'


class EmailNotifier(Notifier):
    """Send notifications over email."""

    def send(self, message: str) -> bool:
        print(f'[EMAIL sent] {message}')
        return True

    def channel_name(self) -> str:
        return 'email'

    def __repr__(self) -> str:
        return 'EmailNotifier()'


class SMSNotifier(Notifier):
    """Send notifications over SMS."""

    def send(self, message: str) -> bool:
        print(f'[SMS sent] {message}')
        return True

    def channel_name(self) -> str:
        return 'sms'

    def __repr__(self) -> str:
        return 'SMSNotifier()'


class PushNotifier(Notifier):
    """Incomplete subclass missing send() to demonstrate ABC enforcement."""

    def channel_name(self) -> str:
        return 'push'

    def __repr__(self) -> str:
        return 'PushNotifier()'


# Captured TypeError when calling PushNotifier():
# TypeError: Can't instantiate abstract class PushNotifier without an implementation for abstract method 'send'


def broadcast(notifiers: list[Notifier], message: str) -> int:
    """Deliver a message across all notifiers and count successes."""
    return sum(1 for notifier in notifiers if notifier.deliver(message))


def main() -> None:
    try:
        PushNotifier()  # type: ignore[abstract]
    except TypeError as exc:
        print('Incomplete ABC subclass blocked ->', exc)

    channels: list[Notifier] = [EmailNotifier(), SMSNotifier()]
    sent_count = broadcast(channels, 'Sprint review at 3pm')
    print('Broadcast success count ->', sent_count)
    # Contrast with Day 10 duck typing:
    # Day 10's total_area() accepted `list[Any]` and trusted each item had `.area()`
    # until called. Annotating `list[Notifier]` with ABC lets mypy catch incompatible
    # items statically and guarantees at instantiation time that send()/channel_name() exist.

    print('Notifier registry ->', [cls.__name__ for cls in Notifier.registry])


if __name__ == '__main__':
    main()

# Reflection:
# In a payment-processing or alerting service, a plugin like `StripeGateway` or
# `PagerDutyNotifier` might rarely run its `refund()` or `escalate()` path. Failing at
# instantiation time with an ABC catches a forgotten method immediately at startup or
# during tests, whereas duck typing silently deploys and crashes weeks later in production.
