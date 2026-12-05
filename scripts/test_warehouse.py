
from sqlalchemy import text

from db import get_engine


EXPECTED_COUNTS = {
    "dim_customer": 99441,
    "dim_product": 32951,
    "dim_seller": 3095,
    "dim_date": 774,
    "payment_summary": 99440,
    "fact_sales": 110197,
    "fact_payments": 103886,
}


TESTS = [
    (
        "Duplicate customer keys",
        """
        SELECT COUNT(*) FROM (
            SELECT customer_id
            FROM warehouse.dim_customer
            GROUP BY customer_id
            HAVING COUNT(*) > 1
        ) duplicates
        """,
        0
    ),
    (
        "Duplicate product keys",
        """
        SELECT COUNT(*) FROM (
            SELECT product_id
            FROM warehouse.dim_product
            GROUP BY product_id
            HAVING COUNT(*) > 1
        ) duplicates
        """,
        0
    ),
    (
        "Duplicate seller keys",
        """
        SELECT COUNT(*) FROM (
            SELECT seller_id
            FROM warehouse.dim_seller
            GROUP BY seller_id
            HAVING COUNT(*) > 1
        ) duplicates
        """,
        0
    ),
    (
        "Duplicate date keys",
        """
        SELECT COUNT(*) FROM (
            SELECT date_key
            FROM warehouse.dim_date
            GROUP BY date_key
            HAVING COUNT(*) > 1
        ) duplicates
        """,
        0
    ),
    (
        "Duplicate sales composite keys",
        """
        SELECT COUNT(*) FROM (
            SELECT order_id, order_item_id
            FROM warehouse.fact_sales
            GROUP BY order_id, order_item_id
            HAVING COUNT(*) > 1
        ) duplicates
        """,
        0
    ),
    (
        "Duplicate payment composite keys",
        """
        SELECT COUNT(*) FROM (
            SELECT order_id, payment_sequential
            FROM warehouse.fact_payments
            GROUP BY order_id, payment_sequential
            HAVING COUNT(*) > 1
        ) duplicates
        """,
        0
    ),
    (
        "Missing customer references",
        """
        SELECT COUNT(*)
        FROM warehouse.fact_sales f
        LEFT JOIN warehouse.dim_customer d
            ON f.customer_id = d.customer_id
        WHERE d.customer_id IS NULL
        """,
        0
    ),
    (
        "Missing product references",
        """
        SELECT COUNT(*)
        FROM warehouse.fact_sales f
        LEFT JOIN warehouse.dim_product d
            ON f.product_id = d.product_id
        WHERE d.product_id IS NULL
        """,
        0
    ),
    (
        "Missing seller references",
        """
        SELECT COUNT(*)
        FROM warehouse.fact_sales f
        LEFT JOIN warehouse.dim_seller d
            ON f.seller_id = d.seller_id
        WHERE d.seller_id IS NULL
        """,
        0
    ),
    (
        "Missing payment summary order keys",
        """
        SELECT COUNT(*)
        FROM warehouse.payment_summary
        WHERE order_id IS NULL
        """,
        0
    ),
    (
        "Payment summary reconciliation",
        """
        
        SELECT ROUND(
           (
                COALESCE(
                   (SELECT SUM(payment_value)
                   FROM warehouse.fact_payments), 0
                )
                -
                COALESCE(
                    (SELECT SUM(total_payment_value)
                    FROM warehouse.payment_summary), 0
                )
            )::NUMERIC,
            2
        )

        """,
        0
    ),
]


def main():
    engine = get_engine()

    passed = 0
    failed = 0

    try:
        print("\n" + "=" * 65)
        print("WAREHOUSE AUTOMATED TESTS")
        print("=" * 65)

        with engine.connect() as connection:

            print("\n--- ROW COUNT VALIDATION ---")

            for table, expected in EXPECTED_COUNTS.items():
                actual = connection.execute(
                    text(
                        f"SELECT COUNT(*) FROM warehouse.{table}"
                    )
                ).scalar_one()

                if actual == expected:
                    print(f"PASS: {table} ({actual:,} rows)")
                    passed += 1
                else:
                    print(
                        f"FAIL: {table} "
                        f"(expected {expected:,}, got {actual:,})"
                    )
                    failed += 1

            print("\n--- DATA INTEGRITY TESTS ---")

            for name, query, expected in TESTS:
                actual = connection.execute(
                    text(query)
                ).scalar_one()

                if actual == expected:
                    print(f"PASS: {name}")
                    passed += 1
                else:
                    print(
                        f"FAIL: {name} "
                        f"(expected {expected}, got {actual})"
                    )
                    failed += 1

        print("\n" + "=" * 65)
        print("WAREHOUSE TEST SUMMARY")
        print("=" * 65)
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Total:  {passed + failed}")

        if failed:
            raise SystemExit(1)

        print("\nALL WAREHOUSE TESTS PASSED")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
