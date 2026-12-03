"""Blended-Finance First-Loss Guarantee Sizing & Impact-Adjusted DFI Capital Allocation.

Calibrated simulation anchored to real 2000-2024 World Bank African FX depreciation
and macro volatility. Explicitly models Wrong-Way FX Credit Risk: when a local currency
devalues sharply against USD, local-revenue SMEs experience both higher default rates
and lower USD-equivalent recovery values.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np
import pandas as pd
from scipy.optimize import minimize


@dataclass
class BlendedFinanceResult:
    structures_df: pd.DataFrame
    allocation_df: pd.DataFrame
    sector_frontier_df: pd.DataFrame
    n_scenarios: int
    facility_size_mm: float


def run_blended_finance_and_impact_lab(
    country_df: pd.DataFrame,
    facility_size_mm: float = 200.0,
    n_scenarios: int = 50000,
    seed: int = 42,
) -> BlendedFinanceResult:
    """Run 50k correlated Wrong-Way FX-Default Monte Carlo scenarios and impact optimization."""
    rng = np.random.default_rng(seed)
    c_df = country_df.copy().reset_index(drop=True)
    n_c = len(c_df)

    # Calibrate per-country annual FX drift, volatility, and base SME PD from real World Bank macro metrics
    fx_vol = (c_df["fx_depr_vol_pct"].to_numpy() / 100.0).clip(0.03, 0.35)
    fx_drift = (c_df["avg_annual_fx_depr_pct"].to_numpy() / 100.0).clip(0.0, 0.18)
    vuln = c_df["macro_fx_vulnerability_score"].to_numpy()
    tier3_mask = (c_df["risk_tier"] == "Tier_3_High_FX_Stress").to_numpy()

    # Realistic base SME default probability (3.5% in Tier 1 resilient up to 8.5% in Tier 3 high-stress)
    base_pd = np.clip(0.032 + 0.00075 * vuln, 0.030, 0.095)
    base_lgd = np.clip(0.45 + 0.0020 * vuln, 0.45, 0.65)

    # Correlated pan-African macro stress factor (heavy-tailed Student-t, df=5) + country idiosyncratic shock
    df_t = 5.0
    scale_t = np.sqrt((df_t - 2.0) / df_t)
    sys_z = rng.standard_t(df=df_t, size=(n_scenarios, 1)) * scale_t
    idio_z = rng.standard_t(df=df_t, size=(n_scenarios, n_c)) * scale_t

    # Correlation ~0.35 across African frontier/EM currencies during global USD dollar squeezes
    rho = 0.35
    z_fx = np.sqrt(rho) * sys_z + np.sqrt(1.0 - rho) * idio_z

    # Realized 1-year FX depreciation shock (positive = local currency weakened vs USD)
    fx_shock = np.clip(fx_drift[None, :] + fx_vol[None, :] * z_fx, -0.20, 0.85)

    # Wrong-Way Credit Risk: sharp FX devaluation (>12%) spikes SME PD via imported input inflation & rate hikes
    fx_stress_excess = np.maximum(fx_shock - 0.12, 0.0)
    realized_pd = np.clip(base_pd[None, :] * (1.0 + 2.4 * fx_stress_excess + 0.30 * np.maximum(sys_z, 0.0)), 0.01, 0.45)

    # USD-equivalent loss rate per country:
    # Credit default loss (PD * LGD) + FX translation erosion on unhedged local-currency principal
    unhedged_fx_erosion = np.maximum(fx_shock - 0.08, 0.0) * 0.45
    loss_rate_unhedged = np.clip(realized_pd * base_lgd[None, :] + unhedged_fx_erosion, 0.0, 0.70)

    # Partially hedged loss rate (TCX-style 60% FX hedge on Tier 3 high-volatility currencies, costing ~3.8% annual carry on Tier 3 share)
    hedged_fx_erosion = np.where(tier3_mask[None, :], unhedged_fx_erosion * 0.40, unhedged_fx_erosion)
    loss_rate_hedged = np.clip(realized_pd * base_lgd[None, :] + hedged_fx_erosion, 0.0, 0.70)

    # Baseline diversified equal-country portfolio weights across the 16 African markets
    w_eq = np.ones(n_c) / n_c
    port_loss_unhedged_pct = (loss_rate_unhedged @ w_eq) * 100.0
    port_loss_hedged_pct = (loss_rate_hedged @ w_eq) * 100.0

    # Evaluate 4 DFI Blended-Finance Structures on the $200M Facility
    tier3_weight = float(w_eq[tier3_mask].sum())
    hedge_cost_pct_facility = tier3_weight * 3.8  # 3.8% annual FX swap carry applied only to Tier 3 slice

    def _eval_structure(
        name: str,
        loss_pct: np.ndarray,
        first_loss_pct: float,
        hedge_carry_pct: float,
    ) -> Dict[str, object]:
        fl_mm = facility_size_mm * (first_loss_pct / 100.0)
        senior_mm = facility_size_mm - fl_mm
        total_loss_mm = facility_size_mm * (loss_pct / 100.0)

        # Concessional first-loss tranche absorbs losses first; commercial senior absorbs only excess
        senior_loss_mm = np.maximum(total_loss_mm - fl_mm, 0.0)
        senior_loss_pct = (senior_loss_mm / senior_mm) * 100.0

        el_senior = float(np.mean(senior_loss_pct))
        var99_senior = float(np.quantile(senior_loss_pct, 0.99))
        cvar99_senior = float(np.mean(senior_loss_pct[senior_loss_pct >= var99_senior]))
        p_senior_impair = float(np.mean(senior_loss_mm > 0.0) * 100.0)
        catalytic_ratio = (senior_mm / fl_mm) if fl_mm > 0 else 0.0

        # Investment-grade commercial hurdle: Senior 99% CVaR <= 3.0% and impairment prob <= 5%
        crowds_in_private = bool((cvar99_senior <= 3.0) and (p_senior_impair <= 5.0))

        return {
            "structure": name,
            "first_loss_tranche_pct": round(first_loss_pct, 1),
            "dfi_concessional_capital_mm": round(fl_mm, 1),
            "commercial_senior_capital_mm": round(senior_mm, 1),
            "catalytic_mobilization_ratio_x": round(catalytic_ratio, 2),
            "annual_fx_hedge_carry_mm": round(facility_size_mm * hedge_carry_pct / 100.0, 2),
            "senior_expected_loss_pct": round(el_senior, 3),
            "senior_99pct_var_pct": round(var99_senior, 2),
            "senior_99pct_cvar_pct": round(cvar99_senior, 2),
            "prob_senior_impairment_pct": round(p_senior_impair, 2),
            "meets_commercial_ig_hurdle": "Yes" if crowds_in_private else "No",
        }

    structures_df = pd.DataFrame(
        [
            _eval_structure("1_Commercial_Only_No_Guarantee", port_loss_unhedged_pct, 0.0, 0.0),
            _eval_structure("2_Blended_12pct_First_Loss", port_loss_unhedged_pct, 12.0, 0.0),
            _eval_structure("3_Blended_18pct_First_Loss", port_loss_unhedged_pct, 18.0, 0.0),
            _eval_structure("4_Blended_12pct_FL_Plus_Tier3_FX_Hedge", port_loss_hedged_pct, 12.0, hedge_cost_pct_facility),
        ]
    )

    # Track 3: Impact-Adjusted Country Capital Allocation Optimization ($200M Facility)
    # Development impact multiplier is higher in lower-credit-depth countries (bigger SME financing gap!)
    credit_depth = c_df["recent_private_credit_pct_gdp"].to_numpy().clip(5.0, 130.0)
    # Jobs supported per $1M deployed (higher in underbanked African SME markets)
    jobs_per_mm = np.round(45.0 + 75.0 * (1.0 - (credit_depth - 5.0) / 125.0), 1)
    # Expected USD net yield after expected credit/FX losses
    gross_yield_pct = 9.0 + 0.08 * vuln  # local credit spread rises with macro risk
    exp_loss_c_pct = np.mean(loss_rate_hedged, axis=0) * 100.0
    net_yield_c = gross_yield_pct - exp_loss_c_pct

    # Subsample 8,000 scenarios for fast deterministic CVaR optimization
    L_opt = loss_rate_hedged[:8000, :]

    def _port_cvar99(w: np.ndarray) -> float:
        pl = L_opt @ w
        q = np.quantile(pl, 0.99)
        return float(np.mean(pl[pl >= q]) * 100.0)

    # Compare 3 DFI Allocation Policies (all capped at 15% max per country, >= 2% min presence):
    # A. Equal-Weight across 16 countries
    # B. Risk-Averse Low-FX Tilt (minimizes 99% CVaR, starving frontier underbanked markets)
    # C. Impact-Optimized under Economic Capital Cap (maximizes jobs supported subject to 99% CVaR <= 14.5%)
    bounds = [(0.02, 0.15) for _ in range(n_c)]
    cons_sum = {"type": "eq", "fun": lambda w: np.sum(w) - 1.0}

    res_min_risk = minimize(
        lambda w: _port_cvar99(w),
        w_eq,
        method="SLSQP",
        bounds=bounds,
        constraints=[cons_sum],
        options={"maxiter": 60, "ftol": 1e-4},
    )
    w_min_risk = res_min_risk.x / np.sum(res_min_risk.x)

    cvar_budget = min(_port_cvar99(w_eq) * 0.92, 16.0)
    res_impact = minimize(
        lambda w: -float(np.dot(w, jobs_per_mm)),
        w_eq,
        method="SLSQP",
        bounds=bounds,
        constraints=[
            cons_sum,
            {"type": "ineq", "fun": lambda w: cvar_budget - _port_cvar99(w)},
        ],
        options={"maxiter": 60, "ftol": 1e-4},
    )
    w_impact = res_impact.x / np.sum(res_impact.x)

    def _summarize_alloc(label: str, w: np.ndarray) -> Dict[str, object]:
        pl_full = (loss_rate_hedged @ w) * 100.0
        q99 = float(np.quantile(pl_full, 0.99))
        cvar99 = float(np.mean(pl_full[pl_full >= q99]))
        el = float(np.mean(pl_full))
        total_jobs = int(round(float(np.dot(w, jobs_per_mm)) * facility_size_mm))
        tier3_share = float(w[tier3_mask].sum() * 100.0)
        jobs_per_mm_ec = total_jobs / max(facility_size_mm * (cvar99 / 100.0), 1e-6)
        return {
            "allocation_strategy": label,
            "expected_loss_pct": round(el, 2),
            "portfolio_99pct_cvar_pct": round(cvar99, 2),
            "economic_capital_mm": round(facility_size_mm * cvar99 / 100.0, 2),
            "tier3_frontier_share_pct": round(tier3_share, 1),
            "estimated_jobs_supported": total_jobs,
            "jobs_per_1m_economic_capital": round(jobs_per_mm_ec, 1),
            "expected_net_yield_pct": round(float(np.dot(w, net_yield_c)), 2),
        }

    frontier_df = pd.DataFrame(
        [
            _summarize_alloc("1_Equal_Weight_16_Countries", w_eq),
            _summarize_alloc("2_Min_Tail_Risk_Conservative", w_min_risk),
            _summarize_alloc("3_Impact_Optimized_With_CVaR_Cap", w_impact),
        ]
    )

    alloc_detail = pd.DataFrame(
        {
            "iso3": c_df["iso3"],
            "country": c_df["country"],
            "risk_tier": c_df["risk_tier"],
            "jobs_per_1m_usd": jobs_per_mm,
            "expected_loss_hedged_pct": np.round(exp_loss_c_pct, 2),
            "weight_equal_pct": np.round(w_eq * 100.0, 2),
            "weight_min_risk_pct": np.round(w_min_risk * 100.0, 2),
            "weight_impact_opt_pct": np.round(w_impact * 100.0, 2),
        }
    )

    return BlendedFinanceResult(
        structures_df=structures_df,
        allocation_df=alloc_detail,
        sector_frontier_df=frontier_df,
        n_scenarios=n_scenarios,
        facility_size_mm=facility_size_mm,
    )
