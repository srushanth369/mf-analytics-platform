# Data Dictionary — Bluestock MF Analytics Platform

## 1. `dim_fund` (`01_fund_master_clean.csv`)
| Column | Data Type | Business Definition | Source |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER (PK) | Unique AMFI scheme code | AMFI India |
| `fund_house` | TEXT | Asset Management Company (AMC) name | AMFI India |
| `scheme_name` | TEXT | Full official mutual fund scheme name | AMFI India |
| `category` | TEXT | Broad category (Equity, Debt, Hybrid) | AMFI India |
| `sub_category` | TEXT | Sub-category (Large Cap, Mid Cap, Small Cap, etc.) | AMFI India |
| `plan` | TEXT | Plan type (Regular / Direct) | AMFI India |
| `launch_date` | TEXT | Scheme launch date (`YYYY-MM-DD`) | AMFI India |
| `benchmark` | TEXT | Official benchmark index name | AMFI India |
| `expense_ratio_pct` | REAL | Annual expense ratio (%) | AMFI India |
| `exit_load_pct` | REAL | Exit load percentage | AMFI India |
| `min_sip_amount` | REAL | Minimum SIP investment (INR) | AMFI India |
| `min_lumpsum_amount` | REAL | Minimum lumpsum investment (INR) | AMFI India |
| `fund_manager` | TEXT | Primary fund manager name | AMFI India |
| `risk_category` | TEXT | SEBI riskometer rating | SEBI / AMFI |
| `sebi_category_code` | TEXT | Internal category code (e.g., EC01, DC01) | Bluestock |

## 2. `dim_date` (Generated)
| Column | Data Type | Business Definition | Source |
| :--- | :--- | :--- | :--- |
| `date` | TEXT (PK) | Calendar date (`YYYY-MM-DD`) | Generated |
| `year` | INTEGER | Calendar year | Generated |
| `quarter` | INTEGER | Quarter (1–4) | Generated |
| `month` | INTEGER | Month number (1–12) | Generated |
| `month_name` | TEXT | Full month name | Generated |
| `day_of_week` | TEXT | Day name (Monday–Sunday) | Generated |
| `is_weekday` | INTEGER | `1` for Mon–Fri, `0` for Sat–Sun | Generated |

## 3. `fact_nav` (`02_nav_history_clean.csv`)
| Column | Data Type | Business Definition | Source |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER (FK) | References `dim_fund.amfi_code` | AMFI / mfapi.in |
| `date` | TEXT (FK) | NAV date (`YYYY-MM-DD`), forward-filled for holidays/weekends | AMFI / mfapi.in |
| `nav` | REAL | Net Asset Value in INR (`> 0`) | AMFI / mfapi.in |
| `daily_return_pct` | REAL | Daily percentage change in NAV | Derived |

## 4. `fact_aum` (`03_aum_by_fund_house_clean.csv`)
| Column | Data Type | Business Definition | Source |
| :--- | :--- | :--- | :--- |
| `date` | TEXT (FK) | Reporting quarter end date (`YYYY-MM-DD`) | AMFI Quarterly |
| `fund_house` | TEXT | AMC name | AMFI Quarterly |
| `aum_lakh_crore` | REAL | Assets Under Management in INR lakh crore | AMFI Quarterly |
| `aum_crore` | REAL | Assets Under Management in INR crore | AMFI Quarterly |
| `num_schemes` | INTEGER | Number of active schemes | AMFI Quarterly |

## 5. `fact_sip_industry` (`04_monthly_sip_inflows_clean.csv`)
| Column | Data Type | Business Definition | Source |
| :--- | :--- | :--- | :--- |
| `month` | TEXT (PK) | Reporting month (`YYYY-MM`) | AMFI Monthly Note |
| `sip_inflow_crore` | REAL | Total monthly SIP inflows (INR crore) | AMFI Monthly Note |
| `active_sip_accounts_crore` | REAL | Active SIP accounts (crore) | AMFI Monthly Note |
| `new_sip_accounts_lakh` | REAL | New SIP registrations (lakh) | AMFI Monthly Note |
| `sip_aum_lakh_crore` | REAL | Total SIP AUM (INR lakh crore) | AMFI Monthly Note |
| `yoy_growth_pct` | REAL | Year-over-year SIP inflow growth (%) | Derived |

## 6. `fact_category_inflows` (`05_category_inflows_clean.csv`)
| Column | Data Type | Business Definition | Source |
| :--- | :--- | :--- | :--- |
| `month` | TEXT | Reporting month (`YYYY-MM`) | AMFI Monthly Note |
| `category` | TEXT | Mutual fund category | AMFI Monthly Note |
| `net_inflow_crore` | REAL | Net inflow/outflow in INR crore | AMFI Monthly Note |

## 7. `fact_folios` (`06_industry_folio_count_clean.csv`)
| Column | Data Type | Business Definition | Source |
| :--- | :--- | :--- | :--- |
| `month` | TEXT (PK) | Reporting month (`YYYY-MM`) | AMFI India |
| `total_folios_crore` | REAL | Total investor folios (crore) | AMFI India |
| `equity_folios_crore` | REAL | Equity scheme folios (crore) | AMFI India |
| `debt_folios_crore` | REAL | Debt scheme folios (crore) | AMFI India |
| `hybrid_folios_crore` | REAL | Hybrid scheme folios (crore) | AMFI India |
| `others_folios_crore` | REAL | Other scheme folios (crore) | AMFI India |

## 8. `fact_performance` (`07_scheme_performance_clean.csv`)
| Column | Data Type | Business Definition | Source |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER (PK, FK) | References `dim_fund.amfi_code` | Derived / AMFI |
| `return_1yr_pct` | REAL | 1-year absolute return (%) | Derived |
| `return_3yr_pct` | REAL | 3-year CAGR (%) | Derived |
| `return_5yr_pct` | REAL | 5-year CAGR (%) | Derived |
| `benchmark_3yr_pct` | REAL | Benchmark 3-year CAGR (%) | NSE / BSE |
| `alpha` | REAL | Excess return over benchmark | Derived |
| `beta` | REAL | Market sensitivity vs benchmark | Derived |
| `sharpe_ratio` | REAL | Risk-adjusted return | Derived |
| `sortino_ratio` | REAL | Downside risk-adjusted return | Derived |
| `std_dev_ann_pct` | REAL | Annualized volatility (%) | Derived |
| `max_drawdown_pct` | REAL | Worst peak-to-trough decline (%) | Derived |
| `aum_crore` | REAL | Scheme-level AUM (INR crore) | AMFI India |
| `expense_ratio_pct` | REAL | Expense ratio (0.1%–2.5% validated) | AMFI India |
| `morningstar_rating` | INTEGER | 1–5 star rating | Simulated |
| `risk_grade` | TEXT | Risk classification | AMFI India |
| `negative_sharpe_flag` | INTEGER | Flag (`1` if Sharpe < 0) | Data Cleaning |
| `expense_ratio_valid` | INTEGER | Flag (`1` if 0.1% ≤ expense ratio ≤ 2.5%) | Data Cleaning |
| `return_anomaly_flag` | INTEGER | Flag (`1` if extreme return detected) | Data Cleaning |

## 9. `fact_transactions` (`08_investor_transactions_clean.csv`)
| Column | Data Type | Business Definition | Source |
| :--- | :--- | :--- | :--- |
| `investor_id` | TEXT | Unique investor ID | Synthetic |
| `transaction_date` | TEXT (FK) | Transaction date (`YYYY-MM-DD`) | Synthetic |
| `amfi_code` | INTEGER (FK) | References `dim_fund.amfi_code` | Synthetic |
| `transaction_type` | TEXT | Standardized: `SIP`, `Lumpsum`, `Redemption` | Synthetic |
| `amount_inr` | REAL | Transaction amount in INR (`> 0`) | Synthetic |
| `state` | TEXT | Investor state (12 Indian states) | Synthetic |
| `city` | TEXT | Investor city | Synthetic |
| `city_tier` | TEXT | `T30` (Top 30) or `B30` (Beyond Top 30) | AMFI / Synthetic |
| `age_group` | TEXT | `18-25`, `26-35`, `36-45`, `46-55`, `56+` | Synthetic |
| `gender` | TEXT | `Male` / `Female` | Synthetic |
| `annual_income_lakh` | REAL | Annual income in INR lakh | Synthetic |
| `payment_mode` | TEXT | `UPI`, `Net Banking`, `Mandate`, `Cheque` | Synthetic |
| `kyc_status` | TEXT | Standardized enum: `Verified`, `Pending`, `Rejected` | Synthetic |

## 10. `fact_holdings` (`09_portfolio_holdings_clean.csv`)
| Column | Data Type | Business Definition | Source |
| :--- | :--- | :--- | :--- |
| `amfi_code` | INTEGER (FK) | References `dim_fund.amfi_code` | AMFI / Public |
| `stock_symbol` | TEXT | Equity ticker symbol | NSE / BSE |
| `stock_name` | TEXT | Company name | NSE / BSE |
| `sector` | TEXT | Industry sector | NSE / BSE |
| `weight_pct` | REAL | Portfolio allocation (%) | Public Disclosures |
| `market_value_cr` | REAL | Holding value (INR crore) | Public Disclosures |
| `current_price_inr` | REAL | Stock price (INR) | NSE / BSE |
| `portfolio_date` | TEXT | Portfolio snapshot date (`YYYY-MM-DD`) | Public Disclosures |

## 11. `fact_benchmark` (`10_benchmark_indices_clean.csv`)
| Column | Data Type | Business Definition | Source |
| :--- | :--- | :--- | :--- |
| `date` | TEXT (FK) | Trading date (`YYYY-MM-DD`) | NSE / BSE |
| `index_name` | TEXT | Benchmark index (Nifty 50, Nifty 100, etc.) | NSE / BSE |
| `close_value` | REAL | Daily closing index value | NSE / BSE |
