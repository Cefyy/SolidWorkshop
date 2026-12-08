from interfaces import Notifier
from models import Customer


class EmailNotifier(Notifier):
    def __init__(self, smtp_host: str) -> None:
        self.smtp_host = smtp_host
        self.sent_messages: list[tuple[str, str]] = []

    def notify(self, customer: Customer, total: int) -> None:
        message = f"Dziękujemy! Zapłacono {total // 100}.{total % 100:02d} zł"
        self.sent_messages.append((customer.email, message))
        print(f"[SMTP @ {self.smtp_host}] Wysłano email do {customer.email}: {message}")


class SmsNotifier(Notifier):  # dodanie SMS
    def __init__(self, gateway: str) -> None:
        self.gateway = gateway
        self.sent_messages: list[tuple[str, str]] = []

    def notify(self, customer: Customer, total: int) -> None:
        message = f"Dziękujemy! Zapłacono {total // 100}.{total % 100:02d} zł"
        self.sent_messages.append((customer.phone, message))
        print(f"[SMS @ {self.gateway}] Wysłano SMS na {customer.phone}: {message}")
