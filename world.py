from Listing import Listing
from Selling_platform import Selling_platform
N_TIMESTEPS = 100
import random
import numpy as np

N_OF_COUNTRIES = 30 #156

import pandas as pd


from dataclasses import dataclass
from Country import Country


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

        for country in self.countries:
            country.step(self.selling_platform, self.month)
        self.month += 1

#Creating an instance of the model
world = World(N_OF_COUNTRIES)
for t in range(N_TIMESTEPS):
    world.step()