"""Dark-theme executive charts for the African DFI & Blended-Finance Risk Lab."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams.update(
    {
        "figure.facecolor": "#0F172A",
        "axes.facecolor": "#1E293B",
        "axes.edgecolor": "#334155",
        "axes.labelcolor": "#E2E8F0",
        "text.color": "#F8FAFC",
        "xtick.color": "#CBD5E1",
        "ytick.color": "#CBD5E1",
        "grid.color": "#334155",
        "grid.alpha": 0.45,
        "font.size": 10.0,
        "axes.titlesize": 11.6,
        "axes.titleweight": "bold",
    }
)


def plot_africa_macro_fx_map(country_df: pd.DataFrame, out_path: Path) -> None:
    """Two-panel chart: Real 2000-2024 World Bank FX Tail Shocks & External Debt vs Reserves."""
    fig, axes = plt.subplots(1, 2, figsize=(14.0, 5.6), dpi=180)
    tier_colors = {
        "Tier_3_High_FX_Stress": "#FB7185",
        "Tier_2_Moderate_FX_Debt": "#F59E0B",
        "Tier_1_Resilient_Low_FX": "#34D399",
    }

    # Panel A: Worst 1-Year Annual FX Depreciation vs USD (2000-2024, Real World Bank)
    ax = axes[0]
    sub = country_df.sort_values("worst_1yr_fx_shock_pct", ascending=False).head(12)
    y_pos = np.arange(len(sub))
    cols = [tier_colors[t] for t in sub["risk_tier"]]
    bars = ax.barh(y_pos, sub["worst_1yr_fx_shock_pct"], height=0.62, color=cols)
    ax.set_yticks(y_pos)
    ax.set_yticklabels([f"{r.country} ({r.iso3})" for _, r in sub.iterrows()], fontsize=8.8)
    ax.invert_yaxis()
    xmax = float(sub["worst_1yr_fx_shock_pct"].max()) * 1.28
    ax.set_xlim(0, xmax)
    ax.set_xlabel("Worst 1-Year Local Currency Depreciation vs USD (%)")
    ax.set_title("A. Real 2000 to 2024 FX Tail Shocks (World Bank WDI)")
    ax.grid(axis="x", linestyle="--")
    for b in bars:
        ax.text(b.get_width() + xmax * 0.015, b.get_y() + b.get_height() / 2, f"{b.get_width():.1f}%", va="center", fontsize=8.3, fontweight="bold")

    # Panel B: Recent External Debt (% GNI) vs FX Import Reserves (Months)
    ax2 = axes[1]
    for tier, col in tier_colors.items():
        t_sub = country_df[country_df["risk_tier"] == tier]
        label = tier.replace("_", " ")
        ax2.scatter(
            t_sub["recent_reserves_months"],
            t_sub["recent_ext_debt_pct_gni"],
            s=95,
            color=col,
            edgecolors="#F8FAFC",
            linewidth=0.8,
            alpha=0.92,
            label=label,
        )
    offsets = {"SEN": (-24, -4), "CIV": (6, 6), "TZA": (6, -9), "EGY": (6, -6)}
    for _, r in country_df.iterrows():
        ox, oy = offsets.get(r["iso3"], (5, 4))
        ax2.annotate(
            r["iso3"],
            (r["recent_reserves_months"], r["recent_ext_debt_pct_gni"]),
            textcoords="offset points",
            xytext=(ox, oy),
            fontsize=8.2,
            color="#E2E8F0",
            fontweight="bold",
        )
    ax2.set_ylim(0, 145)
    ax2.axvline(3.0, color="#FACC15", linestyle="--", linewidth=1.4, label="IMF 3-Month Reserve Floor")
    ax2.set_xlabel("FX Reserves (Months of Imports, 2019-2024 Avg)")
    ax2.set_ylabel("External Debt Stock (% of GNI, 2019-2024 Avg)")
    ax2.set_title("B. Sovereign Debt Burden vs Reserve Buffer (Real World Bank)")
    ax2.grid(True, linestyle="--")
    ax2.legend(frameon=True, facecolor="#0F172A", edgecolor="#334155", fontsize=8.0, loc="upper right")

    fig.tight_layout(pad=2.0)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_blended_finance_waterfall(structures_df: pd.DataFrame, out_path: Path) -> None:
    """Two-panel chart: Senior 99% CVaR Across Blended Structures & Catalytic Mobilization."""
    fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.2), dpi=180)

    short = [
        "Commercial Only\n(0% First-Loss)",
        "Blended\n12% First-Loss",
        "Blended\n18% First-Loss",
        "12% First-Loss +\nTier-3 FX Hedge",
    ]

    # Panel A: Senior Commercial Investor 99% Tail Loss (CVaR)
    ax = axes[0]
    cvars = structures_df["senior_99pct_cvar_pct"].to_numpy()
    colors = ["#FB7185", "#F59E0B", "#34D399", "#38BDF8"]
    bars = ax.bar(short, cvars, width=0.52, color=colors)
    ax.axhline(3.0, color="#FACC15", linestyle="--", linewidth=1.8, label="3.0% Commercial IG Tail Hurdle")
    ymax = max(float(cvars.max()) * 1.28, 6.0)
    ax.set_ylim(0, ymax)
    ax.set_ylabel("Senior Tranche 99% Tail Loss (CVaR %)")
    ax.set_title("A. Senior Investor 99% Tail Risk (50k Calibrated Paths)")
    ax.grid(axis="y", linestyle="--")
    ax.legend(frameon=True, facecolor="#0F172A", edgecolor="#334155", fontsize=8.5)
    for b, p_imp in zip(bars, structures_df["prob_senior_impairment_pct"]):
        ax.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + ymax * 0.025,
            f"{b.get_height():.2f}%\n({p_imp:.1f}% impair)",
            ha="center",
            fontsize=8.3,
            fontweight="bold",
        )

    # Panel B: Catalytic Mobilization Ratio vs DFI Capital Deployed
    ax2 = axes[1]
    blended = structures_df.iloc[1:].copy()
    b_labels = short[1:]
    ratios = blended["catalytic_mobilization_ratio_x"].to_numpy()
    dfi_caps = blended["dfi_concessional_capital_mm"].to_numpy()
    bars2 = ax2.bar(b_labels, ratios, width=0.48, color=["#F59E0B", "#34D399", "#38BDF8"])
    ax2.set_ylim(0, max(float(ratios.max()) * 1.32, 8.0))
    ax2.set_ylabel("Private Capital Mobilized per $1 DFI Equity (x)")
    ax2.set_title("B. Catalytic Mobilization Ratio ($200M Facility)")
    ax2.grid(axis="y", linestyle="--")
    for b, cap, hurdle in zip(bars2, dfi_caps, blended["meets_commercial_ig_hurdle"]):
        ax2.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 0.25,
            f"{b.get_height():.2f}x\n(${cap:.0f}M DFI | IG: {hurdle})",
            ha="center",
            fontsize=8.3,
            fontweight="bold",
        )

    fig.tight_layout(pad=2.0)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def plot_impact_capital_frontier(frontier_df: pd.DataFrame, out_path: Path) -> None:
    """Two-panel chart: Jobs Supported & Jobs per $1M Economic Capital across Allocation Rules."""
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.0), dpi=180)
    short = ["Equal-Weight\n(16 Countries)", "Min Tail-Risk\n(Low-FX Tilt)", "Impact-Optimized\n(CVaR Capped)"]
    colors = ["#94A3B8", "#38BDF8", "#34D399"]

    ax = axes[0]
    jobs_k = frontier_df["estimated_jobs_supported"].to_numpy() / 1000.0
    bars = ax.bar(short, jobs_k, width=0.48, color=colors)
    ax.set_ylim(0, float(jobs_k.max()) * 1.28)
    ax.set_ylabel("Estimated SME Jobs Supported (Thousands)")
    ax.set_title("A. Total Development Impact ($200M Facility)")
    ax.grid(axis="y", linestyle="--")
    for b, t3 in zip(bars, frontier_df["tier3_frontier_share_pct"]):
        ax.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + float(jobs_k.max()) * 0.025,
            f"{b.get_height():.1f}k jobs\n({t3:.0f}% Tier-3 share)",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
        )

    ax2 = axes[1]
    eff = frontier_df["jobs_per_1m_economic_capital"].to_numpy()
    ec_mm = frontier_df["economic_capital_mm"].to_numpy()
    bars2 = ax2.bar(short, eff, width=0.48, color=colors)
    ax2.set_ylim(0, float(eff.max()) * 1.28)
    ax2.set_ylabel("Jobs Supported per $1M of 99% Economic Capital")
    ax2.set_title("B. Impact Efficiency per Dollar of Tail-Risk Capital")
    ax2.grid(axis="y", linestyle="--")
    for b, ec in zip(bars2, ec_mm):
        ax2.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + float(eff.max()) * 0.025,
            f"{b.get_height():.0f} jobs/$1M EC\n(EC: ${ec:.1f}M)",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
        )

    fig.tight_layout(pad=2.0)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
