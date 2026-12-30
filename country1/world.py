from country1.Listing import Listing
from country1.Selling_platform import Selling_platform
N_TIMESTEPS = 12 * 6
import random
import numpy as np

N_OF_COUNTRIES = 156
RANDOM_SEED = 1   # Same number = same world every run. Change it to get another world, None = new every time

import pandas as pd


from dataclasses import dataclass
from country1.Country import Country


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

        self.selling_platform = Selling_platform()

        print("World initalised")

    def step(self):
        """
        Runs each step
        """

        order = random.sample(self.countries, k = len(self.countries))
        print(f"Order is {order}, while countries are {self.countries}")
        for country in order:
            country.step(self.selling_platform, self.month)
        self.month += 1

#Creating an instance of the model
random.seed(RANDOM_SEED)
world = World(N_OF_COUNTRIES)
for t in range(N_TIMESTEPS):
    world.step()