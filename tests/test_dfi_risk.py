"""Unit and economic invariant tests for the African DFI Blended-Finance Risk Lab."""

from __future__ import annotations

import pandas as pd

from dfi_risk.blended_finance_engine import run_blended_finance_and_impact_lab


def _mock_country_panel() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"iso3": "NGA", "country": "Nigeria", "avg_annual_fx_depr_pct": 12.0, "fx_depr_vol_pct": 22.0, "macro_fx_vulnerability_score": 72.0, "risk_tier": "Tier_3_High_FX_Stress", "recent_private_credit_pct_gdp": 13.0},
            {"iso3": "GHA", "country": "Ghana", "avg_annual_fx_depr_pct": 14.0, "fx_depr_vol_pct": 24.0, "macro_fx_vulnerability_score": 78.0, "risk_tier": "Tier_3_High_FX_Stress", "recent_private_credit_pct_gdp": 12.0},
            {"iso3": "KEN", "country": "Kenya", "avg_annual_fx_depr_pct": 4.5, "fx_depr_vol_pct": 8.5, "macro_fx_vulnerability_score": 44.0, "risk_tier": "Tier_2_Moderate_FX_Debt", "recent_private_credit_pct_gdp": 32.0},
            {"iso3": "ZAF", "country": "South Africa", "avg_annual_fx_depr_pct": 5.0, "fx_depr_vol_pct": 11.0, "macro_fx_vulnerability_score": 38.0, "risk_tier": "Tier_2_Moderate_FX_Debt", "recent_private_credit_pct_gdp": 105.0},
            {"iso3": "MAR", "country": "Morocco", "avg_annual_fx_depr_pct": 0.8, "fx_depr_vol_pct": 4.5, "macro_fx_vulnerability_score": 18.0, "risk_tier": "Tier_1_Resilient_Low_FX", "recent_private_credit_pct_gdp": 88.0},
            {"iso3": "CIV", "country": "Cote d'Ivoire", "avg_annual_fx_depr_pct": 0.5, "fx_depr_vol_pct": 5.0, "macro_fx_vulnerability_score": 22.0, "risk_tier": "Tier_1_Resilient_Low_FX", "recent_private_credit_pct_gdp": 23.0},
            {"iso3": "BWA", "country": "Botswana", "avg_annual_fx_depr_pct": 3.0, "fx_depr_vol_pct": 7.0, "macro_fx_vulnerability_score": 15.0, "risk_tier": "Tier_1_Resilient_Low_FX", "recent_private_credit_pct_gdp": 35.0},
            {"iso3": "SEN", "country": "Senegal", "avg_annual_fx_depr_pct": 0.5, "fx_depr_vol_pct": 5.0, "macro_fx_vulnerability_score": 25.0, "risk_tier": "Tier_1_Resilient_Low_FX", "recent_private_credit_pct_gdp": 29.0},
        ]
    )


def test_first_loss_tranche_strictly_reduces_senior_tail_risk():
    res = run_blended_finance_and_impact_lab(_mock_country_panel(), facility_size_mm=200.0, n_scenarios=10000, seed=7)
    s = res.structures_df.set_index("structure")
    cvar_no_fl = float(s.loc["1_Commercial_Only_No_Guarantee", "senior_99pct_cvar_pct"])
    cvar_12 = float(s.loc["2_Blended_12pct_First_Loss", "senior_99pct_cvar_pct"])
    cvar_18 = float(s.loc["3_Blended_18pct_First_Loss", "senior_99pct_cvar_pct"])
    cvar_hedged = float(s.loc["4_Blended_12pct_FL_Plus_Tier3_FX_Hedge", "senior_99pct_cvar_pct"])

    assert cvar_12 < cvar_no_fl
    assert cvar_18 < cvar_12
    assert cvar_hedged < cvar_12


def test_impact_optimization_beats_min_risk_on_jobs_while_respecting_cvar_cap():
    res = run_blended_finance_and_impact_lab(_mock_country_panel(), facility_size_mm=200.0, n_scenarios=10000, seed=9)
    f = res.sector_frontier_df.set_index("allocation_strategy")
    jobs_min = int(f.loc["2_Min_Tail_Risk_Conservative", "estimated_jobs_supported"])
    jobs_imp = int(f.loc["3_Impact_Optimized_With_CVaR_Cap", "estimated_jobs_supported"])
    cvar_eq = float(f.loc["1_Equal_Weight_16_Countries", "portfolio_99pct_cvar_pct"])
    cvar_imp = float(f.loc["3_Impact_Optimized_With_CVaR_Cap", "portfolio_99pct_cvar_pct"])

    assert jobs_imp > jobs_min
    assert cvar_imp <= cvar_eq + 0.5
