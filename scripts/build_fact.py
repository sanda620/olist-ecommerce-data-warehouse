
from pathlib import Path

from db import get_engine


SQL_FILES = [
    "create_fact_sales.sql",
    "create_fact_payments.sql"
]


def main():
    engine = get_engine()

    try:
        print("\n" + "=" * 60)
        print("STARTING FACT TABLE BUILD")
        print("=" * 60)

        for file_name in SQL_FILES:
            sql_path = Path("sql") / file_name

            if not sql_path.is_file():
                raise FileNotFoundError(
                    f"SQL file not found: {sql_path}"
                )

            print(f"\nBuilding: {file_name}")

            sql = sql_path.read_text()

            with engine.begin() as connection:
                connection.exec_driver_sql(sql)

            print(f"Successfully built: {file_name}")

        with engine.connect() as connection:
            for table_name in ["fact_sales", "fact_payments"]:
                result = connection.exec_driver_sql(
                    f"SELECT COUNT(*) FROM warehouse.{table_name}"
                )

                print(
                    f"{table_name}: {result.scalar_one():,} rows"
                )

        print("\n" + "=" * 60)
        print("FACT TABLE BUILD COMPLETED")
        print("=" * 60)

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
