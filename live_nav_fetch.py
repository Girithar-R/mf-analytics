import time
import requests
import pandas as pd


def search_schemes(query):
    r = requests.get("https://api.mfapi.in/mf/search", params={"q": query}, timeout=30)
    r.raise_for_status()
    return r.json()


def fetch_nav(code):
    r = requests.get(f"https://api.mfapi.in/mf/{code}", timeout=30)
    r.raise_for_status()
    js = r.json()
    meta = js["meta"]
    df = pd.DataFrame(js["data"])
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    df["nav"] = pd.to_numeric(df["nav"])
    df["scheme_code"] = code
    df["scheme_name"] = meta["scheme_name"]
    return df.sort_values("date"), meta


# Step 1: run with MODE = "search", pick the right codes from the output.
# Step 2: fill in SCHEMES below, set MODE = "fetch", run again.
MODE = "fetch"

SCHEMES = {
    119018: "HDFC Large Cap (erstwhile Top 100)",
    119598: "SBI Large Cap (erstwhile Bluechip)",
    120586: "ICICI Pru Large Cap (erstwhile Bluechip)",
    118632: "Nippon India Large Cap",
    120465: "Axis Large Cap (erstwhile Bluechip)",
    120152: "Kotak Large Cap (erstwhile Bluechip)",
}

QUERIES = [
    "HDFC Top 100 Direct Growth", "HDFC Large Cap Direct Growth",
    "SBI Bluechip Direct Growth", "SBI Large Cap Direct Growth",
    "ICICI Prudential Bluechip Direct Growth", "ICICI Prudential Large Cap Direct Growth",
    "Axis Bluechip Direct Growth", "Axis Large Cap Direct Growth",
    "Kotak Bluechip Direct Growth", "Kotak Large Cap Direct Growth",
]

if MODE == "search":
    for q in QUERIES:
        print("\n##", q)
        try:
            for s in search_schemes(q)[:8]:
                print(s["schemeCode"], "|", s["schemeName"])
        except Exception as e:
            print("search failed:", e)
        time.sleep(1)
else:
    for code, label in SCHEMES.items():
        try:
            df, meta = fetch_nav(code)
            print(f"{code} -> {meta['scheme_name']} | rows: {len(df)} | "
                  f"{df['date'].min().date()} to {df['date'].max().date()}")
            df.to_csv(f"data/raw/nav_{code}.csv", index=False)
        except Exception as e:
            print(f"FAILED {code} ({label}): {e}")
        time.sleep(1)