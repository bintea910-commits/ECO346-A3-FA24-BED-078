
import pandas as pd

# Load World Bank remittances data
url = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/external/wb_remittances_raw/API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"

df = pd.read_csv(url, skiprows=3)

# Select 2013 and 2023 values
df = df[["Country Name", "Country Code", "2013", "2023"]].copy()

df["2013"] = pd.to_numeric(df["2013"], errors="coerce")
df["2023"] = pd.to_numeric(df["2023"], errors="coerce")

metadata_url = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/external/wb_remittances_raw/Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"

metadata = pd.read_csv(metadata_url)

df = df.merge(
    metadata[["Country Code", "Region"]],
    on="Country Code",
    how="left"
)

df = df[df["Region"].notna()].copy()# Keep countries with values in both years
comparison = df.dropna(subset=["2013", "2023"]).copy()

# Calculate percentage-point change
comparison["Change"] = comparison["2023"] - comparison["2013"]

print("Question 3.1 - Remittances Change (2013–2023)")
print("Countries with values in both years:", len(comparison))
print("Countries with a calculated change:", comparison["Change"].notna().sum())
print(comparison.head())

# Question 3.2 - Increase and Decrease Analysis

increased = comparison[comparison["Change"] > 0]
decreased = comparison[comparison["Change"] < 0]
unchanged = comparison[comparison["Change"] == 0]

# Highest increase
highest_increase = comparison.loc[comparison["Change"].idxmax()]

# Highest decrease
highest_decrease = comparison.loc[comparison["Change"].idxmin()]

print("\nQuestion 3.2 - Increase and Decrease Analysis")

print("Countries with increased remittances:", len(increased))
print("Countries with decreased remittances:", len(decreased))
print("Countries with no change:", len(unchanged))

print("\nLargest Increase:")
print(highest_increase[["Country Name", "Country Code", "2013", "2023", "Change"]])

print("\nLargest Decrease:")
print(highest_decrease[["Country Name", "Country Code", "2013", "2023", "Change"]])

# Question 3.3 - Focus Country: Grenada (GRD)

focus_country = comparison[
    comparison["Country Code"] == "GRD"
]

print("\nQuestion 3.3 - Focus Country (Grenada)")

if not focus_country.empty:
    print(focus_country[
        ["Country Name", "Country Code", "2013", "2023", "Change"]
    ].to_string(index=False))

    print("\nChange in remittances:", 
          round(focus_country["Change"].iloc[0], 4),
          "percentage points")
else:
    print("Grenada has no available values for both 2013 and 2023.")

# Question 3.4 - World Map of Remittances Change (2013-2023)

import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.patches import Patch
from matplotlib.cm import ScalarMappable

# Load world map
world_url = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/geo/world_ne110.gpkg"
world = gpd.read_file(world_url)

# Exclude Antarctica
world = world[world["ADMIN"] != "Antarctica"].copy()

# Fix Kosovo country code
world.loc[world["ADMIN"] == "Kosovo", "ISO_A3_EH"] = "XKX"

# Join remittances change data to world map
map_data = world.merge(
    comparison[["Country Code", "Change"]],
    left_on="ISO_A3_EH",
    right_on="Country Code",
    how="left"
)

# Use Equal Earth projection
map_data = map_data.to_crs("ESRI:54052")

# Symmetric colour scale around zero
max_change = comparison["Change"].abs().max()

norm = mcolors.TwoSlopeNorm(
    vmin=-max_change,
    vcenter=0,
    vmax=max_change
)

# Draw map
fig, ax = plt.subplots(figsize=(16, 9))

map_data.plot(
    column="Change",
    cmap="RdYlGn",
    norm=norm,
    linewidth=0.3,
    edgecolor="white",
    missing_kwds={
        "color": "lightgrey",
        "label": "No data"
    },
    ax=ax
)

# Colourbar
sm = ScalarMappable(norm=norm, cmap="RdYlGn")
sm.set_array([])

cbar = fig.colorbar(sm, ax=ax, orientation="horizontal",
                    fraction=0.035, pad=0.04)
cbar.set_label("Change in personal remittances received (% of GDP), 2013–2023 (percentage points)")
cbar.ax.xaxis.labelpad = 12

# No data legend
ax.legend(
    handles=[
        Patch(facecolor="lightgrey", edgecolor="white", label="No data")
    ],
    loc="lower left"
)

ax.set_title(
    "Change in Personal Remittances Received (% of GDP), 2013–2023\nEqual Earth Projection",
    fontsize=14
)

ax.set_axis_off()

fig.text(
    0.5, 0.005,
    "Source: World Bank, World Development Indicators",
    ha="center",
    fontsize=9
)

fig.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.12)

# Save figure
plt.savefig(
    "figures/Figure3_Remittances_Change.svg",
    format="svg",
    bbox_inches="tight"
)

plt.close()

print("\nQ3.4 map saved successfully.")
print("Mapped countries:", map_data["Change"].notna().sum())
print("Mapped increase:", (map_data["Change"] > 0).sum())
print("Mapped decrease:", (map_data["Change"] < 0).sum())


