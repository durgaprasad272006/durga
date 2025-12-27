import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px


# 1. Load and clean dataset
df = pd.read_csv("Jan_2020_ontime.csv")

# Clean column names
df.columns = df.columns.str.strip().str.replace(r'\r', '', regex=True)

# 2. Filter for on-time flights (arrival delay < 15 minutes)
df_on_time = df[df['ARR_DEL15'] == 0].copy()

# 3. Identify the top two most frequent origin airports

top_airports = df_on_time['ORIGIN'].value_counts().nlargest(2).index.tolist()

airport_1 = top_airports[0]
airport_2 = top_airports[1]

# Prepare filtered data for visuals
df_viz1 = df_on_time[df_on_time['ORIGIN'].isin([airport_1, airport_2])].copy()
df_viz2 = df_viz1.groupby('ORIGIN').size().reset_index(name='Flight_Count')

# --- 4. Visualization 1: Distance Distribution (Box Plot) ---

# A. Matplotlib Box Plot

plt.figure(figsize=(10,6))
df_viz1.boxplot(column='DISTANCE', by='ORIGIN', grid=False)

plt.title(f"Matplotlib: Distance Distribution for Origin Airports {airport_1} vs {airport_2}", fontsize=14)
plt.xlabel("Origin Airport")
plt.ylabel("Distance (Miles)")
plt.suptitle("")  # Remove default suptitle
plt.tight_layout()
plt.savefig("distance_box_plot_mpl.png")
plt.show()
print("✅ Matplotlib Box Plot saved as 'distance_box_plot_mpl.png'")

# B. Plotly Box Plot
fig_px = px.box(
    df_viz1,
    x='ORIGIN',
    y='DISTANCE',
    title=f"Plotly: Distance Distribution for Origin Airports {airport_1} vs {airport_2}",
    labels={'ORIGIN': 'Origin Airport', 'DISTANCE': 'Distance (Miles)'}
)
fig_px.write_json("distance_box_plot_plotly.json")
fig_px.show(renderer="browser")  # <---- IMPORTANT FIX
print("✅ Plotly Box Plot data saved as 'distance_box_plot_plotly.json'")

# --- 5. Visualization 2: Number of On-Time Flights (Bar Plot) ---
plt.figure(figsize=(8, 6))

plt.bar(df_viz2['ORIGIN'], df_viz2['Flight_Count'], color=['skyblue', 'lightcoral'])


plt.title(f"Matplotlib: Number of On-Time Flights from {airport_1} and {airport_2}", fontsize=14)
plt.xlabel("Origin Airport")
plt.ylabel("Number of Flights")
plt.tight_layout()
plt.savefig("airport_flight_count_bar_plot.png")
plt.show()
print("✅ Matplotlib Bar Plot saved as 'airport_flight_count_bar_plot.png'")

# --- 6. Plotly Sunburst Visualization ---
fig_sunburst = px.sunburst(
    df_on_time,
    path=['DAY_OF_WEEK', 'ORIGIN', 'OP_UNIQUE_CARRIER'],
    title="Plotly Sunburst Plot: Day of Week, Origin Airport, and Carrier Hierarchy"
)
fig_sunburst.write_json("sunburst_plot_plotly.json")
fig_sunburst.show(renderer="browser")  # <---- IMPORTANT FIX
print("✅ Plotly Sunburst Plot data saved as 'sunburst_plot_plotly.json'")

# Print the chosen airports
print(f"\n📊 Airports used for comparison: {airport_1} and {airport_2}")