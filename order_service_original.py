class OrderService:

    def process(self, order):
        # 1. oblicz sumę
        total = 0
        for item in order.items:
            total = total + item.price * item.quantity

        # 2. zastosuj rabat
        if order.customer.type == "student":
            total = total * 0.90
        elif order.customer.type == "vip":
            total = total * 0.80

        # 3. pobierz płatność
        if order.payment_type == "card":
            CardTerminal.charge(order.card_number, total)
        elif order.payment_type == "giftcard":
            GiftCardSystem.deduct(order.gift_card_code, total)

        # 4. zapisz zamówienie
        db = MySqlDatabase("shop-db:3306", "admin", "secret")
        db.execute("INSERT INTO orders VALUES (?, ?)", order.id, total)

        # 5. powiadom klienta
        mailer = SmtpMailer("smtp.shop.com")
        mailer.send(order.customer.email, f"Dziękujemy! Zapłacono {total}")
