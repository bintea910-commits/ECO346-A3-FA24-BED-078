### Question 1.1 – Data preparation

The raw World Bank remittances data was reshaped from wide format into long format, with each row representing a country-year observation. The country metadata was joined using the country code. Aggregates with missing Region values were removed.

- Economies remaining: **217**
- Economies with a non-missing 2023 remittances value: **174**
- Metadata matched rows: **17,490**
- Unmatched rows: **66** (Not classified, INX)

### Question 1.2 – Joining remittances to the world map

The 2023 remittances data was joined to the 177 world map units using three different country-code keys.

| Join key | Map units receiving a value |
|---|---:|
| ISO_A3 | 141 |
| ISO_A3_EH | 143 |
| ADM0_A3 | 142 |

**Best join key: ISO_A3_EH**, because it matched the highest number of map units (143 out of 177).

### Question 1.3 – Anti-Joins and Final Map Coverage
The ISO_A3 key misses Norway and France because their ISO_A3 codes are -99, while ISO_A3_EH correctly matches their World Bank codes. Many map units have no remittances value because some territories or countries lack a separate World Bank observation for 2023. Recoding Kosovo's map code to XKX recovers one additional map unit, increasing the final total to 144 map units with values.
### Question 1.4 – Focus Country: Grenada (GRD)

The focus country is Grenada (GRD). Its 2023 remittances value is 3.0453% of GDP. However, Grenada does not have a separate map unit in the world map dataset, so it cannot be displayed on the map.


### Question 1.5 – World Map of Remittances

The map shows personal remittances received (% of GDP) in 2023 using the Equal Earth projection. Antarctica is excluded, and map units with missing data are shown in grey.

![Figure 1](figures/Figure1_Remittances_2023.svg)
### Question 2.1 – Continental Area Shares

The continental area shares were calculated using two map projections: Web Mercator (EPSG:3857) and Equal Earth (EPSG:8857). Antarctica was excluded from the calculations.

| Continent | Web Mercator (%) | Equal Earth (%) |
|---|---:|---:|
| Africa | 10.2 | 22.2 |
| Asia | 14.4 | 23.1 |
| Europe | 31.1 | 17.1 |
| North America | 34.6 | 18.1 |
| Oceania | 3.3 | 6.3 |
| Seven seas (open ocean) | 0.0 | 0.0 |
| South America | 6.4 | 13.2 |
### Question 2.2 – Projection Comparison

The two maps compare world remittances (% of GDP) in 2023 using Web Mercator and Equal Earth projections.

Web Mercator exaggerates the size of areas at higher latitudes. For example, Africa represents 10.2% in Web Mercator but 22.2% in Equal Earth. Europe represents 31.1% in Web Mercator but 17.1% in Equal Earth. Therefore, Equal Earth provides a more realistic comparison of continental areas.

![Figure 2](figures/Figure2_Projection_Comparison.svg)

### Question 3.1 – Remittances Change (2013–2023)
- Countries with values in both years: 167
- Countries with calculated change: 167

#### Increase and Decrease
- Countries with increased remittances: 95
- Countries with decreased remittances: 72
- Countries with no change: 0
- Largest increase: Nicaragua (NIC), +16.3389 percentage points
- Largest decrease: Armenia (ARM), −13.3152 percentage points

#### Focus Country: Grenada (GRD)
- 2013: 4.5730%
- 2023: 3.0453%
- Change: −1.5277 percentage points

### Question 3.2 – World Map
The map shows the change in personal remittances received (% of GDP) between 2013 and 2023 using the Equal Earth projection. Red represents a decrease, green represents an increase, and grey represents missing data. The colour scale is centred at zero with equal ranges on both sides. Of the 167 countries with data, 141 matched the map geometry: 84 show an increase and 57 show a decrease.

![Figure 3](figures/Figure3_Remittances_Change.svg)

### Question 3.3 – Why the Midpoint Must Be Zero

The midpoint must be zero because zero represents no change in remittances between 2013 and 2023. Negative values show a decrease, while positive values show an increase. Both sides of the colour scale must have equal lengths so that increases and decreases are represented fairly. If the two sides are unequal, the map may exaggerate one direction of change and make comparisons misleading.

### Bonus Question: Dorling Cartogram (Population and Remittances, 2023)

The Dorling cartogram represents each country's population through circle size and personal remittances received (% of GDP) through colour. Larger circles indicate more populated countries, while darker colours indicate higher remittance shares. Unlike the choropleth map in Question 1, this cartogram highlights population differences and gives more visual prominence to highly populated countries. It helps compare population size and remittance levels together.

 ![Figure 5](figures/Figure5_Dorling_Cartogram.svg)
