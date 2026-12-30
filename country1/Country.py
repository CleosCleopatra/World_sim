import random 
import numpy as np
import pandas as pd
import math

PRODUCTION_LEVEL = 1
LUCK = 0.3
INCOME_GROUPS = { #From interval, to interval, farm type (1 bad, 2 good, 0 none), factories type)
    "Low income": [0, 1175],
    "Lower-middle income": [1176, 4635],
    "Upper-middle income": [4636, 14375],
    "High income": [14375, np.inf]
}

INCOME_TO_SPENDING = {
    "Low income":         [0, 4, 0, 0, 19, 1, 2, 4, 1,                   92, 37, 14, 15 + 48, 10],
    "Lower-middle income":  [15, 6, 62, 24, 30, 6, 11, 4, 5,               143, 74, 80, 50 + 79, 20],
    "Upper-middle income": [206, 41, 164, 60, 71, 42, 31, 19, 37,         161, 296, 108, 96 + 127, 50],
    "High income":        [211, 537, 641, 72, 346, 199, 233, 243, 256,   438, 546, 302, 209 + 316, 213],
}

N = None
M = 1_000_000
B = 1_000_000_000

PRODUCTS = {
    "Name": ["Computer chips", "Cars", "Crude oil", "Gold", "Refined fuel", "Computers", "Phones and network equipment", "Medicines", "Car parts",
             "Bread and cereals", "Meat", "Milk, cheese and eggs", "Fruits and vegetables", "Sugar and sweets"],
    "Index": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13],

    # Amounts per person per year
    "Low income":         [0, 4, 0, 0, 19, 1, 2, 4, 1,                   92, 37, 14, 15 + 48, 10],
    "Lower-middle income":  [15, 6, 62, 24, 30, 6, 11, 4, 5,               143, 74, 80, 50 + 79, 20],
    "Upper-middle income": [206, 41, 164, 60, 71, 42, 31, 19, 37,         161, 296, 108, 96 + 127, 50],
    "High income":        [211, 537, 641, 72, 346, 199, 233, 243, 256,   438, 546, 302, 209 + 316, 213],

    # Amounts per worker per year
    "Per worker per year, hand (amount)": [N, N, 2000, 4000, 2000, N, N, 1000, 2000,   200, 600, 500, 500, 400],

    # Dollars to build one site
    "Cost to build basic farm (cost)":       [N] * 9 + [1000, 2000, 3000, 2000, 2000],
    "Cost to build advanced farm (cost)":    [N] * 9 + [4*M, 8*M, 25*M, 20*M, 6*M],
    "Cost to build basic factory (cost)":    [1.5*B, 30*M, 80*M, 60*M, 200*M, 5*M, 15*M, 30*M, 8*M,       2*M, 8*M, 6*M, 4*M, 3*M],
    "Cost to build advanced factory (cost)": [25*B, 7.6*B, 9*B, 3*B, 20*B, 500*M, 1*B, 4.1*B, 300*M,      200*M, 400*M, 400*M, 150*M, 400*M],

    # Workers in one site
    "Num workers in basic farm":       [N] * 9 + [2, 2, 2, 2, 2],
    "Num workers in advanced farm":    [N] * 9 + [4, 10, 22, 70, 8],
    "Num workers in basic factory":    [1500, 300, 60, 300, 150, 150, 800, 200, 150,              30, 60, 40, 60, 50],
    "Num workers in advanced factory": [6000, 8500, 500, 450, 2000, 3000, 10000, 1000, 1000,      300, 2500, 400, 500, 600],

    # amounts of goods one site makes per year
    "Output of basic farm (amount)":       [N] * 9 + [1200, 1800, 2000, 3000, 2000],
    "Output of advanced farm (amount)":    [N] * 9 + [2*M, 5*M, 10*M, 8*M, 3*M],
    "Output of basic factory (amount)":    [300*M, 75*M, 47*M, 80*M, 310*M, 50*M, 80*M, 20*M, 10*M,             3*M, 15*M, 8*M, 5*M, 4*M],
    "Output of advanced factory (amount)": [8*B, 12*B, 4.7*B, 1.46*B, 20*B, 4*B, 6*B, 3*B, 500*M,               300*M, 2*B, 800*M, 300*M, 500*M],
}

#load data into a DataFrame object:
PRODUCTS = pd.DataFrame(PRODUCTS)

# Weights for randomly choosing what a country starts with. Rough estimates, not measured data.
# They are shares (%) of the VALUE a country produces, not of its number of buildings:
# one advanced factory makes as much as millions of basic farms.

FOOD = [9, 10, 11, 12, 13] 

# What is produced. Same product order as in PRODUCTS, each row adds up to 100
START_PRODUCT_WEIGHTS = {
    "Low income":          [0, 0, 4, 8, 1, 0, 0, 1, 0,       32, 16, 9, 25, 4],
    "Lower-middle income": [2, 2, 10, 3, 7, 1, 3, 2, 2,      23, 12, 12, 17, 4],
    "Upper-middle income": [5, 6, 11, 3, 5, 7, 7, 2, 4,      12, 17, 6, 12, 3],
    "High income":         [10, 9, 13, 2, 6, 1, 2, 4, 4,     9, 15, 7, 13, 5],
}

# Where food is produced: [basic farm, advanced farm, basic factory, advanced factory]
START_FOOD_SITE_WEIGHTS = {
    "Low income":          [70, 5, 22, 3],
    "Lower-middle income": [45, 15, 30, 10],
    "Upper-middle income": [15, 35, 25, 25],
    "High income":         [2, 48, 10, 40],
}

# Where everything else is produced (no farms): [basic farm, advanced farm, basic factory, advanced factory]
START_OTHER_SITE_WEIGHTS = {
    "Low income":          [0, 0, 95, 5],
    "Lower-middle income": [0, 0, 60, 40],
    "Upper-middle income": [0, 0, 30, 70],
    "High income":         [0, 0, 10, 90],
}


class Country:
    def __init__(self, country_ind):
        """
        Initalisation
        """
        self.population = min(max(random.lognormvariate(math.log(10), 1.5), 1), 1400)
        self.income_per_person = min(max(random.lognormvariate(math.log(8500), 1.2), 300), 100_000)
        self.income_year_before = self.income_per_person * self.population * 1000000
        self.savings = self.income_year_before * 5

        for key in INCOME_GROUPS:
            interval = INCOME_GROUPS[key]
            if self.income_per_person <= interval[1]:
                self.income_group = key
                break
        
        ##TO DO: CHANGE THIS SO ITS DIFFERENT DEPENDING ON HOW RICH YOU ARE##
        self.being_build = [] #For each: [year its done, thing it is for,  factory or farm(1 for factory, 0 for farm), advanced vs basic (1 for advanced, 0 for basic)]
        self.buildings = [] #Same for each
        non_food_weights = START_OTHER_SITE_WEIGHTS[self.income_group]
        food_weights = START_FOOD_SITE_WEIGHTS[self.income_group]
        product_weights = START_PRODUCT_WEIGHTS[self.income_group]


        sites = ["basic farm", "advanced farm", "basic factory", "advanced factory"]
        total = PRODUCTS[self.income_group].sum() * self.population * 1_000_000 

        for product in range(14):
            site_weights = food_weights if product in FOOD else non_food_weights
            luck = random.uniform(1-LUCK, 1 + LUCK)
            for site in range(4):
                if site_weights[site] == 0:
                    continue
                value = total * PRODUCTION_LEVEL * luck * product_weights[product] / 100 * site_weights[site] / 100

                build = site
                if site in (1,3) and value < PRODUCTS.loc[product, f"Output of {sites[site]} (amount)"]:
                    build = site -1

                n = value / PRODUCTS.loc[product, f"Output of {sites[build]} (amount)"]
                n = int(n) + (random.random() < n % 1)
                if n > 0:
                    self.buildings.append([random.randrange(-4, -1), product, build, n])


        self.hand_workers = np.zeros(14)

        #Variables for country
        self.advanced = random.random()
        self.focus = random.random()
        self.focus_good = random.randrange(0, PRODUCTS.shape[0])

        self.id = country_ind

        self.what_we_are_currently_selling = []

        self.inventory = np.zeros(PRODUCTS.shape[0]) #Positive if we have more than we need of soemthing this year, negative if we have more

        #print("Country initalised")
        

    def step(self, selling_platform, months_since_start):
        """
        What should be done at each timestep.
        Perceives:
         - last years state states of the ones it keeps track of.
         - How much money we got last year
        Decides:
         - Changes in strategy
         - What it should do based on the current strategy
        Act:
         - Opens factories and farms
         - If necessary, changes what countries we track
        """
        #Things that happen each year
        #print(f"Months since start = {months_since_start}")
        if months_since_start % 12 == 0:
            #print("year ssss")
            self.year_step()

        #Things that happen each week
        self.sell(selling_platform, months_since_start)
        self.buy(selling_platform, months_since_start)

    def sell(self, selling_platform, month):
        """Sellign things we need to other countries
        
        Args:
            self:
            what_is_for_sale: What is for sale, how much of it, for how much and by whom
            week: Num of weeks since the start of the year
        
        Returns:
            _type_: _description_
        """
        what_to_sell = self.choose_sell(selling_platform, month)
        for prod in what_to_sell:
            self.what_we_are_currently_selling.append(selling_platform.add_to_list(self, prod[0], prod[1], prod[2]))

            before = self.inventory[prod[0]].copy()
            self.inventory[prod[0]] -= prod[1]
            after = self.inventory[prod[0]].copy()

        #print("Selling")


    def choose_sell(self, selling_platform, month):
        """
        Keep a list on what we currently have for sale/that we can sell (Np.inf if it does not have a set price yet, otherwise the 
        price that it had last week).
        Decide what price to sell it on based on:
            - What others have for sale and for what
            - How much more we need
            - How many weeks are left
            - How much we have sold things for in the past
            - How much we offered it for at the last time step
        
        Args:
            self: Includes:
                self.inventory: List with the different things we can buy/sell. Positive for things we can sell, engative for things we can buy.
                self.past_prices: A value for how much we have paid for things in the past, gives a greater weight to the last time step
            week: How many weeks its been since the start of the current year. 
            what_is_for_sale: What is currently for sell, how much of it and by whom
                    
            Returns:
                selling_platform: Updated selling platform. 
        """

        #[product, amount, price]

        what_to_sell = []
        for ind, inv in enumerate(self.inventory):
            if inv > 0:
                price = 1
                if self.inventory[ind] > 2 * PRODUCTS[self.income_group][ind]:
                    
                what_to_sell.append([ind, inv/2, inv])

        return what_to_sell

    def buy(self, selling_platform, month):
        """Buying things we need from other countries

        Args:
            what_is_for_sale: What is for sale, how much of it, for how much and by whom
            week: Num of weeks since the start of the year

        Returns:
            _type_: _description_
        """
        what_to_buy = self.choose_buy(selling_platform, month)


        #print("Buy")
        for buy_id in what_to_buy:

            #print("We get here") 
            sold = selling_platform.buy(buy_id)

            if sold: 
                self.inventory[sold.get_product()] += sold.get_amount()

                ##TO DO: REMOVE##
                if len(self.inventory) <5:
                    print("self inventory is too small")
                for inv in self.inventory:
                    if inv is np.nan:
                        print(f"for {buy_id} and inv {inv}")

                print(f"We bought {sold.get_amount()} of {sold.get_product()}")

    def choose_buy(self, sale_platform, week):
        """Function for deciding what to buy at this timestep.
            Looks at:
                - What is for sale and for how much
                - How much of it we need
                - How much is left of the year
                - How much we have bought the thing fort in the past
            
        Args:
            self: Includes:
                self.inventory: List with the different things we can buy/sell. Positive for things we can sell, engative for things we can buy.
                self.past_prices: A value for how much we have paid for things in the past, gives a greater weight to the last time step
            week: How many weeks its been since the start of the current year. 
            what_is_for_sale: What is currently for sell, how much of it and by whom
        
        Returns:
            to_buy: gives the index in what_is_for_sale of what we want to buy
        """

        # = sale_platform.show_list()
        #if len(platform_list) > 0:
        #    print(f"At this point the sale platform is {platform_list}")

        to_buy = []
        #print(f"Self.inventory = {self.inventory}")
        for ind, inv in enumerate(self.inventory):
            #print(f"Here ind is {ind} and inv is {inv}")
            if inv < 0:
                bought = False
                index_of_to_buy, price_of_to_buy = sale_platform.buy_cheapest(ind, self)
                if index_of_to_buy is not None:
                    if self.income_year_before > price_of_to_buy:
                        bought = True
                        to_buy.append([ind, index_of_to_buy])
                        self.income_year_before -= price_of_to_buy
                    elif self.savings > price_of_to_buy:
                        bought = True
                        to_buy.append([ind, index_of_to_buy])
                        self.savings -= price_of_to_buy
                #if bought is False: 
                #    print(f"We did not buy {inv}")
                    
                

        
        return to_buy



    def year_step(self):
        """
        Advanced things take two years to build. Basic one year.
        Checks whether anything finishes being build this year. 
        Checks whether anything is done with this year.
        Gives them their extra incoem (same amoutn of income as they got from sellign the basic things)
        Calculates the updated GDI and checks whether there has been a change in the income group pop belongs in

        Decides whether to build something new next year and if so what

        """
        #print("Year step")
        self.check_what_we_use()
        self.check_updates_in_building()
        self.check_what_we_will_produce()

        if self.income_year_before > INCOME_GROUPS[self.income_group][1]:
            self.check_income_level()
        self.savings += self.income_year_before
        self.income_year_before = (self.income_per_person * 0.5) * self.population * 1_000_000

        #self.check_what_we_need(created_next_year)
    def check_what_we_use(self):
        income_group = self.check_income_level()
        #amount_needed = INCOME_TO_SPENDING[income_group]
        try:
            used_per_person = np.array(PRODUCTS.loc[:, income_group])
        except: 
            print(f"income_group {income_group}")
        what_we_used = used_per_person * self.population * 1_000_000
        self.inventory = self.inventory - what_we_used

    def check_income_level(self):
        income = self.income_year_before
        income_per_person = income / (self.population * 1_000_000)
        self.income_per_person = income_per_person
        for key in INCOME_GROUPS:
            if income_per_person <= INCOME_GROUPS[key][1]:
                self.income_group = key
                return key 
        print(f"Income per person {income_per_person}")


    def check_what_we_will_produce(self):
        #For each: [year, index of year it began being built, thing it is for,  factory or farm(1 for factory, 0 for farm), advanced vs basic (1 for advanced, 0 for basic)]
        produced = np.zeros(14)
        for buidling in self.buildings:
            _, product, type_of_building, num_buildings = buidling
            if type_of_building == 0 or type_of_building == [0]:
                produced[product] += PRODUCTS.loc[product, "Output of basic farm (amount)"] * num_buildings
            elif type_of_building == 1 or type_of_building == [1]:
                produced[product] += PRODUCTS.loc[product, "Output of advanced farm (amount)"] * num_buildings
            elif type_of_building == 2 or type_of_building == [2]:
                produced[product] += PRODUCTS.loc[product, "Output of basic factory (amount)"] * num_buildings
            else: 
                produced[product] += PRODUCTS.loc[product, "Output of advanced factory (amount)"] * num_buildings
            if np.isnan(produced[product]):
                ("Is nan")
        self.inventory += produced
                    
    def check_what_we_need(self, created_next_year):
        """Check what we need vs. what we have. 
        Looks what we are going to produce the following year as well as how rich we are going to be in the next year.
        """
        income_group = self.check_income_level()
        amount_needed = INCOME_TO_SPENDING[income_group]
        #print(f"Amount needed is {amount_needed}")

        for val in amount_needed:
            if val is np.nan:
                print("Amount needed")
        self.inventory -= np.array(created_next_year)


    def check_updates_in_building(self):
        """
        Checks whether there are any buildings that finishes building
        this year.
        Checks whether there are any buildings that finish this year
        """

    def have_sold(self, sold, ind):
        #print(f"sold: {sold}")
        price = sold.get_price()
        self.income_year_before += price
        #self.inventory[ind] -= sold.get_amount()