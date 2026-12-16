# Validation Report: Kirana Wholesale Pre-Launch Dataset

Generated 2026-12-13 20:30:00. Parameters: OPENING_MONTH 2027-04, KIRANA_COUNT 120, RANDOM_SEED 2026, currency INR.

## Key Alignment & Pre-Launch Rules

- **Pre-launch strict:** Warehouse is not open yet. Zero historical orders, zero GST sales records, zero recovered dues/credit ledger rows.
- **GST skipped:** Per owner rule (vegetable shops & small suppliers have no GST registration), `products.gst_rate` is NULL and all price/margin checks compare pure net prices.
- **Demand unified:** `A018-A020` monthly purchase potential (`40k / 105k / 225k`) × Month-12 `share_of_wallet` (`42%`) aligns directly with `basket_templates` × `(30 / reorder_cycle_days)`.
- **Switch isolation:** `warehouse_zones`, `staff_plan`, and `cost_plan` include `applies_to_switch` (`all`, `own_or_hybrid`, `cold_storage`) so fresh-produce and delivery-mode switches never double-count.
- **All quotes profitable:** 0 supplier quotes exceed `products.price`, and all 15 fresh produce items carry 52 weekly quotes across the full year.

## Checks

| Result | Check | Detail |
|---|---|---|
| PASS | Foreign keys all resolve | 24079 references checked, 0 orphans |
| PASS | No duplicate primary or unique keys | 0 duplicate keys |
| PASS | Enumerated values valid | 32 enumerated columns, 0 bad values |
| PASS | low <= expected <= high (assumptions and shocks) | 0 violations |
| PASS | Price chain: ALL quotes < price <= current_supplier_price <= mrp | 220 products, 0 negative-margin/broken quotes |
| PASS | Payment preference shares in assumptions sum to 100% | expected sum = 100.0% (4 rows) |
| PASS | 0 kiranas with supplier_gap contradicting wants_* flags | 0 contradictions; 5 surveyed + 115 extended |
| PASS | Basket templates: 0 dont_stock items, all within kirana bands | 295 baskets, dont_stock=0, out_band=0, diff_bad=0 |
| PASS | Demand alignment: A018-A020 * M12 wallet within 25% of basket monthly spend | potential*42%=33,180 vs basket_mo=30,763 (ratio=1.08x) |
| PASS | Zone areas sum to 2,000 sq ft | 2000 |
| PASS | Zone monthly costs = Rent + Electricity (fixed + variable) | 88458.27 vs 88458.27 |
| PASS | Non-overlapping quotes & full-year weekly fresh produce quotes | overlaps=0, min fresh quotes/item=106 |
| PASS | Salaries at or above Delhi minimum wage floors | Apr 2025 Delhi floors satisfied |
| PASS | Scenario runs & monthly results populated | 63 runs, 756 monthly rows |

**14 of 14 checks pass.**

## Row Counts

| Table | Rows |
|---|---|
| calendar | 366 |
| suppliers | 24 |
| products | 220 |
| product_supplier_prices | 2,987 |
| kiranas | 120 |
| basket_templates | 3,878 |
| seasonality | 3,439 |
| warehouse_zones | 4 |
| delivery_options | 8 |
| staff_plan | 6 |
| cost_plan | 22 |
| ramp_plan | 12 |
| assumptions | 132 |
| shock_library | 17 |
| chains | 9 |
| chain_steps | 46 |
| fixes | 11 |
| scenario_runs | 63 |
| scenario_monthly_results | 756 |
| **Total** | **12,120** |
