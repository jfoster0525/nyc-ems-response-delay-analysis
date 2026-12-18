# Rebuild NYC EMS Database
# Recreate the database from the original CSV and SQL scripts

from pathlib import Path
import duckdb


# Set Project Paths
folder = Path(__file__).resolve().parent
csv_file = folder / "data" / "ems_jan_2025.csv"
database_file = folder / "ems_project.duckdb"


# Protect Existing Database
# Prevent accidentally overwriting an existing database
if database_file.exists():
    raise FileExistsError(
        "ems_project.duckdb already exists — the existing database will not be overwritten"
    )


# Create Database
con = duckdb.connect(str(database_file))

try:
    # Import original EMS records
    con.execute("""
        CREATE TABLE ems_raw AS
        SELECT *
        FROM read_csv_auto(?, all_varchar=true)
    """, [str(csv_file)])

    print("Original CSV imported successfully")


    # Execute SQL scripts in their original order
    sql_files = [
        "01_data_exploration.sql",
        "02_data_cleaning.sql",
        "03_response_analysis.sql",
        "04_feature_engineering.sql"
    ]

    for filename in sql_files:
        print(f"\nRunning {filename}")

        sql_file = folder / "sql" / filename
        con.execute(sql_file.read_text())

        print(f"Completed {filename}")


    # Verify Final Database Tables
    print("\nRebuilt Database Verification:")

    expected_counts = {
        "ems_raw": 137643,
        "ems_clean": 128418,
        "ems_features": 128418
    }

    for table, expected in expected_counts.items():
        count = con.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        print(f"{table}: {count:,} records")

        if count != expected:
            print(f"WARNING: Expected {expected:,} records")

finally:
    con.close()
