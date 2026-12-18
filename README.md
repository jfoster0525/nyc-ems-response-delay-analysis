# NYC EMS Response Delay Analysis

**Live Interactive Dashboard:** [Explore NYC EMS Response Delays](https://nyc-ems-response-delay-analysis.streamlit.app/)

An end-to-end data science project analyzing New York City Emergency Medical Services (EMS) response times during January 2025

## Project Overview

This project investigates patterns in NYC EMS response times, focusing on geographic disparities, emergency severity, time of day, and recent call volume

Using SQL, Python, statistical analysis, and machine learning, the project explores factors associated with extended ambulance response times and develops classification models to predict whether a response exceeds 12 minutes

An interactive Streamlit dashboard allows users to explore response-time patterns across NYC boroughs

## Dataset

- Period: January 2025
- Original incidents: 137,643
- Cleaned incidents: 128,418
- Modeling incidents: 128,284
- Geographic coverage: All five NYC boroughs

A response delay is defined as exceeding 12 minutes for the purposes of this project. This is not presented as an official NYC EMS performance standard

### Data Source and Attribution

The original dataset was obtained from [NYC Open Data — EMS Incident Dispatch Data](https://data.cityofnewyork.us/Public-Safety/EMS-Incident-Dispatch-Data/76xm-jjuj), published by the City of New York.

- **Dataset:** EMS Incident Dispatch Data
- **Source:** NYC Open Data / FDNY
- **Dataset ID:** 76xm-jjuj
- **Period analyzed:** January 1–31, 2025
- **Original records:** 137,643 incidents

The data originates from the FDNY EMS Computer Aided Dispatch system and contains information about emergency incidents, dispatch activity, and response times.

The January 2025 records were extracted, cleaned, and transformed for this project. All statistical analyses, engineered features, machine learning models, and visualizations were developed independently.

This project is an independent educational analysis and is not affiliated with or endorsed by NYC Open Data or the FDNY.


## Technologies

- SQL and DuckDB — Data exploration, cleaning, and feature engineering
- Python and pandas — Statistical analysis and data manipulation
- SciPy — Statistical hypothesis testing
- scikit-learn — Logistic Regression and Random Forest classification
- Matplotlib and Altair — Data visualizations
- Streamlit — Interactive dashboard

## Project Workflow

1. SQL Data Exploration
2. Data Cleaning
3. Exploratory Data Analysis
4. Feature Engineering
5. Python Statistical Analysis
6. Predictive Modeling
7. Visualizations and Interactive Dashboard
8. Documentation and Final Report


## Key Findings

### Geographic Differences

EMS response times varied considerably across NYC boroughs.

- The Bronx had the highest average response time at 24.96 minutes and the highest 12-minute delay rate at 49.9%
- Staten Island had the lowest average response time at 10.09 minutes and the lowest delay rate at 22.2%
- The Kruskal-Wallis test identified statistically significant differences in response-time distributions across boroughs (p < 0.001)

### Emergency Severity

Emergency priority was strongly associated with response times.

- Life-threatening incidents had an average response time of 8.12 minutes
- Non-life-threatening incidents averaged 21.73 minutes
- Only 13.4% of life-threatening incidents exceeded 12 minutes, compared with 52.7% of non-life-threatening incidents
- A Mann-Whitney U test identified statistically significant differences between the two groups (p < 0.001)

### Recent Call Volume

Higher recent EMS demand was associated with longer response times and greater delay rates.

- Incidents with 0–19 calls in the preceding hour had a 21.0% delay rate
- Incidents with 80–99 preceding calls had a 55.1% delay rate
- Individual-level Pearson and Spearman correlations were 0.186 and 0.204, respectively
- These findings suggest that recent demand contains useful predictive information, although the relationships are observational

### Time of Day

Response delays varied throughout the day.

- Delay rates were lowest during the early morning hours, around 25%
- Delay rates peaked at approximately 50% around 6 PM
- Late afternoon and early evening consistently showed elevated delay rates

## Predictive Modeling

Two classification models were trained to predict whether an EMS response would exceed 12 minutes:

- Logistic Regression
- Random Forest

The modeling dataset contained 128,284 incidents after excluding records without complete previous-hour call history

Incidents were divided chronologically into 80% training and 20% testing data to evaluate performance on later observations

### Initial Model Comparison

| Metric | Logistic Regression | Random Forest |
|---|---|---|
| Accuracy | 74.4% | 74.9% |
| Precision | 68.2% | 70.0% |
| Recall | 60.3% | 58.6% |
| F1 Score | 0.640 | 0.638 |

Random Forest achieved slightly higher accuracy and precision, while Logistic Regression identified more delayed incidents.

### Classification Threshold Adjustment

Logistic Regression was further evaluated using different probability thresholds on a separate validation dataset.

A threshold of 0.40 was selected because it produced the highest F1 score among the tested thresholds.

### Final Logistic Regression Performance

| Metric | Final Result |
|---|---|
| Classification Threshold | 0.40 |
| Accuracy | 73.0% |
| Precision | 62.0% |
| Recall | 73.3% |
| F1 Score | 0.672 |

Lowering the threshold from 0.50 to 0.40 allowed the model to correctly identify 1,251 additional delayed incidents on the testing dataset.

This improvement came with more false-positive predictions, demonstrating the trade-off between identifying potential delays and avoiding false alarms.

The adjusted Logistic Regression model was selected as the final candidate because identifying delayed incidents was prioritized.


## Selected Visualizations

### Borough Response Times

![Borough Response Times](figures/borough_response_times.png)

### Recent Call Volume and Delays

![Call Volume Delay Rates](figures/call_volume_delay_rates.png)

### Borough and Hourly Delay Heatmap

![Borough Hourly Heatmap](figures/borough_hourly_delay_heatmap.png)

### Model Performance Comparison

![Model Performance](figures/model_performance_comparison.png)


## Installation and Setup

### Requirements

- Python 3.9 or newer
- Git
- Python dependencies listed in `requirements.txt`

### 1. Clone the Repository

```bash
git clone https://github.com/jfoster0525/nyc-ems-response-delay-analysis.git
cd nyc-ems-response-delay-analysis
```

### 2. Install Dependencies

```bash
python3 -m pip install -r requirements.txt
```

### 3. Rebuild the Database

The original January 2025 EMS CSV is included in the `data/` directory.

Run:

```bash
python3 rebuild_database.py
```

This imports the original CSV and executes the SQL scripts to recreate the DuckDB database.

The resulting `ems_project.duckdb` file contains the cleaned data and engineered features required for the analysis and dashboard.

The rebuild script does not overwrite an existing database.

### 4. Run the Statistical Analysis

```bash
python3 05_statistical_analysis.py
```

### 5. Run Predictive Modeling

```bash
python3 06_predictive_modeling.py
```

This trains and evaluates the classification models and exports the model performance metrics to the `results/` directory.

### 6. Generate Visualizations

```bash
python3 07_visualizations.py
```

Generated figures are saved in the `figures/` directory.

### 7. Launch the Interactive Dashboard

```bash
python3 -m streamlit run dashboard.py
```

Open the local URL displayed in your terminal to explore the dashboard.

## Limitations

This analysis is based exclusively on January 2025 NYC EMS incidents. The results may not generalize to other months or years.

The 12-minute response threshold was selected for this project and should not be interpreted as an official NYC EMS standard.

Observed associations do not establish causation, and the predictive models have not been validated for real-world EMS dispatch decisions.