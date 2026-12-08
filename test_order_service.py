import unittest

from discounts import Regular, Student, Vip
from interfaces import DiscountPolicy, Notifier, OrderRepository, PaymentProcessor
from models import Customer, Order, OrderItem
from order_service_refactor import OrderService





class FakePaymentProcessor(PaymentProcessor):
    def __init__(self) -> None:
        self.payments: list[tuple[int, int]] = []

    def pay(self, order: Order, amount: int) -> None:
        self.payments.append((order.id, amount))


class FailingPaymentProcessor(PaymentProcessor):
    def pay(self, order: Order, amount: int) -> None:
        raise RuntimeError("Płatność odrzucona przez operatora")


class FakeOrderRepository(OrderRepository):
    def __init__(self) -> None:
        self.saved_orders: dict[int, int] = {}

    def save(self, order_id: int, total: int) -> None:
        self.saved_orders[order_id] = total


class FakeNotifier(Notifier):
    def __init__(self) -> None:
        self.notifications: list[tuple[Customer, int]] = []

    def notify(self, customer: Customer, total: int) -> None:
        self.notifications.append((customer, total))


# --- Testy jednostkowe OrderService ---


class TestOrderService(unittest.TestCase):
    def setUp(self) -> None:
        self.card_payment = FakePaymentProcessor()
        self.giftcard_payment = FakePaymentProcessor()
        self.repository = FakeOrderRepository()
        self.notifier = FakeNotifier()

        self.service = OrderService(
            discount_policies={
                "student": Student(),
                "vip": Vip(),
                "regular": Regular(),
            },
            payment_processors={
                "card": self.card_payment,
                "giftcard": self.giftcard_payment,
            },
            repository=self.repository,
            notifier=self.notifier,
        )

    def test_regular_customer_pays_full_amount(self) -> None:
        customer = Customer(email="anna@example.com", phone="+48111222333", typ="regular")
        order = Order(
            id=1,
            items=[
                OrderItem(price=2500, quantity=2),  # 50.00 zł
                OrderItem(price=1500, quantity=1),  # 15.00 zł
            ],
            customer=customer,
            payment_type="card",
            card_number="1111-2222",
        )

        total = self.service.process(order)

        self.assertEqual(total, 6500)
        self.assertEqual(self.card_payment.payments, [(1, 6500)])
        self.assertEqual(self.repository.saved_orders, {1: 6500})
        self.assertEqual(self.notifier.notifications, [(customer, 6500)])

    def test_student_gets_10_percent_discount(self) -> None:
        customer = Customer(email="jan@example.com", phone="+48222333444", typ="student")
        order = Order(
            id=2,
            items=[OrderItem(price=10000, quantity=1)],  # 100.00 zł
            customer=customer,
            payment_type="card",
            card_number="1234-5678",
        )

        total = self.service.process(order)

        self.assertEqual(total, 9000)
        self.assertEqual(self.card_payment.payments, [(2, 9000)])
        self.assertEqual(self.repository.saved_orders, {2: 9000})
        self.assertEqual(self.notifier.notifications, [(customer, 9000)])

    def test_vip_gets_20_percent_discount_with_giftcard(self) -> None:
        customer = Customer(email="vip@example.com", phone="+48333444555", typ="vip")
        order = Order(
            id=3,
            items=[OrderItem(price=5000, quantity=3)],  # 150.00 zł
            customer=customer,
            payment_type="giftcard",
            gift_card_code="GIFT-2026",
        )

        total = self.service.process(order)

        self.assertEqual(total, 12000)
        self.assertEqual(self.giftcard_payment.payments, [(3, 12000)])
        self.assertEqual(self.card_payment.payments, [])
        self.assertEqual(self.repository.saved_orders, {3: 12000})
        self.assertEqual(self.notifier.notifications, [(customer, 12000)])

    def test_failed_payment_does_not_save_order_or_notify(self) -> None:
        service = OrderService(
            discount_policies={"regular": Regular()},
            payment_processors={"card": FailingPaymentProcessor()},
            repository=self.repository,
            notifier=self.notifier,
        )
        customer = Customer(email="err@example.com", phone="+48444555666", typ="regular")
        order = Order(
            id=4,
            items=[OrderItem(price=4000, quantity=1)],
            customer=customer,
            payment_type="card",
            card_number="0000-0000",
        )

        with self.assertRaises(RuntimeError):
            service.process(order)

        self.assertEqual(self.repository.saved_orders, {})
        self.assertEqual(self.notifier.notifications, [])

    def test_unsupported_payment_type_raises_error(self) -> None:
        customer = Customer(email="x@example.com", phone="+48555666777", typ="regular")
        order = Order(
            id=5,
            items=[OrderItem(price=1000, quantity=1)],
            customer=customer,
            payment_type="blik",
        )

        with self.assertRaises(ValueError):
            self.service.process(order)

        self.assertEqual(self.repository.saved_orders, {})
        self.assertEqual(self.notifier.notifications, [])

    def test_new_payment_and_discount_work_without_changing_order_service(self) -> None:
        class EmployeeDiscount(DiscountPolicy):
            def apply(self, total: int) -> int:
                return round(total * 70 / 100)

        paypal_fake = FakePaymentProcessor()
        service = OrderService(
            discount_policies={"employee": EmployeeDiscount()},
            payment_processors={"paypal": paypal_fake},
            repository=self.repository,
            notifier=self.notifier,
        )
        customer = Customer(email="emp@shop.com", phone="+48666777888", typ="employee")
        order = Order(
            id=6,
            items=[OrderItem(price=10000, quantity=1)],
            customer=customer,
            payment_type="paypal",
            paypal_email="emp@shop.com",
        )

        total = service.process(order)

        self.assertEqual(total, 7000)
        self.assertEqual(paypal_fake.payments, [(6, 7000)])
        self.assertEqual(self.repository.saved_orders, {6: 7000})
        self.assertEqual(self.notifier.notifications, [(customer, 7000)])


if __name__ == "__main__":
    unittest.main()
