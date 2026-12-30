from country1.Listing import Listing
import numpy as np

class Selling_platform:
    def __init__(self):
        """_summary_

        Returns:
            _type_: _description_
        """

        self.platform = {}
        self.next_id = 0

    def show_list(self):
        platform = []
        for prod in self.platform.keys():
            if isinstance(self.platform[prod], int):
                print(f"Prod is {self.platform[prod]}")
            platform.append([self.platform[prod].get_product(), self.platform[prod].get_amount()])
            #print(f"Platform here {platform}")

        if len(self.platform) > 0:
            print("Len is greater")
        return platform

    def add_to_list(self, seller, product, amount, price):
        """Adds product to platform.

        Args:
            seller (Object): Person selling it, we save the object so we can easily send them the money
            product: Index of the type of product that is being sold
            amount: amounts of it
            price: price
        """
        listing = Listing(seller, product, amount, price)
        id = self.next_id
        self.next_id += 1
        self.platform[id] = listing

        return id

    def remove_from_list(self, index):
        #print(f"Index is {index}")
        removed = self.platform.pop(index)
        return removed

    def adjust_price(self, index, new_price):
        try: 
            self.platform[index] = self.platform[index].change_price(new_price)
        except: 
            print("Adjust price")

    def buy(self, index):
        #try: 
            #print("Buy selling platform")
            bought = self.remove_from_list(index[1])
            seller = bought.get_agent()
            seller.have_sold(bought, index[0])

            return bought
        #except:
        #    print("buy")
        #    return None

    def get_listening(self, index):
        try:
            return self.platform[index]
        except: 
            print("Get listening")
            return None

    def buy_cheapest(self, product, buyer):
        #try: 
            cheapest_price_per_unit = np.inf
            cheapest_price = np.inf
            cheapest_ind = None
            for listing in self.platform.keys():
                price = self.platform[listing].get_price()
                price_per_unit = price / self.platform[listing].get_amount()
                loc_product = self.platform[listing].get_product()
                agent = self.platform[listing].get_agent()
                if loc_product == product and price_per_unit < cheapest_price_per_unit and agent is not buyer:
                    cheapest_price = price
                    cheapest_price_per_unit = price_per_unit
                    cheapest_ind = listing

            return cheapest_ind, cheapest_price
        #except:
        #    print("failed at buying cheapest")
        #    return None, None