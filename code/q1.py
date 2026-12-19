
import pandas as pd

# Read World Bank data directly from course repository
data_url = (
    "https://raw.githubusercontent.com/rafi-amiruddin/"
    "DVTE/main/data/external/wb_remittances_raw/"
    "API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
)

metadata_url = (
    "https://raw.githubusercontent.com/rafi-amiruddin/"
    "DVTE/main/data/external/wb_remittances_raw/"
    "Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
)

# Read raw World Bank file (skip three note lines)
raw = pd.read_csv(data_url, skiprows=3)

# Read country metadata
metadata = pd.read_csv(metadata_url)

# Reshape wide data into country-year format
year_columns = [
    col for col in raw.columns if str(col).isdigit()
]

long_data = raw.melt(
    id_vars=[
        "Country Name",
        "Country Code",
        "Indicator Name",
        "Indicator Code"
    ],
    value_vars=year_columns,
    var_name="Year",
    value_name="Remittances"
)

long_data["Year"] = long_data["Year"].astype(int)
long_data["Remittances"] = pd.to_numeric(
    long_data["Remittances"], errors="coerce"
)

# Join with metadata
merged = long_data.merge(
    metadata[["Country Code", "Region"]],
    on="Country Code",
    how="left",
    indicator=True
)

# Check metadata matching
print("Metadata join:")
print(merged["_merge"].value_counts())

# Remove aggregates (no Region)
economies = merged[
    merged["Region"].notna()
].copy()

# Question 1.1 results
print("\nEconomies remaining:", economies["Country Code"].nunique())

data_2023 = economies[
    (economies["Year"] == 2023) &
    (economies["Remittances"].notna())
]

print("Economies with 2023 value:",
      data_2023["Country Code"].nunique())
print("\nUnmatched country codes:")
print(
    merged.loc[
        merged["_merge"] == "left_only",
        ["Country Name", "Country Code"]
    ].drop_duplicates().to_string(index=False)
)

print("\nRows matched but without Region:")
print(
    merged.loc[
        (merged["_merge"] == "both") &
        (merged["Region"].isna()),
        ["Country Name", "Country Code"]
    ].drop_duplicates().to_string(index=False)
)

import geopandas as gpd
import requests
from io import BytesIO

# Read world map directly from course repository
map_url = (
    "https://raw.githubusercontent.com/rafi-amiruddin/"
    "DVTE/main/data/geo/world_ne110.gpkg"
)

response = requests.get(map_url)
response.raise_for_status()

world = gpd.read_file(BytesIO(response.content))

# Check map structure
print("\nWorld map shape:", world.shape)
print("\nMap columns:")
print(world.columns.tolist())

# Prepare 2023 remittances
remit_2023 = data_2023[
    ["Country Code", "Remittances"]
].drop_duplicates(subset="Country Code")

# Test all three join keys
keys = ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]

print("\nQuestion 1.2 - Map join results")

for key in keys:
    joined = world.merge(
        remit_2023,
        left_on=key,
        right_on="Country Code",
        how="left"
    )

    matched = joined["Remittances"].notna().sum()

    print(f"{key}: {matched} out of {len(world)} map units")

# Question 1.3 - Anti-joins using best key

best_key = "ISO_A3_EH"

# Map units without remittances
map_without_data = world.merge(
    remit_2023,
    left_on=best_key,
    right_on="Country Code",
    how="left",
    indicator=True
)

map_anti = map_without_data[
    map_without_data["_merge"] == "left_only"
]

print("\nMap units without remittances:")
print(
    map_anti[["ADMIN", best_key]].to_string(index=False)
)

# Countries with remittances but no map unit
country_anti = remit_2023.merge(
    world,
    left_on="Country Code",
    right_on=best_key,
    how="left",
    indicator=True
)

country_anti = country_anti[
    country_anti["_merge"] == "left_only"
]

print("\nCountries without map units:")
print(
    country_anti[["Country Code", "Remittances"]]
    .to_string(index=False)
)

# Display map units with unusual codes for recoding
print("\nSpecial map codes:")
print(
    world.loc[
        world["ISO_A3_EH"] != world["ADM0_A3"],
        ["ADMIN", "ISO_A3", "ISO_A3_EH", "ADM0_A3"]
    ].to_string(index=False)
)

# Recode Kosovo to match World Bank code
world_fixed = world.copy()

world_fixed.loc[
    world_fixed["ADMIN"] == "Kosovo",
    "ISO_A3_EH"
] = "XKX"

# Final join after recoding
final_map = world_fixed.merge(
    remit_2023,
    left_on="ISO_A3_EH",
    right_on="Country Code",
    how="left"
)

print("\nFinal map units receiving values:")
print(final_map["Remittances"].notna().sum())

print("\nKosovo after recoding:")
print(
    final_map.loc[
        final_map["ADMIN"] == "Kosovo",
        ["ADMIN", "ISO_A3_EH", "Remittances"]
    ]
)
# Identify countries missed by ISO_A3 but matched by ISO_A3_EH

comparison = world.merge(
    remit_2023,
    left_on="ISO_A3_EH",
    right_on="Country Code",
    how="left"
)

missed = comparison[
    (comparison["Remittances"].notna()) &
    (comparison["ISO_A3"] != comparison["Country Code"])
]

print("\nCountries missed by ISO_A3:")
print(
    missed[["ADMIN", "ISO_A3", "ISO_A3_EH", "Country Code"]]
    .to_string(index=False)
)
grenada = remit_2023[
    remit_2023["Country Code"] == "GRD"
]

grenada_map = final_map[
    final_map["ISO_A3_EH"] == "GRD"
]

print("\nQuestion 1.4 - Focus Country")
print("Focus country: Grenada (GRD)")

if not grenada.empty:
    print("2023 remittances value:",
          grenada["Remittances"].iloc[0])
else:
    print("2023 remittances value: no value")

print("Has map unit:", not grenada_map.empty)
# QUESTION 1.5 - World Map of Remittances (2023)

import matplotlib.pyplot as plt
from matplotlib.patches import Patch
# Exclude Antarctica
map_2023 = final_map[
    final_map["ADMIN"] != "Antarctica"
].copy()

# Convert to Equal Earth projection
map_2023 = map_2023.to_crs(epsg=8857)

# Draw map
fig, ax = plt.subplots(figsize=(14, 8))

map_2023.plot(
    column="Remittances",
    cmap="YlOrRd",
    linewidth=0.4,
    edgecolor="white",
    legend=True,
    missing_kwds={
        "color": "lightgrey",
        "edgecolor": "white",
        "label": "No data"
    },
    legend_kwds={
        "label": "Personal remittances received (% of GDP)",
        "orientation": "horizontal",
        "shrink": 0.65
    },
    ax=ax
)
ax.legend(
    handles=[
        Patch(
            facecolor="lightgrey",
            edgecolor="white",
            label="No data"
        )
    ],
    loc="lower left"
)
ax.set_title(
    "Personal Remittances Received (% of GDP), 2023\n"
    "Source: World Bank | Projection: Equal Earth",
    fontsize=14
)

ax.axis("off")

plt.tight_layout()

plt.savefig(
    "figures/Figure1_Remittances_2023.svg",
    format="svg",
    bbox_inches="tight"
)

plt.show()

print("Q1.5 map saved successfully.")

