"""
What each country in COUNTRIES (Country2.py) starts out producing, and in what kind of building.

BUILDING_WEIGHTS[country][product][building type]
    country:       same order as in COUNTRIES
    product:       same order as in PRODUCTS
    building type: 0 basic farm, 1 advanced farm, 2 basic factory, 3 advanced factory

The numbers are shares (%) of everything the country produces, NOT shares of its number of
buildings. Each country adds up to 100. To get the number of buildings:
    total production * weight / 100 / output of one such building
Rough estimates, not measured data. A 0 can mean that the country is too small to fill one such building.
"""

BUILDING_WEIGHTS = [
    [  # 15 million people, $1,000 per person
        [   0,    0,    0,    0],  # Computer chips
        [   0,    0,    0,    0],  # Cars
        [   0,    0, 10.5,    0],  # Crude oil
        [   0,    0, 17.7,    0],  # Gold
        [   0,    0,    0,    0],  # Refined fuel
        [   0,    0,    0,    0],  # Computers
        [   0,    0,    0,    0],  # Phones and network equipment
        [   0,    0,  1.1,    0],  # Medicines
        [   0,    0,  0.6,    0],  # Car parts
        [13.7,    2,  6.9,    0],  # Bread and cereals
        [ 8.1,  1.2,  4.1,    0],  # Meat
        [ 4.8,  0.7,  2.4,    0],  # Milk, cheese and eggs
        [11.7,  1.7,  5.9,    0],  # Fruits and vegetables
        [ 4.2,  0.6,  2.1,    0],  # Sugar and sweets
    ],
    [  # 1,243 million people, $2,000 per person
        [   0,    0,  2.2,    0],  # Computer chips
        [   0,    0,  2.2,    0],  # Cars
        [   0,    0,  6.8,  3.7],  # Crude oil
        [   0,    0,  5.2,  2.9],  # Gold
        [   0,    0,  7.3,    0],  # Refined fuel
        [   0,    0,  1.5,    0],  # Computers
        [   0,    0,  1.8,    1],  # Phones and network equipment
        [   0,    0,  1.5,  0.8],  # Medicines
        [   0,    0,  0.8,  0.5],  # Car parts
        [10.2,  2.8,    6,  1.9],  # Bread and cereals
        [ 4.5,  1.3,  2.7,  0.9],  # Meat
        [ 4.2,  1.2,  2.5,  0.8],  # Milk, cheese and eggs
        [ 9.1,  2.6,  5.5,  1.7],  # Fruits and vegetables
        [ 1.9,  0.5,  1.1,  0.4],  # Sugar and sweets
    ],
    [  # 53 million people, $1,500 per person
        [   0,    0,    0,    0],  # Computer chips
        [   0,    0,    1,    0],  # Cars
        [   0,    0,  9.6,    0],  # Crude oil
        [   0,    0, 12.6,    0],  # Gold
        [   0,    0,  3.8,    0],  # Refined fuel
        [   0,    0,  0.5,    0],  # Computers
        [   0,    0,  1.5,    0],  # Phones and network equipment
        [   0,    0,  1.3,    0],  # Medicines
        [   0,    0,    1,    0],  # Car parts
        [11.5,  2.5,  5.9,  1.6],  # Bread and cereals
        [ 6.4,  1.4,  4.2,    0],  # Meat
        [ 4.4,    1,  2.9,    0],  # Milk, cheese and eggs
        [12.7,  2.8,  6.5,  1.8],  # Fruits and vegetables
        [ 1.6,  0.4,  1.1,    0],  # Sugar and sweets
    ],
    [  # 9 million people, $10,000 per person
        [   0,    0,  4.2,    0],  # Computer chips
        [   0,    0,  4.8,    0],  # Cars
        [   0,    0, 12.7,    0],  # Crude oil
        [   0,    0,  3.2,    0],  # Gold
        [   0,    0,  8.5,    0],  # Refined fuel
        [   0,    0,  4.7,    0],  # Computers
        [   0,    0,  4.8,    0],  # Phones and network equipment
        [   0,    0,  1.7,    0],  # Medicines
        [   0,    0,  4.6,    0],  # Car parts
        [ 1.4,  3.8,  2.4,  2.8],  # Bread and cereals
        [ 1.9,  5.2,  7.1,    0],  # Meat
        [ 0.8,  2.3,  3.1,    0],  # Milk, cheese and eggs
        [ 1.8,  4.9,  3.1,  3.6],  # Fruits and vegetables
        [ 0.9,  2.4,  3.3,    0],  # Sugar and sweets
    ],
    [  # 20 million people, $20,000 per person
        [   0,    0,  8.8,    0],  # Computer chips
        [   0,    0,  7.8,    0],  # Cars
        [   0,    0,    2,  8.1],  # Crude oil
        [   0,    0,  0.6,  2.3],  # Gold
        [   0,    0,  7.8,    0],  # Refined fuel
        [   0,    0,  4.4,    0],  # Computers
        [   0,    0,  3.3,    0],  # Phones and network equipment
        [   0,    0,  3.3,    0],  # Medicines
        [   0,    0,  1.2,  4.9],  # Car parts
        [ 0.8,  4.1,  1.7,  3.3],  # Bread and cereals
        [ 1.1,  5.4,  2.2,  4.3],  # Meat
        [ 0.5,  2.5,    1,    2],  # Milk, cheese and eggs
        [ 1.1,  5.7,  2.3,  4.5],  # Fruits and vegetables
        [ 0.2,  1.3,  0.5,    1],  # Sugar and sweets
    ],
]
