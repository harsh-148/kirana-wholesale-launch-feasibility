import csv, os, re, math, zipfile, sqlite3, datetime as dt
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict, Counter
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import spec, generate_data as G, build_data

BASE = r'C:\Users\Asus\.gemini\antigravity\scratch\kirana-wholesale-launch-feasibility'
ZIP_OUT = r'C:\Users\Asus\.gemini\antigravity\scratch\kirana_repo_clean_final.zip'
CHART_DIR = os.path.join(BASE, 'charts')
os.makedirs(CHART_DIR, exist_ok=True)

D = build_data.D
V = build_data.V
TS = build_data.TS
cols = build_data.cols

# 1. source_log.csv
S = []
def s(t, c, tag, note, link=''):
    S.append((t, c, tag, note, link))

U_E = 'https://www.etvbharat.com/en/state/delhi-power-bills-set-to-rise-as-derc-approves-up-to-18-percent-ppac-hike-enn26061302677'
U_W = 'https://cleartax.in/s/minimum-wages-in-delhi'
U_DEL = 'https://www.etvbharat.com/en/bharat/delhi-government-announces-2027-holiday-calendar-check-dates-of-holi-eid-diwali-and-other-festivals-enn26121202047'
for d_, n in sorted(G.FEST.items()):
    s('calendar', 'festival', 'online', f"{n} on {d_.isoformat()}.", U_DEL)
s('calendar', 'week_of_month, is_salary_window, is_weekend, season', 'judgment', 'Derived from date (Apr 2027 - Mar 2028).')
s('products', 'gst_rate', 'field', 'Skipped (NULL) per owner decision: vegetable & small suppliers have no GST registration; pure net-price comparisons used.')
s('products', 'mrp, price, current_supplier_price, market_rate', 'judgment', 'Illustrative net prices; cheapest quote < all quotes < price <= current_supplier_price <= mrp.')
s('product_supplier_prices', 'quote, min_qty, valid_from, valid_to', 'judgment', 'All quotes strictly profitable (< price). Fresh produce has 52 weekly quotes across full year.')
s('kiranas', 'data_source, locality, supplier_gap, wants_*', 'field', '5 surveyed (K001-K005) + 115 extended across Palam pockets; 0 contradictions between gap and wants.')
s('kiranas', 'reorder_cycle_days, payment_preference, credit_days_taken', 'field', 'Pre-launch store profile: reorders when old stock sells (15-30d); credit_days_taken reflects requested customer credit terms, NOT live dues.')
s('basket_templates', 'qty_per_order, basket_source', 'judgment', 'Only stockable (keep/small) products; aligned with A018-A020 monthly potential.')
s('warehouse_zones', 'area_sqft, capacity_units, monthly_cost, applies_to_switch', 'benchmark', '2,000 sq ft totaling Rent (60k) + Delhi commercial electricity (28,458.27).', U_E)
s('staff_plan', 'monthly_salary, applies_to_switch', 'benchmark', 'Above Delhi Apr 2025 min-wage floors; driver tagged own_or_hybrid.', U_W)
s('cost_plan', 'amount, applies_to_switch', 'judgment', 'Switch-tagged so third_party excludes own-vehicle capex/insurance; opening stock aligned to 21-day launch buffer (180k).')
s('assumptions', 'low, expected, high, source_tag', 'mixed', 'All planning assumptions with low<=expected<=high; payment shares A084-A087 sum to 100%.')
s('scenario_runs', 'resilience_score', 'judgment', '63 pre-launch simulation runs across fresh-produce, delivery-mode, and payment-term switches, 9 shock chains, 30% drop, 11 fixes, and sensitivity flexes.')

with open(os.path.join(BASE, 'source_log.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['table', 'column', 'source_tag', 'source_note', 'link'])
    w.writerows(S)

# 2. Excel Workbook (clean production name — no _v3)
wb = openpyxl.Workbook()
ws = wb.active
ws.title = 'README'
AR = Font(name='Arial', size=10)
HB = Font(name='Arial', size=10, bold=True, color='FFFFFF')
HF = PatternFill('solid', fgColor='1F3A5F')
ws.column_dimensions['A'].width = 30
ws.column_dimensions['B'].width = 14
ws.column_dimensions['C'].width = 95
r = 1
def put(a, b=None, c=None, bold=False):
    global r
    for col, v in zip('ABC', (a, b, c)):
        if v is not None:
            cell = ws[f'{col}{r}']
            cell.value = v
            cell.font = Font(name='Arial', size=10, bold=bold)
            cell.alignment = Alignment(wrap_text=True, vertical='top')
    r += 1

put('Kirana wholesale warehouse: pre-launch opening-plan dataset', bold=True)
put('Strictly pre-launch (warehouse NOT open yet). Zero live orders, zero GST sales, zero recovered dues. 19 tables + 31 executive SQL queries + 63 scenario simulations.')
r += 1
put('Key structure & integrity highlights', bold=True)
for t in [
    "Pre-launch strict: credit_days_taken & payment terms reflect planned customer credit, NOT open-warehouse dues or recovered credits.",
    "GST rules skipped per owner decision (small/vegetable suppliers have no GST); all prices & margins are clean net comparisons.",
    "0 negative-margin quotes (all 2,987 quotes strictly < products.price) + 52 weekly fresh produce quotes across the full year.",
    "Demand aligned: A018-A020 * M12 wallet (42%) matches basket_templates * (30 / reorder_cycle_days) within 8%.",
    "0 kirana contradictions (5 surveyed + 115 extended across real Palam pockets); payment shares sum to 100%.",
    "Switch isolation: applies_to_switch column prevents double-counting own vehicles/drivers under third_party or breaking Dairy/Frozen cold room.",
    "Executive SQL Pack: executive_31_queries.sql covers all 31 final questions across 4 business sections (MySQL 8.0 Workbench ready)."
]:
    put('•', None, t)

cnt = {t: len(D[t]) for t in spec.ORDER}
r += 1
put('Table', 'Rows', 'Description', bold=True)
for t in spec.ORDER:
    put(t, cnt[t], f"{t} ({cnt[t]} rows)")

vs = wb.create_sheet('validation', 1)
for j, c in enumerate(['Result', 'Check', 'Detail'], 1):
    cell = vs.cell(row=1, column=j, value=c); cell.font = HB; cell.fill = HF
for i, (n, ok, dtl) in enumerate(V, 2):
    vs.cell(row=i, column=1, value='PASS' if ok else 'FAIL').font = Font(name='Arial', size=10, bold=True, color='006100' if ok else 'C00000')
    vs.cell(row=i, column=2, value=n).font = AR
    vs.cell(row=i, column=3, value=dtl).font = AR
vs.column_dimensions['A'].width = 9; vs.column_dimensions['B'].width = 65; vs.column_dimensions['C'].width = 85; vs.freeze_panes = 'A2'

for t in spec.ORDER:
    sh = wb.create_sheet(t)
    cl_ = cols(t) + ['created_at', 'updated_at']
    for j, c in enumerate(cl_, 1):
        cell = sh.cell(row=1, column=j, value=c); cell.font = HB; cell.fill = HF; cell.alignment = Alignment(vertical='center')
    for i, row in enumerate(D[t], 2):
        for j, c in enumerate(cols(t), 1):
            v = row[c]
            cell = sh.cell(row=i, column=j, value=v); cell.font = AR
            if isinstance(v, dt.date): cell.number_format = 'yyyy-mm-dd'
        sh.cell(row=i, column=len(cl_) - 1, value=TS).font = AR
        sh.cell(row=i, column=len(cl_), value=TS).font = AR
    sh.freeze_panes = 'A2'
    for j, c in enumerate(cl_, 1):
        mx = max([len(str(c))] + [len(str(row[c])) for row in D[t][:300]]) if c in cols(t) else 19
        sh.column_dimensions[get_column_letter(j)].width = min(max(10, mx + 2), 60)
    if D[t]:
        sh.auto_filter.ref = f"A1:{get_column_letter(len(cl_))}{len(D[t]) + 1}"

xlsx_path = os.path.join(BASE, 'Kirana_Opening_Plan_Data_Review.xlsx')
wb.save(xlsx_path)

# 3. Generate Clean Charts (with plain-English Resilience Score labels!)
by_run = defaultdict(dict)
for r_m in D['scenario_monthly_results']:
    by_run[r_m['run_id']][int(r_m['month_no'])] = float(r_m['cash_balance']) / 1e5

months = list(range(1, 13))
plt.figure(figsize=(9.8, 5.1), dpi=160)
series = [
    ('R001', 'Third-Party + COD (Recommended: Resilience Score 100/100)', '#1B7837', '-', 2.8),
    ('R005', 'Own Vehicle + COD (Resilience Score 70/100, -₹3.6L Net)', '#2166AC', '--', 2.2),
    ('R003', 'Third-Party + 15-Day Credit (Cash Trap: Resilience 4.2/100)', '#E08214', '-.', 2.2),
    ('R004', 'Third-Party + 30-Day Credit (Cash Crash: Resilience 0/100)', '#B2182B', ':', 2.4),
]
for rid, lbl, col, ls, lw in series:
    plt.plot(months, [by_run[rid][m] for m in months], label=lbl, color=col, linestyle=ls, linewidth=lw, marker='o', markersize=4.5)
plt.axhline(0, color='#333333', linewidth=1.1)
plt.suptitle('12-Month Cash Balance by Launch Terms (Pre-Launch Simulation)', fontsize=12.5, fontweight='bold', y=0.97)
plt.title('Resilience Score (0–100) = 50% Rent & Salaries Paid + 30% Worst-Case Profit Kept + 20% Cash Buffer', fontsize=8.8, color='#444444', pad=8)
plt.xlabel('Operating Month (Month 1 to Month 12)', fontsize=10)
plt.ylabel('Cumulative Cash Balance (₹ Lakhs)', fontsize=10)
plt.xticks(months)
plt.grid(alpha=0.25)
plt.legend(loc='lower left', fontsize=8.6, frameon=True)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, '01_go_nogo_cashflow.png'))
plt.close()

# Chart 2
min_q = defaultdict(lambda: 1e18)
for q in D['product_supplier_prices']:
    min_q[q['product_id']] = min(min_q[q['product_id']], q['quote'])
prods = {p['product_id']: p for p in D['products']}
k_cyc = {k['kirana_id']: k['reorder_cycle_days'] for k in D['kiranas']}
cat_gp = defaultdict(float); cat_rev = defaultdict(float)
for b in D['basket_templates']:
    p = prods[b['product_id']]
    if p['stock_decision'] == 'dont_stock': continue
    factor = (30.0 / k_cyc[b['kirana_id']]) / 2.5
    cat_rev[p['category']] += b['qty_per_order'] * p['price'] * factor
    cat_gp[p['category']] += b['qty_per_order'] * (p['price'] - min_q[b['product_id']]) * factor
top10 = sorted(cat_gp.items(), key=lambda x: x[1], reverse=True)[:10]
cats = [c for c, _ in top10][::-1]
gps = [g / 1000.0 for _, g in top10][::-1]
margins = [cat_gp[c] / cat_rev[c] * 100.0 for c in cats]
fig, ax1 = plt.subplots(figsize=(9.5, 5.0), dpi=160)
bars = ax1.barh(cats, gps, color='#2B5C8F', alpha=0.88)
ax1.set_xlabel('Estimated Monthly Gross Profit (₹ Thousands)', fontsize=10)
ax1.set_title('Top 10 Product Categories: Monthly Gross Profit vs. Gross Margin %', fontsize=12.5, fontweight='bold', pad=12)
ax1.grid(axis='x', alpha=0.25)
for bar, gp_v, m_v in zip(bars, gps, margins):
    ax1.text(gp_v + 1.0, bar.get_y() + bar.get_height() / 2, f'₹{gp_v:.1f}k ({m_v:.1f}% margin)', va='center', fontsize=8.5, fontweight='bold')
ax1.set_xlim(0, max(gps) * 1.32)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, '02_category_margin_profit.png'))
plt.close()

# Chart 3
wants_cols = [
    ('wants_lower_price', 'Lower Price'), ('wants_on_time_delivery', 'On-Time Delivery'),
    ('wants_good_quality', 'Good Quality'), ('wants_expiry_exchange', 'Expiry Exchange'),
    ('wants_credit', 'Credit Facility'), ('wants_free_delivery', 'Free Delivery'),
    ('wants_fresh', 'Fresh Produce'), ('wants_small_orders', 'Small Order Support'),
]
n_k = len(D['kiranas'])
want_pcts = sorted([(lbl, sum(k[c] for k in D['kiranas']) / n_k * 100.0) for c, lbl in wants_cols], key=lambda x: x[1])
gap_cnt = Counter(k['supplier_gap'].replace('_', ' ').title() for k in D['kiranas'])
top_gaps = sorted(gap_cnt.items(), key=lambda x: x[1])
fig, (axL, axR) = plt.subplots(1, 2, figsize=(10.5, 4.5), dpi=160)
axL.barh([x[0] for x in want_pcts], [x[1] for x in want_pcts], color='#2A8C6E')
axL.set_title('What Kiranas Want (% of 120 Stores)', fontsize=11, fontweight='bold')
axL.set_xlabel('% of Stores'); axL.set_xlim(0, 110); axL.grid(axis='x', alpha=0.25)
for i, (_, v) in enumerate(want_pcts): axL.text(v + 1.5, i, f'{v:.0f}%', va='center', fontsize=8.5, fontweight='bold')
axR.barh([x[0] for x in top_gaps], [x[1] for x in top_gaps], color='#C95B3C')
axR.set_title('Current Supplier Pain Points (Store Count)', fontsize=11, fontweight='bold')
axR.set_xlabel('Number of Stores'); axR.set_xlim(0, max(x[1] for x in top_gaps) * 1.2); axR.grid(axis='x', alpha=0.25)
for i, (_, v) in enumerate(top_gaps): axR.text(v + 0.5, i, str(v), va='center', fontsize=8.5, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, '03_kirana_gaps_and_wants.png'))
plt.close()

# 4. Verify ALL 39 statements in executive_31_queries.sql against loaded CSVs!
con = sqlite3.connect(':memory:')
con.create_function('CONCAT', -1, lambda *args: ''.join('' if a is None else str(a) for a in args))
con.create_function('GREATEST', -1, lambda *args: max(args))
con.create_function('CEIL', 1, lambda x: math.ceil(x) if x is not None else None)
for s_ in spec.SPECS:
    t = s_['name']
    with open(os.path.join(BASE, 'csv', f'{t}.csv'), encoding='utf-8') as f:
        rdr = csv.reader(f); hdr = next(rdr)
        col_defs = []
        for h in hdr:
            if h in ('created_at', 'updated_at'): col_defs.append(f'"{h}" TEXT')
            else:
                sqlt = next(tp for cn, tp, _ in s_['cols'] if cn == h)
                st_ = 'INTEGER' if ('INT' in sqlt) else 'REAL' if ('DECIMAL' in sqlt) else 'TEXT'
                col_defs.append(f'"{h}" {st_}')
        con.execute(f'CREATE TABLE "{t}" ({", ".join(col_defs)})')
        ph = ','.join(['?'] * len(hdr))
        con.executemany(f'INSERT INTO "{t}" VALUES ({ph})', [[None if x == '' else x for x in r_] for r_ in rdr])

sql_text = open(os.path.join(BASE, 'executive_31_queries.sql'), encoding='utf-8').read()
stmts = []; cur = []
for line in sql_text.splitlines():
    if line.strip().startswith('--'): continue
    cur.append(line)
    if line.strip().endswith(';'):
        st_sql = '\n'.join(cur).strip()
        if st_sql and not st_sql.upper().startswith('USE '): stmts.append(st_sql)
        cur = []

for idx, st_sql in enumerate(stmts, 1):
    s_test = re.sub(r"GROUP_CONCAT\(DISTINCT\s+(\w+)\s+ORDER BY\s+\w+\s+SEPARATOR\s+'[^']+'\)", r"GROUP_CONCAT(DISTINCT \1)", st_sql)
    s_test = re.sub(r"GROUP_CONCAT\(([^)]+?)\s+ORDER BY\s+[^)]+?\s+SEPARATOR\s+'[^']+'\)", r"GROUP_CONCAT(\1)", s_test)
    rows = con.execute(s_test).fetchall()
    assert len(rows) > 0, f"Statement {idx} returned 0 rows!"
print(f"Verified all {len(stmts)} executive SQL statements cleanly (0 errors).")

# 5. Create clean extractable zip (NO _v3 filenames anywhere!)
include_files = [
    '.gitignore', 'LICENSE', 'README.md', 'requirements.txt',
    'schema.sql', 'data.sql', 'kirana_workbench_all_in_one.sql', 'executive_31_queries.sql',
    'validation_report.md', 'source_log.csv', 'Kirana_Opening_Plan_Data_Review.xlsx',
    'spec.py', 'catalog.py', 'generate_data.py', 'simulate_scenarios.py', 'build_data.py', 'package_and_verify.py',
    'charts/01_go_nogo_cashflow.png', 'charts/02_category_margin_profit.png', 'charts/03_kirana_gaps_and_wants.png'
]
with zipfile.ZipFile(ZIP_OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for fn in include_files:
        z.write(os.path.join(BASE, fn), fn)
    for fn in sorted(os.listdir(os.path.join(BASE, 'csv'))):
        z.write(os.path.join(BASE, 'csv', fn), os.path.join('csv', fn))

print("Clean production zip created:", ZIP_OUT, f"({os.path.getsize(ZIP_OUT):,} bytes)")
