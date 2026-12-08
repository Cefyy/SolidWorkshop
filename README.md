# Refaktoryzacja `OrderService` (SOLID)

Projekt porządkuje oryginalny `OrderService` (`order_service_original.py`), który wcześniej jednocześnie liczył rabaty, obsługiwał konkretne płatności, łączył się z bazą MySQL i wysyłał maile przez SMTP. Kwoty przechowywane są w **groszach (`int`)**, żeby uniknąć błędów zaokrągleń typowych dla `float`.

## Schemat architektury

```mermaid
classDiagram
    class OrderService {
        +process(order: Order) int
    }

    class Order {
        +id: int
        +items: list~OrderItem~
        +customer: Customer
        +payment_type: str
    }

    class DiscountPolicy {
        <<interface>>
        +apply(total: int) int
    }
    class PaymentProcessor {
        <<interface>>
        +pay(order: Order, amount: int)
    }
    class OrderRepository {
        <<interface>>
        +save(order_id: int, total: int)
    }
    class Notifier {
        <<interface>>
        +notify(customer: Customer, total: int)
    }

    OrderService --> Order : przetwarza
    OrderService --> DiscountPolicy
    OrderService --> PaymentProcessor
    OrderService --> OrderRepository
    OrderService --> Notifier

    DiscountPolicy <|.. Student
    DiscountPolicy <|.. Vip
    DiscountPolicy <|.. Regular

    PaymentProcessor <|.. CardPaymentProcessor
    PaymentProcessor <|.. GiftCardPaymentProcessor
    PaymentProcessor <|.. PayPalPaymentProcessor

    OrderRepository <|.. MySqlOrderRepository
    OrderRepository <|.. PostgresOrderRepository

    Notifier <|.. EmailNotifier
    Notifier <|.. SmsNotifier
```

`OrderService` zależy wyłącznie od modelu `Order` oraz abstrakcji z `interfaces.py`. Konkretne implementacje (w `main.py`) albo fake'i (w `test_order_service.py`) są tworzone na zewnątrz i wstrzykiwane przez konstruktor.

## Zasady SOLID – gdzie zastosowano, a gdzie świadomie nie

- **S – Single Responsibility Principle (SRP)**  
  `OrderService` odpowiada wyłącznie za kolejność kroków przetwarzania zamówienia. Rabaty (`discounts.py`), płatności (`payments.py`), zapis (`orderrepository.py`) i powiadomienia (`notifier.py`) mają osobne klasy i pliki — każda ma jeden powód do zmiany.  
  *Gdzie świadomie nie zastosowano:* proste sumowanie pozycji (`price * quantity`) zostało w `OrderService`, zamiast tworzyć dla jednej linijki osobną klasę `SubtotalCalculator`.

- **O – Open/Closed Principle (OCP)**  
  Dodanie obsługi **PayPal** (`PayPalPaymentProcessor`), **PostgreSQL** (`PostgresOrderRepository`), **SMS** (`SmsNotifier`) lub kolejnego typu rabatu polega na dopisaniu nowej klasy i przekazaniu jej przy tworzeniu `OrderService` (np. w `main.py`). Kod `OrderService.process()` nie wymaga żadnych modyfikacji ani kolejnych `if/elif`.

- **L – Liskov Substitution Principle (LSP)**  
  Każda implementacja danego interfejsu jest w pełni wymienna — `OrderService` działa tak samo z `MySqlOrderRepository`, `PostgresOrderRepository` jak i z `FakeOrderRepository` w testach.  
  *Gdzie świadomie ograniczono zastosowanie:* celowo nie budowano hierarchii dziedziczenia dla klientów (np. `Student` dziedziczący po `Customer`), tylko użyto kompozycji i płaskich interfejsów, co z góry eliminuje ryzyko łamania LSP w podklasach.

- **I – Interface Segregation Principle (ISP)**  
  Kontrakty w `interfaces.py` są maksymalnie wąskie (każdy ma jedną metodę: `apply`, `pay`, `save`, `notify`). Dzięki temu np. `SmsNotifier` nie musi obsługiwać pól ani metod specyficznych dla e-maila.  
  *Gdzie świadomie nie dzielono dalej:* nie rozbijano repozytorium na osobne interfejsy do odczytu i zapisu, ponieważ aplikacja wykonuje wyłącznie zapis zamówienia.

- **D – Dependency Inversion Principle (DIP)**  
  `OrderService` nie importuje ani nie tworzy w środku `MySqlDatabase`, `SmtpMailer` czy terminali płatniczych — wszystkie zależności dostaje przez konstruktor jako abstrakcje. Dzięki temu testy jednostkowe podstawiają lekkie fake'i działające całkowicie w pamięci.

## Uruchomienie testów i przykładu

Z katalogu projektu (`SolidWorkshop`):

```bash
python -m unittest discover -v
```

Uruchomienie przykładowego przepływu (PayPal + PostgreSQL + SMS):

```bash
python main.py
```
