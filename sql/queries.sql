-- 1. Top 5 funds by AUM
SELECT f.scheme_name, f.fund_house, p.aum_crore
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

-- 2. Average NAV per month across all schemes
SELECT substr(date, 1, 7) AS month, ROUND(AVG(nav), 2) AS avg_nav
FROM fact_nav
GROUP BY month
ORDER BY month;

-- 3. SIP inflow YoY growth
SELECT month, sip_inflow_crore, active_sip_accounts_crore, yoy_growth_pct
FROM fact_sip_industry
WHERE yoy_growth_pct IS NOT NULL
ORDER BY month;

-- 4. Investor transactions by state
SELECT state, COUNT(*) AS txn_count, ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;

-- 5. Funds with expense ratio < 1%
SELECT scheme_name, fund_house, category, plan, expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC;

-- 6. Latest AUM by Fund House (AMC market share)
SELECT fund_house, aum_lakh_crore, num_schemes
FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum)
ORDER BY aum_lakh_crore DESC;

-- 7. Transaction breakdown by type (SIP vs Lumpsum vs Redemption)
SELECT transaction_type, COUNT(*) AS txn_count,
       ROUND(AVG(amount_inr), 2) AS avg_amount_inr,
       ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;

-- 8. Average 3Y return, Alpha & Sharpe Ratio by category
SELECT category,
       ROUND(AVG(return_3yr_pct), 2) AS avg_3yr_return,
       ROUND(AVG(alpha), 2) AS avg_alpha,
       ROUND(AVG(sharpe_ratio), 2) AS avg_sharpe
FROM fact_performance
GROUP BY category
ORDER BY avg_3yr_return DESC;

-- 9. T30 vs B30 city tier contribution
SELECT city_tier, COUNT(*) AS txn_count,
       ROUND(SUM(amount_inr), 2) AS total_amount_inr
FROM fact_transactions
GROUP BY city_tier;

-- 10. KYC status distribution by age group
SELECT age_group, kyc_status, COUNT(*) AS txn_count
FROM fact_transactions
GROUP BY age_group, kyc_status
ORDER BY age_group, kyc_status;
