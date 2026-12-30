import numpy as np
from building_weights import BUILDING_WEIGHTS
num_products = 14

M = 1_000_000
N = None
B = 1_000_000_000

INCOME_GROUPS = { #From interval, to interval, farm type (1 bad, 2 good, 0 none), factories type)
    "Low income": [0, 1175],
    "Lower-middle income": [1176, 4635],
    "Upper-middle income": [4636, 14375],
    "High income": [14375, np.inf]
}

COUNTRIES = {
    "Population": [15_000_000, 1_243_000_000, 53_000_000, 9_000_000, 20_000_000],
    "Income per person": [1000, 2000, 1500, 10000, 20000],
    "Buildings_weights": BUILDING_WEIGHTS #shape = num_products * types of buildings (0 for basic farm, 1 for advanced farm, 2 for basic factory and 3 for advanced factory)
}

class Country:
    def __init__(self, index, products):
        self.index = index

        #Inventories
        self.current_inventory = np.zeros(num_products) # what we currently have that we arent tryign to sell
        self.to_buy_inventory = np.zeros(num_products) # how much we currently need of each

        #population
        self.population = COUNTRIES["Population"][index]

        #Income
        self.income_per_person = COUNTRIES["Income per person"][index]
        self.income = self.income_per_person * self.population

        #Savings
        self.saving = self.income * 2

        #Buildings
        