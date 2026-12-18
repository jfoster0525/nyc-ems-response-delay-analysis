###                                        ###
### IMPORTING THE ORIGINAL CSV INTO DUCKDB ###
###                                        ###

# Import Original EMS Dataset
# Load January 2025 NYC EMS incidents into DuckDB

from pathlib import Path
import duckdb

# Set Project Paths
folder = Path(__file__).resolve().parent
database_file = folder / "ems_project.duckdb"
csv_file = folder / "data" / "ems_jan_2025.csv"


# Import CSV into DuckDB
con = duckdb.connect(str(database_file))

con.execute("""
    CREATE OR REPLACE TABLE ems_raw AS
    SELECT *
    FROM read_csv_auto(?, all_varchar=true)
""", [str(csv_file)])


# Verify Imported Records
count = con.execute("SELECT COUNT(*) FROM ems_raw").fetchone()[0]

print("Total EMS records:", count)

preview = con.execute("SELECT * FROM ems_raw LIMIT 5").df()

print("\nFirst Five Records:")
print(preview)


# Close Database Connection
con.close()
