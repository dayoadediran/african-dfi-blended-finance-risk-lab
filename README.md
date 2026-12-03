# African Development Finance and Blended-Finance Risk Lab

How a Development Finance Institution (DFI) sizes concessional first-loss guarantees, manages local-currency FX wrong-way risk, and allocates capital for maximum SME job impact across **16 African economies**.

**Real data vs calibrated simulation:**
- **Real public data (Track 1):** **400 real country-year records (2000 to 2024)** fetched directly from the **World Bank Open Data API** across 16 African economies (`NGA`, `KEN`, `GHA`, `ZAF`, `EGY`, `MAR`, `CIV`, `SEN`, `ETH`, `TZA`, `RWA`, `UGA`, `ZMB`, `AGO`, `CMR`, `BWA`), covering official USD exchange rates, CPI inflation, real GDP growth, external debt-to-GNI, debt service-to-exports, FX import reserves, and private credit depth.
- **Calibrated simulation (Tracks 2 & 3):** A **50,000-scenario Wrong-Way FX-Default Monte Carlo** anchored to each country's real 2000 to 2024 World Bank FX volatility and macro risk tier to stress-test a modeled **$200M African SME credit facility**, compare blended-finance first-loss vs FX-hedge structures, and optimize jobs supported under a 99% economic capital cap.

---

## 1. Real 2000 to 2024 African sovereign & currency-mismatch risk map (World Bank)

Local-currency lending in Africa faces sharp **wrong-way risk**: when a currency devalues rapidly, local borrowers earn local revenue while imported costs spike, pushing up defaults at the exact moment USD recovery values drop.

- **Tier 3 High FX Stress (real World Bank data):** Nigeria (**129.2%** 2024 Naira FX shock; **19.7%** 2019 to 2024 avg CPI, reaching **33.2%** in 2024), Angola (**119.7%** FX shock, 77.1% ext debt/GNI), Ethiopia (**51.3%** FX shock, **1.36 mo** import reserves), Zambia (**128.5%** ext debt/GNI, 42.3% FX shock), and Ghana (**46.2%** FX shock, **2.73 mo** reserves).
- **Tier 2 Moderate FX & Debt (real):** Egypt (**77.4%** FX shock, 4.59 mo reserves) and Senegal (**123.3%** 2019 to 2024 avg total external debt stock/GNI per World Bank IDS including public + private/SOE debt; **19.7%** worst 1-yr FX shock from the 2015 Euro/CFA move, identical to CFA peers Cote d'Ivoire and Cameroon). *(Note: World Bank reports missing country-level reserves for WAEMU members because reserves are pooled at the BCEAO regional central bank; our table notes median-filled reserve cells for scoring.)*
- **Tier 1 Resilient / Lower FX Volatility (real):** Botswana (10.9% ext debt/GNI, 6.50 mo reserves), Morocco, Cameroon, South Africa, Cote d'Ivoire, Tanzania, Kenya, Uganda, and Rwanda.

<p align="center"><img src="outputs/charts/01_africa_wb_fx_tail_and_debt_map.png" alt="Real 2000 to 2024 World Bank African FX tail shocks and debt vs reserves" width="740"></p>

---

## 2. Blended-finance first-loss guarantee vs FX hedging ($200M facility, 50k calibrated paths)

Commercial pension funds and banks often require senior tranche 99% tail loss (CVaR) below ~3.0% before entering frontier credit. Comparing four structures on a **$200M local-currency SME facility**:

| Structure (Calibrated 50k Scenarios) | DFI First-Loss | Senior Commercial | Mobilization Ratio | FX Hedge Carry / Yr | Senior Expected Loss | Senior 99% CVaR | Senior Impair Prob | Commercial IG Hurdle |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1. Commercial Only (No Guarantee) | $0M (0%) | $200M | 0.00x | $0.00M | 5.813% | **18.64%** | 100.0% | No |
| 2. Blended 12% First-Loss | $24M (12%) | $176M | **7.33x** | $0.00M | 0.108% | 7.54% | 3.24% | No |
| **3. Blended 18% First-Loss** | **$36M (18%)** | **$164M** | **4.56x** | **$0.00M** | **0.019%** | **0.02%** | **0.41%** | **Yes** |
| 4. Blended 12% FL + Tier-3 FX Hedge | $24M (12%) | $176M | **7.33x** | $2.38M | 0.031% | **3.14%** | 1.02% | Near (3.14%) |

- **Practical DFI takeaway:** Without concessional protection, unhedged senior tail risk (**18.64%**) locks out private lenders. An **18% first-loss cushion ($36M)** eliminates almost all senior tail loss (**0.02% CVaR**) and mobilizes **$164M** (**4.56x** catalytic leverage). Pairing a smaller **12% first-loss ($24M)** with targeted **FX hedging only on Tier-3 currencies** ($2.38M/yr carry) preserves **7.33x** leverage and cuts senior 99% CVaR more than in half (from 7.54% to 3.14%).

<p align="center"><img src="outputs/charts/02_blended_finance_first_loss_waterfall.png" alt="Calibrated blended-finance senior 99% tail risk and catalytic mobilization" width="740"></p>

---

## 3. Impact-adjusted capital allocation frontier ($200M facility, calibrated)

| Allocation Strategy (15% Max Country Cap) | Expected Loss | 99% CVaR | Economic Capital | Tier-3 Frontier Share | Est. SME Jobs Supported | Jobs / $1M Econ. Capital |
|---|---:|---:|---:|---:|---:|---:|
| 1. Equal-Weight (16 Countries) | 4.89% | 14.77% | $29.53M | 31.2% | 21,162 | 716.6 |
| 2. Min Tail-Risk (Low-FX Tilt) | 3.35% | 10.16% | $20.32M | **10.0%** | 20,888 | **1,028.0** |
| **3. Impact-Optimized (CVaR Capped)** | **4.57%** | **13.64%** | **$27.27M** | **33.5%** | **22,371** | 820.3 |

Pure risk minimization cuts economic capital to $20.3M, but starves high-need frontier markets down to 10%. Optimizing directly for job creation under a 99% CVaR cap keeps **33.5%** deployed in underbanked Tier-3 markets, supports **+1,483 more SME jobs** than Min-Risk, and still lowers tail risk below Equal-Weight (13.64% vs 14.77%).

<p align="center"><img src="outputs/charts/03_dfi_impact_efficient_frontier.png" alt="Calibrated DFI jobs supported and impact efficiency per $1M economic capital" width="740"></p>

---

## Plain-English terms
- **DFI (Development Finance Institution):** Public or multilateral lenders (such as AfDB, IFC, Afreximbank, BII, FMO) investing to grow private businesses in developing economies while staying financially sustainable.
- **Blended finance & first-loss tranche:** Donor or DFI concessional capital that agrees to absorb the first slice of losses so cautious commercial investors will fund the larger senior slice.
- **Catalytic mobilization ratio:** Dollars of private commercial capital unlocked per $1 of concessional DFI risk capital.
- **Wrong-way FX risk:** When local currency crashes raise borrower defaults and shrink USD recoveries at the exact same time.

## Memo and quick start
- Investment committee memo: [docs/DFI_INVESTMENT_MEMO.md](docs/DFI_INVESTMENT_MEMO.md)
- Streamlit dashboard: [app/dashboard.py](app/dashboard.py) | SQL: [sql/dfi_01_sovereign_fx_vulnerability.sql](sql/dfi_01_sovereign_fx_vulnerability.sql)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_worldbank_data.py   # Real 2000-2024 World Bank WDI/IDS data
python scripts/run_pipeline.py              # DuckDB + 50k Blended-Finance MC + Impact Opt
pytest -v
```

*Author: Adedayo Adediran ([github.com/dayoadediran](https://github.com/dayoadediran)) | MIT License*
