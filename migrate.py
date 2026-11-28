from getpass import getpass
from pathlib import Path

from sqlalchemy import (
    create_engine,
    MetaData,
    select,
    insert,
    text,
    func
)
from sqlalchemy.engine import URL

# 1. SQLite database path
sqlite_path = Path(__file__).parent / "instance" / "foodshare.db"

if not sqlite_path.exists():
    raise FileNotFoundError(f"Database not found: {sqlite_path}")

sqlite_engine = create_engine(
    URL.create("sqlite", database=str(sqlite_path))
)

# 2. MySQL connection
password = getpass("Enter MySQL root password: ")

admin_url = URL.create(
    "mysql+pymysql",
    username="root",
    password=password,
    host="localhost",
    port=3306
)

admin_engine = create_engine(admin_url)

target_database = "foodshare_migrated"

# 3. Create database if it does not exist
with admin_engine.begin() as conn:
    conn.execute(text(
        f"CREATE DATABASE IF NOT EXISTS `{target_database}` "
        "CHARACTER SET utf8mb4 "
        "COLLATE utf8mb4_unicode_ci"
    ))

# 4. Connect to MySQL database
mysql_url = URL.create(
    "mysql+pymysql",
    username="root",
    password=password,
    host="localhost",
    port=3306,
    database=target_database
)

mysql_engine = create_engine(mysql_url)

# 5. Read SQLite tables
sqlite_metadata = MetaData()
sqlite_metadata.reflect(bind=sqlite_engine)

tables = sqlite_metadata.sorted_tables

if not tables:
    raise RuntimeError("No tables found in SQLite.")

print("\nSQLite tables found:")

for table in tables:
    print("-", table.name)

# 6. Create any missing MySQL tables
sqlite_metadata.create_all(mysql_engine)

# Reflect the actual MySQL tables
mysql_metadata = MetaData()
mysql_metadata.reflect(bind=mysql_engine)

print("\nMySQL tables are ready.")

# 7. Copy records into empty MySQL tables
migration_counts = {}

try:
    with sqlite_engine.connect() as source:
        with mysql_engine.begin() as target:

            # Temporarily disable foreign key checks
            target.execute(text("SET FOREIGN_KEY_CHECKS = 0"))

            try:
                for source_table in tables:

                    table_name = source_table.name
                    target_table = mysql_metadata.tables[table_name]

                    print(f"\nChecking table: {table_name}")

                    # Check existing MySQL records
                    existing_count = target.execute(
                        select(func.count()).select_from(target_table)
                    ).scalar_one()

                    if existing_count > 0:
                        print(
                            f"Skipped {table_name}: "
                            f"{existing_count} records already exist."
                        )
                        migration_counts[table_name] = existing_count
                        continue

                    # Read SQLite records
                    result = source.execute(select(source_table))

                    copied = 0

                    while True:
                        rows = result.fetchmany(500)

                        if not rows:
                            break

                        records = [
                            dict(row._mapping)
                            for row in rows
                        ]

                        target.execute(
                            insert(target_table),
                            records
                        )

                        copied += len(records)

                    migration_counts[table_name] = copied

                    print(
                        f"{table_name}: {copied} records copied."
                    )

            finally:
                target.execute(text("SET FOREIGN_KEY_CHECKS = 1"))

    # 8. Verify migration
    print("\n========== MIGRATION REPORT ==========")

    total_records = 0

    with mysql_engine.connect() as conn:

        for table in tables:
            target_table = mysql_metadata.tables[table.name]

            mysql_count = conn.execute(
                select(func.count()).select_from(target_table)
            ).scalar_one()

            sqlite_count = source_count = sqlite_engine.connect().execute(
                select(func.count()).select_from(table)
            ).scalar_one()

            print(
                f"{table.name}: "
                f"SQLite = {sqlite_count}, "
                f"MySQL = {mysql_count}"
            )

            total_records += mysql_count

            if sqlite_count != mysql_count:
                print("WARNING: Count mismatch!")

    print("\nTotal MySQL records:", total_records)
    print("Migration verification completed.")

finally:
    sqlite_engine.dispose()
    mysql_engine.dispose()
    admin_engine.dispose()