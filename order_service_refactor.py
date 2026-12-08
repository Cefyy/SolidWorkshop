from interfaces import DiscountPolicy, Notifier, OrderRepository, PaymentProcessor
from models import Order


class OrderService:
    def __init__(
        self,
        discount_policies: dict[str, DiscountPolicy],
        payment_processors: dict[str, PaymentProcessor],
        repository: OrderRepository,
        notifier: Notifier,
    ) -> None:
        self.discount_policies = discount_policies
        self.payment_processors = payment_processors
        self.repository = repository
        self.notifier = notifier

    def process(self, order: Order) -> int:

        total = sum(item.price * item.quantity for item in order.items)


        policy = self.discount_policies.get(order.customer.typ)
        if policy is not None:
            total = policy.apply(total)

        payment = self.payment_processors.get(order.payment_type)
        if payment is None:
            raise ValueError(f"Nieobsługiwana płatność: {order.payment_type}")
        payment.pay(order, total)


        self.repository.save(order.id, total)

        self.notifier.notify(order.customer, total)

        return total

