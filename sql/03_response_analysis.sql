-- Phase 3: EMS Response Time Analysis
-- NYC EMS Response Delay Project | January 2025 Dataset
-- Response times can depend on where and when a call comes in, its urgency, and how busy EMS is

-- Borough Response-Time Analysis
-- Start with the typical response times in each borough and see whether the averages tell a different story
SELECT
    BOROUGH,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(MEDIAN(response_minutes), 2) AS Median_Response_Mins
FROM ems_clean
GROUP BY BOROUGH
ORDER BY Average_Response_Mins DESC;
-- Findings: The Bronx had the slowest responses, with a 24.96-minute average and an 11.98-minute median

-- Extreme Response Times by Borough
-- Averages can hide long waits, so the 90th percentile and the share over 30 minutes add more context
SELECT
    BOROUGH,
    ROUND(QUANTILE_CONT(response_minutes, 0.90), 2) AS P90_Response_Mins,
    ROUND(MAX(response_minutes), 2) AS Max_Response_Time,
    COUNT(*) FILTER (WHERE response_minutes > 30) AS Responses_Over_30_Mins,
    ROUND(COUNT(*) FILTER (WHERE response_minutes > 30) * 100.0 / COUNT(*), 2) AS Percent_Over_30_Mins
FROM ems_clean
GROUP BY BOROUGH
ORDER BY P90_Response_Mins DESC;
-- Findings: More than one in five Bronx incidents exceeded 30 minutes, versus 2.48% on Staten Island

-- Time-of-Day Analysis
-- Track how incident volume and response times change from midnight through the evening
SELECT
    hour_of_day AS Hour,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(MEDIAN(response_minutes), 2) AS Median_Response_Mins,
    COUNT(*) FILTER (WHERE response_minutes > 30) AS Responses_Over_30_Mins,
    ROUND(COUNT(*) FILTER (WHERE response_minutes > 30) * 100.0 / COUNT(*), 2) AS Percent_Over_30_Mins
FROM ems_clean
GROUP BY hour_of_day
ORDER BY hour_of_day ASC;
-- Findings: Responses averaged 23.81 minutes at 5 PM, while the 30-minute delay rate reached 19.60% at 6 PM

-- Evening Response Delays by Borough
-- The citywide evening spike raises another question: which boroughs are experiencing it most?
SELECT
    BOROUGH,
    hour_of_day AS Hour,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(COUNT(*) FILTER (WHERE response_minutes > 30) * 100.0 / COUNT(*), 2) AS Percent_Over_30_Mins
FROM ems_clean
WHERE hour_of_day IN (17, 18)
GROUP BY BOROUGH, hour_of_day
ORDER BY BOROUGH, hour_of_day;
-- Findings: The Bronx led at both hours, with 31.65% of calls delayed over 30 minutes at 5 PM and 34.30% at 6 PM
-- The borough made up about 39% of extended evening delays despite handling only 23% of evening incidents

-- Day-of-Week Analysis
-- Which days of the week see the most incidents, and do the slower responses follow the same pattern?
SELECT
    day_of_week,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(MEDIAN(response_minutes), 2) AS Median_Response_Mins,
    ROUND(COUNT(*) FILTER (WHERE response_minutes > 30) * 100.0 / COUNT(*), 2) AS Percent_Over_30_Mins
FROM ems_clean
GROUP BY day_of_week
ORDER BY day_of_week ASC;
-- Findings: Friday stood out with an 18.97-minute average and 13.96% of calls taking over 30 minutes

-- Weekday vs. Weekend Analysis
-- Put weekdays and weekends side by side to see whether the weekly pattern holds across both groups
SELECT
    is_weekend,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(MEDIAN(response_minutes), 2) AS Median_Response_Mins,
    ROUND(COUNT(*) FILTER (WHERE response_minutes > 30) * 100.0 / COUNT(*), 2) AS Percent_Over_30_Mins
FROM ems_clean
GROUP BY is_weekend
ORDER BY is_weekend ASC;
-- Findings: Weekday responses averaged 17.49 minutes versus 12.73 on weekends, and the share over 30 minutes was about twice as high

-- Emergency Severity Analysis
-- Does the severity assigned when a call first comes in affect how long EMS takes to respond?
SELECT
    INITIAL_SEVERITY_LEVEL_CODE,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(MEDIAN(response_minutes), 2) AS Median_Response_Mins,
    ROUND(COUNT(*) FILTER (WHERE response_minutes > 30) * 100.0 / COUNT(*), 2) AS Percent_Over_30_Mins
FROM ems_clean
GROUP BY INITIAL_SEVERITY_LEVEL_CODE
ORDER BY INITIAL_SEVERITY_LEVEL_CODE ASC;
-- Findings: Average response time climbed from 6.29 minutes for code 1 to 30.15 minutes for code 7
-- Code 8 was an outlier, though its results come from just 74 incidents

-- Life-Threatening vs. Non-Life-Threatening Emergencies
-- Group severity codes 1–3 as life-threatening and 4–8 as non-life-threatening for a broader look at priority
SELECT
    CASE
        WHEN INITIAL_SEVERITY_LEVEL_CODE IN ('1', '2', '3') THEN 'Life-Threatening'
        ELSE 'Non-Life-Threatening'
    END AS Severity_Category,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(MEDIAN(response_minutes), 2) AS Median_Response_Mins,
    ROUND(COUNT(*) FILTER (WHERE response_minutes > 30) * 100.0 / COUNT(*), 2) AS Percent_Over_30_Mins
FROM ems_clean
GROUP BY Severity_Category
ORDER BY Severity_Category;
-- Findings: Life-threatening calls averaged 8.12 minutes, compared with 21.73 minutes for non-life-threatening calls
-- Only 0.28% of life-threatening calls exceeded 30 minutes, compared with 17.50% of non-life-threatening calls

-- Emergency Call-Type Analysis
-- The ten most frequent call types offer a useful starting point for seeing which emergencies wait longer
SELECT
    INITIAL_CALL_TYPE AS Emergency_Call_Type,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(MEDIAN(response_minutes), 2) AS Median_Response_Mins,
    ROUND(COUNT(*) FILTER (WHERE response_minutes > 30) * 100.0 / COUNT(*), 2) AS Percent_Over_30_Mins
FROM ems_clean
GROUP BY INITIAL_CALL_TYPE
ORDER BY Total_Incidents DESC
LIMIT 10;
-- Findings: Of these ten types, SICK had the longest average response (25.57 min) and highest delay rate (21.46%)

-- Emergency Call Type vs. Severity
-- SICK, INJURY, and CARD have very different response times, so their severity-code breakdown is worth a closer look
SELECT
    INITIAL_CALL_TYPE AS Emergency_Call_Type,
    INITIAL_SEVERITY_LEVEL_CODE AS Severity_Code,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins
FROM ems_clean
WHERE INITIAL_CALL_TYPE IN ('SICK', 'INJURY', 'CARD')
GROUP BY INITIAL_CALL_TYPE, INITIAL_SEVERITY_LEVEL_CODE
ORDER BY INITIAL_CALL_TYPE, INITIAL_SEVERITY_LEVEL_CODE;
-- Findings: Nearly all CARD calls were coded 3, INJURY calls 5, and SICK calls 6

-- Borough Response Times by Emergency Severity
-- The Bronx was slower overall, but does that difference remain within each broad urgency category?
SELECT
    BOROUGH,
    CASE
        WHEN INITIAL_SEVERITY_LEVEL_CODE IN ('1', '2', '3') THEN 'Life-Threatening'
        ELSE 'Non-Life-Threatening'
    END AS Severity_Category,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(MEDIAN(response_minutes), 2) AS Median_Response_Mins,
    ROUND(COUNT(*) FILTER (WHERE response_minutes > 30) * 100.0 / COUNT(*), 2) AS Percent_Over_30_Mins
FROM ems_clean
GROUP BY BOROUGH, Severity_Category
ORDER BY BOROUGH, Severity_Category ASC;
-- Findings: The Bronx remained slowest in both groups, including a 36.43-minute average for non-life-threatening calls

-- Borough Response Times for Severity Codes 5 and 6
-- Keeping codes 5 and 6 separate makes it possible to look at borough differences at the same severity level
SELECT
    BOROUGH,
    INITIAL_SEVERITY_LEVEL_CODE AS Severity_Code,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(MEDIAN(response_minutes), 2) AS Median_Response_Mins,
    ROUND(COUNT(*) FILTER (WHERE response_minutes > 30) * 100.0 / COUNT(*), 2) AS Percent_Over_30_Mins
FROM ems_clean
WHERE INITIAL_SEVERITY_LEVEL_CODE IN ('5', '6')
GROUP BY BOROUGH, Severity_Code
ORDER BY BOROUGH, Severity_Code ASC;
-- Findings: The Bronx was slowest for both codes, and its code 6 calls averaged 47.37 minutes with 46.26% over 30 minutes

-- Hourly Call-Volume Analysis by Borough
-- Each borough has its own daily rhythm, so look at incident counts and response times hour by hour
SELECT
    BOROUGH,
    hour_of_day AS Hour,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins,
    ROUND(COUNT(*) FILTER (WHERE response_minutes > 30) * 100.0 / COUNT(*), 2) AS Percent_Over_30_Mins
FROM ems_clean
GROUP BY BOROUGH, hour_of_day
ORDER BY BOROUGH, hour_of_day;
-- Findings: Both the number of calls and the average wait changed across boroughs and hours

-- Daily Hourly Call-Volume Analysis
-- Split the month into individual dates and hours rather than merging, for example, every 5 PM into one group
SELECT
    BOROUGH,
    CAST(incident_timestamp AS DATE) AS Incident_Date,
    hour_of_day AS Hour,
    COUNT(*) AS Total_Incidents,
    ROUND(AVG(response_minutes), 2) AS Average_Response_Mins
FROM ems_clean
GROUP BY BOROUGH, Incident_Date, hour_of_day
ORDER BY BOROUGH, Incident_Date, hour_of_day;
-- Findings: There were 3,718 borough-date-hour groups in the cleaned dataset

-- Hourly Call Volume and Response Time Correlation
-- Pearson correlation shows how closely hourly incident counts and average response times move together in each borough
SELECT
    BOROUGH,
    COUNT(*) AS Hourly_Groups,
    ROUND(CORR(Total_Incidents, Average_Response_Mins), 3) AS Volume_Response_Correlation
FROM (
    SELECT
        BOROUGH,
        CAST(incident_timestamp AS DATE) AS Incident_Date,
        hour_of_day AS Hour,
        COUNT(*) AS Total_Incidents,
        AVG(response_minutes) AS Average_Response_Mins
    FROM ems_clean
    GROUP BY BOROUGH, Incident_Date, hour_of_day
) AS Hourly_Data
GROUP BY BOROUGH
ORDER BY BOROUGH;
-- Findings: All five correlations were positive, with Manhattan highest at r = 0.534
-- These counts come from cleaned incidents, not all incoming calls, and correlation alone cannot show causation
