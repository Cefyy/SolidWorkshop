from interfaces import OrderRepository


class MySqlOrderRepository(OrderRepository):
    def __init__(self, host: str, user: str, password: str) -> None:
        self.host = host
        self.user = user
        self.password = password
        self.orders: dict[int, int] = {}

    def save(self, order_id: int, total: int) -> None:
        self.orders[order_id] = total
        print(f"[MySQL @ {self.host}] INSERT INTO orders VALUES ({order_id}, {total})")


class PostgresOrderRepository(OrderRepository):  # dodanie Postgresa
    def __init__(self, host: str, user: str, password: str) -> None:
        self.host = host
        self.user = user
        self.password = password
        self.orders: dict[int, int] = {}

    def save(self, order_id: int, total: int) -> None:
        self.orders[order_id] = total
        print(f"[PostgreSQL @ {self.host}] INSERT INTO orders (id, total) VALUES ({order_id}, {total})")
