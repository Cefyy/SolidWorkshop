from dataclasses import dataclass

@dataclass
class OrderItem:
    price: int
    quantity: int

@dataclass
class Customer:
    email: str
    phone: str
    typ: str
    
@dataclass
class Order:
    id: int
    items: list[OrderItem]
    customer: Customer
    payment_type: str
    card_number : str | None = None
    gift_card_code :  str | None = None 
    paypal_email : str | None = None #dodanie Paypal


    
    
