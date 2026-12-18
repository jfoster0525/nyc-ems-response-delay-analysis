
# Phase 7: Data Visualizations
# NYC EMS Response Delay Project | January 2025 Dataset
# Visualize response-time patterns and predictive model performance

from pathlib import Path
import duckdb
import pandas as pd
import matplotlib.pyplot as plt


# Load Data
# Access the engineered EMS dataset and previously saved modeling results
folder = Path(__file__).resolve().parent

con = duckdb.connect(str(folder / "ems_project.duckdb"), read_only=True)
df = con.execute("SELECT * FROM ems_features").df()
con.close()

model_metrics = pd.read_csv(folder / "results" / "model_performance_metrics.csv")

figures_folder = folder / "figures"
figures_folder.mkdir(exist_ok=True)


# Logistic Regression Performance Comparison
# Compare classification performance before and after adjusting the prediction threshold
metrics = model_metrics["Metric"]

original_scores = model_metrics["Threshold 0.50"]
final_scores = model_metrics["Threshold 0.40"]

positions = range(len(metrics))
width = 0.35

plt.figure(figsize=(9, 5))

plt.bar(
    [position - width / 2 for position in positions],
    original_scores,
    width,
    label="Threshold 0.50"
)

plt.bar(
    [position + width / 2 for position in positions],
    final_scores,
    width,
    label="Threshold 0.40"
)

plt.xticks(list(positions), metrics)
plt.ylim(0, 1)
plt.ylabel("Score")
plt.title("Logistic Regression Performance Comparison")
plt.legend()
plt.tight_layout()

plt.savefig(figures_folder / "model_performance_comparison.png", dpi=300)
plt.show()
# Findings:
# The model performance comparison highlights the trade-off introduced by lowering the classification threshold
# Recall increased considerably at the 0.40 threshold, while accuracy and precision decreased
# The higher F1 score supports the decision to prioritize identifying more delayed incidents
# The visualization provides a clear comparison of the original and adjusted model performance


# Borough Response Time Comparison
# Compare average and median response times across NYC boroughs
borough_stats = (
    df.groupby("BOROUGH")["response_minutes"]
    .agg(["mean", "median"])
    .sort_values("mean")
)

positions = range(len(borough_stats))
width = 0.35

plt.figure(figsize=(11, 6))

plt.barh(
    [position - width / 2 for position in positions],
    borough_stats["mean"],
    height=width,
    label="Mean Response Time"
)

plt.barh(
    [position + width / 2 for position in positions],
    borough_stats["median"],
    height=width,
    label="Median Response Time"
)

plt.yticks(list(positions), borough_stats.index)
plt.xlabel("Response Time (Minutes)")
plt.title("Average vs Median EMS Response Times by Borough")
plt.legend()
plt.tight_layout()

plt.savefig(figures_folder / "borough_response_times.png", dpi=300)
plt.show()
# Findings:
# The Bronx had the highest mean response time (24.96 min), followed by Manhattan (15.59 min)
# Staten Island recorded the lowest mean (10.09 min) and median (8.05 min) response times
# Mean response times exceeded medians across every borough, reflecting the influence of unusually long responses
# The Bronx showed the largest difference between its mean and median, highlighting its particularly extended response-time distribution


# Emergency Severity Delay Rates
# Compare the percentage of delayed responses between emergency priority groups

# Classify incidents based on their initial severity codes
df["severity_group"] = df["INITIAL_SEVERITY_LEVEL_CODE"].astype(str).isin(["1", "2", "3"])

df["severity_group"] = df["severity_group"].map({
    True: "Life-Threatening",
    False: "Non-Life-Threatening"
})

# Calculate the percentage of incidents exceeding 12 minutes
severity_delay_rates = (
    df.groupby("severity_group")["delayed_12min"]
    .mean() * 100
)

# Create a bar chart
plt.figure(figsize=(9, 5))

bars = plt.bar(
    severity_delay_rates.index,
    severity_delay_rates.values,
    width=0.5
)

# Display the percentage above each bar
for bar in bars:
    height = bar.get_height()
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height + 1,
        f"{height:.1f}%",
        ha="center"
    )

plt.ylabel("Incidents Delayed Over 12 Minutes (%)")
plt.title("EMS Response Delay Rates by Emergency Severity")
plt.ylim(0, max(severity_delay_rates) * 1.2)
plt.tight_layout()

plt.savefig(figures_folder / "severity_delay_rates.png", dpi=300)
plt.show()
# Findings:
# Only 13.4% of life-threatening incidents exceeded 12 minutes, compared with 52.7% of non-life-threatening incidents
# Non-life-threatening emergencies were approximately 3.9 times as likely to exceed the selected delay threshold
# The substantial difference highlights the relationship between emergency priority and response delays
# These results are consistent with emergency prioritization, although the visualization does not establish causation


# Call Volume and Response Delays
# Visualize how delay rates change with the number of EMS calls in the preceding hour

# Use incidents with complete previous-hour call history
demand_df = df[df["incident_timestamp"] >= "2025-01-01 01:00:00"].copy()

# Group incidents by recent call volume
demand_df["demand_group"] = pd.cut(
    demand_df["previous_hour_calls"],
    bins=[-1, 19, 39, 59, 79, 99, float("inf")],
    labels=["0-19", "20-39", "40-59", "60-79", "80-99", "100+"]
)

# Calculate incident counts and delay percentages
demand_stats = demand_df.groupby("demand_group", observed=True).agg(
    incidents=("INCIDENT_ID", "count"),
    delay_rate=("delayed_12min", "mean")
)

demand_stats["delay_rate"] *= 100

# Exclude the 100+ category from the graph because it contains very few incidents
plot_stats = demand_stats.loc[["0-19", "20-39", "40-59", "60-79", "80-99"]]

plt.figure(figsize=(10, 6))

bars = plt.bar(
    plot_stats.index.astype(str),
    plot_stats["delay_rate"],
    width=0.6
)

# Label each bar with its delay percentage
for bar in bars:
    height = bar.get_height()
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height + 1,
        f"{height:.1f}%",
        ha="center"
    )

plt.xlabel("EMS Calls in the Previous Hour")
plt.ylabel("Incidents Delayed Over 12 Minutes (%)")
plt.title("EMS Response Delay Rates by Recent Call Volume")
plt.ylim(0, 65)
plt.tight_layout()

plt.savefig(figures_folder / "call_volume_delay_rates.png", dpi=300)
plt.show()
# Findings:
# Delay rates increased steadily as previous-hour EMS call volume increased
# Incidents in the 0-19 call group had a 21.0% delay rate, compared with 55.1% in the 80-99 call group
# The pattern suggests that heavier recent demand is associated with a greater likelihood of extended response times
# The 100+ call group was excluded from the chart because it only contained 7 incidents, making its estimate less reliable


# Delay Rates by Borough
# Show which boroughs had the highest percentage of incidents delayed over 12 minutes

borough_delay_rates = (
    df.groupby("BOROUGH")["delayed_12min"]
    .mean() * 100
).sort_values(ascending=False)

plt.figure(figsize=(10, 6))

bars = plt.bar(
    borough_delay_rates.index,
    borough_delay_rates.values,
    width=0.6
)

for bar in bars:
    height = bar.get_height()
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        height + 1,
        f"{height:.1f}%",
        ha="center"
    )

plt.ylabel("Incidents Delayed Over 12 Minutes (%)")
plt.title("EMS Response Delay Rates by Borough")
plt.ylim(0, max(borough_delay_rates.values) * 1.15)
plt.xticks(rotation=20)
plt.tight_layout()

plt.savefig(figures_folder / "borough_delay_rates.png", dpi=300)
plt.show()
# Findings:
# The Bronx had the highest delay rate at 49.9%, with nearly half of its incidents exceeding 12 minutes
# Staten Island recorded the lowest delay rate at 22.2%, representing a 27.7 percentage-point difference from the Bronx
# Manhattan, Brooklyn, and Queens had relatively similar delay rates ranging from 32.3% to 34.6%
# These results reinforce the geographic disparities observed in the earlier borough response-time analysis
# Differences in emergency severity and other operational factors may contribute to these disparities



# Hourly EMS Delay Rates
# Examine how the percentage of delayed incidents changes throughout the day

hourly_delay_rates = (
    df.groupby("hour_of_day")["delayed_12min"]
    .mean() * 100
).sort_index()

plt.figure(figsize=(11, 6))

plt.plot(
    hourly_delay_rates.index,
    hourly_delay_rates.values,
    marker="o",
    linewidth=2
)

plt.xlabel("Hour of Day")
plt.ylabel("Incidents Delayed Over 12 Minutes (%)")
plt.title("EMS Response Delay Rates by Hour of Day")

plt.xticks(range(0, 24, 2))
plt.xlim(0, 23)
plt.ylim(0, max(hourly_delay_rates) * 1.15)
plt.grid(True, alpha=0.3)

plt.tight_layout()

plt.savefig(figures_folder / "hourly_delay_rates.png", dpi=300)
plt.show()
# Findings:
# EMS delay rates varied substantially throughout the day, with the highest rates occurring during the late afternoon and early evening
# Approximately 50% of incidents at 6 PM exceeded 12 minutes, compared with roughly 25% during the early morning hours
# Delay rates increased throughout much of the daytime before declining sharply after the evening peak
# This pattern supports the earlier SQL findings that extended response times were particularly common during evening hours
# Differences in incident volume, emergency priority, and other factors may contribute to these hourly variations


# Borough and Hourly Delay Rate Heatmap
# Compare how delay rates change throughout the day within each NYC borough

# Calculate the percentage of delayed incidents for each borough and hour
borough_hourly = df.pivot_table(
    index="BOROUGH",
    columns="hour_of_day",
    values="delayed_12min",
    aggfunc="mean"
) * 100

# Order boroughs by their overall delay rates
borough_order = (
    df.groupby("BOROUGH")["delayed_12min"]
    .mean()
    .sort_values(ascending=False)
    .index
)

borough_hourly = borough_hourly.reindex(
    index=borough_order,
    columns=range(24)
)

# Create the heatmap
fig, ax = plt.subplots(figsize=(13, 5))

heatmap = ax.imshow(
    borough_hourly.values,
    cmap="YlOrRd",
    aspect="auto",
    vmin=0,
    vmax=borough_hourly.max().max()
)

ax.set_xticks(range(0, 24, 2))
ax.set_xticklabels(range(0, 24, 2))

ax.set_yticks(range(len(borough_hourly.index)))
ax.set_yticklabels(borough_hourly.index)

ax.set_xlabel("Hour of Day")
ax.set_ylabel("Borough")
ax.set_title("EMS Response Delay Rates by Borough and Hour")

# Add a color scale showing the delay percentages
colorbar = fig.colorbar(heatmap, ax=ax)
colorbar.set_label("Incidents Delayed Over 12 Minutes (%)")

plt.tight_layout()

plt.savefig(figures_folder / "borough_hourly_delay_heatmap.png", dpi=300)
plt.show()
# Findings:
# The Bronx consistently displayed higher delay rates than the other boroughs across most hours of the day
# Delay rates generally increased during the late afternoon and early evening, particularly around 5–6 PM
# Staten Island maintained relatively low delay rates throughout much of the day
# The heatmap reveals both geographic and hourly patterns, suggesting that response delays vary by location and time
# These differences may reflect several operational factors and should not be interpreted as causal relationships
