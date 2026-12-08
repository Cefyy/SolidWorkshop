from interfaces import PaymentProcessor
from models import Order


class CardPaymentProcessor(PaymentProcessor):
    def __init__(self) -> None:
        self.charges: list[tuple[str, int]] = []

    def pay(self, order: Order, amount: int) -> None:
        if not order.card_number:
            raise ValueError("Brak numeru karty do płatności.")
        self.charges.append((order.card_number, amount))
        print(f"[CardTerminal] Obciążono kartę {order.card_number} kwotą {amount // 100}.{amount % 100:02d} zł")


class GiftCardPaymentProcessor(PaymentProcessor):
    def __init__(self) -> None:
        self.deductions: list[tuple[str, int]] = []

    def pay(self, order: Order, amount: int) -> None:
        if not order.gift_card_code:
            raise ValueError("Brak kodu karty podarunkowej.")
        self.deductions.append((order.gift_card_code, amount))
        print(f"[GiftCardSystem] Pobrano {amount // 100}.{amount % 100:02d} zł z karty {order.gift_card_code}")


class PayPalPaymentProcessor(PaymentProcessor):  # dodanie PayPala
    def __init__(self) -> None:
        self.charges: list[tuple[str, int]] = []

    def pay(self, order: Order, amount: int) -> None:
        if not order.paypal_email:
            raise ValueError("Brak adresu email konta PayPal.")
        self.charges.append((order.paypal_email, amount))
        print(f"[PayPal] Obciążono konto {order.paypal_email} kwotą {amount // 100}.{amount % 100:02d} zł")
