# African Development Finance and Blended-Finance Risk Lab

## Background
Small and medium-sized businesses (**SMEs**) across Africa create most local jobs, yet struggle to get affordable long-term credit. The core hurdle is a **currency mismatch between borrower and investor**: the African business earns revenue and repays its loan in local currency (such as Naira, Cedi, or Shillings), while a global pension fund or international bank funds the loan and measures returns in US Dollars.

When a local currency weakens sharply against the US Dollar, two bad things hit at once (**wrong-way currency risk**): imported costs and local interest rates jump (causing more local borrowers to miss payments) at the exact same moment each local-currency repayment buys fewer US Dollars.

That currency mismatch is the main reason **Development Finance Institutions (DFIs, public or multilateral lenders such as AfDB, IFC, Afreximbank, BII, and FMO)** exist. To bring cautious private investors into frontier markets, DFIs use **blended finance**: layering concessional DFI or donor equity underneath private lenders. For example, on a **$200M lending pool**, an **18% first-loss cushion** means the DFI absorbs the first **$36M** of pool losses; commercial **senior investors** (who get repaid first) only lose a single dollar if total pool losses exceed $36M.

## Objective
This project studies 25 years of real African macro and currency history to answer three questions for a modeled **$200M African SME lending facility**:
1. Across 16 African economies, which markets saw the sharpest real currency devaluations, inflation spikes, and external debt pressure from 2000 to 2024?
2. How big a DFI first-loss cushion (or targeted currency hedge) is needed to keep senior commercial crash losses under a strict safety hurdle, and how many private dollars does each $1 of DFI capital unlock?
3. How can a DFI allocate $200M across countries to support more SME jobs without breaking its tail-risk capital budget?

## Data used (real vs calibrated simulation)
- **Real public macro data (Part 1):** **400 real country-year records (2000 to 2024)** fetched directly from the **World Bank Open Data API** across **16 African economies** (`Nigeria, Kenya, Ghana, South Africa, Egypt, Morocco, Cote d'Ivoire, Senegal, Ethiopia, Tanzania, Rwanda, Uganda, Zambia, Angola, Cameroon, Botswana`), covering USD exchange rates, yearly inflation (**CPI**), real GDP growth, external debt as a share of national income (**GNI**), central bank foreign-exchange reserves (months of imports), and bank private-credit depth.
- **Calibrated risk and impact simulation (Parts 2 & 3):** Anchored to each country's real 2000 to 2024 World Bank exchange-rate volatility and risk tier, a **50,000-scenario Monte Carlo simulation** (50,000 simulated economic futures) tests blended-finance structures and country allocations on a modeled $200M SME pool.

## Steps taken
1. **Downloaded 25 years of real World Bank macro, currency, and debt data across 16 African countries** and saved them to Parquet for DuckDB SQL queries.
2. **Scored country macro-currency vulnerability (0 to 100)** using four explicit weights (`35% worst 1-year exchange-rate jump + 25% recent inflation + 20% external debt/GNI + 20% low import reserves`) and grouped countries into **Tier 3** (`>= 50`), **Tier 2** (`30 to 49.9`), and **Tier 1** (`< 30`).
3. **Simulated 50,000 correlated economic futures (calibrated)** linking currency shocks directly to higher SME default rates and lower USD recoveries, then compared four blended-finance capital structures.
4. **Optimized country weights for SME job creation under a 99% tail-risk cap (calibrated)** against equal-weight and pure lowest-risk portfolios.

---

## Key findings

### 1. Real 2000 to 2024 currency shocks and debt tiers across 16 African economies (World Bank)
*How to read the exchange-rate numbers:* World Bank tracks **local currency units per 1 US Dollar**. When Nigeria's rate jumped **+129.2%** in 2024 (from 645 to 1,479 Naira per USD), that means the Naira lost **56.4%** of its dollar value (`1 - 1 / 2.292`). Similarly, Angola's **+119.7%** jump in Kwanza per USD meant a **54.5%** loss in dollar value.

- **Tier 3 High FX Stress (score >= 50, real):**
  - **Angola (score 70.0):** Kwanza/USD jumped **+119.7%** (lost **54.5%** of USD value), 21.4% recent CPI, 77.1% external debt/GNI.
  - **Nigeria (60.6):** Naira/USD jumped **+129.2%** in 2024 (lost **56.4%** of USD value); 2019 to 2024 average CPI **19.7%** (reaching **33.2%** in 2024).
  - **Ethiopia (60.6):** Birr/USD jumped **+51.3%** (lost **33.9%** of USD value), 24.7% CPI, **1.36 months** of import reserves (far below the IMF's 3-month safety floor).
  - **Zambia (56.4):** Kwacha/USD jumped **+42.3%** (lost **29.7%** of USD value), **128.5%** external debt/GNI, 14.0% CPI, 2.85 months reserves.
  - **Ghana (52.9):** Cedi/USD jumped **+46.2%** (lost **31.6%** of USD value), 19.9% CPI, **2.73 months** reserves.
- **Tier 2 Moderate FX & Debt (score 30 to 49.9, real):**
  - **Egypt (48.5):** Pound/USD jumped **+77.4%** (lost **43.6%** of USD value), 15.9% CPI, 4.59 months reserves.
  - **Senegal (30.7):** Shares the Euro-pegged CFA Franc (+19.7% jump in 2015 = **16.5%** USD value drop, identical to Cote d'Ivoire and Cameroon) and low 3.8% inflation, which keeps it out of Tier 3 despite high total external debt stock (**123.3%** of GNI per World Bank IDS, which includes public plus private and state-owned enterprise energy debt). By comparison, Cote d'Ivoire (score 16.1, 43.0% debt) and Cameroon (12.8, 33.4% debt) sit in Tier 1, while Zambia lands in Tier 3 because it combines 128.5% debt with a floating currency, 14.0% inflation, and under 3 months of reserves.
- **Tier 1 Resilient / Lower FX Volatility (score < 30, real):** Botswana (3.2), Morocco (8.8), Cameroon (12.8), South Africa (15.6), Cote d'Ivoire (16.1), Tanzania (16.5), Kenya (19.7), Uganda (22.1), and Rwanda (26.9).
- **Important data note on West African reserves:** World Bank leaves individual country reserve rows blank for WAEMU monetary-union members (Senegal and Cote d'Ivoire) because they pool reserves at the regional BCEAO central bank. To score all 16 countries on one scale, missing reserve cells were filled with the 16-country median (**4.59 months**), which directly affects those countries' final scores and tiers.

<p align="center"><img src="outputs/charts/01_africa_wb_fx_tail_and_debt_map.png" alt="Real 2000 to 2024 World Bank African FX tail shocks and debt vs reserves" width="740"></p>

### 2. First-loss guarantees vs targeted currency hedging ($200M facility, 50k calibrated futures)

Because the tail-loss numbers below depend directly on the simulator's setup, here are the exact modeling assumptions (`src/dfi_risk/blended_finance_engine.py`):

| Simulation Parameter | Value / Formula Used |
|---|---|
| Base SME yearly default rate (PD) | 3.2% (lowest-risk Tier 1) up to 9.5% (highest-stress Tier 3) |
| Base Loss Given Default (LGD) | 45% to 65% of defaulted loan balance |
| Wrong-way FX credit sensitivity | Excess currency depreciation above 12% raises default rate by `2.4x` (roughly +24% relative PD rise per +10 percentage points of excess devaluation) |
| Unhedged FX recovery erosion | 45% translation loss on currency depreciation above 8% |
| Cross-country crash correlation | Heavy-tailed Student-t factor (`rho = 0.35`, `df = 5`) across the 16 countries |
| Targeted Tier-3 FX hedge | Covers 60% of FX erosion on Tier-3 currencies via a **TCX-style currency swap** (TCX = The Currency Exchange Fund, a multilateral frontier-market FX hedging facility) at an assumed **3.8%/yr** carry cost |
| Commercial **IG (Investment-Grade)** safety hurdle | **My own illustrative hurdle:** senior worst-1% average loss (**99% CVaR**) `<= 3.0%` and chance of any senior loss `<= 5.0%` |

| Structure ($200M Facility, Calibrated 50k Futures) | DFI First-Loss | Senior Commercial | Mobilization Ratio (Senior / DFI) | Annual FX Hedge Cost | Senior Expected Loss | Senior 99% CVaR | Chance Senior Takes Any Loss | Clears 3% IG Hurdle |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1. Commercial Only (No Cushion) | $0M (0%) | $200M | n/a | $0.00M | 5.813% | **18.64%** | 100.0% | No |
| 2. Blended 12% First-Loss | $24M (12%) | $176M | **7.33x** | $0.00M | 0.108% | 7.54% | 3.24% | No |
| **3. Blended 18% First-Loss** | **$36M (18%)** | **$164M** | **4.56x** | **$0.00M** | **0.019%** | **0.02%** | **0.41%** | **Yes** |
| 4. Blended 12% FL + Tier-3 FX Hedge | $24M (12%) | $176M | **7.33x** | $2.38M | 0.031% | **3.14%** | 1.02% | Near (3.14%) |

- **Why Commercial Only shows 100% chance of senior loss:** With $0 first-loss cushion, even normal routine loan defaults across 16 countries hit senior investors directly, so they absorb at least some loss in 100% of simulated years.
- **Why a bigger cushion gives a lower mobilization ratio (4.56x vs 7.33x):** The ratio divides senior commercial dollars by DFI first-loss dollars (`$164M / $36M = 4.56x` vs `$176M / $24M = 7.33x`). Putting in more DFI equity buys stronger protection (cutting senior 99% CVaR to **0.02%**), but stretches each DFI dollar across fewer private dollars.
- **Role of targeted FX hedging:** Keeping DFI equity at **12% ($24M, 7.33x leverage)** while paying **$2.38M/yr** for a TCX-style swap on only the five volatile Tier-3 currencies cuts senior 99% CVaR more than in half, from **7.54%** to **3.14%**.

<p align="center"><img src="outputs/charts/02_blended_finance_first_loss_waterfall.png" alt="Calibrated blended-finance senior 99% tail risk and catalytic mobilization" width="740"></p>

### 3. Balancing tail-risk capital against SME job creation ($200M facility, calibrated)
*Important assumption note:* The job numbers below are **stylized illustrative estimates**, not audited field evaluations. They assume $1M lent supports between 45 and 120 SME jobs inversely proportional to World Bank bank-credit depth (more incremental jobs where local bank credit is scarcest) so we can compare capital-vs-impact tradeoffs under **economic capital** (the dollar buffer required to survive a worst-1% crash):

| Allocation Strategy (15% Max Country Cap, Calibrated) | Expected Loss | Worst-1% Loss (CVaR) | Economic Capital | Share in Tier-3 Markets | Illustrative SME Jobs | Jobs / $1M Econ. Capital |
|---|---:|---:|---:|---:|---:|---:|
| 1. Equal-Weight (16 Countries) | 4.89% | 14.77% | $29.53M | 31.2% | 21,162 | 716.6 |
| 2. Lowest Tail-Risk (Low-FX Tilt) | 3.35% | 10.16% | $20.32M | **10.0%** | 20,888 | **1,028.0** |
| **3. Impact-Optimized (Under Risk Cap)** | **4.57%** | **13.64%** | **$27.27M** | **33.5%** | **22,371** | 820.3 |

Pure risk minimization lowers economic capital to $20.3M, but cuts Tier-3 frontier markets down to **10%**. Optimizing for jobs under an explicit tail-risk cap keeps **33.5%** in high-need Tier-3 markets, supports **+1,483 more illustrative SME jobs** than lowest-risk weighting, and still lowers worst-1% losses below equal-weighting (13.64% vs 14.77%).

<p align="center"><img src="outputs/charts/03_dfi_impact_efficient_frontier.png" alt="Calibrated DFI jobs supported and impact efficiency per $1M economic capital" width="740"></p>

---

## Memo and how to run

- Investment committee memo: [docs/DFI_INVESTMENT_MEMO.md](docs/DFI_INVESTMENT_MEMO.md)
- Interactive dashboard: [app/dashboard.py](app/dashboard.py) | SQL: [sql/dfi_01_sovereign_fx_vulnerability.sql](sql/dfi_01_sovereign_fx_vulnerability.sql)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_worldbank_data.py   # Real 2000-2024 World Bank WDI/IDS data
python scripts/run_pipeline.py              # DuckDB + 50k Blended-Finance MC + Impact Opt
pytest -v
```

*Personal portfolio project by Adedayo Adediran ([github.com/dayoadediran](https://github.com/dayoadediran)) | MIT License*
