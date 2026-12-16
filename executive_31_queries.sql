-- ============================================================================
-- KIRANA WHOLESALE WAREHOUSE (PRE-LAUNCH): EXECUTIVE DECISION & PLAYBOOK QUERIES
-- Target RDBMS : MySQL 8.0 (Workbench-ready, ONLY_FULL_GROUP_BY compliant)
-- Database     : kirana_wholesale
-- Total Queries: 31 Questions across 4 Executive Sections (Sorted DESC by Weight)
-- Pre-Launch   : Strictly pre-opening data (no live orders, GST sales, or recovered dues)
-- ============================================================================

USE `kirana_wholesale`;

-- ============================================================================
-- SECTION 1: LAUNCH FEASIBILITY & GO / NO-GO GATE (12 Questions)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- S1_Q01 [Weight: CRITICAL]
-- Market Opportunity & Switching Wedge:
-- How much monthly wholesale demand exists in the 2.5 km pocket by shop size,
-- and which current-supplier failures give us our strongest entry wedge?
-- ----------------------------------------------------------------------------
WITH basket_avg AS (
    SELECT bt.kirana_id,
           AVG(b_sum.basket_inr) AS avg_basket_inr
    FROM (
        SELECT kirana_id, basket_no, SUM(qty_per_order * p.price) AS basket_inr
        FROM basket_templates bt
        JOIN products p ON bt.product_id = p.product_id
        GROUP BY bt.kirana_id, bt.basket_no
    ) b_sum
    JOIN (SELECT DISTINCT kirana_id FROM basket_templates) bt ON b_sum.kirana_id = bt.kirana_id
    GROUP BY bt.kirana_id
)
SELECT k.shop_size_band,
       COUNT(*) AS total_kiranas,
       ROUND(AVG(ba.avg_basket_inr), 0) AS avg_order_basket_inr,
       ROUND(AVG(k.reorder_cycle_days), 1) AS avg_reorder_days,
       ROUND(SUM(ba.avg_basket_inr * (30.0 / k.reorder_cycle_days)), 0) AS est_monthly_basket_stream_inr,
       SUM(CASE WHEN k.shop_size_band = 'small'  THEN a18.expected
                WHEN k.shop_size_band = 'medium' THEN a19.expected
                ELSE a20.expected END) AS total_pocket_potential_all_suppliers_inr
FROM kiranas k
JOIN basket_avg ba ON k.kirana_id = ba.kirana_id
CROSS JOIN (SELECT expected FROM assumptions WHERE assumption_id = 'A018') a18
CROSS JOIN (SELECT expected FROM assumptions WHERE assumption_id = 'A019') a19
CROSS JOIN (SELECT expected FROM assumptions WHERE assumption_id = 'A020') a20
GROUP BY k.shop_size_band
ORDER BY total_pocket_potential_all_suppliers_inr DESC;

SELECT k.supplier_gap,
       COUNT(*) AS kirana_count,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_of_stores_pct
FROM kiranas k
GROUP BY k.supplier_gap
ORDER BY kirana_count DESC;


-- ----------------------------------------------------------------------------
-- S1_Q02 [Weight: CRITICAL]
-- Commercial Offer, Revenue Engine & Customer Attraction:
-- Where does our revenue come from (category & size), what price edge do we
-- offer, and which acquisition channel gives the lowest CAC vs 12-month value?
-- ----------------------------------------------------------------------------
SELECT p.category,
       COUNT(DISTINCT p.product_id) AS stockable_skus,
       ROUND(SUM(bt.qty_per_order * p.price * (30.0 / k.reorder_cycle_days)) / 2.5, 0) AS est_monthly_revenue_inr,
       ROUND(SUM(bt.qty_per_order * (p.price - qmin.best_quote) * (30.0 / k.reorder_cycle_days)) / 2.5, 0) AS est_monthly_gross_profit_inr,
       ROUND(AVG((p.current_supplier_price - p.price) / p.current_supplier_price * 100.0), 2) AS avg_price_beat_vs_incumbent_pct
FROM basket_templates bt
JOIN kiranas k ON bt.kirana_id = k.kirana_id
JOIN products p ON bt.product_id = p.product_id
JOIN (SELECT product_id, MIN(quote) AS best_quote FROM product_supplier_prices GROUP BY product_id) qmin
  ON p.product_id = qmin.product_id
WHERE p.stock_decision <> 'dont_stock'
GROUP BY p.category
ORDER BY est_monthly_gross_profit_inr DESC;

SELECT REPLACE(a.name, 'Acquisition cost per kirana: ', '') AS acquisition_channel,
       a.expected AS expected_cac_inr,
       a.low AS min_cac_inr,
       a.high AS max_cac_inr,
       ROUND((SELECT AVG(b_val * (30.0 / k.reorder_cycle_days)) * 12 * 0.14
              FROM kiranas k
              JOIN (SELECT kirana_id, AVG(s_val) AS b_val
                    FROM (SELECT kirana_id, basket_no, SUM(qty_per_order * pr.price) AS s_val
                          FROM basket_templates bt JOIN products pr ON bt.product_id = pr.product_id
                          GROUP BY kirana_id, basket_no) x
                    GROUP BY kirana_id) b ON k.kirana_id = b.kirana_id) / NULLIF(a.expected, 0), 1) AS ltv_to_cac_ratio_12m
FROM assumptions a
WHERE a.category = 'acquisition' AND a.unit = 'INR'
ORDER BY ltv_to_cac_ratio_12m DESC;


-- ----------------------------------------------------------------------------
-- S1_Q03 [Weight: HIGH]
-- Assortment & Cold-Chain Burden vs. Reward:
-- Does Fresh Produce or Cold Storage add profit or mainly risk/capex?
-- (Compares revenue share, shelf life, spoilage, and cold-room cost)
-- ----------------------------------------------------------------------------
SELECT CASE WHEN p.is_fresh = 1 THEN 'Fresh Produce' ELSE CONCAT('Packaged - ', p.storage_type) END AS storage_segment,
       COUNT(DISTINCT p.product_id) AS sku_count,
       ROUND(AVG(p.shelf_life_days), 1) AS avg_shelf_life_days,
       ROUND(SUM(bt.qty_per_order * p.price), 0) AS total_basket_value_inr,
       ROUND(100.0 * SUM(bt.qty_per_order * p.price) / SUM(SUM(bt.qty_per_order * p.price)) OVER (), 2) AS demand_share_pct,
       ROUND(AVG((p.price - qmin.best_quote) / p.price * 100.0), 2) AS avg_gross_margin_pct
FROM products p
LEFT JOIN basket_templates bt ON p.product_id = bt.product_id
JOIN (SELECT product_id, MIN(quote) AS best_quote FROM product_supplier_prices GROUP BY product_id) qmin
  ON p.product_id = qmin.product_id
WHERE p.stock_decision <> 'dont_stock'
GROUP BY CASE WHEN p.is_fresh = 1 THEN 'Fresh Produce' ELSE CONCAT('Packaged - ', p.storage_type) END
ORDER BY total_basket_value_inr DESC;


-- ----------------------------------------------------------------------------
-- S1_Q04 [Weight: CRITICAL]
-- Real Net Margin per Order & Pre-Launch Supplier MOV Check:
-- Can we meet supplier Minimum Order Values in Months 1-2 without overbuying,
-- and what net rupee profit remains per order after discounts, spoilage & delivery?
-- ----------------------------------------------------------------------------
WITH sup_stats AS (
    SELECT type AS supplier_type,
           COUNT(*) AS supplier_count,
           ROUND(AVG(min_order_value), 0) AS avg_mov_inr,
           ROUND(AVG(credit_days), 1) AS avg_credit_days,
           ROUND(AVG(bulk_discount_pct + monthly_commit_discount_pct), 2) AS avg_extra_discount_pct
    FROM suppliers
    GROUP BY type
),
quote_stats AS (
    SELECT s.type AS supplier_type,
           ROUND(AVG(p.price - q.quote), 2) AS avg_unit_gross_profit_inr,
           ROUND(AVG((p.price - q.quote) / p.price * 100.0), 2) AS avg_gross_margin_pct
    FROM product_supplier_prices q
    JOIN suppliers s ON q.supplier_id = s.supplier_id
    JOIN products p ON q.product_id = p.product_id
    GROUP BY s.type
)
SELECT ss.supplier_type,
       ss.supplier_count,
       ss.avg_mov_inr,
       ss.avg_credit_days,
       ss.avg_extra_discount_pct,
       qs.avg_unit_gross_profit_inr,
       qs.avg_gross_margin_pct
FROM sup_stats ss
JOIN quote_stats qs ON ss.supplier_type = qs.supplier_type
ORDER BY qs.avg_gross_margin_pct DESC, ss.avg_mov_inr ASC;

WITH m1_sku_demand AS (
    SELECT bt.product_id,
           SUM(bt.qty_per_order * (30.0 / k.reorder_cycle_days)) * (SELECT kiranas_active / 120.0 FROM ramp_plan WHERE month_no = 1) AS m1_expected_units
    FROM basket_templates bt
    JOIN kiranas k ON bt.kirana_id = k.kirana_id
    GROUP BY bt.product_id
)
SELECT s.type AS supplier_type,
       COUNT(*) AS sku_quotes,
       SUM(CASE WHEN q.min_qty > COALESCE(m1.m1_expected_units, 0) * 2 THEN 1 ELSE 0 END) AS quotes_exceeding_60d_m1_demand,
       ROUND(AVG(q.min_qty * q.quote), 0) AS avg_single_sku_min_buy_inr
FROM product_supplier_prices q
JOIN suppliers s ON q.supplier_id = s.supplier_id
LEFT JOIN m1_sku_demand m1 ON q.product_id = m1.product_id
WHERE q.valid_from = '2027-04-01'
GROUP BY s.type
ORDER BY avg_single_sku_min_buy_inr DESC;


-- ----------------------------------------------------------------------------
-- S1_Q05 [Weight: HIGH]
-- Inventory Refresh & Stock Rotation Speed:
-- How fast must each zone sell to refresh stock well inside shelf life,
-- and how many days does opening stock take to turn back into cash?
-- ----------------------------------------------------------------------------
WITH daily_cartons AS (
    SELECT p.storage_type,
           COUNT(DISTINCT p.product_id) AS active_skus,
           ROUND(AVG(p.shelf_life_days), 0) AS avg_shelf_life_days,
           ROUND(SUM(bt.qty_per_order * p.price) / COUNT(DISTINCT CONCAT(bt.kirana_id, '-', bt.basket_no)), 0) AS avg_basket_contribution_inr
    FROM products p
    LEFT JOIN basket_templates bt ON p.product_id = bt.product_id
    WHERE p.stock_decision <> 'dont_stock'
    GROUP BY p.storage_type
)
SELECT z.storage_type,
       z.capacity_units AS zone_capacity_cartons,
       dc.active_skus,
       dc.avg_shelf_life_days,
       a_hold.expected AS planned_days_held,
       a_safe.expected AS safety_stock_days,
       ROUND(dc.avg_shelf_life_days / NULLIF(a_hold.expected + a_safe.expected, 0), 1) AS safety_margin_turns_before_expiry,
       z.monthly_cost AS zone_monthly_cost_inr
FROM warehouse_zones z
JOIN daily_cartons dc ON z.storage_type = dc.storage_type
JOIN assumptions a_hold ON a_hold.name = CONCAT('Days of stock held: ',
    CASE z.storage_type
         WHEN 'dry' THEN 'dry goods'
         WHEN 'cool_dry' THEN 'cool-dry goods'
         WHEN 'humidity_controlled' THEN 'cool-dry goods'
         ELSE 'cold-chain goods'
    END)
CROSS JOIN (SELECT expected FROM assumptions WHERE assumption_id = 'A047') a_safe
ORDER BY safety_margin_turns_before_expiry ASC, z.monthly_cost DESC;


-- ----------------------------------------------------------------------------
-- S1_Q06 [Weight: CRITICAL]
-- Day-1 Capital Cheque & Unavoidable Monthly Running Burn:
-- Total launch cash needed (by delivery switch) & fixed monthly overhead.
-- ----------------------------------------------------------------------------
SELECT cost_type,
       applies_to_switch,
       fixed_or_variable,
       COUNT(*) AS line_items,
       SUM(amount) AS total_amount_inr
FROM cost_plan
GROUP BY cost_type, applies_to_switch, fixed_or_variable
ORDER BY cost_type ASC, total_amount_inr DESC;

SELECT applies_to_switch,
       role,
       SUM(headcount) AS total_headcount,
       SUM(headcount * monthly_salary) AS base_salary_bill_inr,
       ROUND(SUM(headcount * monthly_salary) * (1 + (SELECT expected/100.0 FROM assumptions WHERE assumption_id = 'A091')), 0) AS fully_loaded_salary_inr
FROM staff_plan
GROUP BY applies_to_switch, role
ORDER BY fully_loaded_salary_inr DESC;


-- ----------------------------------------------------------------------------
-- S1_Q07 [Weight: HIGH]
-- Delivery Model Choice & Third-Party Driver Requirement:
-- Cheapest delivery mode per order & exact 3P drivers needed for M1, M6, M12,
-- including the crowded 11:30 am - 3:00 pm delivery window.
-- ----------------------------------------------------------------------------
SELECT d.mode,
       d.vehicle_type,
       d.fixed_cost_month,
       d.per_order_fee,
       d.cost_per_km,
       d.needs_driver,
       ROUND((d.fixed_cost_month + CASE WHEN d.needs_driver = 1
             THEN (SELECT monthly_salary * 1.17 FROM staff_plan WHERE role = 'driver' LIMIT 1) ELSE 0 END) / 100.0
             + d.per_order_fee + (d.cost_per_km * 3.5 / (SELECT expected FROM assumptions WHERE assumption_id = 'A092')), 2) AS cost_per_order_at_100_orders_mo_inr
FROM delivery_options d
ORDER BY cost_per_order_at_100_orders_mo_inr ASC;

SELECT rp.month_no,
       rp.kiranas_active,
       ROUND(rp.kiranas_active * (SELECT AVG(30.0 / reorder_cycle_days) FROM kiranas) / 30.0, 2) AS avg_orders_per_day,
       ROUND((rp.kiranas_active * (SELECT AVG(30.0 / reorder_cycle_days) FROM kiranas) / 30.0)
             * (SELECT SUM(CASE WHEN preferred_slot = 'midday_1130_1500' THEN 1.0 ELSE 0.0 END) / COUNT(*) FROM kiranas), 2) AS midday_slot_orders_per_day,
       CEIL((rp.kiranas_active * (SELECT AVG(30.0 / reorder_cycle_days) FROM kiranas) / 30.0)
             / (SELECT expected FROM assumptions WHERE assumption_id = 'A090')) AS min_3p_drivers_needed_avg_day,
       CEIL(((rp.kiranas_active * (SELECT AVG(30.0 / reorder_cycle_days) FROM kiranas) / 30.0) * 1.5)
             / (SELECT expected FROM assumptions WHERE assumption_id = 'A090')) AS peak_festival_3p_drivers_needed
FROM ramp_plan rp
WHERE rp.month_no IN (1, 3, 6, 9, 12)
ORDER BY rp.month_no ASC;


-- ----------------------------------------------------------------------------
-- S1_Q08 [Weight: CRITICAL]
-- The Credit & Working Capital Cash Trap:
-- Compare 12-month cash balance & resilience across COD, Advance, 15d & 30d credit.
-- ----------------------------------------------------------------------------
SELECT r.payment_term,
       r.delivery_mode,
       r.resilience_score,
       ROUND(SUM(m.revenue), 0) AS year1_revenue_inr,
       ROUND(SUM(m.net_profit), 0) AS year1_net_profit_inr,
       ROUND(MIN(m.cash_balance), 0) AS lowest_cash_trough_inr,
       ROUND(MAX(CASE WHEN m.month_no = 12 THEN m.cash_balance END), 0) AS ending_cash_m12_inr,
       SUM(m.rent_and_salaries_paid) AS months_rent_salaries_paid
FROM scenario_runs r
JOIN scenario_monthly_results m ON r.run_id = m.run_id
WHERE r.chain_id IS NULL AND r.fix_id IS NULL AND r.flexed_assumption_id IS NULL
  AND r.includes_30pct_drop = 0 AND r.fresh_yes_no = 1 AND r.delivery_mode = 'third_party'
GROUP BY r.payment_term, r.delivery_mode, r.resilience_score
ORDER BY r.resilience_score DESC, ending_cash_m12_inr DESC;


-- ----------------------------------------------------------------------------
-- S1_Q09 [Weight: CRITICAL]
-- Break-Even, Ramp Realism & Capital Payback Timeline:
-- Month-by-month revenue, profit & cash under the winning launch setup (R001).
-- ----------------------------------------------------------------------------
SELECT m.month_no,
       rp.kiranas_active,
       rp.share_of_wallet AS wallet_pct,
       m.revenue AS monthly_revenue_inr,
       m.gross_profit AS monthly_gross_profit_inr,
       m.net_profit AS monthly_net_profit_inr,
       m.cash_balance AS cumulative_cash_inr,
       m.rent_and_salaries_paid
FROM scenario_monthly_results m
JOIN ramp_plan rp ON m.month_no = rp.month_no
WHERE m.run_id = 'R001'
ORDER BY m.month_no ASC;


-- ----------------------------------------------------------------------------
-- S1_Q10 [Weight: HIGH]
-- Top Profit Sensitivity Levers:
-- Which single assumption changes Year-1 net profit the most (high vs low swing)?
-- ----------------------------------------------------------------------------
SELECT a.assumption_id,
       a.name AS flexed_assumption,
       ROUND(MAX(CASE WHEN r.size_case = 'high' THEN tot.net_12m END), 0) AS high_case_net_12m_inr,
       ROUND(MIN(CASE WHEN r.size_case = 'low'  THEN tot.net_12m END), 0) AS low_case_net_12m_inr,
       ROUND(ABS(MAX(CASE WHEN r.size_case = 'high' THEN tot.net_12m END) -
                 MIN(CASE WHEN r.size_case = 'low'  THEN tot.net_12m END)), 0) AS profit_swing_inr
FROM scenario_runs r
JOIN assumptions a ON r.flexed_assumption_id = a.assumption_id
JOIN (SELECT run_id, SUM(net_profit) AS net_12m FROM scenario_monthly_results GROUP BY run_id) tot
  ON r.run_id = tot.run_id
GROUP BY a.assumption_id, a.name
ORDER BY profit_swing_inr DESC;


-- ----------------------------------------------------------------------------
-- S1_Q11 [Weight: CRITICAL]
-- Shock Survival, #1 Preventive Fix & Month-6 Exit Loss:
-- Worst shock chains, top risk fixes, and recoverable vs sunk capital at Month 6.
-- ----------------------------------------------------------------------------
SELECT r.run_id,
       c.chain_name,
       r.size_case,
       r.includes_30pct_drop,
       r.resilience_score,
       ROUND(SUM(m.net_profit), 0) AS year1_net_profit_inr,
       ROUND(MIN(m.cash_balance), 0) AS worst_cash_inr,
       SUM(m.rent_and_salaries_paid) AS months_paid
FROM scenario_runs r
JOIN chains c ON r.chain_id = c.chain_id
JOIN scenario_monthly_results m ON r.run_id = m.run_id
WHERE r.fix_id IS NULL AND r.flexed_assumption_id IS NULL AND r.delivery_mode = 'third_party' AND r.payment_term = 'cod'
GROUP BY r.run_id, c.chain_name, r.size_case, r.includes_30pct_drop, r.resilience_score
ORDER BY r.resilience_score ASC, year1_net_profit_inr ASC;

SELECT f.fix_id,
       f.name AS preventive_fix,
       f.one_time_cost,
       f.monthly_cost,
       f.watch_metric,
       r.resilience_score AS post_fix_resilience_score
FROM fixes f
JOIN scenario_runs r ON f.fix_id = r.fix_id
ORDER BY post_fix_resilience_score DESC, f.monthly_cost ASC;

SELECT SUM(CASE WHEN cost_item LIKE 'Security deposit%' OR cost_item LIKE 'Opening stock%' THEN amount
                WHEN cost_item LIKE 'Racking%' THEN amount * 0.50 ELSE 0 END) AS est_recoverable_exit_assets_inr,
       SUM(CASE WHEN cost_item NOT LIKE 'Security deposit%' AND cost_item NOT LIKE 'Opening stock%'
                 AND cost_item NOT LIKE 'Racking%' THEN amount ELSE amount * 0.50 END) AS est_sunk_one_time_loss_inr
FROM cost_plan
WHERE cost_type = 'one_time' AND applies_to_switch <> 'own_or_hybrid';


-- ----------------------------------------------------------------------------
-- S1_Q12 [Weight: CRITICAL - FINAL VERDICT]
-- Go / No-Go Launch Decision Across All Strategy Combinations:
-- Ranked by resilience score and Year-1 profit against locked Go Criteria.
-- ----------------------------------------------------------------------------
SELECT r.run_id,
       r.fresh_yes_no,
       r.delivery_mode,
       r.payment_term,
       r.resilience_score,
       SUM(m.rent_and_salaries_paid) AS months_paid_of_12,
       ROUND(SUM(m.revenue), 0) AS year1_revenue_inr,
       ROUND(SUM(m.net_profit), 0) AS year1_net_profit_inr,
       CASE
           WHEN SUM(m.rent_and_salaries_paid) = 12 AND r.resilience_score >= 60 AND SUM(m.net_profit) > 0
                THEN 'GO ON THESE TERMS'
           WHEN SUM(m.rent_and_salaries_paid) = 12 AND r.resilience_score >= 60
                THEN 'CONDITIONAL GO (Margin/Payback Watch)'
           ELSE 'NO-GO UNDER THESE TERMS'
       END AS final_verdict
FROM scenario_runs r
JOIN scenario_monthly_results m ON r.run_id = m.run_id
WHERE r.chain_id IS NULL AND r.fix_id IS NULL AND r.flexed_assumption_id IS NULL AND r.includes_30pct_drop = 0
GROUP BY r.run_id, r.fresh_yes_no, r.delivery_mode, r.payment_term, r.resilience_score
ORDER BY r.resilience_score DESC, year1_net_profit_inr DESC;


-- ============================================================================
-- SECTION 2: MERCHANDISING, SHELF-LIFE & MARGIN ENGINE (8 Questions)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- S2_Q01 [Weight: HIGH]
-- Traffic Builders vs. Profit Makers:
-- Which SKUs drive the highest basket frequency vs highest rupee gross profit?
-- ----------------------------------------------------------------------------
SELECT p.product_id,
       p.name,
       p.category,
       p.pack_size,
       COUNT(DISTINCT bt.kirana_id) AS stores_ordering,
       SUM(bt.qty_per_order) AS total_units_in_baskets,
       ROUND(SUM(bt.qty_per_order * p.price), 0) AS basket_revenue_inr,
       ROUND(SUM(bt.qty_per_order * (p.price - qmin.best_quote)), 0) AS basket_gross_profit_inr,
       ROUND((p.price - qmin.best_quote) / p.price * 100.0, 2) AS unit_margin_pct
FROM basket_templates bt
JOIN products p ON bt.product_id = p.product_id
JOIN (SELECT product_id, MIN(quote) AS best_quote FROM product_supplier_prices GROUP BY product_id) qmin
  ON p.product_id = qmin.product_id
GROUP BY p.product_id, p.name, p.category, p.pack_size, p.price, qmin.best_quote
ORDER BY basket_gross_profit_inr DESC, stores_ordering DESC
LIMIT 25;


-- ----------------------------------------------------------------------------
-- S2_Q02 [Weight: CRITICAL]
-- Running Margin & Maximum Safe Discount Ceiling per Product:
-- Buy quote -> selling price -> incumbent price -> safe max discount headroom.
-- ----------------------------------------------------------------------------
SELECT p.product_id,
       p.name,
       p.category,
       ROUND(qmin.best_quote, 2) AS best_supplier_quote_inr,
       p.price AS our_selling_price_inr,
       p.current_supplier_price AS incumbent_price_inr,
       p.market_rate,
       ROUND(p.price - qmin.best_quote, 2) AS running_margin_inr,
       ROUND((p.price - qmin.best_quote) / p.price * 100.0, 2) AS max_safe_discount_ceiling_pct,
       ROUND(GREATEST(0, ((p.price - qmin.best_quote) / p.price * 100.0) - 3.0), 2) AS safe_promo_headroom_keeping_3pct_net_pct
FROM products p
JOIN (SELECT product_id, MIN(quote) AS best_quote FROM product_supplier_prices GROUP BY product_id) qmin
  ON p.product_id = qmin.product_id
WHERE p.stock_decision <> 'dont_stock'
ORDER BY running_margin_inr DESC, max_safe_discount_ceiling_pct DESC
LIMIT 30;


-- ----------------------------------------------------------------------------
-- S2_Q03 [Weight: HIGH]
-- Short Shelf-Life & Fast-Sell SKU Decision:
-- Fast-expiring items (<=30 days), spoilage assumption, and keep/small/drop call.
-- ----------------------------------------------------------------------------
SELECT p.product_id,
       p.name,
       p.category,
       p.shelf_life_days,
       p.storage_type,
       p.damage_risk,
       p.stock_decision,
       ROUND((p.price - qmin.best_quote) / p.price * 100.0, 2) AS gross_margin_pct,
       COALESCE(SUM(bt.qty_per_order), 0) AS total_basket_units
FROM products p
JOIN (SELECT product_id, MIN(quote) AS best_quote FROM product_supplier_prices GROUP BY product_id) qmin
  ON p.product_id = qmin.product_id
LEFT JOIN basket_templates bt ON p.product_id = bt.product_id
WHERE p.shelf_life_days <= 30
GROUP BY p.product_id, p.name, p.category, p.shelf_life_days, p.storage_type, p.damage_risk, p.stock_decision, p.price, qmin.best_quote
ORDER BY total_basket_units DESC, p.shelf_life_days ASC;


-- ----------------------------------------------------------------------------
-- S2_Q04 [Weight: HIGH]
-- Back-End Supplier Slab Stacking (Bulk + Monthly Commitment Discounts):
-- Suppliers offering the highest extra back-end margin on fast-moving SKUs.
-- ----------------------------------------------------------------------------
SELECT s.supplier_id,
       s.name AS supplier_name,
       s.type,
       s.bulk_discount_pct,
       s.monthly_commit_discount_pct,
       ROUND(s.bulk_discount_pct + s.monthly_commit_discount_pct, 2) AS total_backend_discount_pct,
       s.credit_days,
       s.min_order_value,
       s.reliability_score,
       COUNT(DISTINCT q.product_id) AS skus_quoted
FROM suppliers s
JOIN product_supplier_prices q ON s.supplier_id = q.supplier_id
GROUP BY s.supplier_id, s.name, s.type, s.bulk_discount_pct, s.monthly_commit_discount_pct, s.credit_days, s.min_order_value, s.reliability_score
ORDER BY total_backend_discount_pct DESC, s.reliability_score DESC;


-- ----------------------------------------------------------------------------
-- S2_Q05 [Weight: MEDIUM]
-- Shop-Type Starter Pitch (Top Categories per Kirana Format):
-- Highest-spending categories for each of the 5 store types.
-- ----------------------------------------------------------------------------
SELECT k.store_type,
       p.category,
       COUNT(DISTINCT k.kirana_id) AS stores_buying,
       ROUND(SUM(bt.qty_per_order * p.price), 0) AS category_spend_inr
FROM kiranas k
JOIN basket_templates bt ON k.kirana_id = bt.kirana_id
JOIN products p ON bt.product_id = p.product_id
GROUP BY k.store_type, p.category
ORDER BY k.store_type ASC, category_spend_inr DESC;


-- ----------------------------------------------------------------------------
-- S2_Q06 [Weight: MEDIUM]
-- Smart Bundles & Cross-Sell Combos (Boosting Order Value):
-- Most frequent co-purchased product pairs weighted by combined basket profit.
-- ----------------------------------------------------------------------------
SELECT p1.name AS anchor_item,
       p2.name AS addon_item,
       p2.category AS addon_category,
       COUNT(*) AS co_occurrences,
       ROUND(AVG((p1.price - q1.mq) + (p2.price - q2.mq)), 2) AS combined_unit_profit_inr
FROM basket_templates b1
JOIN basket_templates b2 ON b1.kirana_id = b2.kirana_id AND b1.basket_no = b2.basket_no AND b1.product_id < b2.product_id
JOIN products p1 ON b1.product_id = p1.product_id
JOIN products p2 ON b2.product_id = p2.product_id
JOIN (SELECT product_id, MIN(quote) AS mq FROM product_supplier_prices GROUP BY product_id) q1 ON p1.product_id = q1.product_id
JOIN (SELECT product_id, MIN(quote) AS mq FROM product_supplier_prices GROUP BY product_id) q2 ON p2.product_id = q2.product_id
GROUP BY p1.name, p2.name, p2.category
ORDER BY co_occurrences DESC, combined_unit_profit_inr DESC
LIMIT 20;


-- ----------------------------------------------------------------------------
-- S2_Q07 [Weight: MEDIUM]
-- Seasonal & Festival Pricing Rules (When to Hold Full Price vs. Promo):
-- Highest surge periods (hold full margin) vs lowest troughs (targeted promo).
-- ----------------------------------------------------------------------------
SELECT s.period_type,
       s.period,
       p.category,
       ROUND(AVG(s.multiplier), 2) AS avg_demand_multiplier,
       CASE WHEN AVG(s.multiplier) >= 1.20 THEN 'HOLD FULL PRICE (Surge Demand)'
            WHEN AVG(s.multiplier) <= 0.88 THEN 'RUN TARGETED PROMO (Slow Period)'
            ELSE 'STANDARD PRICING' END AS pricing_action
FROM seasonality s
JOIN products p ON s.product_id = p.product_id
GROUP BY s.period_type, s.period, p.category
HAVING AVG(s.multiplier) >= 1.20 OR AVG(s.multiplier) <= 0.88
ORDER BY avg_demand_multiplier DESC;


-- ----------------------------------------------------------------------------
-- S2_Q08 [Weight: MEDIUM]
-- Wallet-Share Expansion Path (15% -> 40%+):
-- Core high-penetration categories (Month 1 hook) vs secondary categories (M2-M3).
-- ----------------------------------------------------------------------------
SELECT p.category,
       COUNT(DISTINCT bt.kirana_id) AS kirana_reach_count,
       ROUND(100.0 * COUNT(DISTINCT bt.kirana_id) / (SELECT COUNT(*) FROM kiranas), 1) AS store_penetration_pct,
       ROUND(SUM(bt.qty_per_order * (p.price - qmin.mq)), 0) AS total_gp_pool_inr,
       CASE WHEN COUNT(DISTINCT bt.kirana_id) >= 75 THEN 'PHASE 1 (M1 Entry Hook)'
            WHEN COUNT(DISTINCT bt.kirana_id) >= 40 THEN 'PHASE 2 (M2 Basket Expansion)'
            ELSE 'PHASE 3 (M3 Niche Margin Add-On)' END AS expansion_wave
FROM basket_templates bt
JOIN products p ON bt.product_id = p.product_id
JOIN (SELECT product_id, MIN(quote) AS mq FROM product_supplier_prices GROUP BY product_id) qmin ON p.product_id = qmin.product_id
GROUP BY p.category
ORDER BY store_penetration_pct DESC, total_gp_pool_inr DESC;


-- ============================================================================
-- SECTION 3: CUSTOMER ACQUISITION, MARKET GAPS & RETENTION STRATEGY (5 Questions)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- S3_Q01 [Weight: HIGH]
-- Kirana Wants Priority Ranking by Store Size:
-- Ranked share of all 8 store requirements across Small, Medium, and Large shops.
-- ----------------------------------------------------------------------------
SELECT shop_size_band,
       COUNT(*) AS stores,
       ROUND(100.0 * AVG(wants_lower_price), 1) AS wants_lower_price_pct,
       ROUND(100.0 * AVG(wants_on_time_delivery), 1) AS wants_on_time_pct,
       ROUND(100.0 * AVG(wants_good_quality), 1) AS wants_good_quality_pct,
       ROUND(100.0 * AVG(wants_expiry_exchange), 1) AS wants_expiry_exchange_pct,
       ROUND(100.0 * AVG(wants_credit), 1) AS wants_credit_pct,
       ROUND(100.0 * AVG(wants_free_delivery), 1) AS wants_free_delivery_pct,
       ROUND(100.0 * AVG(wants_fresh), 1) AS wants_fresh_pct,
       ROUND(100.0 * AVG(wants_small_orders), 1) AS wants_small_orders_pct
FROM kiranas
GROUP BY shop_size_band
ORDER BY stores DESC;


-- ----------------------------------------------------------------------------
-- S3_Q02 [Weight: HIGH]
-- Competitor Vulnerability Map by Old Vendor Type:
-- Top failures experienced by stores buying from each incumbent supplier type.
-- ----------------------------------------------------------------------------
SELECT current_supplier,
       supplier_gap,
       COUNT(*) AS affected_stores,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY current_supplier), 1) AS pct_within_vendor_type
FROM kiranas
GROUP BY current_supplier, supplier_gap
ORDER BY affected_stores DESC;


-- ----------------------------------------------------------------------------
-- S3_Q03 [Weight: HIGH]
-- The Switching Hook (Entry Price + Bulk Tiers + Onboarding Cost):
-- Planned discount tiers & trial-order budget vs incumbent savings per basket.
-- ----------------------------------------------------------------------------
SELECT assumption_id,
       name AS commercial_lever,
       low,
       expected,
       high,
       unit
FROM assumptions
WHERE category IN ('pricing', 'acquisition') AND (name LIKE '%discount%' OR name LIKE '%trial%' OR name LIKE '%commit%')
ORDER BY unit DESC, expected DESC;


-- ----------------------------------------------------------------------------
-- S3_Q04 [Weight: HIGH]
-- Trust-to-Credit Ladder & Service-Recovery Policy:
-- Planned credit limits by size, expected dues risk, and best recovery action.
-- ----------------------------------------------------------------------------
SELECT k.shop_size_band,
       COUNT(*) AS credit_preferring_stores,
       ROUND(AVG(k.credit_days_taken), 1) AS avg_credit_days_requested,
       a_lim.expected AS planned_credit_limit_inr,
       (SELECT expected FROM assumptions WHERE assumption_id = 'A076') AS bad_debt_15d_pct,
       (SELECT expected FROM assumptions WHERE assumption_id = 'A077') AS bad_debt_30d_pct
FROM kiranas k
JOIN assumptions a_lim ON a_lim.name = CONCAT('Credit limit: ', k.shop_size_band, ' kirana')
WHERE k.payment_preference = 'credit'
GROUP BY k.shop_size_band, a_lim.expected
ORDER BY planned_credit_limit_inr DESC;

SELECT CASE WHEN name LIKE 'Priority%' THEN 'Priority Delivery'
            WHEN name LIKE 'Discount%' THEN 'Next-Order Discount (5%)'
            ELSE 'Free Item' END AS recovery_action,
       MAX(CASE WHEN name LIKE '%cost per use%' THEN expected END) AS cost_inr,
       MAX(CASE WHEN name LIKE '%retention effect%' THEN expected END) AS retention_uplift_pp
FROM assumptions
WHERE category = 'recovery' AND (name LIKE 'Priority%' OR name LIKE 'Discount%' OR name LIKE 'Free item%')
GROUP BY CASE WHEN name LIKE 'Priority%' THEN 'Priority Delivery'
              WHEN name LIKE 'Discount%' THEN 'Next-Order Discount (5%)'
              ELSE 'Free Item' END
ORDER BY retention_uplift_pp DESC;


-- ----------------------------------------------------------------------------
-- S3_Q05 [Weight: MEDIUM]
-- Relationship Coverage Model (Field Visits vs. Referrals vs. WhatsApp):
-- Segmenting all 120 stores by value tier for high-touch vs low-touch coverage.
-- ----------------------------------------------------------------------------
SELECT k.route_cluster,
       k.shop_size_band,
       COUNT(*) AS store_count,
       ROUND(AVG(b.avg_bask), 0) AS avg_order_inr,
       CASE WHEN k.shop_size_band = 'large' THEN 'Owner / Senior Rep Field Visit (Rs 900 CAC)'
            WHEN k.shop_size_band = 'medium' THEN 'Trial Offer + Monthly Visit (Rs 1,100 CAC)'
            ELSE 'Referral + WhatsApp Reorder Outreach (Rs 500-700 CAC)' END AS recommended_touch_model
FROM kiranas k
JOIN (
    SELECT kirana_id, AVG(b_val) AS avg_bask
    FROM (SELECT kirana_id, basket_no, SUM(qty_per_order * p.price) AS b_val
          FROM basket_templates bt JOIN products p ON bt.product_id = p.product_id
          GROUP BY kirana_id, basket_no) t
    GROUP BY kirana_id
) b ON k.kirana_id = b.kirana_id
GROUP BY k.route_cluster, k.shop_size_band
ORDER BY avg_order_inr DESC, store_count DESC;


-- ============================================================================
-- SECTION 4: OPERATIONAL RISK CONTROLS & BLIND-SPOT AUDIT (6 Questions)
-- (Pre-Opening Dead-Rent Check Removed per Owner Direction)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- S4_Q01 [Weight: CRITICAL]
-- Cross-Contamination Audit (`keep_away_rule` Inside 4 Shared Storage Zones):
-- Incompatible product groups sharing the same warehouse room.
-- ----------------------------------------------------------------------------
SELECT storage_type,
       keep_away_rule,
       COUNT(*) AS sku_count,
       GROUP_CONCAT(DISTINCT category ORDER BY category SEPARATOR ', ') AS categories_sharing_zone
FROM products
WHERE stock_decision <> 'dont_stock'
GROUP BY storage_type, keep_away_rule
ORDER BY sku_count DESC;


-- ----------------------------------------------------------------------------
-- S4_Q02 [Weight: CRITICAL]
-- The "One-Way Return Trap" (Kiranas Expect Returns, Suppliers Refuse Returns):
-- Products where ALL or majority of active suppliers have accepts_returns = 0.
-- ----------------------------------------------------------------------------
WITH prod_sup AS (
    SELECT DISTINCT q.product_id, q.supplier_id
    FROM product_supplier_prices q
)
SELECT p.product_id,
       p.name,
       p.category,
       p.shelf_life_days,
       COUNT(*) AS total_suppliers,
       SUM(CASE WHEN s.accepts_returns = 0 THEN 1 ELSE 0 END) AS no_return_suppliers,
       ROUND(100.0 * SUM(CASE WHEN s.accepts_returns = 0 THEN 1 ELSE 0 END) / COUNT(*), 0) AS unrecoverable_supplier_pct
FROM products p
JOIN prod_sup ps ON p.product_id = ps.product_id
JOIN suppliers s ON ps.supplier_id = s.supplier_id
WHERE p.stock_decision <> 'dont_stock'
GROUP BY p.product_id, p.name, p.category, p.shelf_life_days
HAVING unrecoverable_supplier_pct >= 50
ORDER BY unrecoverable_supplier_pct DESC, p.shelf_life_days ASC
LIMIT 25;


-- ----------------------------------------------------------------------------
-- S4_Q03 [Weight: HIGH]
-- Unit-Handling Erosion on Low-MRP Packs (Rs 5 / Rs 10 / Rs 20 Items):
-- Impact of Rs 1.10/unit handling cost (A040) on loose single-unit margin.
-- ----------------------------------------------------------------------------
SELECT p.product_id,
       p.name,
       p.brand,
       p.pack_size,
       p.mrp,
       p.price AS unit_selling_price_inr,
       ROUND(p.price - qmin.mq, 2) AS unit_gross_profit_inr,
       a40.expected AS handling_cost_per_unit_inr,
       ROUND((p.price - qmin.mq) - a40.expected, 2) AS net_after_single_unit_handling_inr,
       ROUND(a40.expected / NULLIF(p.price - qmin.mq, 0) * 100.0, 1) AS handling_eats_margin_pct
FROM products p
JOIN (SELECT product_id, MIN(quote) AS mq FROM product_supplier_prices GROUP BY product_id) qmin
  ON p.product_id = qmin.product_id
CROSS JOIN (SELECT expected FROM assumptions WHERE assumption_id = 'A040') a40
WHERE p.mrp <= 30 AND p.stock_decision <> 'dont_stock'
ORDER BY handling_eats_margin_pct DESC
LIMIT 20;


-- ----------------------------------------------------------------------------
-- S4_Q04 [Weight: HIGH]
-- Heavy-vs-Fragile Mix Risk (`loose`/`open` Packaging & High Damage Risk):
-- Share of basket value in loose/open/high-damage items needing crate segregation.
-- ----------------------------------------------------------------------------
SELECT p.packaging_type,
       p.damage_risk,
       COUNT(DISTINCT p.product_id) AS sku_count,
       ROUND(SUM(bt.qty_per_order * p.price), 0) AS basket_value_exposed_inr,
       ROUND(100.0 * SUM(bt.qty_per_order * p.price) / SUM(SUM(bt.qty_per_order * p.price)) OVER (), 2) AS share_of_total_value_pct
FROM basket_templates bt
JOIN products p ON bt.product_id = p.product_id
GROUP BY p.packaging_type, p.damage_risk
ORDER BY basket_value_exposed_inr DESC;


-- ----------------------------------------------------------------------------
-- S4_Q05 [Weight: CRITICAL]
-- Category-Level Cash Cycle Mismatch (0-7 Day Suppliers vs. Credit Stores):
-- Categories forcing upfront supplier cash while kiranas demand 15-40d credit.
-- ----------------------------------------------------------------------------
WITH prod_sup AS (
    SELECT DISTINCT q.product_id, q.supplier_id
    FROM product_supplier_prices q
),
cat_sup_credit AS (
    SELECT p.category,
           ROUND(AVG(s.credit_days), 1) AS avg_supplier_credit_days
    FROM products p
    JOIN prod_sup ps ON p.product_id = ps.product_id
    JOIN suppliers s ON ps.supplier_id = s.supplier_id
    GROUP BY p.category
),
cat_volume AS (
    SELECT p.category,
           ROUND(SUM(bt.qty_per_order * p.price), 0) AS category_basket_volume_inr
    FROM basket_templates bt
    JOIN products p ON bt.product_id = p.product_id
    GROUP BY p.category
)
SELECT csc.category,
       csc.avg_supplier_credit_days,
       ROUND((SELECT AVG(credit_days_taken) FROM kiranas WHERE payment_preference = 'credit'), 1) AS avg_credit_kirana_days,
       ROUND(((SELECT AVG(credit_days_taken) FROM kiranas WHERE payment_preference = 'credit') - csc.avg_supplier_credit_days), 1) AS cash_gap_days_if_sold_on_credit,
       cv.category_basket_volume_inr
FROM cat_sup_credit csc
JOIN cat_volume cv ON csc.category = cv.category
ORDER BY cash_gap_days_if_sold_on_credit DESC, cv.category_basket_volume_inr DESC;


-- ----------------------------------------------------------------------------
-- S4_Q06 [Weight: CRITICAL]
-- Owner's Morning Early-Warning Radar (Top Daily Watch Metrics):
-- Ranked preventive controls, cost, watch metrics & target resilience score.
-- ----------------------------------------------------------------------------
SELECT f.watch_metric,
       COUNT(*) AS linked_controls,
       GROUP_CONCAT(f.name ORDER BY f.fix_id SEPARATOR ' | ') AS preventive_actions,
       ROUND(MAX(r.resilience_score), 2) AS best_resilience_score_achieved,
       MIN(f.monthly_cost) AS lowest_monthly_control_cost_inr
FROM fixes f
JOIN scenario_runs r ON f.fix_id = r.fix_id
GROUP BY f.watch_metric
ORDER BY best_resilience_score_achieved DESC, lowest_monthly_control_cost_inr ASC;
