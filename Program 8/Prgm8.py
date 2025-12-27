# --------------------------------------------
# LAB 8: Immigration Data Visualization
# --------------------------------------------

import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

# Load immigration dataset
df = pd.read_csv("Canada_Immigration_1980_2013.csv")

# Set country as index for easier slicing
df.set_index("Country", inplace=True)

# --------------------------------------------
# 1. Area Plot for Top 6 Immigrant Countries (1990–2013)
# --------------------------------------------

top6 = df.sum(axis=1).sort_values(ascending=False).head(6)
top6_df = df.loc[top6.index, '1990':'2013'].T

top6_df.plot(kind='area', figsize=(10,6))
plt.title("Top 6 Immigrant Countries to Canada (1990–2013)")
plt.xlabel("Year")
plt.ylabel("Number of Immigrants")
plt.grid(True)
plt.show()

# --------------------------------------------
# 2. Year-wise Bar Chart – India (1980–2013)
# --------------------------------------------

india = df.loc["India", '1980':'2013']

plt.figure(figsize=(10,6))
india.plot(kind='bar')
plt.title("Year-wise Immigration from India (1980–2013)")
plt.xlabel("Year")
plt.ylabel("Number of Immigrants")
plt.grid(axis='y')
plt.show()

# --------------------------------------------
# 3. Boxplot for India, Philippines, China
# --------------------------------------------

countries = ["India", "Philippines", "China"]
box_df = df.loc[countries, '1980':'2013'].T

plt.figure(figsize=(8,6))
box_df.boxplot()
plt.title("Boxplot of Immigration: India, Philippines, China")
plt.ylabel("Number of Immigrants")
plt.grid(True)
plt.show()

# --------------------------------------------
# 4. Total Immigrants – India vs France
# --------------------------------------------

totals = df.loc[["India", "France"], '1980':'2013'].sum()

# Area chart
plt.figure(figsize=(7,5))
totals.plot(kind='area')
plt.title("Total Immigration: India vs France")
plt.ylabel("Number of Immigrants")
plt.grid(True)
plt.show()

# Pie chart
plt.figure(figsize=(6,6))
totals.plot(kind='pie', autopct='%1.1f%%')
plt.title("Immigration Share: India vs France")
plt.ylabel("")
plt.show()

# --------------------------------------------
# 5. Scatter Histogram – Fiji & Singapore (2013)
# --------------------------------------------

fiji = df.loc["Fiji", '1980':'2013']
singapore = df.loc["Singapore", '1980':'2013']

scatter_df = pd.DataFrame({
    "Year": list(range(1980, 2013+1)),
    "Fiji": fiji.values,
    "Singapore": singapore.values
})

fig = px.scatter(scatter_df, x="Fiji", y="Singapore",
                 title="Scatter Plot – Fiji vs Singapore Immigrants (1980–2013)")
fig.show()

plt.figure(figsize=(7,5))
plt.hist([fiji.values, singapore.values], label=['Fiji', 'Singapore'])
plt.title("Histogram – Fiji & Singapore (1980–2013)")
plt.xlabel("Number of Immigrants")
plt.ylabel("Frequency")
plt.legend()
plt.show()