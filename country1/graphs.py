"""
Runs the simulation in world.py and draws graphs of the results.

    python graphs.py

Nothing in the other files needs to change: the methods below are wrapped so that
every purchase and every country's inventory is recorded while the world runs.
The graphs are shown on screen and saved in the folder "graphs".
"""
import contextlib
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch
from matplotlib.path import Path as Polygon

from country1.Country import Country, PRODUCTS
from country1.Selling_platform import Selling_platform

# Which graphs to make. Remove the # in front of a graph to make that one too
GRAPHS_TO_MAKE = [
    "income_over_time",       # Who gets richer and who gets poorer?
    "shortages",              # Who is missing what at the end?
    "who_buys_from_whom",     # Who trades with whom?
    # "country_in_detail",    # Everything about one country. Good when something looks odd
    # "inventory_over_time",  # Two countries compared
    # "shortages_summary",    # How common shortages are
    # "for_sale",             # What is left on the platform at the end
]

N_COUNTRIES_SHOWN = 20    # How many countries to show in the heatmaps
N_ARROWS_SHOWN = 60       # How many trade routes to show on the world map (the biggest ones)
COUNTRIES_OVER_TIME = [0, 1]  # Ids of the two countries to compare over time
COUNTRY_IN_DETAIL = 0     # Id of the country whose resources, purchases and sales are shown in detail
HIDE_PRINTS = True         # Hide the simulation's own print statements (makes it much faster)
OUTPUT_FOLDER = Path(__file__).parent / "graphs"

PRODUCT_NAMES = list(PRODUCTS["Name"])
N_PRODUCTS = len(PRODUCT_NAMES)

BLUE = "#257de0"
ORANGE = "#d95926"
GREEN = "#008a17"
TEXT = "#191919"
MUTED = "#666666"
BLUES = LinearSegmentedColormap.from_list("blues", ["#f4f8fd", "#9dc8f7", "#257de0", "#0e3d7e"])

# One colour per product. There are only 8 colours that are easy to tell apart, so
# from the 9th product on they are reused with dashed arrows
ARROW_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
OCEAN = "#eef4fa"
LAND = "#d9dbd6"

# Rough outlines of the continents, as (longitude, latitude)
CONTINENTS = [
    # North America
    [(-166, 66), (-156, 71), (-128, 70), (-95, 72), (-82, 68), (-94, 59), (-82, 55), (-78, 62),
     (-65, 59), (-56, 52), (-66, 44), (-75, 38), (-81, 31), (-80, 25), (-84, 30), (-97, 27),
     (-96, 19), (-87, 21), (-83, 11), (-78, 8), (-86, 11), (-105, 20), (-114, 31), (-124, 41),
     (-124, 49), (-135, 58), (-152, 59), (-164, 55)],
    # Greenland
    [(-55, 60), (-43, 60), (-22, 70), (-20, 80), (-60, 80), (-70, 76), (-54, 70)],
    # South America
    [(-78, 8), (-62, 11), (-50, 1), (-35, -6), (-39, -16), (-48, -27), (-58, -38), (-66, -46),
     (-68, -55), (-75, -50), (-71, -30), (-70, -18), (-81, -5)],
    # Africa
    [(-6, 35), (10, 37), (20, 31), (32, 31), (43, 12), (51, 12), (40, -4), (40, -16), (33, -27),
     (26, -34), (18, -34), (12, -17), (9, 3), (-8, 5), (-17, 14), (-16, 23)],
    # Madagascar
    [(44, -17), (49, -12), (50, -16), (47, -25), (44, -24)],
    # Europe and Asia
    [(-9, 37), (-9, 43), (-1, 44), (-4, 48), (8, 54), (10, 58), (5, 60), (14, 68), (26, 71),
     (42, 67), (68, 69), (80, 73), (104, 77), (140, 73), (178, 69), (178, 64), (162, 58),
     (156, 51), (155, 58), (138, 54), (140, 47), (129, 42), (128, 35), (122, 39), (121, 30),
     (109, 20), (107, 11), (100, 13), (103, 1), (98, 9), (94, 17), (88, 22), (80, 14), (77, 8),
     (72, 20), (57, 26), (50, 29), (59, 22), (44, 12), (35, 28), (36, 36), (27, 37), (28, 41),
     (22, 37), (14, 45), (18, 40), (15, 38), (8, 44), (0, 39), (-5, 36)],
    # Great Britain, Japan, Sumatra, Borneo, New Guinea
    [(-5, 50), (1, 51), (-2, 58), (-6, 58)],
    [(130, 32), (140, 35), (145, 44), (141, 45), (138, 37)],
    [(95, 5), (106, -3), (105, -6)],
    [(109, 1), (117, 7), (118, 1), (115, -4), (110, -3)],
    [(131, -1), (141, -3), (150, -10), (138, -8)],
    # Australia, New Zealand
    [(114, -22), (131, -12), (136, -15), (142, -11), (153, -26), (150, -38), (140, -38),
     (130, -32), (115, -35)],
    [(173, -35), (178, -38), (168, -47), (166, -45)],
]

plt.rcParams.update({
    "font.size": 9, "text.color": TEXT, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": TEXT, "axes.edgecolor": "#cccccc",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "grid.color": "#e6e6e6", "axes.axisbelow": True,
})


# ---------------------------------------------------------------- Recording

trades = []        # One dict per purchase
failed_trades = [] # Same, for purchases that were attempted but where Selling_platform.buy gave None
offers = []        # One dict per time a country puts something up for sale
inventories = []   # inventories[step][country id] = copy of that country's inventory
percentages = []   # Same, but in percent of what the country needs in a year
incomes = {}       # country id -> income per person at the start and after every step
money = {}         # country id -> savings + this year's money, at the start and after every step
steps_taken = {}   # country id -> number of steps it has taken
current_country = None

original_step = Country.step
original_buy = Selling_platform.buy
original_add_to_list = Selling_platform.add_to_list


def percent_of_need(country):
    """
    The inventory in percent of what the country needs in a year. -40 = it is missing 40% of a
    year's need. Shortages add up, so -200 = it is missing two years' worth.
    nan if the country has something it doesn't need at all.
    """
    inventory = np.array(country.inventory, dtype=float)
    need = PRODUCTS[country.income_group].to_numpy(dtype=float) * country.population * 1_000_000
    percent = np.where(inventory == 0, 0.0, np.nan)
    return np.divide(100 * inventory, need, out=percent, where=need > 0)


def recording_step(self, *args, **kwargs):
    """Country.step, but remembers whose turn it is and saves the inventory afterwards"""
    global current_country
    current_country = self
    if self.id not in incomes:   # The first step, so save how it was at the start
        incomes[self.id] = [self.income_per_person]
        money[self.id] = [self.savings + self.income_year_before]
    result = original_step(self, *args, **kwargs)

    step = steps_taken.get(self.id, 0)
    steps_taken[self.id] = step + 1
    if step == len(inventories):
        inventories.append({})
        percentages.append({})
    inventories[step][self.id] = np.array(self.inventory, dtype=float)
    percentages[step][self.id] = percent_of_need(self)
    incomes[self.id].append(self.income_per_person)
    money[self.id].append(self.savings + self.income_year_before)
    return result


def recording_buy(self, index):
    """Selling_platform.buy, but saves who bought what from whom"""
    listing = self.platform.get(index[1])
    result = original_buy(self, index)
    if listing is None:
        return result
    trade = {
        "step": steps_taken.get(current_country.id, 0),
        "buyer": current_country.id,
        "seller": listing.get_agent().id,
        "product": int(listing.get_product()),
        "amount": listing.get_amount(),
        "price": listing.get_price(),
    }
    if result is None:   # The purchase failed, so nothing was traded
        failed_trades.append(trade)
    else:
        trades.append(trade)
    return result


def recording_add_to_list(self, seller, product, amount, price):
    """Selling_platform.add_to_list, but saves who tried to sell what"""
    offers.append({"step": steps_taken.get(seller.id, 0), "seller": seller.id,
                   "product": int(product), "amount": amount, "price": price})
    return original_add_to_list(self, seller, product, amount, price)


def run_simulation():
    """Importing world.py runs the whole simulation, so the wrapping has to happen first"""
    Country.step = recording_step
    Selling_platform.buy = recording_buy
    Selling_platform.add_to_list = recording_add_to_list
    if HIDE_PRINTS:
        with open(os.devnull, "w") as nowhere, contextlib.redirect_stdout(nowhere):
            from country1.world import world
    else:
        from country1.world import world
    return world


# ---------------------------------------------------------------- Graphs

def say_empty(ax, message):
    ax.set_axis_off()
    ax.text(0.5, 0.5, message, ha="center", va="center", color=MUTED,
            fontsize=11, transform=ax.transAxes)


def heatmap(ax, table, colorbar_label):
    """Colours go from 0 to 100. Anything above that gets the darkest colour"""
    image = ax.imshow(table.to_numpy(), cmap=BLUES, aspect="auto", vmin=0, vmax=100)
    for row, column in np.argwhere(table.to_numpy() >= 0.5):   # Write the number in each cell
        value = table.iat[row, column]
        ax.text(column, row, f"{value:.0f}", ha="center", va="center", fontsize=8,
                color="white" if value > 55 else TEXT)
    ax.set_xticks(range(table.shape[1]), table.columns, rotation=45, ha="right")
    ax.set_yticks(range(table.shape[0]), table.index)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    # White lines between the cells
    ax.set_xticks(np.arange(-0.5, table.shape[1]), minor=True)
    ax.set_yticks(np.arange(-0.5, table.shape[0]), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.tick_params(which="minor", length=0)
    colorbar = ax.figure.colorbar(image, ax=ax, label=colorbar_label, extend="max")
    colorbar.outline.set_visible(False)


def plot_for_sale(world):
    """What is on the platform when the simulation ends, and for how much"""
    fig, (ax_amount, ax_price) = plt.subplots(1, 2, figsize=(12, 6), sharey=True,
                                              layout="constrained")
    listings = pd.DataFrame(
        [[int(l.get_product()), l.get_amount(), l.get_price()]
         for l in world.selling_platform.platform.values() if l.get_amount() > 0],
        columns=["product", "amount", "price"])
    if listings.empty:
        say_empty(ax_amount, "Nothing is for sale")
        say_empty(ax_price, "")
        return fig

    listings["unit price"] = listings["price"] / listings["amount"]
    amount = listings.groupby("product")["amount"].sum().reindex(range(N_PRODUCTS), fill_value=0)
    ax_amount.barh(range(N_PRODUCTS), amount, color=BLUE, height=0.6)
    ax_amount.set_yticks(range(N_PRODUCTS), PRODUCT_NAMES)
    ax_amount.invert_yaxis()
    ax_amount.set_title("Amount for sale")
    ax_amount.set_xlabel("Total amount on the platform at the end")
    ax_amount.grid(axis="x")

    prices = listings.groupby("product")["unit price"].agg(["min", "median", "max"])
    ax_price.hlines(prices.index, prices["min"], prices["max"], color="#9dc8f7", linewidth=3)
    ax_price.plot(prices["median"], prices.index, "o", color=BLUE, markersize=8)
    ax_price.set_xlim(left=0)
    ax_price.set_title("Asking price per unit")
    ax_price.set_xlabel("Dot = median, line = cheapest to most expensive")
    ax_price.grid(axis="x")
    return fig


def make_world_map(n_countries):
    """
    Divides the continents between the countries. The countries in the simulation are made
    up, so where they end up is too, but it is the same every time for the same number.

    Returns:
        owner: Grid with the id of the country that each point belongs to, nan for ocean
        extent: The edges of the grid (longitude and latitude)
        positions: positions[country id] = (longitude, latitude) of its middle
    """
    extent = (-180, 180, -58, 84)
    lon, lat = np.meshgrid(np.arange(-179.75, 180, 0.5), np.arange(-57.75, 84, 0.5))
    points = np.column_stack([lon.ravel(), lat.ravel()])
    is_land = np.any([Polygon(outline).contains_points(points) for outline in CONTINENTS], axis=0)
    land = points[is_land]

    # Own random generator, so that the simulation's random numbers are not affected.
    # Each new country is placed as far away as possible from the ones already placed
    middles = [land[np.random.default_rng(1).integers(len(land))]]
    distance = np.full(len(land), np.inf)
    while len(middles) < n_countries:
        distance = np.minimum(distance, np.hypot(*(land - middles[-1]).T))
        middles.append(land[distance.argmax()])
    middles = np.array(middles)

    # All land belongs to the closest country. Moving each country to the middle of its
    # land a few times makes the sizes more even
    for _ in range(4):
        closest = np.argmin([np.hypot(*(land - middle).T) for middle in middles], axis=0)
        for country in range(n_countries):
            own_land = land[closest == country]
            if len(own_land):
                center = own_land.mean(axis=0)
                middles[country] = own_land[np.hypot(*(own_land - center).T).argmin()]
    closest = np.argmin([np.hypot(*(land - middle).T) for middle in middles], axis=0)

    owner = np.full(len(points), np.nan)
    owner[is_land] = closest
    return owner.reshape(lon.shape), extent, middles


def draw_borders(ax, owner, extent):
    """White lines between neighbouring countries"""
    left, right, bottom, top = extent
    height, width = owner.shape
    dx, dy = (right - left) / width, (top - bottom) / height
    def differs(a, b):
        return np.isfinite(a) & np.isfinite(b) & (a != b)
    rows, cols = np.nonzero(differs(owner[:, :-1], owner[:, 1:]))
    x, y = left + (cols + 1) * dx, bottom + rows * dy
    vertical = np.stack([np.column_stack([x, y]), np.column_stack([x, y + dy])], axis=1)
    rows, cols = np.nonzero(differs(owner[:-1], owner[1:]))
    x, y = left + cols * dx, bottom + (rows + 1) * dy
    horizontal = np.stack([np.column_stack([x, y]), np.column_stack([x + dx, y])], axis=1)
    ax.add_collection(LineCollection(np.concatenate([vertical, horizontal]),
                                     colors="white", linewidths=0.8, zorder=1))


def product_style(product):
    """The colour and line style of a product's arrows, always the same for the same product"""
    n_colors = len(ARROW_COLORS)
    return ARROW_COLORS[product % n_colors], "-" if product < n_colors else (0, (4, 2))


def plot_trades(world):
    """World map with arrows from seller to buyer, during the whole simulation"""
    owner, extent, positions = make_world_map(len(world.countries))
    fig, ax = plt.subplots(figsize=(15, 6), layout="constrained")
    ax.imshow(np.where(np.isfinite(owner), 1.0, np.nan), extent=extent, origin="lower",
              cmap=ListedColormap([LAND]), interpolation="nearest", zorder=0)
    draw_borders(ax, owner, extent)
    ax.set_facecolor(OCEAN)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines[:].set_visible(False)

    if not trades:
        message = "No purchases were made during the simulation"
        if failed_trades:
            message += f"\n({len(failed_trades)} were attempted, but Selling_platform.buy failed every time)"
        ax.set_title("Who sells to whom")
        ax.text(0.5, 0.5, message, ha="center", va="center", fontsize=13, transform=ax.transAxes,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 10})
        return fig

    # One arrow per seller, buyer and product
    all_routes = pd.DataFrame(trades).groupby(["seller", "buyer", "product"], as_index=False)["price"].sum()
    all_routes = all_routes[all_routes["seller"] != all_routes["buyer"]]
    routes = all_routes.nlargest(N_ARROWS_SHOWN, "price")
    biggest = routes["price"].max()

    arrows_between = {}   # (seller, buyer) -> number of arrows drawn so far
    for route in routes.itertuples():
        # Arrows between the same two countries bend differently, so they don't cover each other
        n_before = arrows_between.get((route.seller, route.buyer), 0)
        arrows_between[route.seller, route.buyer] = n_before + 1
        color, style = product_style(route.product)
        ax.add_patch(FancyArrowPatch(
            positions[route.seller], positions[route.buyer],
            connectionstyle=f"arc3,rad={0.12 + 0.07 * n_before}", arrowstyle="-|>",
            mutation_scale=14, shrinkA=7, shrinkB=8, color=color, linestyle=style,
            linewidth=1 + 2.5 * route.price / biggest, alpha=0.9, zorder=3))

    for country in sorted(set(routes["seller"]) | set(routes["buyer"])):
        ax.text(*positions[country], str(country), ha="center", va="center", fontsize=7, zorder=4,
                bbox={"boxstyle": "circle,pad=0.25", "facecolor": "white", "edgecolor": MUTED,
                      "linewidth": 0.6})

    handles = []
    for product in sorted(routes["product"].unique()):
        color, style = product_style(product)
        handles.append(Line2D([], [], color=color, linestyle=style, linewidth=2.5,
                              label=PRODUCT_NAMES[product]))
    fig.legend(handles=handles, loc="outside right center", frameon=False, title="What is sold",
               handlelength=3, alignment="left")
    shown = f"the {len(routes)} biggest of {len(all_routes)}" if len(routes) < len(all_routes) else f"all {len(routes)}"
    ax.set_title(f"Who sells to whom ({shown} trade routes)")
    ax.set_xlabel("Arrows go from seller to buyer, thicker = more money. Numbers are country ids. "
                  "Where countries are on the map is made up.")
    return fig


def draw_index(ax, values, title):
    """One line per country. Everyone starts at 100, so 120 = 20% more than at the start"""
    lines = {country: 100 * np.array(v) / v[0] for country, v in values.items()}
    ends = {country: line[-1] for country, line in lines.items()}
    n_months = max(len(line) for line in lines.values()) - 1
    ax.axhline(100, color=MUTED, linewidth=0.8, zorder=1)
    for country, line in lines.items():
        change = ends[country] - 100
        color = MUTED if abs(change) < 0.5 else BLUE if change > 0 else ORANGE
        ax.plot(range(len(line)), line, color=color, linewidth=2)

    low = min(line.min() for line in lines.values())
    high = max(line.max() for line in lines.values())
    margin = max((high - low) * 0.08, 5)
    ax.set_ylim(low - margin, high + margin)
    ax.set_xlim(0, n_months)
    ax.set_title(title)
    ax.set_xlabel("Month")
    ax.set_ylabel("Start = 100")
    ax.grid(axis="y")

    if high - low < 0.5:
        ax.text(0.5, 0.62, "Nothing has changed: no code changes this number yet",
                ha="center", color=MUTED, fontsize=11, transform=ax.transAxes)
        return
    # Country ids at the end of the lines, moved apart so they don't cover each other
    gap = (high - low + 2 * margin) * 0.03
    order = sorted(ends, key=ends.get)
    label_y = [ends[country] for country in order]
    for i in range(1, len(order)):                  # Move up if too close to the one below
        label_y[i] = max(label_y[i], label_y[i - 1] + gap)
    label_y[-1] = min(label_y[-1], high + margin)
    for i in range(len(order) - 2, -1, -1):         # Move back down if they went past the top
        label_y[i] = min(label_y[i], label_y[i + 1] - gap)
    for country, y in zip(order, label_y):
        ax.annotate(str(country), (n_months, ends[country]), xytext=(n_months * 1.03, y),
                    va="center", fontsize=8, annotation_clip=False,
                    arrowprops={"arrowstyle": "-", "color": "#cccccc", "linewidth": 0.6})


def plot_income_over_time():
    """Who gets richer and who gets poorer"""
    fig, (ax_income, ax_money) = plt.subplots(1, 2, figsize=(13, 6), layout="constrained")
    draw_index(ax_income, incomes, "Income per person")
    draw_index(ax_money, money, "Money the country has (savings + this year's money)")
    fig.legend(handles=[Line2D([], [], color=BLUE, linewidth=2, label="More than at the start"),
                        Line2D([], [], color=ORANGE, linewidth=2, label="Less than at the start"),
                        Line2D([], [], color=MUTED, linewidth=2, label="Same")],
               loc="outside lower center", ncols=3, frameon=False,
               title="Numbers at the end of the lines are country ids")
    return fig


def plot_shortages():
    """How much countries are missing at the end, in percent of what they need in a year"""
    fig, ax = plt.subplots(figsize=(11, 8), layout="constrained")
    missing = (-pd.DataFrame(percentages[-1]).T).clip(lower=0).fillna(0)
    missing.columns = PRODUCT_NAMES
    missing = missing[missing.sum(axis=1) > 0]
    if missing.empty:
        say_empty(ax, "No country has unmet needs at the end")
        return fig

    worst = missing.sum(axis=1).nlargest(N_COUNTRIES_SHOWN).index
    heatmap(ax, missing.loc[worst], "Missing, % of a year's need")
    ax.set_title(f"What countries are missing at the end "
                 f"(worst {len(worst)} of {len(missing)} with a shortage)\n"
                 "100 = a whole year's need. Shortages add up, so it can be more")
    ax.set_ylabel("Country id")
    return fig


def plot_shortages_summary():
    """How common shortages are: per product at the end, and over time"""
    fig, (ax_product, ax_time) = plt.subplots(1, 2, figsize=(12, 5.5), layout="constrained")
    final = pd.DataFrame(inventories[-1]).T
    n_countries = len(final)

    short = (final < 0).sum()
    bars = ax_product.barh(range(N_PRODUCTS), short, color=BLUE, height=0.6)
    ax_product.bar_label(bars, padding=3, color=MUTED)
    ax_product.set_yticks(range(N_PRODUCTS), PRODUCT_NAMES)
    ax_product.invert_yaxis()
    ax_product.set_xlim(0, n_countries * 1.08)
    ax_product.set_title("Countries without enough, per product (at the end)")
    ax_product.set_xlabel(f"Number of countries (of {n_countries})")

    over_time = [sum((inv < 0).any() for inv in step.values()) for step in inventories]
    ax_time.plot(range(1, len(over_time) + 1), over_time, color=BLUE, linewidth=2)
    ax_time.set_ylim(0, n_countries * 1.08)
    ax_time.set_title("Countries missing at least one product, over time")
    ax_time.set_xlabel("Step")
    ax_time.set_ylabel(f"Number of countries (of {n_countries})")
    ax_time.grid(axis="y")
    return fig


def plot_inventory_over_time(country_ids):
    """
    How much two countries have of each product after every step, in percent of what they need
    in a year. Negative = not enough
    """
    fig, axes = plt.subplots(4, 4, figsize=(14, 10), sharex=True, layout="constrained")
    axes = axes.flatten()
    steps = range(1, len(inventories) + 1)

    for product, ax in enumerate(axes[:N_PRODUCTS]):
        ax.set_title(PRODUCT_NAMES[product])
        has_data = False
        # The second line is dashed, so both can be seen when they are on top of each other
        for country_id, color, style in zip(country_ids, [BLUE, ORANGE], ["-", (0, (4, 3))]):
            amounts = np.array([step[country_id][product] for step in percentages])
            has_data = has_data or np.isfinite(amounts).any()
            ax.plot(steps, amounts, color=color, linestyle=style, linewidth=2,
                    label=f"Country {country_id}")
        if has_data:
            ax.axhline(0, color=MUTED, linewidth=0.8, zorder=1)
            ax.grid(axis="y")
        else:
            ax.set_yticks([])
            ax.text(0.5, 0.5, "Not needed", ha="center", va="center", color=MUTED,
                    transform=ax.transAxes)

    for ax in axes[N_PRODUCTS:]:
        ax.set_axis_off()
    for ax in axes[N_PRODUCTS - 4:N_PRODUCTS]:   # The lowest graph in each column
        ax.tick_params(labelbottom=True)
        ax.set_xlabel("Step (month)")

    handles, labels = axes[0].get_legend_handles_labels()
    axes[-1].legend(handles, labels, loc="center", frameon=False, fontsize=12)
    fig.suptitle("Amount of each product in % of a year's need (below 0 = not enough, scales differ)",
                 fontweight="bold")
    return fig


def plot_country_in_detail(country_id):
    """How much one country has of each product, and when it buys, sells and tries to sell"""
    fig, axes = plt.subplots(4, 4, figsize=(16, 11), sharex=True, layout="constrained")
    axes = axes.flatten()
    n_steps = len(inventories)

    def steps_with(events, role, product):
        """The steps where the country was the buyer/seller of the product"""
        return sorted({e["step"] for e in events if e[role] == country_id and e["product"] == product})

    for product, ax in enumerate(axes[:N_PRODUCTS]):
        amounts = np.array([step[country_id][product] for step in percentages])
        ax.plot(range(1, n_steps + 1), amounts, color=BLUE, linewidth=2)
        ax.axhline(0, color=MUTED, linewidth=0.8, zorder=1)
        ax.set_title(PRODUCT_NAMES[product])
        ax.grid(axis="y")
        ax.margins(y=0.15)

        # Things are often up for sale every month, so those are lines at the bottom instead
        # of markers on the curve
        for step in steps_with(offers, "seller", product):
            ax.axvline(step + 1, ymax=0.06, color=ORANGE, linewidth=1.2)
        for events, role, marker, color in [(trades, "buyer", "^", GREEN),
                                            (trades, "seller", "v", ORANGE),
                                            (failed_trades, "buyer", "X", TEXT)]:
            steps = steps_with(events, role, product)
            ax.plot([step + 1 for step in steps], amounts[steps], marker, color=color,
                    markersize=9, markeredgecolor="white", zorder=3)

    for ax in axes[N_PRODUCTS:]:
        ax.set_axis_off()
    for ax in axes[N_PRODUCTS - 4:N_PRODUCTS]:   # The lowest graph in each column
        ax.tick_params(labelbottom=True)
        ax.set_xlabel("Step (month)")

    def marker_handle(marker, color, label):
        return Line2D([], [], color=color, marker=marker, linestyle="none", markersize=9,
                      markeredgecolor="white", label=label)
    axes[-1].legend(handles=[
        Line2D([], [], color=BLUE, linewidth=2, label="Amount, % of a year's need"),
        marker_handle("^", GREEN, "Buys"),
        marker_handle("X", TEXT, "Tries to buy, but it fails"),
        Line2D([], [], color=ORANGE, marker="|", linestyle="none", markersize=9,
               markeredgewidth=1.5, label="Puts up for sale (at the bottom)"),
        marker_handle("v", ORANGE, "Sells"),
    ], loc="center", frameon=False, fontsize=11)
    fig.suptitle(f"Country {country_id}: resources, purchases and sales, in % of a year's need "
                 "(below 0 = not enough, scales differ)", fontweight="bold")
    return fig


if __name__ == "__main__":
    world = run_simulation()
    graphs = {
        "income_over_time": plot_income_over_time,
        "for_sale": lambda: plot_for_sale(world),
        "who_buys_from_whom": lambda: plot_trades(world),
        "shortages": plot_shortages,
        "shortages_summary": plot_shortages_summary,
        "inventory_over_time": lambda: plot_inventory_over_time(COUNTRIES_OVER_TIME),
        "country_in_detail": lambda: plot_country_in_detail(COUNTRY_IN_DETAIL),
    }
    figures = {name: graphs[name]() for name in GRAPHS_TO_MAKE}
    OUTPUT_FOLDER.mkdir(exist_ok=True)
    for name, fig in figures.items():
        fig.savefig(OUTPUT_FOLDER / f"{name}.png", dpi=150)
    print(f"{len(trades)} purchases recorded. Graphs saved in {OUTPUT_FOLDER}")
    plt.show()
