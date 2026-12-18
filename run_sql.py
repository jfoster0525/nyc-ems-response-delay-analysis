###                                        ###
###          EXECUTES SQL FILES            ###
###                                        ###

# Locates project files
from pathlib import Path
import duckdb

folder = Path(__file__).resolve().parent

# Connect to existing database
con = duckdb.connect(str(folder / "ems_project.duckdb"))

# Select SQL file
sql_file = folder / "sql" / "04_feature_engineering.sql"

# Read SQL file and remove full-line comments
sql = "\n".join(
    line for line in sql_file.read_text().splitlines()
    if not line.strip().startswith("--")
)

# Execute each SQL statement separately
for query in sql.split(";"):
    query = query.strip()

    if query:
        print("\nQuery:")
        print(query)

        result = con.execute(query)

        if result.description is not None:
            print(result.df())

con.close()