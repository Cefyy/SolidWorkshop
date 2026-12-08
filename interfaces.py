from abc import ABC, abstractmethod
from models import Customer, Order


class PaymentProcessor(ABC):
    @abstractmethod
    def pay(self, order: Order, amount: int) -> None:
        pass


class DiscountPolicy(ABC):
    @abstractmethod
    def apply(self, total: int) -> int:
        pass


class OrderRepository(ABC):
    @abstractmethod
    def save(self, order_id: int, total: int) -> None:
        pass


class Notifier(ABC):
    @abstractmethod
    def notify(self, customer: Customer, total: int) -> None:
        pass
