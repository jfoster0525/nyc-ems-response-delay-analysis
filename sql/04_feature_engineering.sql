-- Phase 4: Feature Engineering
-- NYC EMS Response Delay Project | January 2025 Dataset
-- Create new variables to measure recent EMS demand and prepare the data for predictive modeling

-- Prepare Historical Incident Data
-- Keep all original EMS incidents and convert their timestamps for calculating previous-hour call volume
CREATE OR REPLACE TABLE ems_incident_history AS
SELECT
    INCIDENT_ID,
    BOROUGH,
    TRY_STRPTIME(INCIDENT_DATETIME, '%m/%d/%Y %I:%M:%S %p') AS incident_timestamp
FROM ems_raw;

-- Verify all original incidents were retained and check for missing values
SELECT
    COUNT(*) AS Total_Incidents,
    COUNT(*) FILTER (WHERE BOROUGH IS NULL) AS Missing_Boroughs,
    COUNT(*) FILTER (WHERE incident_timestamp IS NULL) AS Missing_Timestamps
FROM ems_incident_history;


-- Previous-Hour Call Volume
-- Count how many EMS incidents occurred in the same borough during the previous 60 minutes
-- Exclude the current incident and other calls recorded at the exact same time
SELECT
    INCIDENT_ID,
    BOROUGH,
    incident_timestamp,
    COUNT(*) OVER (
        PARTITION BY BOROUGH
        ORDER BY incident_timestamp
        RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
        EXCLUDE GROUP
    ) AS previous_hour_calls
FROM ems_incident_history
LIMIT 10;
-- Findings: Previous-hour call counts increase from 0 to 9 across the first 10 Bronx incidents
-- The rolling window counts earlier incidents in the same borough, excluding simultaneous calls

-- Store Previous-Hour Call Volume
-- Save the rolling 60-minute incident count for every original EMS record
CREATE OR REPLACE TABLE ems_demand_history AS
SELECT
    INCIDENT_ID,
    BOROUGH,
    incident_timestamp,
    COUNT(*) OVER (
        PARTITION BY BOROUGH
        ORDER BY incident_timestamp
        RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW
        EXCLUDE GROUP
    ) AS previous_hour_calls
FROM ems_incident_history;

-- Make sure every incident received a previous-hour call count
SELECT
    COUNT(*) AS Total_Incidents,
    COUNT(DISTINCT INCIDENT_ID) AS Unique_Incidents,
    COUNT(*) FILTER (WHERE previous_hour_calls IS NULL) AS Missing_Call_Counts,
    MIN(previous_hour_calls) AS Minimum_Calls,
    MAX(previous_hour_calls) AS Maximum_Calls
FROM ems_demand_history;
-- Findings: All 137,643 incidents received a previous-hour call count with no missing values
-- The highest recorded count was 103 incidents in the preceding 60 minutes



-- Add Previous-Hour Call Volume to Cleaned Data
-- Copy the cleaned dataset and match each incident with its historical call count
CREATE OR REPLACE TABLE ems_features AS
SELECT *
FROM ems_clean;

ALTER TABLE ems_features
ADD COLUMN previous_hour_calls BIGINT;

UPDATE ems_features
SET previous_hour_calls = ems_demand_history.previous_hour_calls
FROM ems_demand_history
WHERE ems_features.INCIDENT_ID = ems_demand_history.INCIDENT_ID;

-- Verify that all cleaned incidents received their previous-hour call counts
SELECT
    COUNT(*) AS Total_Incidents,
    COUNT(DISTINCT INCIDENT_ID) AS Unique_Incidents,
    COUNT(*) FILTER (WHERE previous_hour_calls IS NULL) AS Missing_Call_Counts,
    MIN(previous_hour_calls) AS Minimum_Calls,
    MAX(previous_hour_calls) AS Maximum_Calls
FROM ems_features;
-- Findings: All 128,418 cleaned incidents were preserved and matched with their historical call counts
-- No missing values were found, with previous-hour call volumes ranging from 0 to 103


-- Create a Response Delay Indicator
-- Flag incidents taking longer than 12 minutes(analytical threshold) so the model can predict whether a response will be delayed
ALTER TABLE ems_features
ADD COLUMN delayed_12min INTEGER;

UPDATE ems_features
SET delayed_12min = CASE
    WHEN response_minutes > 12 THEN 1
    ELSE 0
END;

-- Check how many incidents exceeded the 12-minute threshold
SELECT
    delayed_12min,
    COUNT(*) AS Total_Incidents,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM ems_features), 2) AS Percentage
FROM ems_features
GROUP BY delayed_12min
ORDER BY delayed_12min;
-- Findings: 37.04% of incidents exceeded 12 minutes, while 62.96% did not
-- The target distribution is reasonably balanced for classification modeling


-- Time-of-Day Categories
-- Group incidents into overnight, morning, afternoon, and evening periods
-- These broader categories may help identify recurring response patterns
ALTER TABLE ems_features
ADD COLUMN time_of_day VARCHAR;

UPDATE ems_features
SET time_of_day = CASE
    WHEN hour_of_day BETWEEN 0 AND 5 THEN 'Overnight'
    WHEN hour_of_day BETWEEN 6 AND 11 THEN 'Morning'
    WHEN hour_of_day BETWEEN 12 AND 17 THEN 'Afternoon'
    WHEN hour_of_day BETWEEN 18 AND 23 THEN 'Evening'
    ELSE NULL
END;

-- Check how incidents are distributed across each time period
SELECT
    time_of_day,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(MEDIAN(response_minutes), 2) AS Median_Response_Mins
FROM ems_features
GROUP BY time_of_day
ORDER BY time_of_day;

-- Make sure every incident received a valid time-of-day category
SELECT
    COUNT(*) AS Total_Incidents,
    COUNT(*) FILTER (WHERE time_of_day IS NULL) AS Missing_Categories,
    COUNT(DISTINCT time_of_day) AS Total_Categories
FROM ems_features;
-- Findings: Afternoon incidents had the longest average response time (20.31 min), while overnight incidents were fastest (11.87 min)
-- All 128,418 incidents were assigned to one of the four categories with no missing values


-- Final Feature Verification
-- Make sure the new variables contain valid values and are ready for predictive modeling
SELECT
    COUNT(*) AS Total_Incidents,
    COUNT(DISTINCT INCIDENT_ID) AS Unique_Incidents,
    COUNT(*) FILTER (WHERE previous_hour_calls IS NULL) AS Missing_Call_Counts,
    COUNT(*) FILTER (WHERE previous_hour_calls < 0) AS Negative_Call_Counts,
    COUNT(*) FILTER (WHERE delayed_12min IS NULL OR delayed_12min NOT IN (0, 1)) AS Invalid_Delay_Indicators,
    COUNT(*) FILTER (WHERE time_of_day IS NULL OR time_of_day NOT IN ('Overnight', 'Morning', 'Afternoon', 'Evening')) AS Invalid_Time_Categories,
    COUNT(*) FILTER (
        WHERE delayed_12min != CASE
            WHEN response_minutes > 12 THEN 1
            ELSE 0
        END
    ) AS Incorrect_Delay_Indicators
FROM ems_features;
-- Findings: All 128,418 incidents were preserved with valid engineered features
-- No missing call counts, invalid time categories, or incorrect delay classifications were identified