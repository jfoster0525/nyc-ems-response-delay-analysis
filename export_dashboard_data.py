
# Export Dashboard Dataset
# Save the columns needed for the public Streamlit dashboard

from pathlib import Path
import duckdb


# Set Project Paths
folder = Path(__file__).resolve().parent
database_file = folder / "ems_project.duckdb"

results_folder = folder / "results"
results_folder.mkdir(exist_ok=True)


# Load Dashboard Data
con = duckdb.connect(str(database_file), read_only=True)

dashboard_data = con.execute("""
    SELECT
        INCIDENT_ID,
        BOROUGH,
        incident_timestamp,
        response_minutes,
        delayed_12min,
        INITIAL_SEVERITY_LEVEL_CODE,
        hour_of_day,
        previous_hour_calls
    FROM ems_features
""").df()

con.close()


# Export Compressed CSV
output_file = results_folder / "dashboard_data.csv.gz"

dashboard_data.to_csv(
    output_file,
    index=False,
    compression="gzip"
)

print("Dashboard Dataset Exported Successfully")
print("Total Incidents:", len(dashboard_data))
print("Total Columns:", len(dashboard_data.columns))
print("Saved To:", output_file)
print("File Size (MB):", round(output_file.stat().st_size / 1_000_000, 2))
