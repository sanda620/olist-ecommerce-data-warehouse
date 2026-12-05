# Olist E-Commerce Data Warehouse

An end-to-end data engineering project that transforms raw Brazilian e-commerce data into a structured PostgreSQL data warehouse using Python, SQL, and an automated ETL pipeline. The project includes data quality validation, dimensional modeling, database constraints, and Power BI integration.

## Project Overview

This project uses the public Olist Brazilian E-Commerce dataset, which contains more than 100,000 orders from 2016–2018.

The objective is to build a structured data warehouse that supports reliable analysis of sales, customers, products, sellers, and payment transactions.

### Key Highlights

- 9 raw datasets containing 1.55 million+ records
- Automated Python ETL pipeline
- PostgreSQL staging and warehouse schemas
- 4 dimension tables and 2 fact tables
- Data quality validation before database loading
- Primary keys, foreign keys, and performance indexes
- Automated CSV exports for Power BI

## Architecture
```mermaid
flowchart TD
    A["9 Raw Olist CSV Datasets"] --> B["Python Data Quality Validation"]
    B -->|Validation passes| C["PostgreSQL Staging Schema"]
    B --> R["Data Quality Reports"]

    C --> D["Build Dimension Tables"]
    C --> E["Build Fact Tables"]

    D --> D1["dim_customer"]
    D --> D2["dim_product"]
    D --> D3["dim_seller"]
    D --> D4["dim_date"]
    D --> D5["payment_summary"]

    E --> F1["fact_sales"]
    E --> F2["fact_payments"]

    D1 --> G["Apply Constraints and Indexes"]
    D2 --> G
    D3 --> G
    D4 --> G
    F1 --> G
    F2 --> G

    D5 --> H["PostgreSQL Warehouse"]
    G --> H

    H --> I["Export 6 Warehouse Tables"]
    I --> J["Power BI Analytics"]
```

## Technology Stack

| Category | Technology |
|---|---|
| Programming | Python |
| Data Processing | Pandas |
| Database | PostgreSQL 16 |
| SQL Connectivity | SQLAlchemy, psycopg2 |
| Configuration | python-dotenv |
| Data Modeling | Dimensional Modeling |
| Visualization | Power BI |
| Version Control | Git, GitHub |

## Dataset Overview

The project processes 9 source CSV datasets.

| Dataset | Records |
|---|---:|
| Customers | 99,441 |
| Orders | 99,441 |
| Order Items | 112,650 |
| Payments | 103,886 |
| Products | 32,951 |
| Sellers | 3,095 |
| Reviews | 99,224 |
| Geolocation | 1,000,163 |
| Category Translation | 71 |
| **Total** | **1,550,922** |

## Data Warehouse Design

The warehouse uses separate staging and warehouse schemas.

### Entity Relationship Diagram

The following diagram represents the implemented PostgreSQL warehouse
tables, primary keys, and enforced foreign key relationships.

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_SALES : "customer_id"
    DIM_PRODUCT ||--o{ FACT_SALES : "product_id"
    DIM_SELLER ||--o{ FACT_SALES : "seller_id"

    DIM_CUSTOMER {
        string customer_id PK
        string customer_unique_id
        string customer_city
        string customer_state
    }

    DIM_PRODUCT {
        string product_id PK
        string product_category_name
        string product_category_name_english
        integer product_weight_g
        integer product_length_cm
        integer product_height_cm
        integer product_width_cm
    }

    DIM_SELLER {
        string seller_id PK
        string seller_city
        string seller_state
    }

    DIM_DATE {
        date date_key PK
        integer year
        integer quarter
        integer month
        string month_name
        integer weekday_number
        string weekday_name
    }

    FACT_SALES {
        string order_id PK
        integer order_item_id PK
        string customer_id FK
        string product_id FK
        string seller_id FK
        timestamp order_purchase_timestamp
        decimal price
        decimal freight_value
    }

    FACT_PAYMENTS {
        string order_id PK
        integer payment_sequential PK
        string payment_type
        integer payment_installments
        decimal payment_value
    }

    PAYMENT_SUMMARY {
        string order_id
        decimal total_payment_value
        integer payment_installments
    }
```

### Dimension Tables

| Table | Description | Rows |
|---|---|---:|
| `dim_customer` | Customer information and location attributes | 99,441 |
| `dim_product` | Product attributes and category information | 32,951 |
| `dim_seller` | Seller information and location attributes | 3,095 |
| `dim_date` | Calendar attributes for date-based analysis | 774 |

### Fact Tables

**1. `fact_sales`**

- Grain: One record per delivered order item.
- Composite primary key: `order_id`, `order_item_id`.
- Contains customer, product, seller, purchase timestamp, price, and freight value.
- Records: 110,197.

**2. `fact_payments`**

- Grain: One record per payment transaction.
- Composite primary key: `order_id`, `payment_sequential`.
- Contains payment type, installments, and payment value.
- Records: 103,886.

Keeping sales and payment transactions in separate fact tables avoids duplicating order-level payment values across individual order items.

### Additional Aggregate Table

`payment_summary` stores aggregated payment values and installment information at order level.

- Records: 99,440.

## Data Quality Validation

The pipeline validates source datasets before loading them into PostgreSQL.

Validation includes:

- Required column checks
- Missing and duplicate key checks
- Composite key validation
- Numeric and range validation
- Referential integrity checks
- Payment anomaly detection
- Order timestamp consistency checks

Latest validation results:

| Status | Checks |
|---|---:|
| PASS | 59 |
| INFO | 13 |
| WARNING | 6 |
| Critical failures | 0 |

Warnings are retained for investigation rather than silently modifying source records. They include repeated review IDs, unusual payment records, and missing timestamps in some delivered orders.

Generated reports:

- `reports/data_quality_report.csv`
- `reports/payment_anomaly_review.csv`

## ETL Pipeline

The complete pipeline is orchestrated by `scripts/etl_runner.py`.

| Stage | Script | Responsibility |
|---|---|---|
| 1 | `validate_data.py` | Validate source data quality |
| 2 | `load_staging.py` | Load raw CSVs into PostgreSQL staging |
| 3 | `build_dimensions.py` | Create dimension and payment summary tables |
| 4 | `build_fact.py` | Build sales and payment fact tables |
| 5 | `apply_constraints.py` | Apply primary keys, foreign keys, and indexes |
| 6 | `export_powerbi.py` | Export warehouse tables for Power BI |

Run validation without loading the database:

```bash
python3 scripts/etl_runner.py --validate-only
```

Run the complete pipeline:

```bash
python3 scripts/etl_runner.py
```

## Power BI Integration

The pipeline exports six warehouse tables into `data/processed/`:

- `dim_customer.csv`
- `dim_product.csv`
- `dim_seller.csv`
- `dim_date.csv`
- `fact_sales.csv`
- `fact_payments.csv`

These CSV files can be imported into Power BI for interactive reporting and analysis.

The repository also contains the Power BI report and dashboard assets in the `dashboards/` directory.

## Project Structure

```text
olist-ecommerce-data-warehouse/
│
├── data/
│   ├── raw/                  # Original Olist datasets
│   └── processed/            # Warehouse CSV exports
│
├── dashboards/               # Power BI report and images
│
├── notebooks/                # Data exploration
│
├── reports/                  # Generated validation reports
│
├── scripts/
│   ├── validate_data.py
│   ├── load_staging.py
│   ├── build_dimensions.py
│   ├── build_fact.py
│   ├── apply_constraints.py
│   ├── export_powerbi.py
│   ├── etl_runner.py
│   ├── config.py
│   └── db.py
│
├── sql/
│   ├── create_dim_customer.sql
│   ├── create_dim_product.sql
│   ├── create_dim_seller.sql
│   ├── create_dim_date.sql
│   ├── create_payment_summary.sql
│   ├── create_fact_sales.sql
│   ├── create_fact_payments.sql
│   └── add_constraints_indexes.sql
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/sanda620/olist-ecommerce-data-warehouse.git

cd olist-ecommerce-data-warehouse
```

### 2. Create a virtual environment

```bash
python3 -m venv venv

source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database named `olist_dw` if it does not already exist.

```bash
createdb olist_dw
```

Copy the environment template:

```bash
cp .env.example .env
```

Update `.env` with your local PostgreSQL credentials:

```text
DB_HOST=localhost
DB_NAME=olist_dw
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
DB_PORT=5432
```

### 5. Run the ETL pipeline

```bash
python3 scripts/etl_runner.py
```

The pipeline validates the raw data, loads staging tables, builds warehouse tables, applies constraints and indexes, and exports the data for Power BI.

## Key Skills Demonstrated

- Python-based ETL development
- PostgreSQL database management
- SQL transformations and data modeling
- Staging and warehouse layer design
- Data quality validation
- Fact and dimension table development
- Primary and foreign key constraints
- Database indexing
- Automated pipeline orchestration
- Power BI data integration
- Git and GitHub version control

## Future Improvements

- Implement incremental ETL processing.
- Add automated pipeline testing.
- Introduce logging and failure recovery.
- Improve warehouse date relationships.
- Explore cloud-based data engineering services.

