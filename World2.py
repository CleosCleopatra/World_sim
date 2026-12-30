
num_countries = 150
num_products = 14
from Country2 import Country
from Product import Product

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


class World: 
    def __init__(self):
        self.month = 0
        self.countries = []
        self.products = []

        for prod in range(num_products):
            cost_to_build = [[PRODUCTS["Cost to build basic farm (cost)"][prod], PRODUCTS["Cost to build advanced farm (cost)"][prod]], 
                             [PRODUCTS["Cost to build basic factory (cost)"][prod], PRODUCTS["Cost to build advanced factory (cost)"][prod]]]

            num_workers = [[PRODUCTS["Num workers in basic farm"][prod], PRODUCTS["Num workers in advanced farm"][prod]],
                           [PRODUCTS["Num workers in basic factory"][prod], PRODUCTS["Num workers in advanced factory"][prod]]]

            output_building = [[PRODUCTS["Output of basic farm (amount)"][prod], PRODUCTS["Output of advanced farm (amount)"][prod]],
                               [PRODUCTS["Output of basic factory (amount)"][prod], PRODUCTS["Output of advanced factory (amount)"][prod]]]
           
            Product(PRODUCTS["Name"][prod], prod, cost_to_build, num_workers, output_building)

        for c in range(num_countries):
            country = Country(c, self.products)
            self.countries.append(country)
