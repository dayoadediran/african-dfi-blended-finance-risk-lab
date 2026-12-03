"""Real 2000-2024 World Bank Sovereign, External Debt & FX Vulnerability Engine (DuckDB SQL)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict

import duckdb
import numpy as np
import pandas as pd


def run_sovereign_fx_vulnerability_audit(
    parquet_path: Path,
    sql_dir: Path,
) -> Dict[str, object]:
    """Query real World Bank WDI/IDS data in DuckDB and score FX & sovereign debt vulnerability."""
    con = duckdb.connect()
    con.execute(f"CREATE VIEW wb_africa AS SELECT * FROM '{parquet_path.as_posix()}';")
    sql_text = (sql_dir / "dfi_01_sovereign_fx_vulnerability.sql").read_text(encoding="utf-8")
    df = con.execute(sql_text).df()
    total_obs = int(con.execute("SELECT COUNT(*) FROM wb_africa").fetchone()[0])
    con.close()

    # Fill any rare missing World Bank debt/reserve cells using cross-country median so scoring is deterministic
    for col in [
        "fx_depr_vol_pct",
        "worst_1yr_fx_shock_pct",
        "recent_avg_cpi_pct",
        "recent_ext_debt_pct_gni",
        "recent_debt_svc_pct_exp",
        "recent_reserves_months",
        "recent_private_credit_pct_gdp",
    ]:
        df[col] = df[col].fillna(df[col].median())

    # Transparent 0-100 Macro-FX Vulnerability Score:
    # 35% FX tail shock + 25% recent inflation + 20% external debt/GNI + 20% low FX import reserves
    def _minmax(s: pd.Series, invert: bool = False) -> pd.Series:
        lo, hi = float(s.min()), float(s.max())
        norm = (s - lo) / max(hi - lo, 1e-9)
        return (1.0 - norm) if invert else norm

    vuln = (
        35.0 * _minmax(df["worst_1yr_fx_shock_pct"].clip(0, 120))
        + 25.0 * _minmax(df["recent_avg_cpi_pct"].clip(0, 45))
        + 20.0 * _minmax(df["recent_ext_debt_pct_gni"].clip(0, 120))
        + 20.0 * _minmax(df["recent_reserves_months"].clip(0, 12), invert=True)
    )
    df["macro_fx_vulnerability_score"] = np.round(vuln, 1)

    def _tier(score: float) -> str:
        if score >= 50.0:
            return "Tier_3_High_FX_Stress"
        if score >= 30.0:
            return "Tier_2_Moderate_FX_Debt"
        return "Tier_1_Resilient_Low_FX"

    df["risk_tier"] = df["macro_fx_vulnerability_score"].apply(_tier)
    df = df.sort_values("macro_fx_vulnerability_score", ascending=False).reset_index(drop=True)

    return {
        "total_country_year_rows": total_obs,
        "n_countries": int(len(df)),
        "country_table": df,
    }
