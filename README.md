# African Development Finance and Blended-Finance Risk Lab

Small and medium-sized businesses (SMEs) across Africa face a massive credit gap, even when underlying businesses are profitable. A core barrier for global pension funds and commercial banks is **currency-mismatch wrong-way risk**: when a local currency devalues sharply against the US Dollar, local-revenue borrowers face imported inflation and higher interest rates (pushing default rates up) at the exact moment USD-converted recoveries shrink.

**Development Finance Institutions (DFIs, public and multilateral lenders such as AfDB, IFC, Afreximbank, BII, and FMO)** use **blended finance** (layering concessional public or donor risk capital underneath commercial investors) to absorb those extreme tail losses and crowd in private money. This project combines **25 years of real World Bank data (2000 to 2024)** across **16 African economies** with a **calibrated 50,000-scenario Monte Carlo engine** modeling how to size first-loss guarantees, weigh targeted FX hedging, and optimize SME job creation under a strict tail-risk budget.

---

## 1. Sovereign debt and currency-mismatch vulnerability across 16 African economies (real World Bank data)

Using **400 real country-year records (2000 to 2024)** pulled directly from the **World Bank Open Data API** (`WDI` and International Debt Statistics `IDS`) and aggregated in DuckDB SQL, I measured each economy's worst single-year USD exchange-rate depreciation, recent **CPI inflation (Consumer Price Index, annual cost-of-living growth)**, external debt stock as a share of **GNI (Gross National Income)**, and **FX import reserves** (how many months of imports a central bank can cover, where the IMF views 3 months as a key safety floor):

- **Tier 3 High FX Stress (real World Bank data):** Nigeria (**129.2%** 2024 Naira FX shock; **19.7%** 2019 to 2024 average CPI, reaching **33.2%** in 2024), Angola (**119.7%** FX shock, 77.1% external debt/GNI), Ethiopia (**51.3%** FX shock, **1.36 months** of import reserves), Zambia (**128.5%** external debt/GNI, 42.3% FX shock), and Ghana (**46.2%** FX shock, **2.73 months** of reserves).
- **Tier 2 Moderate FX & Debt (real):** Egypt (**77.4%** FX shock, 4.59 months reserves) and Senegal (**123.3%** 2019 to 2024 average total external debt stock/GNI per World Bank IDS, which includes public plus private and state-owned enterprise project debt; **19.7%** worst 1-year FX shock from the 2015 Euro/CFA move, identical to CFA peers Cote d'Ivoire and Cameroon). *(Note: World Bank leaves individual country reserve lines blank for WAEMU members because reserves are pooled at the regional BCEAO central bank; our scoring table fills those blanks with the cross-country median of 4.59 months.)*
- **Tier 1 Resilient / Lower FX Volatility (real):** Botswana (10.9% external debt/GNI, 6.50 months reserves), Morocco, Cameroon, South Africa, Cote d'Ivoire, Tanzania, Kenya, Uganda, and Rwanda.

<p align="center"><img src="outputs/charts/01_africa_wb_fx_tail_and_debt_map.png" alt="Real 2000 to 2024 World Bank African FX tail shocks and debt vs reserves" width="740"></p>

---

## 2. Sizing a blended-finance first-loss tranche vs FX hedging (calibrated 50k scenarios)

To see how structural risk transfer unlocks commercial capital, I calibrated a **50,000-scenario correlated Student-t Monte Carlo simulation** to each country's real 2000 to 2024 World Bank FX volatility and macro tier for a modeled **$200M local-currency African SME credit facility**.

In a blended-finance waterfall, a **concessional first-loss tranche** (junior equity put up by a DFI or donor) agrees to absorb the initial losses so commercial **senior investors** only lose money in rare extreme crashes. Senior institutional investors typically look for **99% Conditional Value-at-Risk (99% CVaR, the average loss across the worst 1% of scenarios)** below ~3.0%, while DFIs track the **catalytic mobilization ratio** (how many dollars of private senior capital get unlocked per $1 of DFI concessional capital):

| Structure ($200M Facility, Calibrated 50k Paths) | DFI First-Loss | Senior Commercial | Mobilization Ratio | FX Hedge Carry / Yr | Senior Expected Loss | Senior 99% CVaR | Senior Impair Prob | Commercial IG Hurdle |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1. Commercial Only (No Guarantee) | $0M (0%) | $200M | 0.00x | $0.00M | 5.813% | **18.64%** | 100.0% | No |
| 2. Blended 12% First-Loss | $24M (12%) | $176M | **7.33x** | $0.00M | 0.108% | 7.54% | 3.24% | No |
| **3. Blended 18% First-Loss** | **$36M (18%)** | **$164M** | **4.56x** | **$0.00M** | **0.019%** | **0.02%** | **0.41%** | **Yes** |
| 4. Blended 12% FL + Tier-3 FX Hedge | $24M (12%) | $176M | **7.33x** | $2.38M | 0.031% | **3.14%** | 1.02% | Near (3.14%) |

- **What this means for structuring:** Unprotected senior investors face **18.64%** tail loss and refuse to participate. Committing an **18% first-loss cushion ($36M)** wipes out virtually all senior tail risk (**0.02% CVaR**) and crowds in **$164M** of private capital (**4.56x** leverage). Alternatively, keeping DFI equity smaller at **12% ($24M, 7.33x leverage)** while buying a targeted **local-currency FX hedge** (like a TCX currency swap) strictly on the five volatile Tier-3 currencies (**$2.38M/year** carry cost) cuts senior 99% CVaR more than in half from **7.54%** to **3.14%**.

<p align="center"><img src="outputs/charts/02_blended_finance_first_loss_waterfall.png" alt="Calibrated blended-finance senior 99% tail risk and catalytic mobilization" width="740"></p>

---

## 3. Balancing tail-risk capital against SME job creation (calibrated optimization)

Unlike a purely commercial fund, a DFI cannot simply avoid every frontier market to minimize risk. Using **economic capital** (the dollar buffer required to survive a 99% CVaR tail shock) and stylized SME job multipliers linked inversely to World Bank private credit depth (assuming $1M creates more incremental SME jobs where bank credit is scarcest), I compared three allocation rules across the 16 countries (capped at 15% max per country):

| Allocation Strategy ($200M Facility, Calibrated) | Expected Loss | 99% CVaR | Economic Capital | Tier-3 Frontier Share | Est. SME Jobs Supported | Jobs / $1M Econ. Capital |
|---|---:|---:|---:|---:|---:|---:|
| 1. Equal-Weight (16 Countries) | 4.89% | 14.77% | $29.53M | 31.2% | 21,162 | 716.6 |
| 2. Min Tail-Risk (Low-FX Tilt) | 3.35% | 10.16% | $20.32M | **10.0%** | 20,888 | **1,028.0** |
| **3. Impact-Optimized (CVaR Capped)** | **4.57%** | **13.64%** | **$27.27M** | **33.5%** | **22,371** | 820.3 |

Pure risk minimization trims economic capital to $20.3M, but slashes Tier-3 frontier countries down to **10%**, starving the exact underbanked economies a DFI exists to serve. Optimizing directly for jobs under an explicit 99% CVaR cap keeps **33.5%** in high-need Tier-3 markets, supports **+1,483 more SME jobs** than Min-Risk, and still lowers tail risk below an equal-weight portfolio (13.64% vs 14.77%). *(Honest caveat: job multipliers here are stylized functions of private credit depth to illustrate capital-vs-impact tradeoffs, not audited project evaluations.)*

<p align="center"><img src="outputs/charts/03_dfi_impact_efficient_frontier.png" alt="Calibrated DFI jobs supported and impact efficiency per $1M economic capital" width="740"></p>

---

## Memo and how to run

- Investment committee memo: [docs/DFI_INVESTMENT_MEMO.md](docs/DFI_INVESTMENT_MEMO.md)
- Interactive Streamlit app: [app/dashboard.py](app/dashboard.py) | DuckDB SQL: [sql/dfi_01_sovereign_fx_vulnerability.sql](sql/dfi_01_sovereign_fx_vulnerability.sql)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_worldbank_data.py   # Real 2000-2024 World Bank WDI/IDS data
python scripts/run_pipeline.py              # DuckDB + 50k Blended-Finance MC + Impact Opt
pytest -v
```

*Personal portfolio project by Adedayo Adediran ([github.com/dayoadediran](https://github.com/dayoadediran)) | MIT License*
