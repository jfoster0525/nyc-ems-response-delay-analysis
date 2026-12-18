# Project Setup Verification
# Check that the files and database tables needed to reproduce the EMS analysis are available

from pathlib import Path
import duckdb


# Check Required Project Files
folder = Path(__file__).resolve().parent

required_files = [
    "data/ems_jan_2025.csv",
    "import_data.py",
    "run_sql.py",
    "sql/01_data_exploration.sql",
    "sql/02_data_cleaning.sql",
    "sql/03_response_analysis.sql",
    "sql/04_feature_engineering.sql",
    "05_statistical_analysis.py",
    "06_predictive_modeling.py",
    "07_visualizations.py",
    "dashboard.py",
    "requirements.txt",
    "README.md"
]

print("Project File Verification:")

for filename in required_files:
    if (folder / filename).is_file():
        print(f"OK: {filename}")
    else:
        print(f"MISSING: {filename}")


# Check Database Tables
database_file = folder / "ems_project.duckdb"

if database_file.exists():
    con = duckdb.connect(str(database_file), read_only=True)

    existing_tables = [
        row[0] for row in con.execute("SHOW TABLES").fetchall()
    ]

    print("\nDatabase Table Verification:")

    for table in ["ems_raw", "ems_clean", "ems_features"]:
        if table in existing_tables:
            count = con.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count:,} records")
        else:
            print(f"MISSING: {table}")

    con.close()
else:
    print("\nDatabase file not found")
