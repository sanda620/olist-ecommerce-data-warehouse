
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from config import RAW_DATA_PATH
from db import get_engine


FILES = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "category_translation": "product_category_name_translation.csv"
}


def load_staging():
    data_directory = Path(RAW_DATA_PATH)

    # Check that all source files exist before loading.
    missing_files = [
        filename
        for filename in FILES.values()
        if not (data_directory / filename).is_file()
    ]

    if missing_files:
        raise FileNotFoundError(
            f"Missing source files: {missing_files}"
        )

    engine = get_engine()

    try:
        print("\n" + "=" * 60)
        print("STARTING STAGING DATA LOAD")
        print("=" * 60)

        # Ensure the staging schema exists.
        with engine.begin() as connection:
            connection.execute(
                text("CREATE SCHEMA IF NOT EXISTS staging")
            )

        total_rows = 0

        for table_name, filename in FILES.items():
            file_path = data_directory / filename

            print(f"\nLoading: {table_name}")

            df = pd.read_csv(file_path)

            df.to_sql(
                name=table_name,
                con=engine,
                schema="staging",
                if_exists="replace",
                index=False,
                chunksize=1000
            )

            row_count = len(df)
            total_rows += row_count

            print(f"Successfully loaded {row_count:,} rows")

        print("\n" + "=" * 60)
        print("STAGING LOAD COMPLETED")
        print(f"Tables loaded: {len(FILES)}")
        print(f"Total rows loaded: {total_rows:,}")
        print("=" * 60)

    finally:
        engine.dispose()


if __name__ == "__main__":
    load_staging()
