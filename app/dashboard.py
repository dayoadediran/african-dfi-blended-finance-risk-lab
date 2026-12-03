"""Interactive Streamlit dashboard for the African DFI & Blended-Finance Risk Lab."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"

st.set_page_config(page_title="African DFI Blended-Finance Risk Lab", layout="wide")
st.title("African Development Finance: Macro-FX Risk, First-Loss Sizing & Impact Allocation")

summary_path = OUT / "summary_metrics.json"
if not summary_path.exists():
    st.warning("Run `python scripts/run_pipeline.py` first to generate outputs.")
    st.stop()

summary = json.loads(summary_path.read_text(encoding="utf-8"))
wb = summary["world_bank_real_track"]
bf = summary["blended_finance_calibrated_track"]

c1, c2, c3 = st.columns(3)
c1.metric("Real World Bank Economies", wb["n_countries"])
c2.metric("Real Country-Year Records (2000-2024)", wb["total_country_year_rows"])
c3.metric("Blended Facility Modeled", f"${bf['facility_size_mm']:.0f}M ({bf['n_scenarios']:,} paths)")

tab1, tab2, tab3 = st.tabs(["Real World Bank FX & Debt Map", "Blended First-Loss Sizing", "Impact Capital Frontier"])

with tab1:
    st.image(str(OUT / "charts" / "01_africa_wb_fx_tail_and_debt_map.png"), use_container_width=True)
    st.dataframe(pd.read_csv(OUT / "tables" / "dfi_01_africa_sovereign_fx_vulnerability.csv"), use_container_width=True)

with tab2:
    st.image(str(OUT / "charts" / "02_blended_finance_first_loss_waterfall.png"), use_container_width=True)
    st.dataframe(pd.read_csv(OUT / "tables" / "dfi_02_blended_finance_structures.csv"), use_container_width=True)

with tab3:
    st.image(str(OUT / "charts" / "03_dfi_impact_efficient_frontier.png"), use_container_width=True)
    st.dataframe(pd.read_csv(OUT / "tables" / "dfi_03_impact_allocation_frontier.csv"), use_container_width=True)
    st.dataframe(pd.read_csv(OUT / "tables" / "dfi_04_country_weights.csv"), use_container_width=True)
