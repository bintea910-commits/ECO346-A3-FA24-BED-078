
import pandas as pd

# Load WDI multi-country dataset
url = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/wdi_multi.csv"

df = pd.read_csv(url)

print("Dataset shape:", df.shape)
print("\nColumn names:")
print(df.columns.tolist())

print("\nFirst five rows:")
print(df.head())

# Bonus - Prepare 2023 population data

pop_2023 = df[df["year"] == 2023].copy()

pop_2023 = pop_2023[["iso3", "country", "pop"]]

print("\nBonus - Population Data for 2023")
print("Countries with 2023 population:", len(pop_2023))
print("Missing population values:", pop_2023["pop"].isna().sum())

print("\nFirst five rows:")
print(pop_2023.head())

# Bonus - Join 2023 remittances with population

remit_url = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/external/wb_remittances_raw/API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"

remit_df = pd.read_csv(remit_url, skiprows=3)

remit_2023 = remit_df[["Country Code", "2023"]].copy()
remit_2023["2023"] = pd.to_numeric(
    remit_2023["2023"], errors="coerce"
)

metadata_url = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/external/wb_remittances_raw/Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"

metadata = pd.read_csv(metadata_url)

remit_2023 = remit_2023.merge(
    metadata[["Country Code", "Region"]],
    on="Country Code",
    how="left"
)

remit_2023 = remit_2023[
    remit_2023["Region"].notna()
].copy()

bonus_data = pop_2023.merge(
    remit_2023,
    left_on="iso3",
    right_on="Country Code",
    how="inner"
)

bonus_data = bonus_data.dropna(
    subset=["pop", "2023"]
)

print("\nBonus - Joined 2023 Data")
print("Countries with population and remittances:", len(bonus_data))
print("Missing values:", bonus_data[["pop", "2023"]].isna().sum().sum())
print(bonus_data[["country", "iso3", "pop", "2023"]].head())
# Check Dorling cartogram package
try:
    import cartogram
    print("Cartogram package is available.")
except ImportError:
    print("Cartogram package is not installed.")
# Bonus - Dorling Cartogram

import geopandas as gpd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

# Load world map
world_url = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/geo/world_ne110.gpkg"
world = gpd.read_file(world_url)

# Project to Equal Earth
world = world.to_crs("ESRI:54052")

# Remove Antarctica
world = world[world["ADMIN"] != "Antarctica"].copy()

# Country centroids
world["centroid"] = world.geometry.centroid
world["x"] = world["centroid"].x
world["y"] = world["centroid"].y

# Join remittances and population
cartogram_data = world.merge(
    bonus_data,
    left_on="ISO_A3_EH",
    right_on="iso3",
    how="inner"
)

cartogram_data = cartogram_data.dropna(
    subset=["pop", "2023"]
).copy()

print("\nDorling Cartogram Data")
print("Countries included:", len(cartogram_data))

# Initial circle positions
positions = cartogram_data[["x", "y"]].to_numpy(dtype=float).copy()

# Circle areas proportional to population
pop = cartogram_data["pop"].to_numpy(dtype=float)

xmin, ymin, xmax, ymax = world.total_bounds
map_area = (xmax - xmin) * (ymax - ymin)

radii = np.sqrt(
    (pop / pop.sum()) * (map_area * 0.12) / np.pi
)

# Adjust positions to reduce circle overlap
original_positions = positions.copy()

for iteration in range(1000):
    movement = np.zeros_like(positions)

    for i in range(len(positions)):
        differences = positions[i] - positions
        distances = np.sqrt(
            (differences ** 2).sum(axis=1)
        )
        distances[i] = np.inf

        required = radii[i] + radii
        overlap = required - distances

        for j in np.where(overlap > 0)[0]:
            direction = differences[j] / max(distances[j], 1)
            movement[i] += direction * overlap[j] * 0.12

    positions += movement
    positions += (original_positions - positions) * 0.002

# Plot cartogram
fig, ax = plt.subplots(figsize=(16, 10))

values = cartogram_data["2023"].to_numpy()
norm = Normalize(vmin=values.min(), vmax=values.max())
cmap = plt.cm.YlOrRd

for i in range(len(positions)):
    circle = Circle(
        positions[i],
        radii[i],
        facecolor=cmap(norm(values[i])),
        edgecolor="black",
        linewidth=0.35
    )
    ax.add_patch(circle)
ax.scatter(*positions.T, s=0.1)
# Colour legend
sm = ScalarMappable(norm=norm, cmap=cmap)
sm.set_array([])

cbar = fig.colorbar(
    sm,
    ax=ax,
    orientation="horizontal",
    fraction=0.035,
    pad=0.04
)
cbar.set_label("Personal remittances received (% of GDP), 2023")
# Population Size Legend

from matplotlib.lines import Line2D

population_legend = [
    Line2D(
        [0], [0],
        marker="o",
        color="gray",
        markerfacecolor="lightgray",
        markersize=5,
        linestyle="None",
        label="10 million"
    ),
    Line2D(
        [0], [0],
        marker="o",
        color="gray",
        markerfacecolor="lightgray",
        markersize=16,
        linestyle="None",
        label="100 million"
    ),
    Line2D(
        [0], [0],
        marker="o",
        color="gray",
        markerfacecolor="lightgray",
        markersize=35,
        linestyle="None",
        label="1 billion"
    )
]

ax.legend(
    handles=population_legend,
    title="Population (illustrative circle sizes)",
    loc="lower left",
    frameon=False,
    fontsize=9,
    title_fontsize=10, labelspacing=2.8,handletextpad=3
)
ax.set_title(
    "Dorling Cartogram: Population and Remittances (2023)",
    fontsize=15,
    pad=15
)

ax.set_aspect("equal")
ax.axis("off")

fig.text(
    0.5, 0.02,
    "Source: World Bank (WDI and Remittances Database)",
    ha="center",
    fontsize=9
)

plt.tight_layout(rect=[0, 0.06, 1, 1])

plt.savefig(
    "figures/Figure5_Dorling_Cartogram.svg",
    format="svg",
    bbox_inches="tight"
)

plt.show()

print("Dorling cartogram saved successfully.")
