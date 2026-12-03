"""Download real 2000-2024 World Bank WDI & External Debt data for 16 African economies."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"

COUNTRIES = [
    "NGA", "KEN", "GHA", "ZAF", "EGY", "MAR", "CIV", "SEN",
    "ETH", "TZA", "RWA", "UGA", "ZMB", "AGO", "CMR", "BWA",
]

INDICATORS = {
    "PA.NUS.FCRF": "fx_lcu_per_usd",
    "FP.CPI.TOTL.ZG": "cpi_inflation_pct",
    "NY.GDP.MKTP.KD.ZG": "real_gdp_growth_pct",
    "DT.DOD.DECT.GN.ZS": "external_debt_pct_gni",
    "DT.TDS.DECT.EX.ZS": "debt_service_pct_exports",
    "FI.RES.TOTL.MO": "fx_reserves_months_imports",
    "FS.AST.PRVT.GD.ZS": "private_credit_pct_gdp",
}


def fetch_indicator(code: str, col_name: str) -> pd.DataFrame:
    country_str = ";".join(COUNTRIES)
    url = f"https://api.worldbank.org/v2/country/{country_str}/indicator/{code}?date=2000:2024&format=json&per_page=1000"
    res = subprocess.run(["curl", "-s", "--fail", "--retry", "3", url], capture_output=True, text=True, check=True)
    payload = json.loads(res.stdout)
    rows = []
    for rec in payload[1]:
        rows.append(
            {
                "iso3": rec["countryiso3code"],
                "country": rec["country"]["value"],
                "year": int(rec["date"]),
                col_name: float(rec["value"]) if rec["value"] is not None else None,
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROC_DIR.mkdir(parents=True, exist_ok=True)

    panel: pd.DataFrame | None = None
    for code, col in INDICATORS.items():
        print(f"Fetching World Bank indicator {code} ({col})...")
        df = fetch_indicator(code, col)
        df.to_csv(RAW_DIR / f"wb_{col}.csv", index=False)
        if panel is None:
            panel = df
        else:
            panel = panel.merge(df[["iso3", "year", col]], on=["iso3", "year"], how="outer")

    assert panel is not None
    panel = panel.sort_values(["iso3", "year"]).reset_index(drop=True)
    # Compute realized annual FX depreciation against USD (% change in LCU per USD; >0 means local currency weakened)
    panel["fx_depreciation_pct"] = panel.groupby("iso3")["fx_lcu_per_usd"].pct_change() * 100.0
    out_pq = PROC_DIR / "africa_wb_macro_2000_2024.parquet"
    panel.to_parquet(out_pq, index=False)
    print(f"[done] Saved {len(panel):,} real country-year rows across {panel['iso3'].nunique()} African economies to {out_pq}")


if __name__ == "__main__":
    main()
