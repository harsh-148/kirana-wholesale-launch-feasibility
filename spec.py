# Kirana Wholesale Warehouse — Pre-Launch Opening-Plan Schema (19 Tables, 6 Groups)
# Improvements over v2:
# 1. Added `applies_to_switch` on warehouse_zones, staff_plan, and cost_plan so fresh-produce and delivery-mode switches never double-count.
# 2. Kept `gst_rate` nullable and unused in pricing math (small suppliers & vegetable vendors have no GST registration).
# 3. Pre-launch strict: no orders, deliveries, GST sales, or recovered dues tables.

IDT = 'VARCHAR(10)'

def T(name, cols, pk, fks=(), checks=(), uniques=()):
    return dict(name=name, cols=cols, pk=pk, fks=list(fks), checks=list(checks), uniques=list(uniques))

SPECS = [
    T('calendar', [
        ('date_key', 'DATE', 1),
        ('week_of_month', 'TINYINT', 1),
        ('is_salary_window', 'TINYINT(1)', 1),
        ('is_weekend', 'TINYINT(1)', 1),
        ('festival', 'VARCHAR(60)', 0),
        ('season', 'VARCHAR(15)', 1),
    ], ['date_key'], checks=[
        "week_of_month BETWEEN 1 AND 5",
        "season IN ('summer','monsoon','post_monsoon','winter','spring')"
    ]),

    T('suppliers', [
        ('supplier_id', IDT, 1),
        ('name', 'VARCHAR(80)', 1),
        ('type', 'VARCHAR(25)', 1),
        ('credit_days', 'SMALLINT', 1),
        ('min_order_value', 'DECIMAL(12,2)', 1),
        ('bulk_discount_pct', 'DECIMAL(5,2)', 1),
        ('monthly_commit_discount_pct', 'DECIMAL(5,2)', 1),
        ('lead_time_days', 'TINYINT', 1),
        ('reliability_score', 'DECIMAL(3,1)', 1),
        ('accepts_returns', 'TINYINT(1)', 1),
    ], ['supplier_id'], checks=[
        "type IN ('direct_manufacturer','company_distributor','local_distributor','wholesale_market','local_maker','cold_storage_supplier')",
        "reliability_score BETWEEN 1.0 AND 5.0"
    ]),

    T('products', [
        ('product_id', IDT, 1),
        ('name', 'VARCHAR(100)', 1),
        ('category', 'VARCHAR(40)', 1),
        ('brand', 'VARCHAR(40)', 1),
        ('pack_size', 'VARCHAR(20)', 1),
        ('is_fresh', 'TINYINT(1)', 1),
        ('packaging_type', 'VARCHAR(10)', 1),
        ('shelf_life_days', 'SMALLINT', 1),
        ('storage_type', 'VARCHAR(25)', 1),
        ('keep_away_rule', 'VARCHAR(80)', 1),
        ('damage_risk', 'VARCHAR(10)', 1),
        ('mrp', 'DECIMAL(12,2)', 1),
        ('price', 'DECIMAL(12,2)', 1),
        ('current_supplier_price', 'DECIMAL(12,2)', 1),
        ('market_rate', 'DECIMAL(12,2)', 1),
        ('gst_rate', 'DECIMAL(5,2)', 0),
        ('stock_decision', 'VARCHAR(12)', 1),
    ], ['product_id'], checks=[
        "packaging_type IN ('packed','loose','open')",
        "storage_type IN ('dry','cool_dry','cold','humidity_controlled')",
        "damage_risk IN ('low','medium','high')",
        "stock_decision IN ('keep','small','dont_stock')",
        "price <= current_supplier_price",
        "current_supplier_price <= mrp"
    ], uniques=[['name', 'brand', 'pack_size']]),

    T('product_supplier_prices', [
        ('price_id', IDT, 1),
        ('product_id', IDT, 1),
        ('supplier_id', IDT, 1),
        ('quote', 'DECIMAL(12,2)', 1),
        ('min_qty', 'INT', 1),
        ('valid_from', 'DATE', 1),
        ('valid_to', 'DATE', 1),
    ], ['price_id'], fks=[
        ('product_id', 'products', 'product_id'),
        ('supplier_id', 'suppliers', 'supplier_id'),
        ('valid_from', 'calendar', 'date_key'),
        ('valid_to', 'calendar', 'date_key')
    ], checks=["valid_from <= valid_to"], uniques=[['product_id', 'supplier_id', 'valid_from']]),

    T('kiranas', [
        ('kirana_id', IDT, 1),
        ('store_name', 'VARCHAR(80)', 1),
        ('locality', 'VARCHAR(70)', 1),
        ('distance_km', 'DECIMAL(4,2)', 1),
        ('route_cluster', 'CHAR(1)', 1),
        ('store_type', 'VARCHAR(25)', 1),
        ('shop_size_band', 'VARCHAR(10)', 1),
        ('current_supplier', 'VARCHAR(50)', 1),
        ('supplier_gap', 'VARCHAR(30)', 1),
        ('wants_lower_price', 'TINYINT(1)', 1),
        ('wants_credit', 'TINYINT(1)', 1),
        ('wants_free_delivery', 'TINYINT(1)', 1),
        ('wants_small_orders', 'TINYINT(1)', 1),
        ('wants_good_quality', 'TINYINT(1)', 1),
        ('wants_on_time_delivery', 'TINYINT(1)', 1),
        ('wants_expiry_exchange', 'TINYINT(1)', 1),
        ('wants_fresh', 'TINYINT(1)', 1),
        ('reorder_cycle_days', 'TINYINT', 1),
        ('order_regularity', 'VARCHAR(15)', 1),
        ('basket_band', 'VARCHAR(12)', 1),
        ('preferred_slot', 'VARCHAR(25)', 1),
        ('payment_preference', 'VARCHAR(10)', 1),
        ('credit_days_taken', 'TINYINT', 1),
        ('data_source', 'VARCHAR(10)', 1),
    ], ['kirana_id'], checks=[
        "distance_km BETWEEN 0.30 AND 2.50",
        "route_cluster IN ('A','B','C')",
        "store_type IN ('general_kirana','provision_store','departmental_store','mini_mart','dairy_snacks_corner')",
        "shop_size_band IN ('small','medium','large')",
        "current_supplier IN ('local_distributor','wholesale_market','local_distributor_plus_local_maker','wholesale_market_plus_local_maker')",
        "supplier_gap IN ('high_price','no_credit','late_delivery','frequent_stockouts','no_expiry_exchange','poor_quality','min_order_too_high','none_stated')",
        "reorder_cycle_days BETWEEN 15 AND 40",
        "order_regularity IN ('regular','semi_regular','irregular')",
        "basket_band IN ('up_to_10k','10k_to_25k','25k_to_50k')",
        "preferred_slot IN ('morning_before_1130','midday_1130_1500','evening_after_1500')",
        "payment_preference IN ('cash','upi','credit')",
        "data_source IN ('surveyed','extended')",
        "(payment_preference = 'credit') = (credit_days_taken > 0)"
    ]),

    T('basket_templates', [
        ('template_id', IDT, 1),
        ('kirana_id', IDT, 1),
        ('basket_no', 'TINYINT', 1),
        ('product_id', IDT, 1),
        ('qty_per_order', 'INT', 1),
        ('basket_source', 'VARCHAR(10)', 1),
    ], ['template_id'], fks=[
        ('kirana_id', 'kiranas', 'kirana_id'),
        ('product_id', 'products', 'product_id')
    ], checks=[
        "basket_no BETWEEN 1 AND 3",
        "qty_per_order > 0",
        "basket_source IN ('surveyed','extended')"
    ], uniques=[['kirana_id', 'basket_no', 'product_id']]),

    T('seasonality', [
        ('season_id', IDT, 1),
        ('product_id', IDT, 1),
        ('period_type', 'VARCHAR(10)', 1),
        ('period', 'VARCHAR(60)', 1),
        ('multiplier', 'DECIMAL(4,2)', 1),
    ], ['season_id'], fks=[
        ('product_id', 'products', 'product_id')
    ], checks=[
        "period_type IN ('month','festival')",
        "multiplier BETWEEN 0.70 AND 1.60"
    ], uniques=[['product_id', 'period_type', 'period']]),

    T('warehouse_zones', [
        ('zone_id', IDT, 1),
        ('storage_type', 'VARCHAR(25)', 1),
        ('capacity_units', 'INT', 1),
        ('area_sqft', 'INT', 1),
        ('monthly_cost', 'DECIMAL(12,2)', 1),
        ('applies_to_switch', 'VARCHAR(20)', 1),
    ], ['zone_id'], checks=[
        "storage_type IN ('dry','cool_dry','cold','humidity_controlled')",
        "applies_to_switch IN ('all','cold_storage','fresh_only')"
    ], uniques=[['storage_type']]),

    T('delivery_options', [
        ('option_id', IDT, 1),
        ('mode', 'VARCHAR(12)', 1),
        ('vehicle_type', 'VARCHAR(70)', 1),
        ('fixed_cost_month', 'DECIMAL(12,2)', 1),
        ('cost_per_km', 'DECIMAL(8,2)', 1),
        ('per_order_fee', 'DECIMAL(8,2)', 1),
        ('capacity_kg', 'INT', 1),
        ('needs_driver', 'TINYINT(1)', 1),
    ], ['option_id'], checks=["mode IN ('own','third_party','hybrid')"]),

    T('staff_plan', [
        ('staff_plan_id', IDT, 1),
        ('role', 'VARCHAR(10)', 1),
        ('headcount', 'TINYINT', 1),
        ('monthly_salary', 'DECIMAL(12,2)', 1),
        ('start_month', 'DATE', 1),
        ('applies_to_switch', 'VARCHAR(20)', 1),
    ], ['staff_plan_id'], fks=[('start_month', 'calendar', 'date_key')], checks=[
        "role IN ('packer','driver','office','manager')",
        "applies_to_switch IN ('all','own_or_hybrid')"
    ]),

    T('cost_plan', [
        ('cost_id', IDT, 1),
        ('cost_item', 'VARCHAR(80)', 1),
        ('cost_type', 'VARCHAR(10)', 1),
        ('amount', 'DECIMAL(12,2)', 1),
        ('fixed_or_variable', 'VARCHAR(10)', 1),
        ('start_month', 'DATE', 1),
        ('applies_to_switch', 'VARCHAR(20)', 1),
    ], ['cost_id'], fks=[('start_month', 'calendar', 'date_key')], checks=[
        "cost_type IN ('one_time','monthly')",
        "fixed_or_variable IN ('fixed','variable')",
        "applies_to_switch IN ('all','own_or_hybrid','cold_storage')"
    ]),

    T('ramp_plan', [
        ('month_no', 'TINYINT', 1),
        ('kiranas_active', 'INT', 1),
        ('share_of_wallet', 'DECIMAL(5,2)', 1),
    ], ['month_no'], checks=["month_no BETWEEN 1 AND 12"]),

    T('assumptions', [
        ('assumption_id', IDT, 1),
        ('category', 'VARCHAR(30)', 1),
        ('name', 'VARCHAR(140)', 1),
        ('unit', 'VARCHAR(30)', 1),
        ('low', 'DECIMAL(14,4)', 1),
        ('expected', 'DECIMAL(14,4)', 1),
        ('high', 'DECIMAL(14,4)', 1),
        ('source_tag', 'VARCHAR(10)', 1),
        ('source_note', 'VARCHAR(400)', 1),
        ('switch_name', 'VARCHAR(30)', 0),
    ], ['assumption_id'], checks=[
        "low <= expected",
        "expected <= high",
        "source_tag IN ('field','benchmark','online','judgment')"
    ]),

    T('shock_library', [
        ('shock_id', IDT, 1),
        ('family', 'VARCHAR(10)', 1),
        ('name', 'VARCHAR(90)', 1),
        ('size_low', 'DECIMAL(8,2)', 1),
        ('size_expected', 'DECIMAL(8,2)', 1),
        ('size_high', 'DECIMAL(8,2)', 1),
        ('duration_months', 'TINYINT', 1),
        ('hits', 'VARCHAR(25)', 1),
    ], ['shock_id'], checks=[
        "family IN ('natural','delivery','price','credit')",
        "hits IN ('sales_pct','delivery_cost','purchase_price','collection_delay_days','bad_debt_pct')"
    ]),

    T('chains', [
        ('chain_id', IDT, 1),
        ('chain_name', 'VARCHAR(90)', 1),
    ], ['chain_id']),

    T('chain_steps', [
        ('step_id', IDT, 1),
        ('chain_id', IDT, 1),
        ('shock_id', IDT, 1),
        ('step_order', 'TINYINT', 1),
        ('trigger_probability', 'DECIMAL(4,2)', 1),
        ('lag_months', 'TINYINT', 1),
    ], ['step_id'], fks=[
        ('chain_id', 'chains', 'chain_id'),
        ('shock_id', 'shock_library', 'shock_id')
    ], checks=[
        "trigger_probability BETWEEN 0 AND 1",
        "lag_months BETWEEN 0 AND 3"
    ], uniques=[['chain_id', 'step_order']]),

    T('fixes', [
        ('fix_id', IDT, 1),
        ('breaks_step_id', IDT, 1),
        ('name', 'VARCHAR(90)', 1),
        ('one_time_cost', 'DECIMAL(12,2)', 1),
        ('monthly_cost', 'DECIMAL(12,2)', 1),
        ('watch_metric', 'VARCHAR(60)', 1),
    ], ['fix_id'], fks=[('breaks_step_id', 'chain_steps', 'step_id')]),

    T('scenario_runs', [
        ('run_id', IDT, 1),
        ('chain_id', IDT, 0),
        ('fix_id', IDT, 0),
        ('flexed_assumption_id', IDT, 0),
        ('size_case', 'VARCHAR(10)', 1),
        ('includes_30pct_drop', 'TINYINT(1)', 1),
        ('delivery_mode', 'VARCHAR(12)', 1),
        ('payment_term', 'VARCHAR(12)', 1),
        ('fresh_yes_no', 'TINYINT(1)', 1),
        ('resilience_score', 'DECIMAL(5,2)', 0),
    ], ['run_id'], fks=[
        ('chain_id', 'chains', 'chain_id'),
        ('fix_id', 'fixes', 'fix_id'),
        ('flexed_assumption_id', 'assumptions', 'assumption_id')
    ], checks=[
        "size_case IN ('low','expected','high')",
        "delivery_mode IN ('own','third_party','hybrid')",
        "payment_term IN ('cod','advance','credit_15','credit_30')"
    ]),

    T('scenario_monthly_results', [
        ('run_id', IDT, 1),
        ('month_no', 'TINYINT', 1),
        ('revenue', 'DECIMAL(14,2)', 1),
        ('gross_profit', 'DECIMAL(14,2)', 1),
        ('net_profit', 'DECIMAL(14,2)', 1),
        ('cash_balance', 'DECIMAL(14,2)', 1),
        ('rent_and_salaries_paid', 'TINYINT(1)', 1),
    ], ['run_id', 'month_no'], fks=[
        ('run_id', 'scenario_runs', 'run_id')
    ], checks=["month_no BETWEEN 1 AND 12"]),
]

ORDER = [s['name'] for s in SPECS]

def ddl(db='kirana_wholesale'):
    out = [
        f"-- Kirana wholesale warehouse: pre-launch opening-plan schema (MySQL 8.0)\n"
        f"CREATE DATABASE IF NOT EXISTS `{db}` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;\n"
        f"USE `{db}`;\nSET FOREIGN_KEY_CHECKS=0;\n"
    ]
    for s in reversed(SPECS):
        out.append(f"DROP TABLE IF EXISTS `{s['name']}`;")
    out.append('')
    for s in SPECS:
        lines = []
        for c, t, nn in s['cols']:
            lines.append(f"  `{c}` {t} {'NOT NULL' if nn else 'NULL'}")
        lines.append("  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP")
        lines.append("  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP")
        lines.append("  PRIMARY KEY (" + ", ".join(f"`{c}`" for c in s['pk']) + ")")
        for i, u in enumerate(s['uniques']):
            lines.append(f"  UNIQUE KEY `uq_{s['name']}_{i+1}` (" + ", ".join(f"`{c}`" for c in u) + ")")
        for col, rt, rc in s['fks']:
            lines.append(f"  KEY `ix_{s['name']}_{col}` (`{col}`)")
        for col, rt, rc in s['fks']:
            lines.append(f"  CONSTRAINT `fk_{s['name']}_{col}` FOREIGN KEY (`{col}`) REFERENCES `{rt}` (`{rc}`)")
        for i, ck in enumerate(s['checks']):
            lines.append(f"  CONSTRAINT `chk_{s['name']}_{i+1}` CHECK ({ck})")
        out.append(f"CREATE TABLE `{s['name']}` (\n" + ",\n".join(lines) + "\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;\n")
    out.append("SET FOREIGN_KEY_CHECKS=1;\n")
    return "\n".join(out)
