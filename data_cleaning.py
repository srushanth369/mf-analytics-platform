import os
import pandas as pd
import numpy as np

RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)


def strip_text_cols(df: pd.DataFrame) -> pd.DataFrame:
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()
    return df


# 1. Fund Master
fund = pd.read_csv(os.path.join(RAW_DIR, "01_fund_master.csv"))
fund = strip_text_cols(fund)
fund["launch_date"] = pd.to_datetime(fund["launch_date"], errors="coerce")
fund = fund.drop_duplicates(subset=["amfi_code"])
fund.to_csv(os.path.join(PROCESSED_DIR, "01_fund_master_clean.csv"), index=False)
print(f"01_fund_master_clean.csv -> {len(fund)} rows")

# 2. NAV History (parse dates, sort, forward-fill holidays/weekends, deduplicate, validate NAV > 0)
nav = pd.read_csv(os.path.join(RAW_DIR, "02_nav_history.csv"))
nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
nav = nav.dropna(subset=["date"]).sort_values(["amfi_code", "date"])
nav = nav.drop_duplicates(subset=["amfi_code", "date"])

# Reindex to calendar days per scheme to forward-fill weekends/holidays
nav_filled = (
    nav.set_index("date")
    .groupby("amfi_code")["nav"]
    .resample("D")
    .ffill()
    .reset_index()
)
nav_filled = nav_filled[nav_filled["nav"] > 0].copy()
nav_filled["daily_return_pct"] = (
    nav_filled.groupby("amfi_code")["nav"].pct_change() * 100
).round(4)
nav_filled["date"] = nav_filled["date"].dt.strftime("%Y-%m-%d")
nav_filled.to_csv(os.path.join(PROCESSED_DIR, "02_nav_history_clean.csv"), index=False)
print(f"02_nav_history_clean.csv -> {len(nav_filled)} rows (from {len(nav)} raw)")

# 3. AUM by Fund House
aum = pd.read_csv(os.path.join(RAW_DIR, "03_aum_by_fund_house.csv"))
aum = strip_text_cols(aum)
aum["date"] = pd.to_datetime(aum["date"], errors="coerce").dt.strftime("%Y-%m-%d")
aum = aum.drop_duplicates(subset=["date", "fund_house"])
aum.to_csv(os.path.join(PROCESSED_DIR, "03_aum_by_fund_house_clean.csv"), index=False)
print(f"03_aum_by_fund_house_clean.csv -> {len(aum)} rows")

# 4. Monthly SIP Inflows
sip = pd.read_csv(os.path.join(RAW_DIR, "04_monthly_sip_inflows.csv"))
sip = strip_text_cols(sip).drop_duplicates(subset=["month"])
sip.to_csv(os.path.join(PROCESSED_DIR, "04_monthly_sip_inflows_clean.csv"), index=False)
print(f"04_monthly_sip_inflows_clean.csv -> {len(sip)} rows")

# 5. Category Inflows
cat = pd.read_csv(os.path.join(RAW_DIR, "05_category_inflows.csv"))
cat = strip_text_cols(cat).drop_duplicates(subset=["month", "category"])
cat.to_csv(os.path.join(PROCESSED_DIR, "05_category_inflows_clean.csv"), index=False)
print(f"05_category_inflows_clean.csv -> {len(cat)} rows")

# 6. Industry Folio Count
folio = pd.read_csv(os.path.join(RAW_DIR, "06_industry_folio_count.csv"))
folio = strip_text_cols(folio).drop_duplicates(subset=["month"])
folio.to_csv(os.path.join(PROCESSED_DIR, "06_industry_folio_count_clean.csv"), index=False)
print(f"06_industry_folio_count_clean.csv -> {len(folio)} rows")

# 7. Scheme Performance (numeric validation, anomaly flags, expense_ratio 0.1%-2.5%)
perf = pd.read_csv(os.path.join(RAW_DIR, "07_scheme_performance.csv"))
perf = strip_text_cols(perf)
for col in ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "sharpe_ratio", "expense_ratio_pct"]:
    perf[col] = pd.to_numeric(perf[col], errors="coerce")
perf["negative_sharpe_flag"] = perf["sharpe_ratio"] < 0
perf["expense_ratio_valid"] = perf["expense_ratio_pct"].between(0.1, 2.5)
perf["return_anomaly_flag"] = (perf["return_1yr_pct"].abs() > 50) | (perf["return_3yr_pct"].abs() > 40)
perf.to_csv(os.path.join(PROCESSED_DIR, "07_scheme_performance_clean.csv"), index=False)
print(f"07_scheme_performance_clean.csv -> {len(perf)} rows")

# 8. Investor Transactions (standardize type, amount > 0, date format, KYC enum)
txn = pd.read_csv(os.path.join(RAW_DIR, "08_investor_transactions.csv"))
txn = strip_text_cols(txn)
txn["transaction_date"] = pd.to_datetime(txn["transaction_date"], errors="coerce")
txn = txn.dropna(subset=["transaction_date"])
txn["transaction_type"] = txn["transaction_type"].str.upper().map({
    "SIP": "SIP",
    "LUMPSUM": "Lumpsum",
    "LUMP SUM": "Lumpsum",
    "REDEMPTION": "Redemption",
})
txn = txn[txn["transaction_type"].notna() & (txn["amount_inr"] > 0)]
txn["kyc_status"] = txn["kyc_status"].str.title()
txn = txn[txn["kyc_status"].isin(["Verified", "Pending", "Rejected"])]
txn["transaction_date"] = txn["transaction_date"].dt.strftime("%Y-%m-%d")
txn.to_csv(os.path.join(PROCESSED_DIR, "08_investor_transactions_clean.csv"), index=False)
print(f"08_investor_transactions_clean.csv -> {len(txn)} rows")

# 9. Portfolio Holdings
hold = pd.read_csv(os.path.join(RAW_DIR, "09_portfolio_holdings.csv"))
hold = strip_text_cols(hold)
hold["portfolio_date"] = pd.to_datetime(hold["portfolio_date"], errors="coerce").dt.strftime("%Y-%m-%d")
hold = hold.drop_duplicates()
hold.to_csv(os.path.join(PROCESSED_DIR, "09_portfolio_holdings_clean.csv"), index=False)
print(f"09_portfolio_holdings_clean.csv -> {len(hold)} rows")

# 10. Benchmark Indices
bench = pd.read_csv(os.path.join(RAW_DIR, "10_benchmark_indices.csv"))
bench = strip_text_cols(bench)
bench["date"] = pd.to_datetime(bench["date"], errors="coerce").dt.strftime("%Y-%m-%d")
bench = bench.drop_duplicates(subset=["date", "index_name"])
bench.to_csv(os.path.join(PROCESSED_DIR, "10_benchmark_indices_clean.csv"), index=False)
print(f"10_benchmark_indices_clean.csv -> {len(bench)} rows")

print("\nAll 10 cleaned datasets saved to data/processed/!")
