
from pathlib import Path

from db import get_engine


def main():
    sql_path = Path("sql/add_constraints_indexes.sql")

    if not sql_path.is_file():
        raise FileNotFoundError(
            f"SQL file not found: {sql_path}"
        )

    sql = sql_path.read_text()
    engine = get_engine()

    try:
        print("\n" + "=" * 60)
        print("APPLYING DATABASE CONSTRAINTS AND INDEXES")
        print("=" * 60)

        with engine.begin() as connection:
            connection.exec_driver_sql(sql)

        print("\nConstraints and indexes created successfully")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
