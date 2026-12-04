
from pathlib import Path
import pandas as pd

RAW = Path("data/raw")
REPORT_DIR = Path("reports")
REPORT_DIR.mkdir(exist_ok=True)

results = []
frames = {}


def record(dataset, check, status, affected, details):
    results.append({
        "dataset": dataset,
        "check": check,
        "status": status,
        "affected_records": int(affected),
        "details": details
    })


def load_dataset(filename, required_columns, keep=False):
    path = RAW / filename

    if not path.exists():
        record(filename, "File exists", "FAIL", 1, "Source file not found")
        return None

    df = pd.read_csv(path)

    missing_columns = sorted(set(required_columns) - set(df.columns))

    if missing_columns:
        record(
            filename,
            "Required columns",
            "FAIL",
            len(missing_columns),
            f"Missing columns: {missing_columns}"
        )
        return None

    record(
        filename,
        "Required columns",
        "PASS",
        0,
        "All required columns exist"
    )

    if keep:
        frames[filename] = df

    return df


def check_required_keys(df, filename, keys):
    count = int(df[keys].isna().any(axis=1).sum())

    record(
        filename,
        "Required key completeness",
        "FAIL" if count else "PASS",
        count,
        f"Key columns: {keys}"
    )


def check_duplicates(df, filename, keys):
    count = int(df.duplicated(subset=keys).sum())

    record(
        filename,
        f"Duplicate key check: {keys}",
        "FAIL" if count else "PASS",
        count,
        f"Duplicate combinations: {count}"
    )


def check_numeric_column(
    df,
    filename,
    column,
    required=False,
    minimum=None,
    maximum=None,
    integer=False
):
    raw = df[column]
    values = pd.to_numeric(raw, errors="coerce")

    missing = raw.isna()
    invalid_text = raw.notna() & values.isna()

    record(
        filename,
        f"Missing numeric values: {column}",
        "FAIL" if required and missing.sum() else (
            "INFO" if missing.sum() else "PASS"
        ),
        missing.sum(),
        "Required numeric values are missing"
        if required else "Optional numeric values are missing"
    )

    record(
        filename,
        f"Nonnumeric values: {column}",
        "FAIL" if invalid_text.sum() else "PASS",
        invalid_text.sum(),
        "Values could not be converted to numbers"
    )

    valid = values.notna()

    if minimum is not None:
        invalid_min = valid & (values < minimum)
    else:
        invalid_min = pd.Series(False, index=df.index)

    if maximum is not None:
        invalid_max = valid & (values > maximum)
    else:
        invalid_max = pd.Series(False, index=df.index)

    invalid_range = invalid_min | invalid_max

    record(
        filename,
        f"Numeric range: {column}",
        "FAIL" if invalid_range.sum() else "PASS",
        invalid_range.sum(),
        f"Minimum: {minimum}, Maximum: {maximum}"
    )

    if integer:
        non_integer = valid & (values % 1 != 0)

        record(
            filename,
            f"Integer validity: {column}",
            "FAIL" if non_integer.sum() else "PASS",
            non_integer.sum(),
            "Values must be whole numbers"
        )

    return values


# Expected source structure and key definitions

specs = {
    "olist_customers_dataset.csv": {
        "columns": [
            "customer_id", "customer_unique_id",
            "customer_zip_code_prefix", "customer_city",
            "customer_state"
        ],
        "keys": ["customer_id"]
    },
    "olist_orders_dataset.csv": {
        "columns": [
            "order_id", "customer_id", "order_status",
            "order_purchase_timestamp", "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date"
        ],
        "keys": ["order_id"]
    },
    "olist_order_items_dataset.csv": {
        "columns": [
            "order_id", "order_item_id", "product_id",
            "seller_id", "shipping_limit_date", "price",
            "freight_value"
        ],
        "keys": ["order_id", "order_item_id"]
    },
    "olist_order_payments_dataset.csv": {
        "columns": [
            "order_id", "payment_sequential", "payment_type",
            "payment_installments", "payment_value"
        ],
        "keys": ["order_id", "payment_sequential"]
    },
    "olist_order_reviews_dataset.csv": {
        "columns": [
            "review_id", "order_id", "review_score",
            "review_comment_title", "review_comment_message",
            "review_creation_date", "review_answer_timestamp"
        ],
        "keys": ["review_id", "order_id"]
    },
    "olist_products_dataset.csv": {
        "columns": [
            "product_id", "product_category_name",
            "product_name_lenght", "product_description_lenght",
            "product_photos_qty", "product_weight_g",
            "product_length_cm", "product_height_cm",
            "product_width_cm"
        ],
        "keys": ["product_id"]
    },
    "olist_sellers_dataset.csv": {
        "columns": [
            "seller_id", "seller_zip_code_prefix",
            "seller_city", "seller_state"
        ],
        "keys": ["seller_id"]
    },
    "olist_geolocation_dataset.csv": {
        "columns": [
            "geolocation_zip_code_prefix", "geolocation_lat",
            "geolocation_lng", "geolocation_city",
            "geolocation_state"
        ],
        "keys": None
    },
    "product_category_name_translation.csv": {
        "columns": [
            "product_category_name",
            "product_category_name_english"
        ],
        "keys": ["product_category_name"]
    }
}


# 1. Load and validate source files

for filename, spec in specs.items():

    df = load_dataset(
        filename,
        spec["columns"],
        keep=filename != "olist_geolocation_dataset.csv"
    )

    if df is None:
        continue

    record(
        filename,
        "Row count",
        "INFO",
        len(df),
        "Source records inspected"
    )

    if spec["keys"]:
        check_required_keys(df, filename, spec["keys"])
        check_duplicates(df, filename, spec["keys"])

    # Review IDs are not unique by themselves.
    if filename == "olist_order_reviews_dataset.csv":
        repeated_ids = int(df["review_id"].duplicated().sum())

        record(
            filename,
            "Repeated review_id values",
            "WARNING" if repeated_ids else "PASS",
            repeated_ids,
            "Repeated review IDs are investigated separately; "
            "review_id and order_id composite key is checked"
        )


# 2. Numeric validation

items = frames.get("olist_order_items_dataset.csv")
payments = frames.get("olist_order_payments_dataset.csv")
reviews = frames.get("olist_order_reviews_dataset.csv")
products = frames.get("olist_products_dataset.csv")

if items is not None:
    for column in ["price", "freight_value"]:
        check_numeric_column(
            items, "olist_order_items_dataset.csv",
            column, required=True, minimum=0
        )

if reviews is not None:
    check_numeric_column(
        reviews, "olist_order_reviews_dataset.csv",
        "review_score", required=True, minimum=1, maximum=5,
        integer=True
    )

if products is not None:
    for column in [
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ]:
        check_numeric_column(
            products, "olist_products_dataset.csv",
            column, required=False, minimum=0
        )


# 3. Payment-specific validation

payment_anomalies = []

if payments is not None:

    payment_file = "olist_order_payments_dataset.csv"

    payment_value = check_numeric_column(
        payments, payment_file,
        "payment_value", required=True, minimum=0
    )

    installments = check_numeric_column(
        payments, payment_file,
        "payment_installments", required=True, minimum=0,
        integer=True
    )

    sequence = check_numeric_column(
        payments, payment_file,
        "payment_sequential", required=True, minimum=1,
        integer=True
    )

    # Credit-card payments with zero installments.
    zero_card = (
        payments["payment_type"].eq("credit_card")
        & installments.eq(0)
    )

    record(
        payment_file,
        "Credit-card payments with zero installments",
        "WARNING" if zero_card.sum() else "PASS",
        zero_card.sum(),
        "Review zero installment counts; source values are preserved"
    )

    # Undefined payment types.
    undefined_type = payments["payment_type"].eq("not_defined")

    record(
        payment_file,
        "Undefined payment types",
        "WARNING" if undefined_type.sum() else "PASS",
        undefined_type.sum(),
        "Payment method is unspecified in the source data"
    )

    # Unexpected payment types.
    allowed_types = {
        "credit_card",
        "boleto",
        "voucher",
        "debit_card",
        "not_defined"
    }

    unexpected_type = (
        payments["payment_type"].notna()
        & ~payments["payment_type"].isin(allowed_types)
    )

    record(
        payment_file,
        "Unexpected payment types",
        "WARNING" if unexpected_type.sum() else "PASS",
        unexpected_type.sum(),
        "Values outside the expected payment type list"
    )

    # Build a review file without modifying source records.
    for index, row in payments.iterrows():

        reasons = []

        if (
            row["payment_type"] == "credit_card"
            and pd.notna(installments.loc[index])
            and installments.loc[index] == 0
        ):
            reasons.append("Credit card has zero installments")

        if row["payment_type"] == "not_defined":
            reasons.append("Payment type is not defined")

        if reasons:
            anomaly = row.to_dict()
            anomaly["review_reason"] = "; ".join(reasons)
            payment_anomalies.append(anomaly)


# 4. Order timestamp checks

orders = frames.get("olist_orders_dataset.csv")

if orders is not None:

    delivered = orders["order_status"].eq("delivered")

    for column in [
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date"
    ]:
        count = int((delivered & orders[column].isna()).sum())

        record(
            "olist_orders_dataset.csv",
            f"Delivered orders missing {column}",
            "WARNING" if count else "PASS",
            count,
            "Investigate missing timestamps for delivered orders"
        )


# 5. Referential integrity checks

customers = frames.get("olist_customers_dataset.csv")
items = frames.get("olist_order_items_dataset.csv")
products = frames.get("olist_products_dataset.csv")
sellers = frames.get("olist_sellers_dataset.csv")


def check_reference(
    source, source_column,
    target, target_column,
    description
):
    if source is None or target is None:
        return

    valid_values = set(target[target_column].dropna())

    invalid = (
        source[source_column].notna()
        & ~source[source_column].isin(valid_values)
    )

    count = int(invalid.sum())

    record(
        "Cross-dataset",
        description,
        "FAIL" if count else "PASS",
        count,
        f"Unmatched references in {source_column}"
    )


check_reference(
    orders, "customer_id",
    customers, "customer_id",
    "Orders reference existing customers"
)

check_reference(
    items, "order_id",
    orders, "order_id",
    "Order items reference existing orders"
)

check_reference(
    items, "product_id",
    products, "product_id",
    "Order items reference existing products"
)

check_reference(
    items, "seller_id",
    sellers, "seller_id",
    "Order items reference existing sellers"
)


# 6. Export payment anomaly review file

anomaly_path = REPORT_DIR / "payment_anomaly_review.csv"

if payment_anomalies:
    pd.DataFrame(payment_anomalies).to_csv(
        anomaly_path, index=False
    )
else:
    pd.DataFrame(
        columns=list(payments.columns) + ["review_reason"]
        if payments is not None else ["review_reason"]
    ).to_csv(anomaly_path, index=False)


# 7. Generate overall validation report

report = pd.DataFrame(results)

report_path = REPORT_DIR / "data_quality_report.csv"
report.to_csv(report_path, index=False)

print("\n" + "=" * 65)
print("DATA QUALITY VALIDATION SUMMARY")
print("=" * 65)

print(report.groupby("status").size().to_string())

print("\nFailed checks:")

failed = report[report["status"] == "FAIL"]

if failed.empty:
    print("None")
else:
    print(
        failed[
            ["dataset", "check", "affected_records", "details"]
        ].to_string(index=False)
    )

print("\nWarnings:")

warnings = report[report["status"] == "WARNING"]

if warnings.empty:
    print("None")
else:
    print(
        warnings[
            ["dataset", "check", "affected_records"]
        ].to_string(index=False)
    )

print(f"\nFull report saved to: {report_path}")
print(f"Payment review file saved to: {anomaly_path}")

if not failed.empty:
    print("\nVALIDATION FAILED")
    raise SystemExit(1)

print("\nVALIDATION COMPLETED: No critical failures")
