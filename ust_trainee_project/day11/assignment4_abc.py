from abc import ABC, abstractmethod
from typing import ClassVar


class Notifier(ABC):
    """Abstract base class defining notification delivery contract."""

    registry: ClassVar[list[type["Notifier"]]] = []

    def __init_subclass__(cls, **kwargs: object) -> None:
        """Register concrete subclasses automatically when defined."""
        super().__init_subclass__(**kwargs)
        Notifier.registry.append(cls)

    def __repr__(self) -> str:
        """Return constructor-shaped representation."""
        return f"{type(self).__name__}()"

    @abstractmethod
    def send(self, message: str) -> bool:
        """Send message over the notification channel."""

    @abstractmethod
    def channel_name(self) -> str:
        """Return channel identifier string."""

    def deliver(self, message: str) -> bool:
        """Log delivery channel and delegate sending to send()."""
        print(f"via {self.channel_name()}")
        return self.send(message)


class EmailNotifier(Notifier):
    """Concrete email notification channel."""

    def channel_name(self) -> str:
        """Return 'email' channel name."""
        return "email"

    def send(self, message: str) -> bool:
        """Simulate sending an email message."""
        print(f"Sending email: {message}")
        return True


class SMSNotifier(Notifier):
    """Concrete SMS notification channel."""

    def channel_name(self) -> str:
        """Return 'sms' channel name."""
        return "sms"

    def send(self, message: str) -> bool:
        """Simulate sending an SMS message."""
        print(f"Sending SMS: {message}")
        return True


class PushNotifier(Notifier):
    """Incomplete subclass missing send() to demonstrate ABC enforcement."""

    def channel_name(self) -> str:
        """Return 'push' channel name."""
        return "push"


# TypeError when instantiating PushNotifier():
# TypeError: Can't instantiate abstract class PushNotifier without an implementation for abstract method send


def broadcast(notifiers: list[Notifier], message: str) -> int:
    """Deliver message across all notifiers and return successful count."""
    successes = 0
    for notifier in notifiers:
        if notifier.deliver(message):
            successes += 1
    return successes


# Contrast with Day 10 duck-typed total_area():
# Unlike duck typing—which only discovers a missing method when that method is
# actually executed on an object—a Notifier ABC guarantees at instantiation time
# that every concrete instance implements send() and channel_name().
#
# Reflection: In a production alert or billing service where channels are
# instantiated dynamically from configuration, failing at instantiation time stops
# a broken notifier from being constructed and registered early, avoiding a
# silent runtime failure later when a critical alert is triggered.


if __name__ == "__main__":
    print(EmailNotifier().deliver("Sprint review at 3pm"))
    count = broadcast([EmailNotifier(), SMSNotifier()], "Standup at 9am")
    print("Broadcast delivered count:", count)
    print("Registered Notifier subclasses:", Notifier.registry)
    try:
        PushNotifier()  # type: ignore[abstract]
    except TypeError as exc:
        print("PushNotifier TypeError:", exc)