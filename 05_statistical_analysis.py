
# Phase 5: Python Statistical Analysis
# NYC EMS Response Delay Project | January 2025 Dataset
# Examine response-time distributions and relationships using Python and pandas

from pathlib import Path
import duckdb
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Connect to the existing DuckDB database
folder = Path(__file__).resolve().parent
con = duckdb.connect(str(folder / "ems_project.duckdb"), read_only=True)

# Load the feature-engineered EMS dataset into pandas
df = con.execute("SELECT * FROM ems_features").df()

con.close()

# Check the size of the dataset
print("Dataset Shape:")
print(df.shape)

# Display the first five incidents and their important variables
print("\nFirst Five Incidents:")
print(df[[
    "INCIDENT_ID",
    "BOROUGH",
    "incident_timestamp",
    "response_minutes",
    "previous_hour_calls",
    "delayed_12min",
    "time_of_day"
]].head())

# Summarize the distribution of EMS response times
print("\nResponse Time Statistics:")
print(df["response_minutes"].describe().round(2))
# Findings:
# The feature-engineered dataset was successfully loaded into pandas, containing 128,418 incidents and 40 columns
# All cleaned incidents were retained, including the newly engineered variables for call volume, time of day, and response delays
# The average response time was 16.32 minutes, while the median was considerably lower at 9.62 minutes
# The standard deviation of 23.92 minutes indicates substantial variability in response times across incidents
# Half of all incidents had response times between 6.43 and 15.88 minutes, representing the interquartile range
# Response times ranged from approximately 1 second to 535.53 minutes, showing that some recorded responses were exceptionally long
# The large difference between the mean and median suggests a right-skewed distribution, which will be investigated further in Step 2




# Response-Time Distribution and Outlier Analysis
# Examine how response times are distributed and identify unusually long responses
print("\nResponse Time Skewness:")
print(round(df["response_minutes"].skew(), 2))

# Find response times at the 90th, 95th, and 99th percentiles
print("\nResponse Time Percentiles:")
print(df["response_minutes"].quantile([0.90, 0.95, 0.99]).round(2))

# Calculate the interquartile range to identify potential outliers
Q1 = df["response_minutes"].quantile(0.25)
Q3 = df["response_minutes"].quantile(0.75)
IQR = Q3 - Q1

upper_bound = Q3 + 1.5 * IQR

print("\nOutlier Analysis:")
print("Interquartile Range:", round(IQR, 2))
print("Upper Outlier Boundary:", round(upper_bound, 2))

# Count incidents above the upper outlier boundary
outliers = df[df["response_minutes"] > upper_bound]

print("Potential Outliers:", len(outliers))
print("Percentage of Incidents:", round(len(outliers) / len(df) * 100, 2))

# Check how many responses exceed different time thresholds
print("\nExtended Response Times:")

for minutes in [30, 60, 120]:
    count = (df["response_minutes"] > minutes).sum()
    percentage = count / len(df) * 100

    print(f"Over {minutes} minutes: {count:,} incidents ({percentage:.2f}%)")
# Findings:
# Response times are heavily right-skewed (6.10), with the mean (16.32 min) substantially higher than the median (9.62 min)
# This indicates that unusually long responses are pulling the average upward, making the median a better representation of a typical incident
# The 90th percentile was 31.47 minutes, while the 99th percentile reached 124.27 minutes, revealing a substantial upper tail
# Using the IQR method, 13,651 incidents (10.63%) were identified as potential outliers above 30.06 minutes
# Additionally, 5,175 incidents (4.03%) exceeded one hour, and 1,398 (1.09%) exceeded two hours
# These extended responses are important to investigate because they may represent significant operational delays or unusual dispatch circumstances
# Rather than removing them automatically, their influence on statistical results and predictive models should be examined




# Response-Time Visualizations
# A histogram shows where most response times fall, while a boxplot highlights their spread and extreme values
# Create a folder for project figures
figures_folder = folder / "figures"
figures_folder.mkdir(exist_ok=True)

# Histogram of EMS response times
plt.figure(figsize=(10, 6))
plt.hist(df["response_minutes"], bins=60, range=(0, 150))

plt.axvline(df["response_minutes"].mean(), linestyle="--", label="Mean")
plt.axvline(df["response_minutes"].median(), linestyle="-", label="Median")

plt.title("NYC EMS Response Time Distribution - January 2025")
plt.xlabel("Response Time (Minutes)")
plt.ylabel("Number of Incidents")
plt.legend()
# Note that response times above 150 minutes are not displayed
plt.figtext(
    0.5, 0.01,
    "Note: Response times above 150 minutes are excluded from the visualization, but remain in the dataset",
    ha="center",
    fontsize=9
)
plt.tight_layout()

plt.savefig(figures_folder / "response_time_histogram.png", dpi=300)
plt.show()


# Response-Time Boxplot
# Show the median, middle 50%, and unusually long response times

plt.figure(figsize=(10, 5))

box = plt.boxplot(df["response_minutes"], vert=False,
    patch_artist=True, showfliers=False)

# Spread outlier points vertically to prevent them from overlapping
outliers = df[df["response_minutes"] > upper_bound]["response_minutes"]

points = plt.scatter(
    outliers,
    np.random.default_rng(42).uniform(0.8, 1.2, len(outliers)),
    color="red", s=5, alpha=0.2
)

plt.xlim(0, 150)
plt.title("NYC EMS Response Time Boxplot - January 2025")
plt.xlabel("Response Time (Minutes)")
plt.yticks([1], ["EMS Incidents"])

plt.legend(
    [box["boxes"][0], box["medians"][0], box["whiskers"][0], points],
    ["Middle 50% (IQR)", "Median", "Whiskers", "Potential Outliers"]
)

plt.tight_layout()
plt.savefig(figures_folder / "response_time_boxplot.png", dpi=300)
plt.show()
# Findings:
# Most EMS response times are concentrated around 5–10 minutes, with frequencies decreasing as response times increase
# The mean (16.32 min) lies noticeably above the median (9.62 min), confirming the influence of unusually long responses
# The distribution has a pronounced right tail, with some incidents extending beyond 100 minutes
# This reinforces the importance of using median and percentile statistics alongside the mean when evaluating EMS performance
# Longer responses will remain in the dataset because they may represent meaningful operational delays rather than data errors


# Statistical Comparison of Borough Response Times
# Test whether the distribution of response times differs across NYC boroughs

from scipy.stats import kruskal

borough_groups = [
    group["response_minutes"]
    for borough, group in df.groupby("BOROUGH")
]

statistic, p_value = kruskal(*borough_groups)

print("\nBorough Response-Time Comparison:")
print("Kruskal-Wallis Statistic:", round(statistic, 2))
print("P-Value:", p_value)

# Review average and median response times for each borough
print("\nResponse Times by Borough:")
print(
    df.groupby("BOROUGH")["response_minutes"]
    .agg(["count", "mean", "median"])
    .round(2)
)
# Findings:
# The Kruskal-Wallis test identified statistically significant differences in response-time distributions across NYC boroughs (H = 4415.09, p < 0.001)
# This provides strong evidence against the hypothesis that all five boroughs share the same response-time distribution
# The Bronx had the highest mean (24.96 min) and median (11.98 min), while Staten Island had the lowest (10.09 and 8.05 min)
# These results support the geographic disparities identified during the earlier SQL analysis
# However, the test does not identify which individual borough pairs differ or explain the causes of these differences
# Further comparisons are necessary to understand whether emergency priority and other factors contribute to the disparities


# Emergency Severity Statistical Comparison
# Test whether response times differ between life-threatening and non-life-threatening incidents
from scipy.stats import mannwhitneyu

# Separate incidents into the two emergency priority groups
life_threatening = df[df["INITIAL_SEVERITY_LEVEL_CODE"].isin(["1", "2", "3"])]["response_minutes"]
non_life_threatening = df[~df["INITIAL_SEVERITY_LEVEL_CODE"].isin(["1", "2", "3"])]["response_minutes"]

# Run the Mann-Whitney U test
statistic, p_value = mannwhitneyu(life_threatening, non_life_threatening)

print("\nEmergency Severity Comparison:")
print("Mann-Whitney U Statistic:", round(statistic, 2))
print("P-Value:", p_value)

# Show response-time statistics for both categories
print("\nLife-Threatening Emergencies:")
print(life_threatening.describe().round(2))

print("\nNon-Life-Threatening Emergencies:")
print(non_life_threatening.describe().round(2))
# Findings:
# Phase 3 revealed substantial differences in response times between life-threatening and non-life-threatening emergencies
# The Mann-Whitney U test builds on those findings by confirming that the response-time distributions differ significantly (p < 0.001)
# Life-threatening incidents averaged 8.12 minutes compared with 21.73 minutes for non-life-threatening incidents, consistent with the earlier SQL results
# The difference also persists in the medians (7.32 vs 12.60 min), showing that extreme response times do not fully explain the disparity
# Non-life-threatening incidents had much greater variability, with a standard deviation of 29.36 minutes compared with 4.70 minutes
# Together, these results strengthen the evidence that emergency severity is associated with response time, making it a promising predictor for future modeling
# However, statistical significance does not establish that emergency priority alone causes these differences


# Previous-Hour Call Volume Analysis
# Check whether incidents occurring during busier periods tend to have longer response times

# Exclude the first hour of January because December's incident history is unavailable
df_demand = df[df["incident_timestamp"] >= "2025-01-01 01:00:00"].copy()

# Calculate correlations across all NYC incidents
print("\nPrevious-Hour Call Volume Correlations:")
print("Pearson:", round(df_demand["previous_hour_calls"].corr(df_demand["response_minutes"], method="pearson"), 3))
print("Spearman:", round(df_demand["previous_hour_calls"].corr(df_demand["response_minutes"], method="spearman"), 3))

# Examine the relationship separately for each borough
print("\nCall Volume Correlations by Borough:")

for borough in sorted(df_demand["BOROUGH"].unique()):
    borough_data = df_demand[df_demand["BOROUGH"] == borough]

    pearson = borough_data["previous_hour_calls"].corr(borough_data["response_minutes"], method="pearson")
    spearman = borough_data["previous_hour_calls"].corr(borough_data["response_minutes"], method="spearman")

    print(f"{borough}: Pearson = {pearson:.3f}, Spearman = {spearman:.3f}")
# Findings:
# Phase 3 found moderate positive correlations between hourly incident volume and average response times across NYC boroughs
# Using individual incidents and the engineered previous_hour_calls feature, Phase 5 found weaker positive correlations (Pearson = 0.186, Spearman = 0.204)
# All five boroughs maintained positive relationships, with Staten Island showing the highest Pearson correlation (0.277)
# Manhattan had the strongest Spearman correlation (0.258), suggesting a somewhat stronger rank-based relationship in that borough
# The weaker correlations suggest that hourly demand patterns do not fully explain response-time differences at the individual incident level
# Recent call volume may still be useful for prediction, particularly when combined with emergency severity, borough, and time-of-day information
# These relationships are observational and do not establish that higher call volume directly causes longer response times


# Response Delays by Call Volume
# Group incidents by the number of calls in the previous hour to see how response times change as demand increases

df_demand["demand_group"] = pd.cut(
    df_demand["previous_hour_calls"],
    bins=[-1, 19, 39, 59, 79, 99, float("inf")],
    labels=["0-19", "20-39", "40-59", "60-79", "80-99", "100+"]
)

# Calculate response-time statistics for each demand group
demand_summary = df_demand.groupby("demand_group", observed=True).agg(
    Total_Incidents=("INCIDENT_ID", "count"),
    Average_Response_Mins=("response_minutes", "mean"),
    Median_Response_Mins=("response_minutes", "median"),
    Delay_Rate=("delayed_12min", "mean")
)

# Convert the delay rate into a percentage
demand_summary["Delay_Rate"] = demand_summary["Delay_Rate"] * 100

print("\nResponse Times by Previous-Hour Call Volume:")
print(demand_summary.round(2))
# Findings:
# Phase 3 identified positive relationships between hourly EMS call volume and average response times across all boroughs
# Phase 5 found weaker correlations at the individual incident level, but grouping incidents by recent demand revealed a consistent increase in delays
# Incidents with 0–19 previous-hour calls averaged 9.90 minutes, with 20.97% exceeding the 12-minute threshold
# At 80–99 previous-hour calls, average response times increased to 27.04 minutes and the delay rate reached 55.07%
# The 100+ category had the highest delay rate (71.43%), but only contained 7 incidents, making that estimate unreliable
# These findings suggest previous_hour_calls may be a useful predictive feature when combined with severity, borough, and time-of-day information
# Differences between demand groups may also reflect other factors, so the relationship should not be interpreted as causal


# Final Feature Review
# Check whether our selected predictors are complete before building a classification model

feature_columns = [
    "BOROUGH",
    "INITIAL_SEVERITY_LEVEL_CODE",
    "INITIAL_CALL_TYPE",
    "hour_of_day",
    "day_of_week",
    "is_weekend",
    "time_of_day",
    "previous_hour_calls"
]

# Exclude incidents without a complete previous-hour history
model_df = df_demand.copy()

print("\nModeling Dataset Shape:")
print(model_df.shape)

# Check for missing values in the predictors and target
print("\nMissing Values:")
print(model_df[feature_columns + ["delayed_12min"]].isnull().sum())

# Check the distribution of delayed and non-delayed incidents
print("\nTarget Distribution (%):")
print(
    (model_df["delayed_12min"].value_counts(normalize=True) * 100).round(2)
)
# Findings:
# After excluding incidents without complete previous-hour history, 128,284 records remained available for predictive modeling
# All eight selected predictors and the delayed_12min target contained no missing values
# The target distribution remained relatively balanced, with 37.05% of incidents exceeding the 12-minute threshold
# Phase 3 identified borough, time of day, severity, call type, and incident volume as factors associated with response times
# Phase 5 strengthened these findings through statistical comparisons, correlation analysis, and response-time distribution analysis
# These variables will now be used to test how accurately a classification model can predict extended EMS response times
# Response-time measurements will be excluded from the model inputs to prevent target leakage
