
# NYC EMS Response Delay Dashboard
# January 2025 Dataset
# Explore incident volumes, response times, and delay rates across NYC boroughs

from pathlib import Path
import duckdb
import streamlit as st
import pandas as pd
import altair as alt


# Dashboard Setup
st.set_page_config(
    page_title="NYC EMS Response Delay Dashboard",
    layout="wide"
)

st.title("NYC EMS Response Delay Analysis")
st.write("Explore EMS response times and delays across New York City during January 2025")


# Load Data
folder = Path(__file__).resolve().parent

@st.cache_data
def load_data():
    data = pd.read_csv(
        folder / "results" / "dashboard_data.csv.gz",
        compression="gzip",
        parse_dates=["incident_timestamp"]
    )
    return data

df = load_data()


# Borough Filter
borough_options = ["All Boroughs"] + sorted(df["BOROUGH"].unique().tolist())

selected_borough = st.sidebar.selectbox(
    "Select Borough",
    borough_options
)

if selected_borough == "All Boroughs":
    filtered_df = df
else:
    filtered_df = df[df["BOROUGH"] == selected_borough]


# Summary Statistics
total_incidents = len(filtered_df)
average_response = filtered_df["response_minutes"].mean()
median_response = filtered_df["response_minutes"].median()
delay_rate = filtered_df["delayed_12min"].mean() * 100

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Incidents", f"{total_incidents:,}")
col2.metric("Average Response", f"{average_response:.2f} min")
col3.metric("Median Response", f"{median_response:.2f} min")
col4.metric("Delay Rate", f"{delay_rate:.2f}%")



# Hourly Delay Rate Chart
# Display how response delays change throughout the day for the selected borough
st.subheader("Hourly EMS Response Delay Rates")

hourly_delay_rates = (
    filtered_df.groupby("hour_of_day")["delayed_12min"]
    .mean()
    .mul(100)
    .reindex(range(24))
    .reset_index(name="delay_rate")
)

st.line_chart(
    hourly_delay_rates,
    x="hour_of_day",
    y="delay_rate",
    x_label="Hour of Day",
    y_label="Incidents Delayed Over 12 Minutes (%)"
)

st.caption(
    "Percentage of EMS incidents exceeding 12 minutes, grouped by hour of day"
)



# Emergency Severity Delay Rates
# Compare response delays by emergency priority for the selected borough

st.subheader("Response Delay Rates by Emergency Severity")

# Classify incidents into emergency priority groups
severity_df = filtered_df.copy()

severity_df["severity_group"] = (
    severity_df["INITIAL_SEVERITY_LEVEL_CODE"]
    .astype(str)
    .isin(["1", "2", "3"])
    .map({
        True: "Life-Threatening",
        False: "Non-Life-Threatening"
    })
)

# Calculate delay rates for each group
severity_rates = (
    severity_df.groupby("severity_group")["delayed_12min"]
    .mean()
    .mul(100)
    .reindex(["Life-Threatening", "Non-Life-Threatening"])
    .reset_index(name="Delay Rate (%)")
)

# Display an interactive bar chart
st.bar_chart(
    severity_rates,
    x="severity_group",
    y="Delay Rate (%)",
    x_label="Emergency Severity",
    y_label="Delay Rate (%)",
    height=400
)

st.caption(
    "Percentage of incidents exceeding 12 minutes by emergency priority group"
)



# Call Volume and Response Delay Rates
# Examine how recent EMS demand relates to response delays for the selected borough

st.subheader("Response Delay Rates by Recent Call Volume")

# Exclude incidents without complete previous-hour call history
demand_df = filtered_df[
    filtered_df["incident_timestamp"] >= "2025-01-01 01:00:00"
].copy()

# Group incidents by the number of calls in the preceding hour
demand_df["demand_group"] = pd.cut(
    demand_df["previous_hour_calls"],
    bins=[-1, 19, 39, 59, 79, 99, float("inf")],
    labels=["0-19", "20-39", "40-59", "60-79", "80-99", "100+"]
)

# Calculate delay percentages for each demand group
demand_rates = (
    demand_df.groupby("demand_group", observed=True)["delayed_12min"]
    .mean()
    .mul(100)
    .reindex(["0-19", "20-39", "40-59", "60-79", "80-99"])
    .dropna()
    .reset_index(name="Delay Rate (%)")
)

# Display an interactive bar chart
st.bar_chart(
    demand_rates,
    x="demand_group",
    y="Delay Rate (%)",
    x_label="EMS Calls in Previous Hour",
    y_label="Delay Rate (%)",
    sort=False,
    height=400
)

st.caption(
    "Percentage of incidents exceeding 12 minutes by previous-hour call volume"
)



# Borough and Hourly Delay Rate Heatmap
# Compare response delays by borough and hour with interactive tooltips

st.subheader("EMS Response Delay Rates by Borough and Hour")

# Calculate delay rates and incident counts for each borough and hour
heatmap_data = (
    filtered_df.groupby(["BOROUGH", "hour_of_day"])
    .agg(
        delay_rate=("delayed_12min", "mean"),
        incidents=("INCIDENT_ID", "count")
    )
    .reset_index()
)

heatmap_data["delay_rate"] *= 100

# Shorten Staten Island's label for easier display
heatmap_data["borough_label"] = heatmap_data["BOROUGH"].replace({
    "RICHMOND / STATEN ISLAND": "STATEN ISLAND"
})

# Keep boroughs in a consistent order
borough_order = [
    "BRONX",
    "MANHATTAN",
    "BROOKLYN",
    "QUEENS",
    "RICHMOND / STATEN ISLAND"
]

# Build an interactive heatmap
heatmap = alt.Chart(heatmap_data).mark_rect().encode(
    x=alt.X(
        "hour_of_day:O",
        title="Hour of Day",
        sort=list(range(24))
    ),
    y=alt.Y(
    "borough_label:N",
    title="Borough",
    sort=[
        "BRONX",
        "MANHATTAN",
        "BROOKLYN",
        "QUEENS",
        "STATEN ISLAND"
    ]
    ),
    color=alt.Color(
        "delay_rate:Q",
        title="Delay Rate (%)",
        scale=alt.Scale(scheme="yelloworangered", domain=[0, 65])
    ),
    tooltip=[
        alt.Tooltip("BOROUGH:N", title="Borough"),
        alt.Tooltip("hour_of_day:O", title="Hour"),
        alt.Tooltip("delay_rate:Q", title="Delay Rate (%)", format=".1f"),
        alt.Tooltip("incidents:Q", title="Total Incidents")
    ]
).properties(
    height=250 if selected_borough == "All Boroughs" else 100
)

st.altair_chart(heatmap, use_container_width=True)

st.caption(
    "Darker cells indicate higher delay rates. Hover over a cell to see its exact percentage and incident count"
)



# Predictive Model Performance
# Compare logistic regression performance at the original and adjusted thresholds

st.divider()
st.subheader("Predictive Model Performance")

# Load the model evaluation results saved during Phase 6
metrics_file = folder / "results" / "model_performance_metrics.csv"

if metrics_file.exists():
    model_metrics = pd.read_csv(metrics_file)

    # Reshape results for a grouped bar chart
    model_comparison = model_metrics.melt(
        id_vars="Metric",
        var_name="Threshold",
        value_name="Score"
    )

    # Create an interactive model comparison chart
    model_chart = alt.Chart(model_comparison).mark_bar().encode(
        x=alt.X(
            "Metric:N",
            title=None,
            sort=["Accuracy", "Precision", "Recall", "F1 Score"]
        ),
        xOffset="Threshold:N",
        y=alt.Y(
            "Score:Q",
            title="Performance",
            scale=alt.Scale(domain=[0, 1]),
            axis=alt.Axis(format="%")
        ),
        color=alt.Color(
            "Threshold:N",
            title="Classification Threshold"
        ),
        tooltip=[
            alt.Tooltip("Metric:N", title="Metric"),
            alt.Tooltip("Threshold:N", title="Threshold"),
            alt.Tooltip("Score:Q", title="Score", format=".1%")
        ]
    ).properties(height=400)

    st.altair_chart(model_chart, use_container_width=True)

    st.caption(
        "Logistic Regression results on the held-out January 25–31 testing dataset "
        "across all NYC boroughs. These results are not affected by the borough filter"
    )

else:
    st.warning(
        "Model performance results not found. Run 06_predictive_modeling.py first"
    )



# Project Information and Limitations
# Explain the dataset, methodology, and scope of the analysis

st.divider()
st.subheader("About This Project")

st.write(
    "This project analyzes NYC EMS response times from January 2025 "
    "to investigate geographic differences, emergency severity, "
    "recent call volume, and factors associated with delayed responses"
)

with st.expander("Dataset and Methodology"):
    st.markdown("""
    - **Dataset:** NYC EMS incidents from January 2025
    - **Original records:** 137,643 incidents
    - **Cleaned dataset:** 128,418 incidents
    - **Delay definition:** Response time exceeding 12 minutes
    - **Analysis tools:** SQL, DuckDB, Python, pandas, and statistical testing
    - **Predictive models:** Logistic Regression and Random Forest
    - **Model evaluation:** Chronological 80/20 training and testing split
    """)

with st.expander("Limitations"):
    st.markdown("""
    - The analysis covers only January 2025 and may not represent other periods
    - The 12-minute delay threshold was selected for this project and is not presented as an official NYC EMS standard
    - Observed relationships do not establish causation
    - The models cannot account for every operational factor influencing response times
    - Predictive performance has not been validated on additional months of EMS data
    - The dashboard is intended for exploratory analysis and is not a real-time EMS dispatch tool
    """)
