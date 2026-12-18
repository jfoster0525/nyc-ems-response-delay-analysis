-- Phase 1: Data Exploration
-- NYC EMS Response Delay Project | January 2025 Dataset
-- Examine dataset structure, incident distributions, emergency classifications, and missing values.

-- Dataset overview
-- 137,643 records with no duplicate incident IDs.
SELECT
    COUNT(*) AS total_incidents,
    COUNT(DISTINCT INCIDENT_ID) AS unique_incidents
FROM ems_raw;


-- Examining original columns and data types.
DESCRIBE ems_raw;
SELECT *
FROM ems_raw
LIMIT 10;


-- Verifing January 2025 date coverage
-- No missing dates or records outside the expected January pattern.
SELECT
    COUNT(*) FILTER (WHERE INCIDENT_DATETIME IS NULL) AS missing_dates,
    COUNT(*) FILTER (WHERE INCIDENT_DATETIME NOT LIKE '01/%/2025%') AS outside_january
FROM ems_raw;


-- Checking borough distribution
-- Brooklyn had the most incidents (27.83%), followed by the Bronx (24.21%).
SELECT
    BOROUGH,
    COUNT(*) AS incidents_per_borough,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM ems_raw), 2) AS borough_percentage
FROM ems_raw
GROUP BY BOROUGH
ORDER BY incidents_per_borough DESC;


-- Checking I=initial emergency severity
-- Eight severity levels identified; codes 5 and 2 were most common.
SELECT
    INITIAL_SEVERITY_LEVEL_CODE,
    COUNT(*) AS total_incidents
FROM ems_raw
GROUP BY INITIAL_SEVERITY_LEVEL_CODE
ORDER BY total_incidents DESC;


-- Finding most common emergency call types
-- SICK, INJURY, and UNKNOW were the three most frequent categories.
SELECT
    INITIAL_CALL_TYPE,
    COUNT(*) AS total_incidents
FROM ems_raw
GROUP BY INITIAL_CALL_TYPE
ORDER BY total_incidents DESC
LIMIT 10;


-- Checking for missing data
-- 8,093 missing response times (5.88%).
-- No NULL values in borough or initial severity.
SELECT
    COUNT(*) FILTER (WHERE INCIDENT_RESPONSE_SECONDS_QY IS NULL) AS missing_response_times,
    COUNT(*) FILTER (WHERE BOROUGH IS NULL) AS missing_boroughs,
    COUNT(*) FILTER (WHERE INITIAL_SEVERITY_LEVEL_CODE IS NULL) AS missing_severity
FROM ems_raw;


-- Response-time validity
-- All 8,093 missing response times correspond to invalid (N) records.
-- Valid (Y) records have non-NULL response times.
SELECT
    VALID_INCIDENT_RSPNS_TIME_INDC,
    COUNT(*) AS total_incidents,
    COUNT(*) FILTER (WHERE INCIDENT_RESPONSE_SECONDS_QY IS NULL) AS missing_response_times,
    COUNT(*) FILTER (WHERE INCIDENT_RESPONSE_SECONDS_QY IS NOT NULL) AS recorded_response_times
FROM ems_raw
GROUP BY VALID_INCIDENT_RSPNS_TIME_INDC
ORDER BY total_incidents DESC;