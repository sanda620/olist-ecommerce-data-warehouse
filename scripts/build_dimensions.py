
from pathlib import Path

from sqlalchemy import text

from db import get_engine


SQL_FILES = [
    "create_dim_customer.sql",
    "create_dim_product.sql",
    "create_dim_date.sql",
    "create_dim_seller.sql",
    "create_payment_summary.sql"
]


def run_sql(engine, file_path):
    sql_path = Path("sql") / file_path

    if not sql_path.is_file():
        raise FileNotFoundError(f"SQL file not found: {sql_path}")

    sql = sql_path.read_text()

    print(f"\nBuilding: {file_path}")

    with engine.begin() as connection:
        connection.exec_driver_sql(sql)

    print(f"Successfully built: {file_path}")


def main():
    engine = get_engine()

    try:
        print("\n" + "=" * 60)
        print("STARTING DIMENSION BUILD")
        print("=" * 60)

        # Ensure the warehouse schema exists.
        with engine.begin() as connection:
            connection.execute(
                text("CREATE SCHEMA IF NOT EXISTS warehouse")
            )
        # Remove fact tables before rebuilding referenced dimensions.
        with engine.begin() as connection:
            connection.execute(
                text("DROP TABLE IF EXISTS warehouse.fact_sales")
            )
            connection.execute(
                text("DROP TABLE IF EXISTS warehouse.fact_payments")
            )

        for file_name in SQL_FILES:
            run_sql(engine, file_name)

        print("\n" + "=" * 60)
        print("DIMENSION BUILD COMPLETED")
        print(f"SQL scripts executed: {len(SQL_FILES)}")
        print("=" * 60)

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
