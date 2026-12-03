# African Development Finance and Blended-Finance Risk Lab

## Background
Small and medium-sized businesses (**SMEs**) across Africa create most local jobs, yet struggle to get affordable loans. Even when an African business is healthy in local currency (such as Naira, Cedi, or Shillings), global pension funds and commercial banks often refuse to lend because of **currency-mismatch wrong-way risk**: when a local currency drops sharply against the US Dollar, local prices and interest rates jump (causing more borrowers to miss payments) at the exact same moment USD loan recoveries lose value.

**Development Finance Institutions (DFIs)** are public or multilateral lenders (such as AfDB, IFC, Afreximbank, BII, and FMO) whose mission is to finance growing businesses in developing economies while staying financially sustainable. To bring cautious private investors into frontier markets, DFIs use **blended finance**, where DFI or donor money agrees to absorb the first slice of losses (**a first-loss cushion**) so commercial **senior lenders** face much lower crash risk.

## Objective
This project models how a DFI measures macro-currency risk and structures a **$200M African SME credit facility** to answer three questions:
1. Across 16 major African economies, which countries experienced the sharpest real currency devaluations, inflation spikes, and external debt pressure over the past 25 years?
2. How large a concessional first-loss cushion (or targeted currency hedge) is needed to lower senior investor crash risk below a commercial safety threshold, and how many private dollars does each $1 of DFI capital unlock?
3. How can a DFI allocate $200M across countries to maximize SME job creation without exceeding a strict tail-risk capital limit?

## Data used (real vs calibrated simulation)
- **Real public macro data (Part 1):** **400 real country-year records (2000 to 2024)** fetched directly from the **World Bank Open Data API** across **16 African economies** (`Nigeria, Kenya, Ghana, South Africa, Egypt, Morocco, Cote d'Ivoire, Senegal, Ethiopia, Tanzania, Rwanda, Uganda, Zambia, Angola, Cameroon, Botswana`), covering USD exchange rates, yearly inflation (**CPI**), real GDP growth, external debt as a share of national income (**GNI**), central bank foreign-exchange reserves (measured in months of imports), and private bank credit depth.
- **Calibrated risk and impact simulation (Parts 2 & 3):** Anchored to each country's real 2000 to 2024 World Bank exchange-rate volatility and macro risk tier, a **50,000-scenario Monte Carlo simulation** (running 50,000 random economic futures) models a **$200M local-currency SME credit facility** to compare blended-finance structures and capital allocations.

## Steps taken
1. **Downloaded 25 years of real World Bank macro and debt data across 16 African countries:** Saved 7 World Bank indicators (2000 to 2024) into Parquet and computed yearly local-currency depreciation against the US Dollar.
2. **Scored country macro-FX vulnerability in DuckDB SQL (real):** Ranked all 16 countries into three clear risk tiers (Tier 1 Resilient, Tier 2 Moderate FX & Debt, Tier 3 High FX Stress) based on worst 1-year currency drop, recent inflation, external debt load, and import reserve buffers.
3. **Built a 50,000-scenario Wrong-Way FX-Default simulator (calibrated):** Linked currency crashes directly to higher borrower defaults and lower USD recoveries, then tested four funding structures (no guarantee, 12% first-loss, 18% first-loss, and 12% first-loss plus targeted currency hedging on Tier-3 countries).
4. **Optimized country weights for SME jobs under a risk cap (calibrated):** Compared equal weights, pure lowest-risk weights, and an impact-optimized allocation capped at 15% per country.

---

## Key findings

### 1. Real 2000 to 2024 currency shocks and debt buffers across 16 African markets (World Bank)
- **Tier 3 High FX Stress (real):** Nigeria (**129.2%** 2024 Naira drop; **19.7%** 2019 to 2024 average yearly inflation, reaching **33.2%** in 2024), Angola (**119.7%** FX drop, 77.1% external debt/GNI), Ethiopia (**51.3%** FX drop, **1.36 months** of import reserves, well below the IMF's 3-month safety floor), Zambia (**128.5%** external debt/GNI, 42.3% FX drop), and Ghana (**46.2%** FX drop, **2.73 months** reserves).
- **Tier 2 Moderate FX & Debt (real):** Egypt (**77.4%** FX drop, 4.59 months reserves) and Senegal (**123.3%** 2019 to 2024 average total external debt stock/GNI per World Bank records, covering public plus private/state-enterprise project debt; **19.7%** worst 1-year FX drop from the 2015 Euro/CFA move, identical to CFA peers Cote d'Ivoire and Cameroon). *(Note: World Bank leaves individual country reserve rows blank for WAEMU members because they pool reserves at the regional BCEAO central bank; our scoring table fills those blanks with the 16-country median of 4.59 months.)*
- **Tier 1 Resilient / Lower FX Volatility (real):** Botswana (10.9% external debt/GNI, 6.50 months reserves), Morocco, Cameroon, South Africa, Cote d'Ivoire, Tanzania, Kenya, Uganda, and Rwanda.

<p align="center"><img src="outputs/charts/01_africa_wb_fx_tail_and_debt_map.png" alt="Real 2000 to 2024 World Bank African FX tail shocks and debt vs reserves" width="740"></p>

### 2. First-loss guarantees vs targeted currency hedging ($200M facility, 50k calibrated scenarios)
Cautious commercial senior lenders typically want **99% tail loss (99% CVaR, the average loss across the worst 1% of future scenarios)** below **3.0%** before investing. DFIs measure efficiency with the **catalytic mobilization ratio** (how many dollars of private commercial capital get unlocked per $1 of DFI first-loss equity):

| Structure ($200M Facility, Calibrated 50k Futures) | DFI First-Loss | Senior Commercial | Private $ per $1 DFI | Annual FX Hedge Cost | Senior Expected Loss | Senior Worst-1% Avg Loss (CVaR) | Chance Senior Loses Anything | Meets 3% Safety Hurdle |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1. Commercial Only (No Guarantee) | $0M (0%) | $200M | 0.00x | $0.00M | 5.813% | **18.64%** | 100.0% | No |
| 2. Blended 12% First-Loss | $24M (12%) | $176M | **7.33x** | $0.00M | 0.108% | 7.54% | 3.24% | No |
| **3. Blended 18% First-Loss** | **$36M (18%)** | **$164M** | **4.56x** | **$0.00M** | **0.019%** | **0.02%** | **0.41%** | **Yes** |
| 4. Blended 12% FL + Tier-3 FX Hedge | $24M (12%) | $176M | **7.33x** | $2.38M | 0.031% | **3.14%** | 1.02% | Near (3.14%) |

- Without a first-loss cushion, senior investors face **18.64%** worst-1% losses and walk away. An **18% DFI first-loss tranche ($36M)** cuts senior worst-1% losses to **0.02%** and unlocks **$164M** of commercial money (**4.56x** leverage). Alternatively, keeping DFI equity smaller at **12% ($24M, 7.33x leverage)** and buying a targeted **currency hedge** (like a TCX swap) only on the five volatile Tier-3 currencies (**$2.38M/year** cost) cuts senior tail risk more than in half from **7.54%** to **3.14%**.

<p align="center"><img src="outputs/charts/02_blended_finance_first_loss_waterfall.png" alt="Calibrated blended-finance senior 99% tail risk and catalytic mobilization" width="740"></p>

### 3. Balancing tail-risk capital against SME job creation ($200M facility, calibrated)
Using **economic capital** (the dollar buffer needed to survive a worst-1% crash) and stylized SME job multipliers tied inversely to World Bank bank-credit depth (assuming $1M creates more new jobs where local bank credit is scarcest):

| Allocation Strategy (15% Max Country Cap, Calibrated) | Expected Loss | Worst-1% Loss (CVaR) | Economic Capital | Share in Tier-3 Markets | Est. SME Jobs Supported | Jobs / $1M Econ. Capital |
|---|---:|---:|---:|---:|---:|---:|
| 1. Equal-Weight (16 Countries) | 4.89% | 14.77% | $29.53M | 31.2% | 21,162 | 716.6 |
| 2. Lowest Tail-Risk (Low-FX Tilt) | 3.35% | 10.16% | $20.32M | **10.0%** | 20,888 | **1,028.0** |
| **3. Impact-Optimized (Under Risk Cap)** | **4.57%** | **13.64%** | **$27.27M** | **33.5%** | **22,371** | 820.3 |

Simply minimizing risk cuts economic capital to $20.3M, but shrinks Tier-3 frontier countries down to **10%**, starving the exact underbanked economies a DFI exists to help. Optimizing for jobs under an explicit tail-risk cap keeps **33.5%** in high-need Tier-3 markets, supports **+1,483 more SME jobs** than lowest-risk weighting, and still lowers worst-1% losses below equal-weighting (13.64% vs 14.77%). *(Honest caveat: job multipliers are stylized illustrations based on bank credit depth, not audited project impact studies.)*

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
