
import pandas as pd
import numpy as np

nav = pd.read_csv("data/raw/02_nav_history.csv")
fund = pd.read_csv("data/raw/01_fund_master.csv")

nav["date"] = pd.to_datetime(nav["date"])
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")

nav = nav.dropna(subset=["amfi_code", "date", "nav"])
nav = nav.sort_values(["amfi_code", "date"])

nav["daily_return"] = (
    nav.groupby("amfi_code")["nav"].pct_change()
)

sharpe_report = (
    nav.groupby("amfi_code")["daily_return"]
    .agg(mean_return="mean", std_return="std")
    .reset_index()
)

sharpe_report["sharpe_ratio"] = (
    sharpe_report["mean_return"] /
    sharpe_report["std_return"]
) * np.sqrt(252)

sharpe_report = sharpe_report.replace(
    [np.inf, -np.inf], np.nan
)

fund_details = fund[
    ["amfi_code", "scheme_name", "fund_house", "risk_category"]
].drop_duplicates("amfi_code")

recommendation_data = sharpe_report.merge(
    fund_details,
    on="amfi_code",
    how="inner"
).dropna(subset=["sharpe_ratio", "risk_category"])


def recommend_funds(risk_appetite):

    risk_appetite = risk_appetite.strip().title()

    if risk_appetite not in ["Low", "Moderate", "High"]:
        print("Enter Low, Moderate, or High.")
        return

    filtered = recommendation_data[
        recommendation_data["risk_category"].str.lower()
        == risk_appetite.lower()
    ]

    if filtered.empty:
        print("No funds found for this category.")
        return

    result = filtered.sort_values(
        "sharpe_ratio", ascending=False
    ).head(3)

    print(f"\nTop funds for {risk_appetite} risk appetite:")
    print(
        result[
            ["scheme_name", "fund_house", "sharpe_ratio"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    appetite = input("Enter risk appetite (Low/Moderate/High): ")
    recommend_funds(appetite)
