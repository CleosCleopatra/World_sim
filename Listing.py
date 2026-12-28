
class Listing:
    def __init__(self, seller, product, amount, price):
        self.seller = seller
        self.product = product
        self.amount = amount
        self.price = price
        self.sold = False

    def change_price(self, new_price):
        self.price = new_price

    def get_agent(self):
        return self.seller

    def get_price(self):
        return self.price

    def get_product(self):
        return self.product

    def get_amount(self):
        return self.amount