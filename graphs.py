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
from matplotlib.colors import LinearSegmentedColormap

from Country import Country, PRODUCTS
from Selling_platform import Selling_platform

N_COUNTRIES_SHOWN = 20    # How many countries to show in the heatmaps
COUNTRIES_OVER_TIME = [0, 1]  # Ids of the two countries to compare over time
HIDE_PRINTS = False        # Hide the simulation's own print statements (makes it much faster)
OUTPUT_FOLDER = Path(__file__).parent / "graphs"

PRODUCT_NAMES = list(PRODUCTS["Name"])
N_PRODUCTS = len(PRODUCT_NAMES)

BLUE = "#257de0"
ORANGE = "#d95926"
TEXT = "#191919"
MUTED = "#666666"
BLUES = LinearSegmentedColormap.from_list("blues", ["#f4f8fd", "#9dc8f7", "#257de0", "#0e3d7e"])

plt.rcParams.update({
    "font.size": 9, "text.color": TEXT, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": TEXT, "axes.edgecolor": "#cccccc",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "grid.color": "#e6e6e6", "axes.axisbelow": True,
})


# ---------------------------------------------------------------- Recording

trades = []        # One dict per purchase
inventories = []   # inventories[step][country id] = copy of that country's inventory
steps_taken = {}   # country id -> number of steps it has taken
current_country = None

original_step = Country.step
original_buy = Selling_platform.buy


def recording_step(self, *args, **kwargs):
    """Country.step, but remembers whose turn it is and saves the inventory afterwards"""
    global current_country
    current_country = self
    result = original_step(self, *args, **kwargs)

    step = steps_taken.get(self.id, 0)
    steps_taken[self.id] = step + 1
    if step == len(inventories):
        inventories.append({})
    inventories[step][self.id] = np.array(self.inventory, dtype=float)
    return result


def recording_buy(self, index):
    """Selling_platform.buy, but saves who bought what from whom"""
    listing = self.platform[index]
    result = original_buy(self, index)
    trades.append({
        "step": steps_taken.get(current_country.id, 0),
        "buyer": current_country.id,
        "seller": listing.get_agent().id,
        "product": int(listing.get_product()),
        "amount": listing.get_amount(),
        "price": listing.get_price(),
    })
    return result


def run_simulation():
    """Importing world.py runs the whole simulation, so the wrapping has to happen first"""
    Country.step = recording_step
    Selling_platform.buy = recording_buy
    if HIDE_PRINTS:
        with open(os.devnull, "w") as nowhere, contextlib.redirect_stdout(nowhere):
            from world import world
    else:
        from world import world
    return world


# ---------------------------------------------------------------- Graphs

def say_empty(ax, message):
    ax.set_axis_off()
    ax.text(0.5, 0.5, message, ha="center", va="center", color=MUTED,
            fontsize=11, transform=ax.transAxes)


def heatmap(ax, table, colorbar_label):
    image = ax.imshow(table.to_numpy(), cmap=BLUES, aspect="auto", vmin=0)
    ax.set_xticks(range(table.shape[1]), table.columns, rotation=45, ha="right")
    ax.set_yticks(range(table.shape[0]), table.index)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    # White lines between the cells
    ax.set_xticks(np.arange(-0.5, table.shape[1]), minor=True)
    ax.set_yticks(np.arange(-0.5, table.shape[0]), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5)
    ax.tick_params(which="minor", length=0)
    colorbar = ax.figure.colorbar(image, ax=ax, label=colorbar_label)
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


def plot_trades():
    """Who buys from whom, during the whole simulation"""
    fig, ax = plt.subplots(figsize=(11, 8), layout="constrained")
    if not trades:
        say_empty(ax, "No purchases were made during the simulation")
        return fig

    table = pd.DataFrame(trades).pivot_table(
        index="buyer", columns="seller", values="price", aggfunc="sum", fill_value=0)
    buyers = table.sum(axis=1).nlargest(N_COUNTRIES_SHOWN).index
    sellers = table.sum(axis=0).nlargest(N_COUNTRIES_SHOWN).index
    heatmap(ax, table.loc[buyers, sellers], "Total money paid")
    ax.set_title(f"Who buys from whom ({len(buyers)} biggest buyers and {len(sellers)} biggest sellers)")
    ax.set_xlabel("Seller (country id)")
    ax.set_ylabel("Buyer (country id)")
    return fig


def plot_shortages():
    """Which countries are missing what at the end. Negative inventory = not enough"""
    fig, ax = plt.subplots(figsize=(11, 8), layout="constrained")
    missing = (-pd.DataFrame(inventories[-1]).T).clip(lower=0)
    missing.columns = PRODUCT_NAMES
    missing = missing[missing.sum(axis=1) > 0]
    if missing.empty:
        say_empty(ax, "No country has unmet needs at the end")
        return fig

    worst = missing.sum(axis=1).nlargest(N_COUNTRIES_SHOWN).index
    heatmap(ax, missing.loc[worst], "Amount missing")
    ax.set_title(f"What countries are missing at the end "
                 f"(worst {len(worst)} of {len(missing)} with a shortage)")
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
    """How much two countries have of each product, after every step. Negative = not enough"""
    fig, axes = plt.subplots(4, 4, figsize=(14, 10), sharex=True, layout="constrained")
    axes = axes.flatten()
    steps = range(1, len(inventories) + 1)

    for product, ax in enumerate(axes[:N_PRODUCTS]):
        ax.set_title(PRODUCT_NAMES[product])
        has_data = False
        # The second line is dashed, so both can be seen when they are on top of each other
        for country_id, color, style in zip(country_ids, [BLUE, ORANGE], ["-", (0, (4, 3))]):
            amounts = np.array([step[country_id][product] for step in inventories])
            has_data = has_data or np.isfinite(amounts).any()
            ax.plot(steps, amounts, color=color, linestyle=style, linewidth=2,
                    label=f"Country {country_id}")
        if has_data:
            ax.axhline(0, color=MUTED, linewidth=0.8, zorder=1)
            ax.grid(axis="y")
        else:
            ax.set_yticks([])
            ax.text(0.5, 0.5, "No data (nan)", ha="center", va="center", color=MUTED,
                    transform=ax.transAxes)

    for ax in axes[N_PRODUCTS:]:
        ax.set_axis_off()
    for ax in axes[N_PRODUCTS - 4:N_PRODUCTS]:   # The lowest graph in each column
        ax.tick_params(labelbottom=True)
        ax.set_xlabel("Step (month)")

    handles, labels = axes[0].get_legend_handles_labels()
    axes[-1].legend(handles, labels, loc="center", frameon=False, fontsize=12)
    fig.suptitle("Amount of each product over time (below 0 = not enough, scales differ)",
                 fontweight="bold")
    return fig


if __name__ == "__main__":
    world = run_simulation()
    figures = {
        "for_sale": plot_for_sale(world),
        "who_buys_from_whom": plot_trades(),
        "shortages": plot_shortages(),
        "shortages_summary": plot_shortages_summary(),
        "inventory_over_time": plot_inventory_over_time(COUNTRIES_OVER_TIME),
    }
    OUTPUT_FOLDER.mkdir(exist_ok=True)
    for name, fig in figures.items():
        fig.savefig(OUTPUT_FOLDER / f"{name}.png", dpi=150)
    print(f"{len(trades)} purchases recorded. Graphs saved in {OUTPUT_FOLDER}")
    plt.show()
