
import geopandas as gpd
import pandas as pd
import requests
from io import BytesIO

# Load world map directly from course repository
map_url = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/geo/world_ne110.gpkg"

response = requests.get(map_url)
response.raise_for_status()

world = gpd.read_file(BytesIO(response.content))

# Exclude Antarctica
world = world[world["ADMIN"] != "Antarctica"].copy()

# Calculate continental area shares in both projections
results = []

for projection, epsg in [
    ("Web Mercator", 3857),
    ("Equal Earth", 8857)
]:
    projected = world.to_crs(epsg=epsg)

    projected["Area"] = projected.geometry.area

    continent_area = (
        projected.groupby("CONTINENT")["Area"].sum()
    )

    total_area = continent_area.sum()

    shares = (continent_area / total_area) * 100

    for continent, share in shares.items():
        results.append({
            "Continent": continent,
            "Projection": projection,
            "Area Share (%)": round(share, 1)
        })

# Display results
results_df = pd.DataFrame(results)

table = results_df.pivot(
    index="Continent",
    columns="Projection",
    values="Area Share (%)"
)

print("\nQuestion 2.1 - Continental Area Shares (%)")
print(table.to_string())

# QUESTION 2.2 - Projection Comparison Map

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable

# Load remittances data
data_url = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/external/wb_remittances_raw/API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"

metadata_url = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/external/wb_remittances_raw/Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"

raw = pd.read_csv(data_url, skiprows=3)
metadata = pd.read_csv(metadata_url)

# Select 2023 remittances
remit_2023 = raw[["Country Code", "2023"]].copy()

remit_2023["Remittances"] = pd.to_numeric(
    remit_2023["2023"], errors="coerce"
)

# Remove aggregates and missing values
remit_2023 = remit_2023.merge(
    metadata[["Country Code", "Region"]],
    on="Country Code",
    how="left"
)

remit_2023 = remit_2023[
    remit_2023["Region"].notna()
    & remit_2023["Remittances"].notna()
].copy()

# Recode Kosovo
world_fixed = world.copy()

world_fixed.loc[
    world_fixed["ADMIN"] == "Kosovo",
    "ISO_A3_EH"
] = "XKX"

# Join data to world map
final_map = world_fixed.merge(
    remit_2023[["Country Code", "Remittances"]],
    left_on="ISO_A3_EH",
    right_on="Country Code",
    how="left"
)

# Exclude Antarctica
final_map = final_map[
    final_map["ADMIN"] != "Antarctica"
].copy()

# Create both projections
web_map = final_map.to_crs(epsg=3857)
equal_map = final_map.to_crs(epsg=8857)

# Use the same colour scale
vmin = final_map["Remittances"].min()
vmax = final_map["Remittances"].max()
norm = Normalize(vmin=vmin, vmax=vmax)

fig, axes = plt.subplots(
    1, 2, figsize=(18, 6), gridspec_kw={"width_ratios": [1, 1.4]}
)

maps = [
    (axes[0], web_map, "Web Mercator (EPSG:3857)"),
    (axes[1], equal_map, "Equal Earth (EPSG:8857)")
]

for ax, map_data, projection in maps:

    map_data.plot(
        column="Remittances",
        cmap="YlOrRd",
        norm=norm,
        linewidth=0.3,
        edgecolor="white",
        missing_kwds={
            "color": "lightgrey",
            "edgecolor": "white"
        },
        ax=ax
    )

    ax.set_title(
        "Personal Remittances Received (% of GDP), 2023\n"
        + projection,
        fontsize=11
    )

    ax.legend(
        handles=[
            Patch(
                facecolor="lightgrey",
                edgecolor="white",
                label="No data"
            )
        ],
        loc="upper left"
    )

    ax.axis("off")

# Shared colour bar
sm = ScalarMappable(
    norm=norm,
    cmap="YlOrRd"
)
sm.set_array([])
cbar = fig.colorbar(
    sm,
    ax=axes,
    orientation="horizontal",
    fraction=0.025,
    pad=0.02,
    shrink=0.5
)

cbar.set_label(
    "Personal remittances received (% of GDP)"
)

fig.suptitle(
    "World Remittances: Projection Comparison, 2023\n"
    "Source: World Bank",
    fontsize=14
)
fig.subplots_adjust(
    left=0.02,
    right=0.94,
    top=0.88,
    bottom=0.04,
    wspace=0.03
)
plt.savefig(
    "figures/Figure2_Projection_Comparison.svg",
    format="svg",
    bbox_inches="tight"
)

plt.show()

print("Q2.2 projection comparison map saved successfully.")
