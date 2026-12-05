
from pathlib import Path

import pandas as pd

from db import get_engine


TABLES = [
    "dim_customer",
    "dim_product",
    "dim_seller",
    "dim_date",
    "fact_sales",
    "fact_payments"
]


def main():
    output_dir = Path("data/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    engine = get_engine()

    try:
        print("\n" + "=" * 60)
        print("EXPORTING DATA WAREHOUSE TABLES")
        print("=" * 60)

        for table in TABLES:
            query = f"SELECT * FROM warehouse.{table}"

            df = pd.read_sql(query, engine)

            output_path = output_dir / f"{table}.csv"

            df.to_csv(output_path, index=False)

            print(
                f"{table}: {len(df):,} rows exported"
            )

        print("\nPOWER BI EXPORT COMPLETED")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
