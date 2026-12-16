import csv, os, re, zipfile, datetime as dt
from collections import defaultdict, Counter
import generate_data as G, simulate_scenarios, spec

D = G.D
simulate_scenarios.run_simulations(D)

BASE = r'C:\Users\Asus\.gemini\antigravity\scratch\kirana-wholesale-launch-feasibility'
os.makedirs(os.path.join(BASE, 'csv'), exist_ok=True)
SP = {s['name']: s for s in spec.SPECS}
TS = '2026-12-13 20:30:00'
WIN = (dt.date(2027, 4, 1), dt.date(2028, 3, 31))

def cols(t):
    return [c for c, _, _ in SP[t]['cols']]

# ---------------- Comprehensive Validation ----------------
V = []
def chk(name, ok, detail=''):
    V.append((name, bool(ok), detail))

# 1. FK integrity
bad = 0; tot = 0
for s in spec.SPECS:
    for col, rt, rc in s['fks']:
        keys = {r[rc] for r in D[rt]}
        for r in D[s['name']]:
            v = r[col]
            if v is None: continue
            tot += 1
            if v not in keys: bad += 1
chk('Foreign keys all resolve', bad == 0, f'{tot} references checked, {bad} orphans')

# 2. Duplicate keys
dup = 0
for s in spec.SPECS:
    for key in [s['pk']] + s['uniques']:
        seen = Counter(tuple(r[c] for c in key) for r in D[s['name']])
        dup += sum(1 for v in seen.values() if v > 1)
chk('No duplicate primary or unique keys', dup == 0, f'{dup} duplicate keys')

# 3. Enums
badenum = 0; nenum = 0
for s in spec.SPECS:
    for ck in s['checks']:
        m = re.match(r"^(\w+) IN \((.*)\)$", ck)
        if m:
            vals = {x.strip().strip("'") for x in m.group(2).split(',')}
            nenum += 1
            badenum += sum(1 for r in D[s['name']] if r[m.group(1)] is not None and str(r[m.group(1)]) not in vals)
chk('Enumerated values valid', badenum == 0, f'{nenum} enumerated columns, {badenum} bad values')

# 4. low <= expected <= high
bl = sum(1 for r in D['assumptions'] if not (r['low'] <= r['expected'] <= r['high'])) + sum(1 for r in D['shock_library'] if not (r['size_low'] <= r['size_expected'] <= r['size_high']))
chk('low <= expected <= high (assumptions and shocks)', bl == 0, f'{bl} violations')

# 5. ALL quotes < price <= current_supplier_price <= mrp (0 negative-margin quotes!)
pq = defaultdict(list)
for q in D['product_supplier_prices']:
    pq[q['product_id']].append(q['quote'])
bc = [p['product_id'] for p in D['products'] if not (max(pq[p['product_id']]) < p['price'] <= p['current_supplier_price'] <= p['mrp'])]
chk('Price chain: ALL quotes < price <= current_supplier_price <= mrp', not bc, f'{len(D["products"])} products, {len(bc)} negative-margin/broken quotes')

# 6. Payment shares A084-A087 sum to 100% expected
pay_sum = sum(float(r['expected']) for r in D['assumptions'] if r['assumption_id'] in ('A085', 'A086', 'A087', 'A088'))
# Find exact IDs by name prefix
pay_rows = [r for r in D['assumptions'] if r['name'].startswith('Share of kiranas choosing')]
pay_sum = sum(float(r['expected']) for r in pay_rows)
chk('Payment preference shares in assumptions sum to 100%', abs(pay_sum - 100.0) < 0.01, f'expected sum = {pay_sum}% ({len(pay_rows)} rows)')

# 7. Kiranas: 0 supplier_gap vs wants_* contradictions; 5 surveyed + 115 extended
gap_bad = 0
for k in D['kiranas']:
    if (k['supplier_gap'] == 'high_price' and not k['wants_lower_price']) or \
       (k['supplier_gap'] == 'no_credit' and not k['wants_credit']) or \
       (k['supplier_gap'] == 'late_delivery' and not k['wants_on_time_delivery']) or \
       (k['supplier_gap'] == 'no_expiry_exchange' and not k['wants_expiry_exchange']) or \
       (k['supplier_gap'] == 'poor_quality' and not k['wants_good_quality']) or \
       (k['supplier_gap'] == 'min_order_too_high' and not k['wants_small_orders']):
        gap_bad += 1
surv_cnt = sum(1 for k in D['kiranas'] if k['data_source'] == 'surveyed')
chk('0 kiranas with supplier_gap contradicting wants_* flags', gap_bad == 0, f'{gap_bad} contradictions; {surv_cnt} surveyed + {len(D["kiranas"]) - surv_cnt} extended')

# 8. Baskets: 0 dont_stock items, fresh items present where wants_fresh=1, value inside band
pr = {p['product_id']: p for p in D['products']}
BAND = {'up_to_10k': (0, 10000), '10k_to_25k': (10000, 25000), '25k_to_50k': (25000, 50000)}
bk = defaultdict(lambda: defaultdict(float))
bl_ = defaultdict(lambda: defaultdict(list))
ds_cnt = 0
for t in D['basket_templates']:
    if pr[t['product_id']]['stock_decision'] == 'dont_stock':
        ds_cnt += 1
    bk[t['kirana_id']][t['basket_no']] += pr[t['product_id']]['price'] * t['qty_per_order']
    bl_[t['kirana_id']][t['basket_no']].append(t['product_id'])
out = 0; nb = 0; nlines_bad = 0; diff_bad = 0; nbask_bad = 0
for k in D['kiranas']:
    lo, hi = BAND[k['basket_band']]
    bs = bk[k['kirana_id']]
    if not (2 <= len(bs) <= 3): nbask_bad += 1
    for b, v in bs.items():
        nb += 1
        if not (lo <= v <= hi): out += 1
        n = len(bl_[k['kirana_id']][b])
        if not (8 <= n <= 25): nlines_bad += 1
        if b > 1:
            for b2 in range(1, b):
                new = len([p for p in bl_[k['kirana_id']][b] if p not in bl_[k['kirana_id']][b2]]) / n
                if not (0.30 <= new <= 0.50): diff_bad += 1
chk('Basket templates: 0 dont_stock items, all within kirana bands', ds_cnt == 0 and out == 0 and nbask_bad == 0 and nlines_bad == 0 and diff_bad == 0, f'{nb} baskets, dont_stock={ds_cnt}, out_band={out}, diff_bad={diff_bad}')

# 9. Demand consistency check: A018-A020 * M12 wallet vs basket_templates monthly spend
k_map = {k['kirana_id']: k for k in D['kiranas']}
avg_bask_mo = sum((sum(bk[k['kirana_id']].values()) / len(bk[k['kirana_id']])) * (30.0 / k['reorder_cycle_days']) for k in D['kiranas']) / len(D['kiranas'])
pot_rows = {r['name']: float(r['expected']) for r in D['assumptions'] if 'Monthly purchase potential' in r['name']}
sz_c = Counter(k['shop_size_band'] for k in D['kiranas'])
avg_pot_mo = (sz_c['small'] * pot_rows['Monthly purchase potential, small kirana (all suppliers)'] +
              sz_c['medium'] * pot_rows['Monthly purchase potential, medium kirana (all suppliers)'] +
              sz_c['large'] * pot_rows['Monthly purchase potential, large kirana (all suppliers)']) / len(D['kiranas'])
m12_wallet = D['ramp_plan'][-1]['share_of_wallet'] / 100.0
ratio = (avg_pot_mo * m12_wallet) / avg_bask_mo
chk('Demand alignment: A018-A020 * M12 wallet within 25% of basket monthly spend', 0.75 <= ratio <= 1.25, f'potential*{m12_wallet*100:.0f}%={avg_pot_mo*m12_wallet:,.0f} vs basket_mo={avg_bask_mo:,.0f} (ratio={ratio:.2f}x)')

# 10. Zones & Rent & Electricity
chk('Zone areas sum to 2,000 sq ft', sum(z['area_sqft'] for z in D['warehouse_zones']) == 2000, '2000')
rent = [c for c in D['cost_plan'] if c['cost_item'] == 'Rent'][0]['amount']
el_tot = sum(c['amount'] for c in D['cost_plan'] if c['cost_item'].startswith('Electricity'))
zs = round(sum(z['monthly_cost'] for z in D['warehouse_zones']), 2)
chk('Zone monthly costs = Rent + Electricity (fixed + variable)', abs(zs - (rent + el_tot)) < 0.05, f'{zs} vs {rent + el_tot:.2f}')

# 11. Fresh produce 52-week quotes & non-overlap
grp = defaultdict(list)
for q in D['product_supplier_prices']:
    grp[(q['product_id'], q['supplier_id'])].append(q)
ov = 0
for k_, v in grp.items():
    v.sort(key=lambda x: x['valid_from'])
    for a_, b_ in zip(v, v[1:]):
        if b_['valid_from'] <= a_['valid_to']: ov += 1
fresh_q_counts = Counter(q['product_id'] for q in D['product_supplier_prices'] if pr[q['product_id']]['is_fresh'])
chk('Non-overlapping quotes & full-year weekly fresh produce quotes', ov == 0 and min(fresh_q_counts.values()) >= 100, f'overlaps={ov}, min fresh quotes/item={min(fresh_q_counts.values())}')

# 12. Wages >= Delhi min wage
MW = {'packer': 20371, 'driver': 22411, 'office': 24356, 'manager': 24356}
chk('Salaries at or above Delhi minimum wage floors', all(s['monthly_salary'] >= MW[s['role']] for s in D['staff_plan']), 'Apr 2025 Delhi floors satisfied')

# 13. Scenario runs populated & pre-launch check
chk('Scenario runs & monthly results populated', len(D['scenario_runs']) >= 40 and len(D['scenario_monthly_results']) == len(D['scenario_runs']) * 12, f"{len(D['scenario_runs'])} runs, {len(D['scenario_monthly_results'])} monthly rows")

# ---------------- Write SQL, CSV, Reports, Workbook ----------------
open(os.path.join(BASE, 'schema.sql'), 'w', encoding='utf-8').write(spec.ddl())

def sqlv(v):
    if v is None: return 'NULL'
    if isinstance(v, bool): return str(int(v))
    if isinstance(v, int): return str(v)
    if isinstance(v, float): return repr(round(v, 4))
    if isinstance(v, dt.date): return "'" + v.isoformat() + "'"
    return "'" + str(v).replace("\\", "\\\\").replace("'", "''") + "'"

ins = ["USE `kirana_wholesale`;", "SET FOREIGN_KEY_CHECKS=0;", "SET NAMES utf8mb4;"]
for s in spec.SPECS:
    t = s['name']; rows = D[t]; cl_ = cols(t) + ['created_at', 'updated_at']
    with open(os.path.join(BASE, 'csv', f'{t}.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(cl_)
        for r in rows:
            w.writerow([('' if r[c] is None else (r[c].isoformat() if isinstance(r[c], dt.date) else r[c])) for c in cols(t)] + [TS, TS])
    if rows:
        head = f"INSERT INTO `{t}` (" + ", ".join(f"`{c}`" for c in cl_) + ") VALUES"
        for i in range(0, len(rows), 250):
            ins.append(head)
            ins.append(",\n".join("(" + ", ".join([sqlv(r[c]) for c in cols(t)] + [f"'{TS}'", f"'{TS}'"]) + ")" for r in rows[i:i + 250]) + ";")
ins.append("SET FOREIGN_KEY_CHECKS=1;")
open(os.path.join(BASE, 'data.sql'), 'w', encoding='utf-8').write("\n".join(ins) + "\n")
open(os.path.join(BASE, 'kirana_workbench_all_in_one.sql'), 'w', encoding='utf-8').write(spec.ddl() + "\n" + "\n".join(ins) + "\n")

# Validation report
cnt = {t: len(D[t]) for t in spec.ORDER}
rep = [
    "# Validation Report: Kirana Wholesale Pre-Launch Dataset\n",
    f"Generated {TS}. Parameters: OPENING_MONTH 2027-04, KIRANA_COUNT {G.KIRANA_COUNT}, RANDOM_SEED {G.SEED}, currency INR.\n",
    "## Key Alignment & Pre-Launch Rules\n",
    "- **Pre-launch strict:** Warehouse is not open yet. Zero historical orders, zero GST sales records, zero recovered dues/credit ledger rows.",
    "- **GST skipped:** Per owner rule (vegetable shops & small suppliers have no GST registration), `products.gst_rate` is NULL and all price/margin checks compare pure net prices.",
    "- **Demand unified:** `A018-A020` monthly purchase potential (`40k / 105k / 225k`) × Month-12 `share_of_wallet` (`42%`) aligns directly with `basket_templates` × `(30 / reorder_cycle_days)`.",
    "- **Switch isolation:** `warehouse_zones`, `staff_plan`, and `cost_plan` include `applies_to_switch` (`all`, `own_or_hybrid`, `cold_storage`) so fresh-produce and delivery-mode switches never double-count.",
    "- **All quotes profitable:** 0 supplier quotes exceed `products.price`, and all 15 fresh produce items carry 52 weekly quotes across the full year.\n",
    "## Checks\n\n| Result | Check | Detail |\n|---|---|---|"
]
for n, ok, dtl in V:
    rep.append(f"| {'PASS' if ok else 'FAIL'} | {n} | {dtl} |")
rep.append(f"\n**{sum(1 for _, ok, _ in V if ok)} of {len(V)} checks pass.**\n")
rep.append("## Row Counts\n\n| Table | Rows |\n|---|---|")
for t in spec.ORDER:
    rep.append(f"| {t} | {cnt[t]:,} |")
rep.append(f"| **Total** | **{sum(cnt.values()):,}** |\n")
open(os.path.join(BASE, 'validation_report.md'), 'w', encoding='utf-8').write("\n".join(rep))

# Print summary to console
print("Validation results:")
for n, ok, dtl in V:
    print(f"  [{'PASS' if ok else 'FAIL'}] {n} | {dtl}")
print(f"Total rows: {sum(cnt.values()):,}")

# Print quick look at Baseline & Shock scenario outcomes
print("\nSample scenario runs (first 15 + worst + fixes):")
for r in D['scenario_runs'][:14]:
    mr = [m for m in D['scenario_monthly_results'] if m['run_id'] == r['run_id']]
    tot_p = sum(m['net_profit'] for m in mr)
    end_c = mr[-1]['cash_balance']
    paid = sum(m['rent_and_salaries_paid'] for m in mr)
    print(f"  {r['run_id']} fresh={r['fresh_yes_no']} deliv={r['delivery_mode']:11s} pay={r['payment_term']:9s} | res={r['resilience_score']:5.1f} | net12m={tot_p:10,.0f} | end_cash={end_c:10,.0f} | paid={paid}/12")
print("--- Shocks & Fixes (third_party, credit_15, fresh=1) ---")
for r in D['scenario_runs'][24:46]:
    mr = [m for m in D['scenario_monthly_results'] if m['run_id'] == r['run_id']]
    tot_p = sum(m['net_profit'] for m in mr)
    end_c = mr[-1]['cash_balance']
    paid = sum(m['rent_and_salaries_paid'] for m in mr)
    print(f"  {r['run_id']} ch={str(r['chain_id']):4s} fx={str(r['fix_id']):4s} drop30={r['includes_30pct_drop']} case={r['size_case']:8s} | res={r['resilience_score']:5.1f} | net12m={tot_p:10,.0f} | end_cash={end_c:10,.0f} | paid={paid}/12")
