
import argparse
import subprocess
import sys
import time


def run(step, command):
    print(f"\n{'=' * 60}")
    print(f"RUNNING: {step}")
    print("=" * 60)

    start = time.time()

    try:
        subprocess.run(command, check=True)

    except subprocess.CalledProcessError as error:
        print(f"\nFAILED: {step}")
        print(f"Exit code: {error.returncode}")
        raise SystemExit(error.returncode)

    elapsed = round(time.time() - start, 2)

    print(f"\nCOMPLETED: {step} ({elapsed} seconds)")


def main():
    parser = argparse.ArgumentParser(
        description="Olist E-Commerce ETL Pipeline"
    )

    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Run data quality validation without loading the database"
    )

    args = parser.parse_args()

    python = sys.executable

    # Step 1: Validate source data
    run(
        "DATA QUALITY VALIDATION",
        [python, "scripts/validate_data.py"]
    )

    if args.validate_only:
        print("\nVALIDATION-ONLY RUN COMPLETED")
        return

    # Step 2: Load staging tables
    run(
        "STAGING LOAD",
        [python, "scripts/load_staging.py"]
    )

    # Step 3: Build dimensions
    run(
        "DIMENSIONS BUILD",
        [python, "scripts/build_dimensions.py"]
    )

    # Step 4: Build fact tables
    run(
        "FACT TABLE BUILD",
        [python, "scripts/build_fact.py"]
    )

    # Step 5: Apply database constraints and indexes
    run(
        "DATABASE CONSTRAINTS AND INDEXES",
        [python, "scripts/apply_constraints.py"]
    )

    # Step 6: Export Power BI data
    run(
        "EXPORT TO POWER BI",
        [python, "scripts/export_powerbi.py"]
    )

    print("\n" + "=" * 60)
    print("ETL PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    main()
