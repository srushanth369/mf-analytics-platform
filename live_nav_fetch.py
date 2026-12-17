import os
import time
import requests
import pandas as pd

RAW_DATA_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DATA_DIR, exist_ok=True)

# Step 4: Single target scheme
HDFC_SCHEME = {"125497": "HDFC_Top_100_Direct"}

# Step 5: 5 key large-cap schemes
FIVE_KEY_SCHEMES = {
    "119551": "SBI_Bluechip",
    "120503": "ICICI_Bluechip",
    "118632": "Nippon_Large_Cap",
    "119092": "Axis_Bluechip",
    "120841": "Kotak_Bluechip",
}


def fetch_scheme_nav(scheme_code):
    """Fetch live NAV JSON from mfapi.in and return a parsed DataFrame."""
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    print(f"Fetching {url} ...")

    response = requests.get(url, timeout=15)
    response.raise_for_status()
    payload = response.json()

    meta = payload.get("meta", {})
    nav_records = payload.get("data", [])

    if not nav_records:
        print(f"  [WARNING] No NAV data returned for scheme {scheme_code}")
        return pd.DataFrame()

    df = pd.DataFrame(nav_records)
    # Attach metadata columns so the CSV is self-contained
    df["scheme_code"] = meta.get("scheme_code", scheme_code)
    df["scheme_name"] = meta.get("scheme_name", "Unknown")
    df["fund_house"] = meta.get("fund_house", "Unknown")
    df["scheme_category"] = meta.get("scheme_category", "Unknown")

    # Convert types cleanly
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")

    print(f"  -> Success: {len(df):,} rows | Latest NAV: {df['nav'].iloc[0]} on {df['date'].iloc[0].strftime('%Y-%m-%d')}")
    return df


def main():
    # --- STEP 4: Fetch HDFC Top 100 Direct (125497) ---
    print("=" * 60)
    print("STEP 4: FETCHING LIVE NAV FOR HDFC TOP 100 DIRECT (125497)")
    print("=" * 60)
    hdfc_df = fetch_scheme_nav("125497")
    if not hdfc_df.empty:
        hdfc_path = os.path.join(RAW_DATA_DIR, "live_nav_125497_hdfc_top_100.csv")
        hdfc_df.to_csv(hdfc_path, index=False)
        print(f"Saved Step 4 CSV to: {hdfc_path}\n")

    # --- STEP 5: Fetch 5 Key Schemes ---
    print("=" * 60)
    print("STEP 5: FETCHING LIVE NAV FOR 5 KEY SCHEMES")
    print("=" * 60)
    all_five_dfs = []

    for code, label in FIVE_KEY_SCHEMES.items():
        try:
            df = fetch_scheme_nav(code)
            if not df.empty:
                # Save individual raw CSV
                indiv_path = os.path.join(RAW_DATA_DIR, f"live_nav_{code}_{label}.csv")
                df.to_csv(indiv_path, index=False)
                all_five_dfs.append(df)
            time.sleep(0.5)  # Polite delay to avoid rate-limiting
        except Exception as e:
            print(f"  [ERROR] Failed to fetch {code} ({label}): {e}")

    # Also save a combined CSV of all 5 schemes for easy loading on Day 2
    if all_five_dfs:
        combined_df = pd.concat(all_five_dfs, ignore_index=True)
        combined_path = os.path.join(RAW_DATA_DIR, "live_nav_5_key_schemes_combined.csv")
        combined_df.to_csv(combined_path, index=False)
        print(f"\nSaved combined 5-scheme CSV ({len(combined_df):,} rows) to: {combined_path}")


if __name__ == "__main__":
    main()