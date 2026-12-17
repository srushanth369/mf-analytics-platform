import os
import pandas as pd

# Path to raw CSV files
RAW_DATA_DIR = os.path.join("data", "raw")

CSV_FILES = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]


def load_and_inspect_datasets():
    """Step 3: Load all 10 CSVs, print shape, dtypes, head, and check anomalies."""
    print("=" * 70)
    print("STEP 3: LOADING & INSPECTING ALL 10 DATASETS")
    print("=" * 70)

    datasets = {}

    for filename in CSV_FILES:
        filepath = os.path.join(RAW_DATA_DIR, filename)
        if not os.path.exists(filepath):
            print(f"[WARNING] File not found: {filepath}")
            continue

        df = pd.read_csv(filepath)
        datasets[filename] = df

        print(f"\n--- {filename} ---")
        print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
        print("\nData Types:")
        print(df.dtypes)
        print("\nFirst 5 Rows:")
        print(df.head())

        # Anomaly Checks: Missing values & Duplicates
        null_counts = df.isnull().sum()
        null_cols = null_counts[null_counts > 0]
        dup_count = df.duplicated().sum()

        print("\nAnomaly Check:")
        if len(null_cols) > 0:
            print(f"  Missing values found:\n{null_cols.to_string()}")
        else:
            print("  Missing values: None")
        print(f"  Duplicate rows: {dup_count}")

    return datasets


def explore_fund_master(fund_master):
    """Step 6: Explore unique fund houses, categories, sub-categories, risk grades, and AMFI codes."""
    print("\n" + "=" * 70)
    print("STEP 6: EXPLORING FUND MASTER (01_fund_master.csv)")
    print("=" * 70)

    # Print exact column names so you can verify schema
    print("Columns:", list(fund_master.columns))

    # Helper to safely find and print unique values even if column casing varies slightly
    for col in fund_master.columns:
        col_lower = col.lower()
        if any(k in col_lower for k in ["amc", "fund_house", "category", "sub_category", "risk"]):
            uniques = fund_master[col].dropna().unique()
            print(f"\nUnique '{col}' ({len(uniques)}):")
            for val in sorted(uniques):
                print(f"  - {val}")

    # Understand AMFI scheme code structure
    amfi_col = next((c for c in fund_master.columns if "amfi" in c.lower() or "scheme_code" in c.lower()), None)
    if amfi_col:
        codes = fund_master[amfi_col].astype(str)
        print(f"\nAMFI Code Column Identified: '{amfi_col}'")
        print(f"  Total unique AMFI codes: {codes.nunique()}")
        print(f"  Sample AMFI codes: {codes.head(5).tolist()}")
        print(f"  Code length range: {codes.str.len().min()} to {codes.str.len().max()} digits")
        print("  Note: AMFI scheme codes are unique 6-digit numeric identifiers assigned by AMFI India.")
    return amfi_col


def validate_amfi_codes(fund_master, nav_history, amfi_col_master):
    """Step 7: Confirm every AMFI code in fund_master exists in nav_history & print quality summary."""
    print("\n" + "=" * 70)
    print("STEP 7: VALIDATING AMFI CODES & DATA QUALITY SUMMARY")
    print("=" * 70)

    amfi_col_nav = next((c for c in nav_history.columns if "amfi" in c.lower() or "scheme_code" in c.lower()), None)

    if not amfi_col_master or not amfi_col_nav:
        print("[ERROR] Could not automatically locate AMFI code column in one of the tables.")
        print(f"fund_master columns: {list(fund_master.columns)}")
        print(f"nav_history columns: {list(nav_history.columns)}")
        return

    master_codes = set(fund_master[amfi_col_master].dropna().astype(str).str.strip())
    nav_codes = set(nav_history[amfi_col_nav].dropna().astype(str).str.strip())

    missing_in_nav = master_codes - nav_codes
    extra_in_nav = nav_codes - master_codes
    matched_codes = master_codes.intersection(nav_codes)

    print(f"Total unique codes in fund_master : {len(master_codes)}")
    print(f"Total unique codes in nav_history : {len(nav_codes)}")
    print(f"Matched codes (in both)           : {len(matched_codes)}")
    print(f"Codes in master MISSING in nav    : {len(missing_in_nav)}")
    if missing_in_nav:
        print(f"  -> Missing codes: {sorted(missing_in_nav)}")
    print(f"Extra codes in nav NOT in master  : {len(extra_in_nav)}")
    if extra_in_nav:
        print(f"  -> Extra codes: {sorted(extra_in_nav)}")

    # Short Data Quality Summary
    print("\n--- DATA QUALITY SUMMARY ---")
    if len(missing_in_nav) == 0:
        print("1. Referential Integrity: PASS — 100% of schemes in fund_master exist in nav_history.")
    else:
        print(f"1. Referential Integrity: WARNING — {len(missing_in_nav)} scheme(s) in fund_master have no NAV records.")

    print(f"2. NAV Volume: {len(nav_history):,} daily NAV records loaded.")
    print("3. Next Action (Day 2 ETL): Convert date columns from object/string to datetime, handle any nulls via forward-fill/imputation, and enforce primary/foreign keys in SQLite.")


if __name__ == "__main__":
    data = load_and_inspect_datasets()
    if "01_fund_master.csv" in data and "02_nav_history.csv" in data:
        amfi_col = explore_fund_master(data["01_fund_master.csv"])
        validate_amfi_codes(data["01_fund_master.csv"], data["02_nav_history.csv"], amfi_col)