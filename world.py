N_TIMESTEPS = 100
import random
import numpy as np

NUM_OF_COUNTRIES = 156

import pandas as pd

PRODUCTS = {
    "Name": ["Computer chips", "Cars", "Crude oil", "Gold", "Refined fuel", "Computers", "Phones and network equipment", "Medicines", "Car parts", "Bread and cereals", "Meat", "Milk, cheese and eggs", "Fruits and vegetables", "Sugar and sweets"],
    "Spend low (amount)": [0, 4, 0, 0, 19, 1, 2, 4, 1, 92, 37, 14, 15+48, 10],
    "Spend low middle (amoutn)": [15, 6, 62, 24, 30, 6, 11, 4, 5, 143, 74, 80, 50 + 79, 20],
    "Spend high middle (amount)": [206, 41, 164, 60, 71, 42, 31, 19, 37, 161, 296, 108, 96 + 127, 50],
    "Spend high (amount)": [211, 537, 641, 72, 346, 199, 233, 243, 256, 438, 546, 302, 209+316, 213],
    "Per worker per year, hand (amount)": [None, None, 2000, 4000, 5000, None, None, 1000, 2000, 200, 600, 700, None, 250, 500, 400],
    "Cost to build basic farm (cost))": [None, None, None, None, None, None, None, None, None, 1000, 2000, 3000, 3000, 2500, 2000, 2000],
    "Cost to build advanced farm (cost)": [None, None, None, None, None, None, None, None, None, 4000000, 8000000, 50000000, 25000000, 4000000, 20000000, 6000000],
    "Cost to build basic factory (cost)": [1500000000, 30000000, 80000000, 60000000, 200000000, 5000000, 15000000, 30000000, 8000000, 2000000, 8000000, 15000000, 4000000, 6000000, 6000000, 4000000, 3000000],
    "Cost to build advanced factory (cost)": [25000000000, 7600000000, 9000000000, 3000000000, 20000000000, 500000000, 1000000000, 4100000000, 300000000, 200000000, 400000000, 100000000, 400000000, 400000000, 150000000, 400000000],
    "Num people in basic farm": [None, None, None, None, None, None, None, None, None, 2, 2, 2, 2, 2, 2, 2],
    "Num workers in adv. farm": [None, None, None, None, None, None, None, None, None, 4, 10, 30, 22, 3, 70, 8],
    "Num workers in basic factory": [1500, 300, 60, 300, 150, 150, 800, 200, 150, 30, 60, 100, 40, 40, 60, 50],
    "Num workers in advanced factory": [6000, 8500, 500, 450, 2000, 3000, 10000, 1000, 1000, 300, 2500, 500, 400, 200, 500, 600]
}

#load data into a DataFrame object:
PRODUCTS = pd.DataFrame(PRODUCTS)

INCOME_GROUPS = { #From interval, to interval, farm type (1 bad, 2 good, 0 none), factories type)
    "Low income": [0, 1175],
    "Lower-middle income": [1176, 4635],
    "Upper-middle income": [4636, 14375],
    "High income": [14375, np.inf]
}


class Country:
    def __init__(self):
        """
        Initalisation
        """
        self.population = random.randrange(1, 1500) #How many millions in pop the country has
        self.income_per_person = random.randrange(1, 20000)
        self.income_year_before = self.income_per_person * self.population * 1000000
        self.savings = self.income_year_before * 5

        self.being_build = [] #For each: [year, index of year it began being built,  factory or farm(1 for factory, 0 for farm), advanced vs basic (1 for advanced, 0 for basic)]
        self.buildings = [] #Same for each

        #Variables for country
        self.advanced = random.random()
        self.focus = random.random()
        self.focus_good = random.choice(PRODUCTS.shape[1])
        

    def step(self, weeks_since_start):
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
        #Things that happen each week
        self.sell()
        self.buy()
        #Things that happen each year
        if weeks_since_start % 52 == 0:
            self.year_step

    def sell(self, what_is_for_sale, week):
        """Sellign things we need to other countries
        
        Args:
            self:
            what_is_for_sale: What is for sale, how much of it, for how much and by whom
            week: Num of weeks since the start of the year
        
        Returns:
            _type_: _description_
        """

    def choose_sell(self, what_is_for_sale, week):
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
                to_buy: gives the index in what_is_for_sale of what we want to buy
        """

    def buy(self, what_is_for_sale, week):
        """Buying things we need from other countries

        Args:
            what_is_for_sale: What is for sale, how much of it, for how much and by whom
            week: Num of weeks since the start of the year

        Returns:
            _type_: _description_
        """
        what_to_buy = self.choose_buy(what_is_for_sale, week)
        updated_what_is_for_sale = what_is_for_sale.copy()
        for buy in what_to_buy: 
            what_bought = buy[index]
            amount_bought = buy[amount]
            self.inventory[what_bought] =+ amount_bought
            updated_what_is_for_sale.remove(buy)
            who_bought = buy[seller]

            who_bought.sold(buy)

        return updated_what_is_for_sale

    def choose_buy(self, what_is_for_ssale, week):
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



    def year_step(self):
        """
        Advanced things take two years to build. Basic one year.
        Checks whether anything finishes being build this year. 
        Checks whether anything is done with this year.
        Gives them their extra incoem (same amoutn of income as they got from sellign the basic things)
        Calculates the updated GDI and checks whether there has been a change in the income group pop belongs in

        Decides whether to build something new next year and if so what

        """
        self.check_updates_in_building()

    def check_updates_in_building(self):
        """
        Checks whether there are any buildings that finishes building
        this year.
        Checks whether there are any buildings that finish this year
        """

class World:
    def __init__(self, n_countries):
        """
        Initialisation
        """
        self.month = 0
        self.countries = []
        for country_ind in range(n_countries): 
            country = Country(country_ind)
            self.countries.append(country)

    def step(self):
        """
        Runs each step
        """

        for country in self.countries:
            country.step(self.month)

#Creating an instance of the model
world = World()
for t in range(N_TIMESTEPS):
    world.step()