-- Kirana wholesale warehouse: pre-launch opening-plan schema (MySQL 8.0)
CREATE DATABASE IF NOT EXISTS `kirana_wholesale` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE `kirana_wholesale`;
SET FOREIGN_KEY_CHECKS=0;

DROP TABLE IF EXISTS `scenario_monthly_results`;
DROP TABLE IF EXISTS `scenario_runs`;
DROP TABLE IF EXISTS `fixes`;
DROP TABLE IF EXISTS `chain_steps`;
DROP TABLE IF EXISTS `chains`;
DROP TABLE IF EXISTS `shock_library`;
DROP TABLE IF EXISTS `assumptions`;
DROP TABLE IF EXISTS `ramp_plan`;
DROP TABLE IF EXISTS `cost_plan`;
DROP TABLE IF EXISTS `staff_plan`;
DROP TABLE IF EXISTS `delivery_options`;
DROP TABLE IF EXISTS `warehouse_zones`;
DROP TABLE IF EXISTS `seasonality`;
DROP TABLE IF EXISTS `basket_templates`;
DROP TABLE IF EXISTS `kiranas`;
DROP TABLE IF EXISTS `product_supplier_prices`;
DROP TABLE IF EXISTS `products`;
DROP TABLE IF EXISTS `suppliers`;
DROP TABLE IF EXISTS `calendar`;

CREATE TABLE `calendar` (
  `date_key` DATE NOT NULL,
  `week_of_month` TINYINT NOT NULL,
  `is_salary_window` TINYINT(1) NOT NULL,
  `is_weekend` TINYINT(1) NOT NULL,
  `festival` VARCHAR(60) NULL,
  `season` VARCHAR(15) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`date_key`),
  CONSTRAINT `chk_calendar_1` CHECK (week_of_month BETWEEN 1 AND 5),
  CONSTRAINT `chk_calendar_2` CHECK (season IN ('summer','monsoon','post_monsoon','winter','spring'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `suppliers` (
  `supplier_id` VARCHAR(10) NOT NULL,
  `name` VARCHAR(80) NOT NULL,
  `type` VARCHAR(25) NOT NULL,
  `credit_days` SMALLINT NOT NULL,
  `min_order_value` DECIMAL(12,2) NOT NULL,
  `bulk_discount_pct` DECIMAL(5,2) NOT NULL,
  `monthly_commit_discount_pct` DECIMAL(5,2) NOT NULL,
  `lead_time_days` TINYINT NOT NULL,
  `reliability_score` DECIMAL(3,1) NOT NULL,
  `accepts_returns` TINYINT(1) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`supplier_id`),
  CONSTRAINT `chk_suppliers_1` CHECK (type IN ('direct_manufacturer','company_distributor','local_distributor','wholesale_market','local_maker','cold_storage_supplier')),
  CONSTRAINT `chk_suppliers_2` CHECK (reliability_score BETWEEN 1.0 AND 5.0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `products` (
  `product_id` VARCHAR(10) NOT NULL,
  `name` VARCHAR(100) NOT NULL,
  `category` VARCHAR(40) NOT NULL,
  `brand` VARCHAR(40) NOT NULL,
  `pack_size` VARCHAR(20) NOT NULL,
  `is_fresh` TINYINT(1) NOT NULL,
  `packaging_type` VARCHAR(10) NOT NULL,
  `shelf_life_days` SMALLINT NOT NULL,
  `storage_type` VARCHAR(25) NOT NULL,
  `keep_away_rule` VARCHAR(80) NOT NULL,
  `damage_risk` VARCHAR(10) NOT NULL,
  `mrp` DECIMAL(12,2) NOT NULL,
  `price` DECIMAL(12,2) NOT NULL,
  `current_supplier_price` DECIMAL(12,2) NOT NULL,
  `market_rate` DECIMAL(12,2) NOT NULL,
  `gst_rate` DECIMAL(5,2) NULL,
  `stock_decision` VARCHAR(12) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`product_id`),
  UNIQUE KEY `uq_products_1` (`name`, `brand`, `pack_size`),
  CONSTRAINT `chk_products_1` CHECK (packaging_type IN ('packed','loose','open')),
  CONSTRAINT `chk_products_2` CHECK (storage_type IN ('dry','cool_dry','cold','humidity_controlled')),
  CONSTRAINT `chk_products_3` CHECK (damage_risk IN ('low','medium','high')),
  CONSTRAINT `chk_products_4` CHECK (stock_decision IN ('keep','small','dont_stock')),
  CONSTRAINT `chk_products_5` CHECK (price <= current_supplier_price),
  CONSTRAINT `chk_products_6` CHECK (current_supplier_price <= mrp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `product_supplier_prices` (
  `price_id` VARCHAR(10) NOT NULL,
  `product_id` VARCHAR(10) NOT NULL,
  `supplier_id` VARCHAR(10) NOT NULL,
  `quote` DECIMAL(12,2) NOT NULL,
  `min_qty` INT NOT NULL,
  `valid_from` DATE NOT NULL,
  `valid_to` DATE NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`price_id`),
  UNIQUE KEY `uq_product_supplier_prices_1` (`product_id`, `supplier_id`, `valid_from`),
  KEY `ix_product_supplier_prices_product_id` (`product_id`),
  KEY `ix_product_supplier_prices_supplier_id` (`supplier_id`),
  KEY `ix_product_supplier_prices_valid_from` (`valid_from`),
  KEY `ix_product_supplier_prices_valid_to` (`valid_to`),
  CONSTRAINT `fk_product_supplier_prices_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`),
  CONSTRAINT `fk_product_supplier_prices_supplier_id` FOREIGN KEY (`supplier_id`) REFERENCES `suppliers` (`supplier_id`),
  CONSTRAINT `fk_product_supplier_prices_valid_from` FOREIGN KEY (`valid_from`) REFERENCES `calendar` (`date_key`),
  CONSTRAINT `fk_product_supplier_prices_valid_to` FOREIGN KEY (`valid_to`) REFERENCES `calendar` (`date_key`),
  CONSTRAINT `chk_product_supplier_prices_1` CHECK (valid_from <= valid_to)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `kiranas` (
  `kirana_id` VARCHAR(10) NOT NULL,
  `store_name` VARCHAR(80) NOT NULL,
  `locality` VARCHAR(70) NOT NULL,
  `distance_km` DECIMAL(4,2) NOT NULL,
  `route_cluster` CHAR(1) NOT NULL,
  `store_type` VARCHAR(25) NOT NULL,
  `shop_size_band` VARCHAR(10) NOT NULL,
  `current_supplier` VARCHAR(50) NOT NULL,
  `supplier_gap` VARCHAR(30) NOT NULL,
  `wants_lower_price` TINYINT(1) NOT NULL,
  `wants_credit` TINYINT(1) NOT NULL,
  `wants_free_delivery` TINYINT(1) NOT NULL,
  `wants_small_orders` TINYINT(1) NOT NULL,
  `wants_good_quality` TINYINT(1) NOT NULL,
  `wants_on_time_delivery` TINYINT(1) NOT NULL,
  `wants_expiry_exchange` TINYINT(1) NOT NULL,
  `wants_fresh` TINYINT(1) NOT NULL,
  `reorder_cycle_days` TINYINT NOT NULL,
  `order_regularity` VARCHAR(15) NOT NULL,
  `basket_band` VARCHAR(12) NOT NULL,
  `preferred_slot` VARCHAR(25) NOT NULL,
  `payment_preference` VARCHAR(10) NOT NULL,
  `credit_days_taken` TINYINT NOT NULL,
  `data_source` VARCHAR(10) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`kirana_id`),
  CONSTRAINT `chk_kiranas_1` CHECK (distance_km BETWEEN 0.30 AND 2.50),
  CONSTRAINT `chk_kiranas_2` CHECK (route_cluster IN ('A','B','C')),
  CONSTRAINT `chk_kiranas_3` CHECK (store_type IN ('general_kirana','provision_store','departmental_store','mini_mart','dairy_snacks_corner')),
  CONSTRAINT `chk_kiranas_4` CHECK (shop_size_band IN ('small','medium','large')),
  CONSTRAINT `chk_kiranas_5` CHECK (current_supplier IN ('local_distributor','wholesale_market','local_distributor_plus_local_maker','wholesale_market_plus_local_maker')),
  CONSTRAINT `chk_kiranas_6` CHECK (supplier_gap IN ('high_price','no_credit','late_delivery','frequent_stockouts','no_expiry_exchange','poor_quality','min_order_too_high','none_stated')),
  CONSTRAINT `chk_kiranas_7` CHECK (reorder_cycle_days BETWEEN 15 AND 40),
  CONSTRAINT `chk_kiranas_8` CHECK (order_regularity IN ('regular','semi_regular','irregular')),
  CONSTRAINT `chk_kiranas_9` CHECK (basket_band IN ('up_to_10k','10k_to_25k','25k_to_50k')),
  CONSTRAINT `chk_kiranas_10` CHECK (preferred_slot IN ('morning_before_1130','midday_1130_1500','evening_after_1500')),
  CONSTRAINT `chk_kiranas_11` CHECK (payment_preference IN ('cash','upi','credit')),
  CONSTRAINT `chk_kiranas_12` CHECK (data_source IN ('surveyed','extended')),
  CONSTRAINT `chk_kiranas_13` CHECK ((payment_preference = 'credit') = (credit_days_taken > 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `basket_templates` (
  `template_id` VARCHAR(10) NOT NULL,
  `kirana_id` VARCHAR(10) NOT NULL,
  `basket_no` TINYINT NOT NULL,
  `product_id` VARCHAR(10) NOT NULL,
  `qty_per_order` INT NOT NULL,
  `basket_source` VARCHAR(10) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`template_id`),
  UNIQUE KEY `uq_basket_templates_1` (`kirana_id`, `basket_no`, `product_id`),
  KEY `ix_basket_templates_kirana_id` (`kirana_id`),
  KEY `ix_basket_templates_product_id` (`product_id`),
  CONSTRAINT `fk_basket_templates_kirana_id` FOREIGN KEY (`kirana_id`) REFERENCES `kiranas` (`kirana_id`),
  CONSTRAINT `fk_basket_templates_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`),
  CONSTRAINT `chk_basket_templates_1` CHECK (basket_no BETWEEN 1 AND 3),
  CONSTRAINT `chk_basket_templates_2` CHECK (qty_per_order > 0),
  CONSTRAINT `chk_basket_templates_3` CHECK (basket_source IN ('surveyed','extended'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `seasonality` (
  `season_id` VARCHAR(10) NOT NULL,
  `product_id` VARCHAR(10) NOT NULL,
  `period_type` VARCHAR(10) NOT NULL,
  `period` VARCHAR(60) NOT NULL,
  `multiplier` DECIMAL(4,2) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`season_id`),
  UNIQUE KEY `uq_seasonality_1` (`product_id`, `period_type`, `period`),
  KEY `ix_seasonality_product_id` (`product_id`),
  CONSTRAINT `fk_seasonality_product_id` FOREIGN KEY (`product_id`) REFERENCES `products` (`product_id`),
  CONSTRAINT `chk_seasonality_1` CHECK (period_type IN ('month','festival')),
  CONSTRAINT `chk_seasonality_2` CHECK (multiplier BETWEEN 0.70 AND 1.60)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `warehouse_zones` (
  `zone_id` VARCHAR(10) NOT NULL,
  `storage_type` VARCHAR(25) NOT NULL,
  `capacity_units` INT NOT NULL,
  `area_sqft` INT NOT NULL,
  `monthly_cost` DECIMAL(12,2) NOT NULL,
  `applies_to_switch` VARCHAR(20) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`zone_id`),
  UNIQUE KEY `uq_warehouse_zones_1` (`storage_type`),
  CONSTRAINT `chk_warehouse_zones_1` CHECK (storage_type IN ('dry','cool_dry','cold','humidity_controlled')),
  CONSTRAINT `chk_warehouse_zones_2` CHECK (applies_to_switch IN ('all','cold_storage','fresh_only'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `delivery_options` (
  `option_id` VARCHAR(10) NOT NULL,
  `mode` VARCHAR(12) NOT NULL,
  `vehicle_type` VARCHAR(70) NOT NULL,
  `fixed_cost_month` DECIMAL(12,2) NOT NULL,
  `cost_per_km` DECIMAL(8,2) NOT NULL,
  `per_order_fee` DECIMAL(8,2) NOT NULL,
  `capacity_kg` INT NOT NULL,
  `needs_driver` TINYINT(1) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`option_id`),
  CONSTRAINT `chk_delivery_options_1` CHECK (mode IN ('own','third_party','hybrid'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `staff_plan` (
  `staff_plan_id` VARCHAR(10) NOT NULL,
  `role` VARCHAR(10) NOT NULL,
  `headcount` TINYINT NOT NULL,
  `monthly_salary` DECIMAL(12,2) NOT NULL,
  `start_month` DATE NOT NULL,
  `applies_to_switch` VARCHAR(20) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`staff_plan_id`),
  KEY `ix_staff_plan_start_month` (`start_month`),
  CONSTRAINT `fk_staff_plan_start_month` FOREIGN KEY (`start_month`) REFERENCES `calendar` (`date_key`),
  CONSTRAINT `chk_staff_plan_1` CHECK (role IN ('packer','driver','office','manager')),
  CONSTRAINT `chk_staff_plan_2` CHECK (applies_to_switch IN ('all','own_or_hybrid'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `cost_plan` (
  `cost_id` VARCHAR(10) NOT NULL,
  `cost_item` VARCHAR(80) NOT NULL,
  `cost_type` VARCHAR(10) NOT NULL,
  `amount` DECIMAL(12,2) NOT NULL,
  `fixed_or_variable` VARCHAR(10) NOT NULL,
  `start_month` DATE NOT NULL,
  `applies_to_switch` VARCHAR(20) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`cost_id`),
  KEY `ix_cost_plan_start_month` (`start_month`),
  CONSTRAINT `fk_cost_plan_start_month` FOREIGN KEY (`start_month`) REFERENCES `calendar` (`date_key`),
  CONSTRAINT `chk_cost_plan_1` CHECK (cost_type IN ('one_time','monthly')),
  CONSTRAINT `chk_cost_plan_2` CHECK (fixed_or_variable IN ('fixed','variable')),
  CONSTRAINT `chk_cost_plan_3` CHECK (applies_to_switch IN ('all','own_or_hybrid','cold_storage'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `ramp_plan` (
  `month_no` TINYINT NOT NULL,
  `kiranas_active` INT NOT NULL,
  `share_of_wallet` DECIMAL(5,2) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`month_no`),
  CONSTRAINT `chk_ramp_plan_1` CHECK (month_no BETWEEN 1 AND 12)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `assumptions` (
  `assumption_id` VARCHAR(10) NOT NULL,
  `category` VARCHAR(30) NOT NULL,
  `name` VARCHAR(140) NOT NULL,
  `unit` VARCHAR(30) NOT NULL,
  `low` DECIMAL(14,4) NOT NULL,
  `expected` DECIMAL(14,4) NOT NULL,
  `high` DECIMAL(14,4) NOT NULL,
  `source_tag` VARCHAR(10) NOT NULL,
  `source_note` VARCHAR(400) NOT NULL,
  `switch_name` VARCHAR(30) NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`assumption_id`),
  CONSTRAINT `chk_assumptions_1` CHECK (low <= expected),
  CONSTRAINT `chk_assumptions_2` CHECK (expected <= high),
  CONSTRAINT `chk_assumptions_3` CHECK (source_tag IN ('field','benchmark','online','judgment'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `shock_library` (
  `shock_id` VARCHAR(10) NOT NULL,
  `family` VARCHAR(10) NOT NULL,
  `name` VARCHAR(90) NOT NULL,
  `size_low` DECIMAL(8,2) NOT NULL,
  `size_expected` DECIMAL(8,2) NOT NULL,
  `size_high` DECIMAL(8,2) NOT NULL,
  `duration_months` TINYINT NOT NULL,
  `hits` VARCHAR(25) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`shock_id`),
  CONSTRAINT `chk_shock_library_1` CHECK (family IN ('natural','delivery','price','credit')),
  CONSTRAINT `chk_shock_library_2` CHECK (hits IN ('sales_pct','delivery_cost','purchase_price','collection_delay_days','bad_debt_pct'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `chains` (
  `chain_id` VARCHAR(10) NOT NULL,
  `chain_name` VARCHAR(90) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`chain_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `chain_steps` (
  `step_id` VARCHAR(10) NOT NULL,
  `chain_id` VARCHAR(10) NOT NULL,
  `shock_id` VARCHAR(10) NOT NULL,
  `step_order` TINYINT NOT NULL,
  `trigger_probability` DECIMAL(4,2) NOT NULL,
  `lag_months` TINYINT NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`step_id`),
  UNIQUE KEY `uq_chain_steps_1` (`chain_id`, `step_order`),
  KEY `ix_chain_steps_chain_id` (`chain_id`),
  KEY `ix_chain_steps_shock_id` (`shock_id`),
  CONSTRAINT `fk_chain_steps_chain_id` FOREIGN KEY (`chain_id`) REFERENCES `chains` (`chain_id`),
  CONSTRAINT `fk_chain_steps_shock_id` FOREIGN KEY (`shock_id`) REFERENCES `shock_library` (`shock_id`),
  CONSTRAINT `chk_chain_steps_1` CHECK (trigger_probability BETWEEN 0 AND 1),
  CONSTRAINT `chk_chain_steps_2` CHECK (lag_months BETWEEN 0 AND 3)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `fixes` (
  `fix_id` VARCHAR(10) NOT NULL,
  `breaks_step_id` VARCHAR(10) NOT NULL,
  `name` VARCHAR(90) NOT NULL,
  `one_time_cost` DECIMAL(12,2) NOT NULL,
  `monthly_cost` DECIMAL(12,2) NOT NULL,
  `watch_metric` VARCHAR(60) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`fix_id`),
  KEY `ix_fixes_breaks_step_id` (`breaks_step_id`),
  CONSTRAINT `fk_fixes_breaks_step_id` FOREIGN KEY (`breaks_step_id`) REFERENCES `chain_steps` (`step_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `scenario_runs` (
  `run_id` VARCHAR(10) NOT NULL,
  `chain_id` VARCHAR(10) NULL,
  `fix_id` VARCHAR(10) NULL,
  `flexed_assumption_id` VARCHAR(10) NULL,
  `size_case` VARCHAR(10) NOT NULL,
  `includes_30pct_drop` TINYINT(1) NOT NULL,
  `delivery_mode` VARCHAR(12) NOT NULL,
  `payment_term` VARCHAR(12) NOT NULL,
  `fresh_yes_no` TINYINT(1) NOT NULL,
  `resilience_score` DECIMAL(5,2) NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`run_id`),
  KEY `ix_scenario_runs_chain_id` (`chain_id`),
  KEY `ix_scenario_runs_fix_id` (`fix_id`),
  KEY `ix_scenario_runs_flexed_assumption_id` (`flexed_assumption_id`),
  CONSTRAINT `fk_scenario_runs_chain_id` FOREIGN KEY (`chain_id`) REFERENCES `chains` (`chain_id`),
  CONSTRAINT `fk_scenario_runs_fix_id` FOREIGN KEY (`fix_id`) REFERENCES `fixes` (`fix_id`),
  CONSTRAINT `fk_scenario_runs_flexed_assumption_id` FOREIGN KEY (`flexed_assumption_id`) REFERENCES `assumptions` (`assumption_id`),
  CONSTRAINT `chk_scenario_runs_1` CHECK (size_case IN ('low','expected','high')),
  CONSTRAINT `chk_scenario_runs_2` CHECK (delivery_mode IN ('own','third_party','hybrid')),
  CONSTRAINT `chk_scenario_runs_3` CHECK (payment_term IN ('cod','advance','credit_15','credit_30'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `scenario_monthly_results` (
  `run_id` VARCHAR(10) NOT NULL,
  `month_no` TINYINT NOT NULL,
  `revenue` DECIMAL(14,2) NOT NULL,
  `gross_profit` DECIMAL(14,2) NOT NULL,
  `net_profit` DECIMAL(14,2) NOT NULL,
  `cash_balance` DECIMAL(14,2) NOT NULL,
  `rent_and_salaries_paid` TINYINT(1) NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`run_id`, `month_no`),
  KEY `ix_scenario_monthly_results_run_id` (`run_id`),
  CONSTRAINT `fk_scenario_monthly_results_run_id` FOREIGN KEY (`run_id`) REFERENCES `scenario_runs` (`run_id`),
  CONSTRAINT `chk_scenario_monthly_results_1` CHECK (month_no BETWEEN 1 AND 12)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

SET FOREIGN_KEY_CHECKS=1;
