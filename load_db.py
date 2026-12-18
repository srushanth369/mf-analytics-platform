import os
import pandas as pd
from sqlalchemy import create_engine, text

os.makedirs("data/db", exist_ok=True)
DB_PATH = "bluestock_mf.db"
engine = create_engine(f"sqlite:///{DB_PATH}")

# Execute schema.sql first
with open(os.path.join("sql", "schema.sql"), "r", encoding="utf-8") as f:
    schema_sql = f.read()

with engine.begin() as conn:
    for stmt in schema_sql.split(";"):
        if stmt.strip():
            conn.execute(text(stmt))

# Build dim_date from nav_history + transactions date span
nav_df = pd.read_csv("data/processed/02_nav_history_clean.csv")
dates = pd.date_range(nav_df["date"].min(), nav_df["date"].max(), freq="D")
dim_date = pd.DataFrame({
    "date": dates.strftime("%Y-%m-%d"),
    "year": dates.year,
    "quarter": dates.quarter,
    "month": dates.month,
    "month_name": dates.strftime("%B"),
    "day_of_week": dates.strftime("%A"),
    "is_weekday": (dates.dayofweek < 5).astype(int),
})
dim_date.to_sql("dim_date", engine, if_exists="replace", index=False)

table_map = {
    "dim_fund": "data/processed/01_fund_master_clean.csv",
    "fact_nav": "data/processed/02_nav_history_clean.csv",
    "fact_aum": "data/processed/03_aum_by_fund_house_clean.csv",
    "fact_sip_industry": "data/processed/04_monthly_sip_inflows_clean.csv",
    "fact_category_inflows": "data/processed/05_category_inflows_clean.csv",
    "fact_folios": "data/processed/06_industry_folio_count_clean.csv",
    "fact_performance": "data/processed/07_scheme_performance_clean.csv",
    "fact_transactions": "data/processed/08_investor_transactions_clean.csv",
    "fact_holdings": "data/processed/09_portfolio_holdings_clean.csv",
    "fact_benchmark": "data/processed/10_benchmark_indices_clean.csv",
}

print("\n=== Row Count Verification ===")
for table_name, csv_path in table_map.items():
    df = pd.read_csv(csv_path)
    df.to_sql(table_name, engine, if_exists="replace", index=False)
    with engine.connect() as conn:
        db_rows = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
    match = "OK" if len(df) == db_rows else "MISMATCH"
    print(f"{table_name:<22} CSV: {len(df):>6} | DB: {db_rows:>6} | {match}")

print(f"\nDatabase loaded: {DB_PATH}")

