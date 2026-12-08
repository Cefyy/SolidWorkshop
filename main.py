from discounts import Regular, Student, Vip
from models import Customer, Order, OrderItem
from notifier import EmailNotifier, SmsNotifier
from order_service_refactor import OrderService
from orderrepository import MySqlOrderRepository, PostgresOrderRepository
from payments import (
    CardPaymentProcessor,
    GiftCardPaymentProcessor,
    PayPalPaymentProcessor,
)


def main() -> None:
    service = OrderService(
        discount_policies={
            "student": Student(),
            "vip": Vip(),
            "regular": Regular(),
        },
        payment_processors={
            "card": CardPaymentProcessor(),
            "giftcard": GiftCardPaymentProcessor(),
            "paypal": PayPalPaymentProcessor(),
        },
        repository=PostgresOrderRepository("pg-db:5432", "admin", "secret"),
        notifier=SmsNotifier("sms.shop.com"),
    )

    order = Order(
        id=1,
        items=[
            OrderItem(price=5000, quantity=2),  # 2 x 50.00 zł
            OrderItem(price=1000, quantity=1),  # 1 x 10.00 zł
        ],
        customer=Customer(email="jan@example.com", phone="+48123456789", typ="student"),
        payment_type="paypal",
        paypal_email="jan@example.com",
    )

    service.process(order)


if __name__ == "__main__":
    main()
