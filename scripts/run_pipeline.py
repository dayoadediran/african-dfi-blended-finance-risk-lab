"""End-to-end runner for the African Development Finance and Blended-Finance Risk Lab."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dfi_risk.blended_finance_engine import run_blended_finance_and_impact_lab
from dfi_risk.reporting import (
    plot_africa_macro_fx_map,
    plot_blended_finance_waterfall,
    plot_impact_capital_frontier,
)
from dfi_risk.sovereign_fx_audit import run_sovereign_fx_vulnerability_audit


def main() -> None:
    parser = argparse.ArgumentParser(description="Run African DFI & Blended-Finance Risk pipeline.")
    parser.add_argument("--n-scenarios", type=int, default=50000)
    parser.add_argument("--facility-mm", type=float, default=200.0)
    parser.add_argument("--skip-plots", action="store_true")
    args = parser.parse_args()

    out_dir = ROOT / "outputs"
    tables_dir = out_dir / "tables"
    charts_dir = out_dir / "charts"
    tables_dir.mkdir(parents=True, exist_ok=True)
    charts_dir.mkdir(parents=True, exist_ok=True)

    pq_path = ROOT / "data" / "processed" / "africa_wb_macro_2000_2024.parquet"
    if not pq_path.exists():
        raise FileNotFoundError("Run `python scripts/download_worldbank_data.py` first to fetch real World Bank data.")

    print("\n[1/2] Running Track 1: Real 2000-2024 World Bank Sovereign & FX Vulnerability Audit...")
    wb_res = run_sovereign_fx_vulnerability_audit(pq_path, ROOT / "sql")
    country_df = wb_res["country_table"]
    country_df.to_csv(tables_dir / "dfi_01_africa_sovereign_fx_vulnerability.csv", index=False)
    print(f"  -> Audited {wb_res['total_country_year_rows']:,} real World Bank country-year rows across {wb_res['n_countries']} African economies:")
    print(country_df[["iso3", "country", "worst_1yr_fx_shock_pct", "recent_avg_cpi_pct", "recent_ext_debt_pct_gni", "recent_reserves_months", "macro_fx_vulnerability_score", "risk_tier"]].to_string(index=False))

    print(f"\n[2/2] Running Track 2 & 3: Calibrated {args.n_scenarios:,}-Scenario Blended-Finance & Impact Allocation (${args.facility_mm:.0f}M Facility)...")
    bf_res = run_blended_finance_and_impact_lab(
        country_df,
        facility_size_mm=args.facility_mm,
        n_scenarios=args.n_scenarios,
        seed=42,
    )
    bf_res.structures_df.to_csv(tables_dir / "dfi_02_blended_finance_structures.csv", index=False)
    bf_res.sector_frontier_df.to_csv(tables_dir / "dfi_03_impact_allocation_frontier.csv", index=False)
    bf_res.allocation_df.to_csv(tables_dir / "dfi_04_country_weights.csv", index=False)

    print("\n  -> Blended-Finance First-Loss & FX Hedge Comparison:")
    print(bf_res.structures_df.to_string(index=False))
    print("\n  -> Impact-Adjusted Capital Allocation Frontier:")
    print(bf_res.sector_frontier_df.to_string(index=False))

    if not args.skip_plots:
        plot_africa_macro_fx_map(country_df, charts_dir / "01_africa_wb_fx_tail_and_debt_map.png")
        plot_blended_finance_waterfall(bf_res.structures_df, charts_dir / "02_blended_finance_first_loss_waterfall.png")
        plot_impact_capital_frontier(bf_res.sector_frontier_df, charts_dir / "03_dfi_impact_efficient_frontier.png")

    summary = {
        "world_bank_real_track": {
            "total_country_year_rows": wb_res["total_country_year_rows"],
            "n_countries": wb_res["n_countries"],
            "countries": country_df.to_dict(orient="records"),
        },
        "blended_finance_calibrated_track": {
            "facility_size_mm": bf_res.facility_size_mm,
            "n_scenarios": bf_res.n_scenarios,
            "structures": bf_res.structures_df.to_dict(orient="records"),
            "impact_frontier": bf_res.sector_frontier_df.to_dict(orient="records"),
        },
    }
    (out_dir / "summary_metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\n[complete] Saved all outputs to {out_dir}")


if __name__ == "__main__":
    main()
