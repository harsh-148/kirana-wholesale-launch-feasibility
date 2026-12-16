# Kirana Wholesale Warehouse — Pre-Launch Feasibility & Go / No-Go Decision System

> **Core Decision:** *Should we invest to open a 2,000 sq ft B2B kirana wholesale warehouse in Palam, Delhi — and under which exact delivery, pricing, and credit terms?*

---

## 1. How This Project Was Built (Field Research, Scope of AI & Transparency)

Unlike generic Kaggle/tutorial datasets, this project started with a real pre-launch business problem: **evaluating whether a new wholesale warehouse supplying local kirana stores should open before spending Day-1 capital.**

### 3-Stage Methodology
1. **Manual Field Interviews & Direct Ground Observation (Human-Collected Core):**
   - Manually interviewed **5–6 local kirana store owners** to gather direct feedback on vendor pricing, credit habits, and stockouts.
   - Sat and directly observed **10+ nearby kirana stores** across peak and off-peak hours (product movement, delivery timings, reorder behavior) and **observed local warehouse operations** (storage, handling, and dispatch workflows).
   - Real field patterns captured: `15–30` day reorder cycles (stores reorder only when old stock sells), crowded midday delivery slot (`11:30 am – 3:00 pm`), `40%–60%` incumbent stockouts, and unbilled/non-GST trade among small vegetable & local makers.
2. **Scoped Use of Python & AI for Dataset Enhancement:**
   - Manually observing `15–20` stores is enough to learn real ground patterns, **but not enough rows to stress-test 120 stores across a 2.5 km catchment (`19.6 sq km`) or 220 SKUs over 12 months**.
   - Therefore, I designed the schema and business rules myself and used **Python scripts (`generate_data.py`, `simulate_scenarios.py`) alongside AI-assisted productivity tooling** to synthetically expand the remaining store profiles, store names, and benchmark stress-test tables—while keeping every assumption explicitly tagged (`field`, `benchmark`, `online`, or `judgment`) in [`source_log.csv`](source_log.csv) and [`assumptions.csv`](csv/assumptions.csv).
3. **Strict Pre-Launch Integrity:**
   - The warehouse is **not open yet** — so there are **zero fabricated historical orders, zero GST sales records, and zero live recovered customer dues**. Customer credit preferences and expected ageing benchmarks are modeled purely to test working-capital risk.

---

## 2. Executive Answer & Visual Findings

**Verdict: `CONDITIONAL GO` — Launch ONLY with Asset-Light Third-Party Delivery + Cash-on-Delivery (or Tightly Capped Earned Credit).**

- **What "Resilience Score (0–100)" means:** A weighted survival metric combining **50%** months where rent & salaries are fully paid, **30%** profit kept during the worst shock chain vs. baseline, and **20%** ending cash buffer (capped at 3 months of fixed costs).
- Broad Day-1 `15-day` or `30-day` credit drains cash into unpaid receivables (`-₹7.5L` to `-₹38.1L` ending cash), and owning a dedicated vehicle + full-time driver from Day 1 loses `-₹3.64L` in Year 1 during ramp-up.
- Launching lean with `third_party` per-order delivery (`₹85–₹125`) + `COD` achieves **100.0 / 100 Resilience Score**, pays rent and salaries **12/12 months**, and turns a modest **+₹30,872** Year-1 net profit (`+₹40,049` packaged-only) with **₹19.85L** ending cash—subject to locking real distributor quotes and targeting >=2% net margin in Year 2.

![12-Month Cash Balance by Launch Terms](charts/01_go_nogo_cashflow.png)

![Top 10 Categories by Gross Profit and Margin](charts/02_category_margin_profit.png)

![Kirana Requirements and Current Supplier Gaps](charts/03_kirana_gaps_and_wants.png)

---

## 3. Summary Decision Scorecard

| Decision Dimension | Winning Launch Choice | Key Numbers Observed |
|---|---|---|
| **Final Verdict (`S1_Q12`)** | **GO ON STRICT TERMS** (`third_party` + `COD`) | **Resilience Score: `100.0 / 100`**, **12/12 months** rent & salaries paid |
| **Year-1 Outlook** | `R001` (with Fresh) / `R013` (Packaged Only) | Revenue **₹2.73 Cr** (`R001`) / **₹2.65 Cr** (`R013`), Net **+₹30,872** / **+₹40,049** |
| **Delivery Mode (`S1_Q07`)** | **Third-Party Per-Order (`₹85–₹125`)** | Own vehicle + driver loses **-₹3.64L** in Year 1 (`R005`) |
| **Credit Cash Trap (`S1_Q08`)** | **Avoid Broad Day-1 Credit** | `15-day` (`R003`) / `30-day` (`R004`) credit turns ending cash **-₹7.50L** to **-₹38.13L** |
| **Unit Handling Trap (`S4_Q03`)** | **Enforce Carton Minimums on ₹5–₹20 Packs** | At `₹1.10/unit` handling (`A040`), loose ₹5 Parle-G picking loses **-₹0.56/unit** (`203.7%` erosion) |
| **Worst Shock Chain (`S1_Q11`)** | `CH09` (30% 3-mo sales drop + credit stress) | Drops resilience to **45.6–53.3**; top control metric is `on_time_delivery_pct` |

---

## 4. Database Architecture (19 Tables, 6 Groups — MySQL 8.0)

Normalized relational schema with strict primary keys, `16` foreign keys, `24` secondary indexes, `49` `CHECK` constraints, and switch-isolation tags (`applies_to_switch` on `warehouse_zones`, `staff_plan`, and `cost_plan`). **14 of 14 automated data integrity checks pass** (see [`validation_report.md`](validation_report.md)).

```mermaid
flowchart LR
    G1["1. Customers & Demand<br/>kiranas (120)<br/>basket_templates (295 baskets)<br/>seasonality"] --> G6["6. Risk & Decision<br/>shock_library (17)<br/>chains (9) & chain_steps (46)<br/>fixes (11)<br/>scenario_runs (63)<br/>scenario_monthly_results (756)"]
    G2["2. Products & Suppliers<br/>products (220)<br/>suppliers (24)<br/>product_supplier_prices (2,987)"] --> G6
    G3["3. Warehouse & Delivery<br/>warehouse_zones (4)<br/>delivery_options (8)"] --> G6
    G4["4. People & Costs<br/>staff_plan (6)<br/>cost_plan (22)<br/>ramp_plan (12)"] --> G6
    G5["5. Calendar & Assumptions<br/>calendar (366 days)<br/>assumptions (132 rows)"] --> G6
```

---

## 5. The 31-Question Executive SQL Framework

All queries live in [`executive_31_queries.sql`](executive_31_queries.sql) (`ONLY_FULL_GROUP_BY`-compliant MySQL 8.0, sorted descending by business impact):

1. **Section 1 — Launch Feasibility & Go / No-Go Gate (`S1_Q01`–`S1_Q12`):** Pocket demand, revenue & CAC payback, fresh/cold-chain trade-off, supplier MOV vs M1 volume, zone turnover, Day-1 capex & monthly burn, 3P driver requirements (`11:30–15:00` slot), credit cash trap, 12-month ramp, sensitivity levers, shock survival & Month-6 exit loss, final Go/No-Go verdict.
2. **Section 2 — Merchandising, Shelf-Life & Margin Engine (`S2_Q01`–`S2_Q08`):** Traffic builders vs profit makers, running margin & max safe discount ceiling per SKU, short shelf-life (`<=30d`) keep/drop audit, back-end supplier discount slabs, store-format starter pitches, cross-sell bundles, seasonal pricing rules, wallet-share expansion path.
3. **Section 3 — Customer Acquisition, Market Gaps & Retention Strategy (`S3_Q01`–`S3_Q05`):** Ranked store wants by shop size, incumbent vendor vulnerability map, switching-hook design, trust-to-credit & recovery policy, field-visit vs referral/WhatsApp coverage model.
4. **Section 4 — Operational Risk Controls & Blind-Spot Audit (`S4_Q01`–`S4_Q06`):** Zone cross-contamination (`keep_away_rule`), one-way no-return supplier trap (`accepts_returns = 0`), ₹5–₹30 pack handling erosion, loose/fragile mix risk, category-level supplier-vs-kirana credit gap, morning early-warning radar (`watch_metric`).

---

## 6. Repository Structure & Quick Start

```text
├── README.md                              # Project story, visuals & findings
├── requirements.txt                       # Python dependencies (openpyxl, matplotlib)
├── charts/                                # Executive visual charts
├── schema.sql                             # MySQL 8.0 DDL (19 tables, FKs, CHECKs)
├── data.sql                               # Pre-launch seed data (12,120 rows)
├── kirana_workbench_all_in_one.sql        # Single-click MySQL Workbench setup script
├── executive_31_queries.sql               # 31 executive queries across 4 business sections
├── csv/                                   # 19 normalized CSV tables
├── spec.py / catalog.py / generate_data.py# Reproducible schema & data generator
├── simulate_scenarios.py                  # 12-month cash-flow & shock-chain engine
├── build_data.py / package_and_verify.py  # Validation suite & Excel/SQL packager
├── Kirana_Opening_Plan_Data_Review.xlsx   # Multi-sheet business review workbook
├── validation_report.md                   # Full 14-check integrity report
└── source_log.csv                         # Column-level source & assumption provenance
```

### Option A: Run in MySQL 8.0 Workbench
1. Open [`kirana_workbench_all_in_one.sql`](kirana_workbench_all_in_one.sql) and execute to create and load `kirana_wholesale`.
2. Open [`executive_31_queries.sql`](executive_31_queries.sql) and run section-by-section from `S1_Q01` to `S4_Q06`.

### Option B: Rebuild & Re-Verify from Python
```bash
pip install -r requirements.txt
python package_and_verify.py
```
