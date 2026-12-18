from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import linregress

# ------------------------------------------------------------------
# STEP 0: Paths & Load Cleaned Data (Weekdays Only)
# ------------------------------------------------------------------
PROC_DIR = Path("data/processed")
REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

master = pd.read_csv(PROC_DIR / "01_fund_master_clean.csv")
nav = pd.read_csv(PROC_DIR / "02_nav_history_clean.csv", parse_dates=["date"])
bench = pd.read_csv(PROC_DIR / "10_benchmark_indices_clean.csv", parse_dates=["date"])

# Remove forward-filled Saturday/Sunday rows so volatility isn't diluted
nav = nav[nav["date"].dt.dayofweek < 5].sort_values(["amfi_code", "date"]).reset_index(drop=True)
bench = bench[bench["date"].dt.dayofweek < 5].sort_values(["index_name", "date"]).reset_index(drop=True)

# ------------------------------------------------------------------
# STEP 1: Compute Daily Returns & Validate Distribution
# ------------------------------------------------------------------
nav["daily_return"] = nav.groupby("amfi_code")["nav"].pct_change()

r_all = nav["daily_return"].dropna()
print("=== STEP 1: Daily Return Distribution (Weekdays Only) ===")
print(r_all.describe().to_string())
print(f"Outliers (|r| > 15%): {(r_all.abs() > 0.15).sum()}")

nav.to_csv(PROC_DIR / "returns_computed.csv", index=False)

plt.figure(figsize=(9, 4.5))
plt.hist(r_all * 100, bins=80, color="#1D4E89", alpha=0.8, edgecolor="white")
plt.axvline(r_all.mean() * 100, color="#D62828", linestyle="--", label=f"Mean: {r_all.mean()*100:.4f}%")
plt.title("Distribution of Daily Returns — All 40 Schemes (Weekdays Only)")
plt.xlabel("Daily Return (%)")
plt.ylabel("Frequency")
plt.legend()
plt.grid(alpha=0.25)
plt.tight_layout()
plt.savefig(REPORTS_DIR / "daily_returns_distribution.png", dpi=150)
plt.close()

# ------------------------------------------------------------------
# STEP 2: Compute 1Y, 3Y, and 5Y (or Max Available) CAGR
# ------------------------------------------------------------------
def calc_cagr(grp: pd.DataFrame, years: int):
    g = grp.sort_values("date")
    end_date, start_date = g["date"].max(), g["date"].min()
    target_start = end_date - pd.DateOffset(years=years)

    if target_start < start_date:
        actual_n = (end_date - start_date).days / 365.25
        return (g["nav"].iloc[-1] / g["nav"].iloc[0]) ** (1 / actual_n) - 1, round(actual_n, 2)

    start_row = g.loc[(g["date"] - target_start).abs().idxmin()]
    actual_n = (end_date - start_row["date"]).days / 365.25
    return (g["nav"].iloc[-1] / start_row["nav"]) ** (1 / actual_n) - 1, round(actual_n, 2)

cagr_rows = []
for code, grp in nav.groupby("amfi_code"):
    c1, _ = calc_cagr(grp, 1)
    c3, _ = calc_cagr(grp, 3)
    c5, span5 = calc_cagr(grp, 5)
    cagr_rows.append({
        "amfi_code": code,
        "cagr_1yr_pct": round(c1 * 100, 2),
        "cagr_3yr_pct": round(c3 * 100, 2),
        "cagr_5yr_or_max_pct": round(c5 * 100, 2),
        "max_span_yrs": span5,
    })

cagr_df = pd.DataFrame(cagr_rows)
cagr_df.to_csv(PROC_DIR / "cagr_report.csv", index=False)

# ------------------------------------------------------------------
# STEP 3 & 4: Sharpe Ratio, Sortino Ratio (Rf = 6.5%) & Max Drawdown
# ------------------------------------------------------------------
rf_daily = 0.065 / 252
risk_rows = []

for code, grp in nav.groupby("amfi_code"):
    g = grp.sort_values("date").copy()
    r = g["daily_return"].dropna()
    excess = r - rf_daily

    # Sharpe (total std) & Sortino (negative return days only)
    sharpe = (excess.mean() / r.std(ddof=1)) * np.sqrt(252)
    neg_r = r[r < 0]
    sortino = (excess.mean() / neg_r.std(ddof=1)) * np.sqrt(252)

    # Maximum Drawdown & worst peak-to-trough date range
    g["running_max"] = g["nav"].cummax()
    g["drawdown"] = g["nav"] / g["running_max"] - 1
    trough_idx = g["drawdown"].idxmin()
    max_dd = g.loc[trough_idx, "drawdown"]
    trough_date = g.loc[trough_idx, "date"]
    peak_val = g.loc[trough_idx, "running_max"]
    peak_date = g.loc[:trough_idx].loc[g.loc[:trough_idx, "nav"] == peak_val, "date"].iloc[0]

    risk_rows.append({
        "amfi_code": code,
        "ann_vol_pct": round(r.std(ddof=1) * np.sqrt(252) * 100, 2),
        "sharpe_ratio": round(sharpe, 4),
        "sortino_ratio": round(sortino, 4),
        "max_drawdown_pct": round(max_dd * 100, 2),
        "dd_peak_date": peak_date.strftime("%Y-%m-%d"),
        "dd_trough_date": trough_date.strftime("%Y-%m-%d"),
        "dd_duration_days": int((trough_date - peak_date).days),
    })

risk_df = pd.DataFrame(risk_rows)
risk_df[["amfi_code", "ann_vol_pct", "sharpe_ratio"]].sort_values("sharpe_ratio", ascending=False).to_csv(
    PROC_DIR / "sharpe_values.csv", index=False
)
risk_df[["amfi_code", "sortino_ratio"]].sort_values("sortino_ratio", ascending=False).to_csv(
    PROC_DIR / "sortino_values.csv", index=False
)
risk_df[["amfi_code", "max_drawdown_pct", "dd_peak_date", "dd_trough_date", "dd_duration_days"]].sort_values(
    "max_drawdown_pct", ascending=True
).to_csv(PROC_DIR / "max_drawdown.csv", index=False)

# ------------------------------------------------------------------
# STEP 5: OLS Alpha, Beta & Tracking Error vs. NIFTY100 & NIFTY50
# ------------------------------------------------------------------
bench_piv = bench.pivot(index="date", columns="index_name", values="close_value").sort_index()
bench_ret = bench_piv.pct_change().reset_index()

ab_rows = []
for code, grp in nav.groupby("amfi_code"):
    m = (
        grp[["date", "daily_return"]]
        .merge(bench_ret[["date", "NIFTY100", "NIFTY50"]], on="date", how="inner")
        .dropna()
    )
    slope, intercept, r_val, p_val, std_err = linregress(m["NIFTY100"], m["daily_return"])
    ab_rows.append({
        "amfi_code": code,
        "alpha_ann_pct": round(intercept * 252 * 100, 2),
        "beta": round(slope, 4),
        "r_squared": round(r_val ** 2, 4),
        "p_value": round(p_val, 6),
        "std_err": round(std_err, 6),
        "tracking_error_nifty100_pct": round((m["daily_return"] - m["NIFTY100"]).std(ddof=1) * np.sqrt(252) * 100, 2),
        "tracking_error_nifty50_pct": round((m["daily_return"] - m["NIFTY50"]).std(ddof=1) * np.sqrt(252) * 100, 2),
    })

ab_df = pd.DataFrame(ab_rows)
alpha_beta_out = (
    master[["amfi_code", "scheme_name", "fund_house", "sub_category", "plan"]]
    .merge(ab_df, on="amfi_code")
    .sort_values("alpha_ann_pct", ascending=False)
    .reset_index(drop=True)
)
alpha_beta_out.to_csv(PROC_DIR / "alpha_beta.csv", index=False)

# ------------------------------------------------------------------
# STEP 6 & 7: Composite Fund Scorecard (0–100)
# ------------------------------------------------------------------
scorecard = (
    master[["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan", "expense_ratio_pct"]]
    .merge(cagr_df, on="amfi_code")
    .merge(risk_df, on="amfi_code")
    .merge(ab_df, on="amfi_code")
)

scorecard["rank_3yr_cagr"] = scorecard["cagr_3yr_pct"].rank(pct=True) * 100
scorecard["rank_sharpe"] = scorecard["sharpe_ratio"].rank(pct=True) * 100
scorecard["rank_alpha"] = scorecard["alpha_ann_pct"].rank(pct=True) * 100
scorecard["rank_inv_expense"] = scorecard["expense_ratio_pct"].rank(ascending=False, pct=True) * 100
scorecard["rank_inv_maxdd"] = scorecard["max_drawdown_pct"].rank(ascending=True, pct=True) * 100

scorecard["composite_score"] = (
    0.30 * scorecard["rank_3yr_cagr"]
    + 0.25 * scorecard["rank_sharpe"]
    + 0.20 * scorecard["rank_alpha"]
    + 0.15 * scorecard["rank_inv_expense"]
    + 0.10 * scorecard["rank_inv_maxdd"]
).round(2)

scorecard = scorecard.sort_values("composite_score", ascending=False).reset_index(drop=True)
scorecard["overall_rank"] = scorecard.index + 1
scorecard.to_csv(PROC_DIR / "fund_scorecard.csv", index=False)

# ------------------------------------------------------------------
# STEP 8: 3-Year Benchmark Comparison Chart (PNG)
# ------------------------------------------------------------------
end_date = nav["date"].max()
start_3y = end_date - pd.DateOffset(years=3)
top5 = scorecard.head(5)

plt.figure(figsize=(12, 6.5))
colors = ["#0B6E4F", "#1D4E89", "#E07A5F", "#6D597A", "#2A9D8F"]
for i, row in top5.iterrows():
    sub = nav[(nav["amfi_code"] == row["amfi_code"]) & (nav["date"] >= start_3y)].sort_values("date")
    rebased = (sub["nav"] / sub["nav"].iloc[0]) * 100
    plt.plot(sub["date"], rebased, label=row["scheme_name"].replace(" - Growth", ""), linewidth=2, color=colors[i])

b_sub = bench_piv.loc[bench_piv.index >= start_3y].dropna(subset=["NIFTY50", "NIFTY100"])
plt.plot(b_sub.index, (b_sub["NIFTY50"] / b_sub["NIFTY50"].iloc[0]) * 100,
         label="Nifty 50", linewidth=2.2, linestyle="--", color="#111111")
plt.plot(b_sub.index, (b_sub["NIFTY100"] / b_sub["NIFTY100"].iloc[0]) * 100,
         label="Nifty 100", linewidth=2.2, linestyle=":", color="#D62828")

plt.title("3-Year Rebased Performance (Weekdays Only): Top 5 Scorecard Funds vs. Nifty 50 & Nifty 100",
          fontsize=12.5, fontweight="bold")
plt.xlabel("Date", fontsize=11)
plt.ylabel("Rebased Value (Base = 100)", fontsize=11)
plt.legend(loc="upper left", fontsize=8.5, frameon=True)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(REPORTS_DIR / "benchmark_comparison.png", dpi=150)
plt.close()

print("\n=== DAY 4 COMPLETE — TOP 5 SCORECARD ===")
print(top5[["overall_rank", "amfi_code", "scheme_name", "cagr_3yr_pct", "sharpe_ratio", "alpha_ann_pct", "max_drawdown_pct", "composite_score"]].to_string(index=False))
