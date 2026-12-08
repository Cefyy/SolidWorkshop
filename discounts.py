from interfaces import DiscountPolicy


class Student(DiscountPolicy):
    def apply(self, total: int) -> int:
        return round(total * 90 / 100)


class Vip(DiscountPolicy):
    def apply(self, total: int) -> int:
        return round(total * 80 / 100)


class Regular(DiscountPolicy):
    def apply(self, total: int) -> int:
        return total
