-- Phase 2: Data Cleaning
-- NYC EMS Response Delay Project | January 2025 Dataset
-- Identify data-quality issues, exclude unsuitable records, and prepare the cleaned dataset for analysis.

-- Checking missing and non-numeric response times
-- 8,093 missing records. commas caused numeric conversion issues
SELECT
    COUNT(*) AS total_incidents,
    COUNT(*) FILTER (WHERE INCIDENT_RESPONSE_SECONDS_QY IS NULL) AS missing_response_times,
    COUNT(*) FILTER (
        WHERE INCIDENT_RESPONSE_SECONDS_QY IS NOT NULL
        AND TRY_CAST(REPLACE(INCIDENT_RESPONSE_SECONDS_QY, ',', '') AS DOUBLE) IS NULL
    ) AS failed_conversions
FROM ems_raw;


-- Identifing zero, negative, and extreme response times
-- Found 959 zero-second responses, 0 negative responses, and a maximum response time of 32,295 seconds
SELECT
    COUNT(*) FILTER (WHERE TRY_CAST(REPLACE(INCIDENT_RESPONSE_SECONDS_QY, ',', '') AS DOUBLE) = 0) AS zero_responses,
    COUNT(*) FILTER (WHERE TRY_CAST(REPLACE(INCIDENT_RESPONSE_SECONDS_QY, ',', '') AS DOUBLE) < 0) AS negative_responses,
    MAX(TRY_CAST(REPLACE(INCIDENT_RESPONSE_SECONDS_QY, ',', '') AS DOUBLE)) AS max_response_seconds
FROM ems_raw;


-- Compare standby and non-standby incidents
-- Standby incidents have much higher mean response times, but similar medians, suggesting extreme values affect the mean
SELECT
    STANDBY_INDICATOR,
    COUNT(*) AS total_incidents,
    COUNT(INCIDENT_RESPONSE_SECONDS_QY) AS recorded_responses,
    ROUND(AVG(TRY_CAST(REPLACE(INCIDENT_RESPONSE_SECONDS_QY, ',', '') AS DOUBLE)), 2) AS avg_response_seconds,
    MEDIAN(TRY_CAST(REPLACE(INCIDENT_RESPONSE_SECONDS_QY, ',', '') AS DOUBLE)) AS median_response_seconds
FROM ems_raw
GROUP BY STANDBY_INDICATOR;


-- Investigating zero-second responses by standby category
-- 54 standby and 905 non-standby incidents have zero response times
-- All 905 non-standby zero-second records had identical incident, assignment, and arrival timestamps.
SELECT
    STANDBY_INDICATOR,
    COUNT(*) AS zero_second_incidents
FROM ems_raw
WHERE TRY_CAST(REPLACE(INCIDENT_RESPONSE_SECONDS_QY, ',', '') AS DOUBLE) = 0
GROUP BY STANDBY_INDICATOR;


-- Creating the cleaned EMS dataset
-- Exclude invalid response times, standby incidents, and zero-second responses. Preserve all original records in ems_raw
CREATE OR REPLACE TABLE ems_clean AS
SELECT *,
    TRY_CAST(REPLACE(INCIDENT_RESPONSE_SECONDS_QY, ',', '') AS DOUBLE) AS response_seconds,
    response_seconds / 60.0 AS response_minutes,
    TRY_STRPTIME(INCIDENT_DATETIME, '%m/%d/%Y %I:%M:%S %p') AS incident_timestamp,
    EXTRACT(HOUR FROM incident_timestamp) AS hour_of_day,
    EXTRACT(DOW FROM incident_timestamp) AS day_of_week,
    CASE
        WHEN day_of_week IN (0, 6) THEN 1
        ELSE 0
    END AS is_weekend
FROM ems_raw
WHERE VALID_INCIDENT_RSPNS_TIME_INDC = 'Y'
AND STANDBY_INDICATOR = 'N'
AND TRY_CAST(REPLACE(INCIDENT_RESPONSE_SECONDS_QY, ',', '') AS DOUBLE) > 0;


-- Verify the cleaned dataset
-- Expected: 128,418 records and zero invalid/missing values.
SELECT
    COUNT(*) AS total_records,
    COUNT(*) FILTER (WHERE incident_timestamp IS NULL) AS missing_timestamps,
    COUNT(*) FILTER (WHERE response_minutes IS NULL) AS missing_response_times,
    COUNT(*) FILTER (WHERE hour_of_day IS NULL OR hour_of_day NOT BETWEEN 0 AND 23) AS invalid_hours,
    COUNT(*) FILTER (WHERE is_weekend IS NULL OR is_weekend NOT IN (0, 1)) AS invalid_weekend_values
FROM ems_clean;