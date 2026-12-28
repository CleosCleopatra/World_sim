from Listing import Listing
import numpy as np

class Selling_platform:
    def __init__(self):
        """_summary_

        Returns:
            _type_: _description_
        """

        self.platform = {}

    def add_to_list(self, seller, product, amount, price):
        """Adds product to platform.

        Args:
            seller (Object): Person selling it, we save the object so we can easily send them the money
            product: Index of the type of product that is being sold
            amount: amounts of it
            price: price
        """
        listing = Listing(seller, product, amount, price)
        id = len(self.platform)
        self.platform[id] = listing

        return id

    def remove_from_list(self, index):
        removed = self.platform.pop(index)
        return removed

    def adjust_price(self, index, new_price):
        try: 
            self.platform[index] = self.platform[index].change_price(new_price)
        except: 
            print("Adjust price")

    def buy(self, index):
        try: 
            print("Buy selling platform")
            bought = self.remove_from_list(index)
            seller = bought.get_agent()
            seller.have_sold(bought)

            return bought
        except:
            print("buy")
            return None

    def get_listening(self, index):
        try:
            return self.platform[index]
        except: 
            print("Get listening")
            return None

    def buy_cheapest(self, product):
        try: 
            cheapest_price = np.inf
            cheapest_ind = None
            for listing in self.platform:
                print(f"Listening is {listing}")
                price = listing.get_price()
                loc_product = listing.get_product()
                if loc_product == product and price < cheapest_price:
                    cheapest_price = price
                    cheapest_ind = listing.get_index()

            return cheapest_ind, cheapest_price
        except:
            print("buy cheapest")
            return None, None