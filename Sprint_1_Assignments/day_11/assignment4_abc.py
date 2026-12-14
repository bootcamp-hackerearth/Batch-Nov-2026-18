from abc import ABC, abstractmethod


class Notifier(ABC):
    @abstractmethod
    def send(self, message: str) -> bool: ...

    @abstractmethod
    def channel_name(self) -> str: ...

    def deliver(self, message: str) -> bool:
        print(f"via {self.channel_name()}")
        return self.send(message)


class EmailNotifier(Notifier):
    def send(self, message: str) -> bool:
        print(f"Email sent: {message}")
        return True

    def channel_name(self) -> str:
        return "email"


class SMSNotifier(Notifier):
    def send(self, message: str) -> bool:
        print(f"SMS sent: {message}")
        return True

    def channel_name(self) -> str:
        return "sms"


class PushNotifier(Notifier):
    def channel_name(self) -> str:
        return "push"


# The ABC guarantees each notifier implements send/channel_name and is a
# Notifier, enforced at instantiation. Duck-typed total_area() only checks
# shape.area() at call time -- a missing method fails late, mid-loop.
def broadcast(notifiers: list[Notifier], message: str) -> int:
    return sum(notifier.deliver(message) for notifier in notifiers)


def main() -> None:
    print(EmailNotifier().deliver("Sprint review at 3pm"))
    print(SMSNotifier().deliver("Your code is 1234"))

    # TypeError: Can't instantiate abstract class PushNotifier without an implementation for abstract method 'send'
    try:
        PushNotifier()
    except TypeError as exc:
        print(f"PushNotifier() -> TypeError: {exc}")

    print()
    notifiers = [EmailNotifier(), SMSNotifier()]
    print(f"broadcast -> {broadcast(notifiers, 'Meeting moved to 4pm')}")


if __name__ == "__main__":
    main()
