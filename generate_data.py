import random, math, datetime as dt
from collections import defaultdict
import catalog, spec

SEED = 2026
KIRANA_COUNT = 120
OPENING = dt.date(2027, 4, 1)
END = dt.date(2028, 3, 31)
R = random.Random(SEED)

def rr(a, b):
    return R.uniform(a, b)

def d2(x):
    return round(x + 1e-9, 2)

D = {}

# ---------- 1. calendar ----------
FEST = {
    dt.date(2027, 4, 19): 'Mahavir Jayanti',
    dt.date(2027, 5, 17): 'Eid-ul-Zuha (Bakrid)',
    dt.date(2027, 5, 20): 'Buddha Purnima',
    dt.date(2027, 6, 16): 'Muharram',
    dt.date(2027, 8, 17): 'Raksha Bandhan',
    dt.date(2027, 8, 25): 'Janmashtami',
    dt.date(2027, 9, 4): 'Ganesh Chaturthi',
    dt.date(2027, 9, 30): 'Navratri begins',
    dt.date(2027, 10, 9): 'Dussehra',
    dt.date(2027, 10, 18): 'Karwa Chauth',
    dt.date(2027, 10, 28): 'Naraka Chaturdashi',
    dt.date(2027, 10, 29): 'Diwali',
    dt.date(2027, 10, 30): 'Govardhan Puja',
    dt.date(2027, 10, 31): 'Bhai Dooj',
    dt.date(2027, 11, 4): 'Chhath Puja',
    dt.date(2027, 11, 14): 'Guru Nanak Jayanti',
    dt.date(2027, 12, 25): 'Christmas',
    dt.date(2028, 1, 13): 'Lohri',
    dt.date(2028, 1, 14): 'Makar Sankranti',
    dt.date(2028, 2, 23): 'Maha Shivratri',
    dt.date(2028, 2, 26): 'Eid-ul-Fitr',
    dt.date(2028, 3, 10): 'Holi',
}

def season(m):
    return 'summer' if m in (4, 5, 6) else 'monsoon' if m in (7, 8, 9) else 'post_monsoon' if m in (10, 11) else 'winter' if m in (12, 1) else 'spring'

cal = []
d = OPENING
while d <= END:
    cal.append(dict(
        date_key=d,
        week_of_month=(d.day - 1) // 7 + 1,
        is_salary_window=int(d.day <= 7),
        is_weekend=int(d.weekday() >= 5),
        festival=FEST.get(d),
        season=season(d.month)
    ))
    d += dt.timedelta(days=1)
D['calendar'] = cal

# ---------- 2. suppliers ----------
SUP = [
    ('direct_manufacturer', ['Agrani Foods Manufacturing Pvt Ltd', 'Kisan Mills Industries Ltd', 'Suryoday Edible Oils Ltd', 'Nirmal Consumer Products Ltd']),
    ('company_distributor', ['Trimurti Distribution Co', 'Capital FMCG Distributors Pvt Ltd', 'Ganga Trading and Distribution', 'Metro Brands Distribution LLP']),
    ('local_distributor', ['Shiv Shakti Agencies', 'Delhi West Traders', 'Mahavir Provision Suppliers', 'Jai Ambe Agencies', 'Nangloi Road Wholesale Agencies']),
    ('wholesale_market', ['Mandi Fresh Wholesale', 'Naya Bazar Kirana Wholesale', 'Sadar Bazar Grain Merchants', 'Khari Baoli Spice Merchants']),
    ('local_maker', ['Balaji Namkeen Works', 'Shree Chakki Udyog', 'Gopal Mithai and Bakers', 'Janta Pickle and Papad Udyog']),
    ('cold_storage_supplier', ['Polar Chill Cold Chain', 'Frostline Dairy and Frozen Supply', 'Arctic Fresh Logistics']),
]
P_ = {
    'direct_manufacturer': dict(cr=(15, 45), mov=(45000, 120000), bd=(2.0, 5.0), mc=(1.0, 3.0), lt=(4, 7), rel=(3.8, 4.6), ret=0.9),
    'company_distributor': dict(cr=(15, 30), mov=(15000, 40000), bd=(1.0, 3.0), mc=(0.5, 2.0), lt=(2, 3), rel=(3.6, 4.5), ret=0.9),
    'local_distributor': dict(cr=(7, 30), mov=(3000, 12000), bd=(0.0, 1.5), mc=(0.0, 1.0), lt=(1, 2), rel=(3.0, 4.2), ret=0.5),
    'wholesale_market': dict(cr=(0, 7), mov=(2000, 10000), bd=(0.0, 1.0), mc=(0.0, 0.5), lt=(1, 1), rel=(3.2, 4.3), ret=0.2),
    'local_maker': dict(cr=(0, 7), mov=(2000, 8000), bd=(0.0, 2.0), mc=(0.0, 1.0), lt=(1, 2), rel=(3.3, 4.4), ret=0.2),
    'cold_storage_supplier': dict(cr=(3, 15), mov=(5000, 15000), bd=(0.5, 2.0), mc=(0.0, 1.5), lt=(1, 2), rel=(3.5, 4.5), ret=0.7),
}
sups = []
sid = 1
SBT = defaultdict(list)
for typ, names in SUP:
    p = P_[typ]
    for nm in names:
        s = dict(
            supplier_id=f"S{sid:03d}",
            name=nm,
            type=typ,
            credit_days=R.randint(*p['cr']),
            min_order_value=d2(round(rr(*p['mov']), -2)),
            bulk_discount_pct=d2(rr(*p['bd'])),
            monthly_commit_discount_pct=d2(rr(*p['mc'])),
            lead_time_days=R.randint(*p['lt']),
            reliability_score=round(rr(*p['rel']), 1),
            accepts_returns=int(R.random() < p['ret'])
        )
        sups.append(s)
        SBT[typ].append(s)
        sid += 1
D['suppliers'] = sups

# ---------- 3. products (GST skipped per owner decision: pure price comparison) ----------
ELIG = {
    'A': ['local_maker', 'direct_manufacturer', 'wholesale_market', 'local_distributor', 'company_distributor'],
    'B': ['direct_manufacturer', 'wholesale_market', 'company_distributor', 'local_distributor'],
    'C': ['wholesale_market', 'direct_manufacturer', 'company_distributor', 'local_distributor'],
    'D': ['direct_manufacturer', 'wholesale_market', 'company_distributor', 'local_distributor'],
    'E': ['direct_manufacturer', 'company_distributor', 'wholesale_market', 'local_distributor'],
    'F': ['direct_manufacturer', 'company_distributor', 'local_distributor'],
    'G': ['direct_manufacturer', 'wholesale_market', 'company_distributor', 'local_maker', 'local_distributor'],
    'H': ['direct_manufacturer', 'company_distributor', 'local_distributor'],
    'I': ['direct_manufacturer', 'company_distributor', 'local_distributor'],
    'J': ['local_maker', 'direct_manufacturer', 'company_distributor', 'local_distributor'],
    'K': ['direct_manufacturer', 'company_distributor', 'local_distributor'],
    'L': ['direct_manufacturer', 'company_distributor', 'wholesale_market', 'local_distributor'],
    'M': ['direct_manufacturer', 'local_maker', 'company_distributor', 'local_distributor'],
    'N': ['cold_storage_supplier', 'company_distributor', 'local_distributor'],
    'O': ['wholesale_market', 'local_maker', 'local_distributor'],
    'P': ['local_maker', 'company_distributor', 'local_distributor'],
    'Q': ['cold_storage_supplier', 'company_distributor', 'local_distributor'],
    'R': ['wholesale_market', 'local_maker', 'local_distributor'],
    'S': ['direct_manufacturer', 'company_distributor', 'local_distributor'],
    'T': ['direct_manufacturer', 'company_distributor', 'local_distributor'],
    'U': ['direct_manufacturer', 'company_distributor', 'wholesale_market', 'local_distributor'],
}
TF = {
    'direct_manufacturer': 1.00,
    'local_maker': 1.01,
    'cold_storage_supplier': 1.02,
    'company_distributor': 1.035,
    'wholesale_market': 1.055,
    'local_distributor': 1.075,
}
STD = [1, 2, 3, 4, 6, 8, 10, 12, 15, 20, 24, 25, 30, 36, 40, 48, 50, 60, 72, 96, 100, 120, 144, 200]

def carton(price, pack, code):
    if code == 'R':
        return 5 if 'dozen' in pack else 20 if 'bunch' in pack else 10
    if pack in ('25 kg', '10 kg'):
        return 1
    if pack in ('5 kg', '5 L'):
        return 2
    t = 900 / max(price, 0.5)
    return min(STD, key=lambda s: abs(math.log(s) - math.log(max(t, 1))))

raw = catalog.parse()
prods = []
META = {}
for i, p in enumerate(raw, 1):
    cat, sto, pkg, shelf, keep, dmg, gst, mlo, mhi, pat = catalog.CATS[p['code']]
    o = p['opts']
    sto = o.get('storage', sto)
    pkg = o.get('pkg', pkg)
    shelf = int(o.get('shelf', shelf))
    m = rr(mlo, mhi) / 100.0
    # Pure net-price rule (GST skipped per owner direction: small & vegetable suppliers have no GST)
    price = d2(p['mrp'] * (1 - m))
    csp = d2(min(price * rr(1.025, 1.07), p['mrp']))
    mr = d2(min(csp * rr(0.98, 1.03), p['mrp']))
    dm = dmg
    if p['code'] == 'L' and 'Bottle' in p['name']:
        dm = 'medium'
    pid = f"P{i:03d}"
    row = dict(
        product_id=pid,
        name=p['name'],
        category=cat,
        brand=p['brand'],
        pack_size=p['pack'],
        is_fresh=int(p['code'] == 'R'),
        packaging_type=pkg,
        shelf_life_days=shelf,
        storage_type=sto,
        keep_away_rule=keep,
        damage_risk=dm,
        mrp=d2(p['mrp']),
        price=price,
        current_supplier_price=csp,
        market_rate=mr,
        gst_rate=None,  # Skipped per owner decision
        stock_decision='keep'
    )
    prods.append(row)
    META[pid] = dict(code=p['code'], speed=p['speed'], margin=m, carton=carton(price, p['pack'], p['code']), pattern=pat, name=p['name'], brand=p['brand'])

sc = {}
for r_ in prods:
    mt = META[r_['product_id']]
    shelf_s = min(r_['shelf_life_days'], 365) / 365
    mar_s = min(max((mt['margin'] * 100 - 3) / 27, 0), 1)
    spd = mt['speed'] / 5
    pen = (0.06 if r_['storage_type'] == 'cold' else 0) + (0.05 if r_['damage_risk'] == 'high' else 0)
    sc[r_['product_id']] = 0.35 * shelf_s + 0.25 * mar_s + 0.40 * spd - pen
vals = sorted(sc.values())
lo_cut = vals[int(len(vals) * 0.13)]
mid_cut = vals[int(len(vals) * 0.40)]
for r_ in prods:
    s = sc[r_['product_id']]
    r_['stock_decision'] = 'dont_stock' if s < lo_cut else 'small' if s < mid_cut else 'keep'
D['products'] = prods

# ---------- 4. product_supplier_prices (ALL quotes < price; 52 weekly quotes for fresh) ----------
QS = [dt.date(2027, 4, 1), dt.date(2027, 7, 1), dt.date(2027, 10, 1), dt.date(2028, 1, 1)]
VOL = {'Tomato': 0.10, 'Green Chilli': 0.08, 'Onion': 0.06, 'Potato': 0.04, 'Ginger': 0.05, 'Garlic': 0.05, 'Lemon': 0.08, 'Cauliflower': 0.08, 'Cabbage': 0.07, 'Carrot': 0.06, 'Capsicum': 0.07, 'Cucumber': 0.07, 'Spinach': 0.08, 'Banana': 0.05, 'Apple': 0.04}
FSEAS = {
    'Tomato': [0.95, 1.05, 1.15, 1.25, 1.15, 1.05, 0.95, 0.90, 0.85, 0.90, 0.92, 0.95],
    'Onion': [0.92, 0.95, 1.00, 1.08, 1.15, 1.20, 1.15, 1.00, 0.92, 0.88, 0.88, 0.92],
    'Lemon': [1.15, 1.25, 1.20, 1.05, 0.98, 0.92, 0.88, 0.85, 0.85, 0.90, 0.95, 1.05],
}
quotes = []
qn = 1

def mq(ptype, code, c):
    if code == 'R':
        return {'wholesale_market': R.randint(5, 15) * 10, 'local_distributor': R.randint(1, 4) * 10, 'local_maker': R.randint(2, 8) * 10}.get(ptype, 20)
    mult = {'direct_manufacturer': R.randint(10, 25), 'company_distributor': R.randint(2, 6), 'wholesale_market': R.randint(2, 8), 'local_distributor': R.randint(1, 3), 'local_maker': R.randint(2, 6), 'cold_storage_supplier': R.randint(2, 5)}[ptype]
    return c * mult

for r_ in prods:
    pid = r_['product_id']
    mt = META[pid]
    code = mt['code']
    el = ELIG[code]
    n = R.choices([2, 3], weights=[55, 45])[0]
    n = min(n, len(el))
    w = [len(el) - i for i in range(len(el))]
    types = []
    pool = list(el)
    ww = list(w)
    while len(types) < n:
        t = R.choices(pool, weights=ww)[0]
        i_ = pool.index(t)
        pool.pop(i_)
        ww.pop(i_)
        types.append(t)
    chosen = [R.choice(SBT[t]) for t in types]
    fmin = min(TF[t] for t in types)
    # Realistic wholesale margin 11%-16% (packaged) and 18%-24% (fresh), so even non-cheapest suppliers stay profitable
    mk = rr(0.20, 0.26) if code == 'R' else rr(0.13, 0.18)
    base = r_['price'] / (1 + mk)
    for t, s in zip(types, chosen):
        rel = TF[t] / fmin * (1 + rr(-0.002, 0.002))
        mq_ = mq(t, code, mt['carton'])
        if code == 'R':
            vol = VOL.get(mt['name'], 0.06)
            x = 0.0
            seas = FSEAS.get(mt['name'])
            # Full 52-week weekly quotes across the 366-day year for fresh-produce pricing checks!
            start = OPENING
            wk = 0
            while start <= END:
                v_to = min(start + dt.timedelta(days=6), END)
                x = 0.6 * x + R.gauss(0, vol)
                m_idx = (start.year - 2027) * 12 + start.month - 4
                sf = seas[min(max(m_idx, 0), 11)] if seas else 1.0
                q = d2(min(base * rel * math.exp(x) * sf * (1 + rr(-0.01, 0.01)), r_['price'] * 0.95))
                quotes.append(dict(price_id=f"PQ{qn:05d}", product_id=pid, supplier_id=s['supplier_id'], quote=q, min_qty=mq_, valid_from=start, valid_to=v_to))
                qn += 1
                start = v_to + dt.timedelta(days=1)
                wk += 1
        else:
            k = R.choices([1, 2, 3, 4], weights=[25, 35, 25, 15])[0]
            idx = [0] + sorted(R.sample([1, 2, 3], k - 1)) if k > 1 else [0]
            froms = [QS[0]] + [QS[i] + dt.timedelta(days=R.randint(0, 20)) for i in idx[1:]]
            drift = 1.0
            for j, f in enumerate(froms):
                if j > 0:
                    drift *= 1 + rr(-0.01, 0.01)
                to = (froms[j + 1] - dt.timedelta(days=1)) if j + 1 < len(froms) else END
                q = d2(min(base * rel * drift, r_['price'] * 0.97))
                quotes.append(dict(price_id=f"PQ{qn:05d}", product_id=pid, supplier_id=s['supplier_id'], quote=q, min_qty=mq_, valid_from=f, valid_to=to))
                qn += 1
D['product_supplier_prices'] = quotes

# ---------- 5. kiranas (5 surveyed + 115 extended; 0 gap-vs-wants contradictions; realistic localities) ----------
PRE = ['Shree', 'New', 'Jai', 'Om', 'Radhe', 'Balaji', 'Sai', 'Krishna', 'Ganesh', 'Maa', 'Laxmi', 'Mahalaxmi', 'Durga', 'Hanuman', 'Shiv', 'Bholenath', 'Ambe', 'Ram', 'Kamdhenu', 'Annapurna', 'Sunrise', 'Metro', 'Star', 'Royal', 'Modern', 'Satyam', 'Fresh', 'Lucky', 'Mangal', 'Diamond']
SUF = ['General Store', 'Kirana Store', 'Provision Store', 'Super Mart', 'Departmental Store', 'Mini Mart', 'Traders', 'Dairy and General Store', 'Daily Needs', 'Grocery Store']
used = set()
K = []
nA = round(KIRANA_COUNT * 0.20)
nB = round(KIRANA_COUNT * 0.30)
nC = KIRANA_COUNT - nA - nB
cl = ['A'] * nA + ['B'] * nB + ['C'] * nC
R.shuffle(cl)
nS = round(KIRANA_COUNT * 0.60)
nM = round(KIRANA_COUNT * 0.30)
sizes = ['small'] * nS + ['medium'] * nM + ['large'] * (KIRANA_COUNT - nS - nM)
R.shuffle(sizes)
BANDS = {'A': (0.30, 1.00), 'B': (1.01, 1.80), 'C': (1.81, 2.50)}
LOCS = {
    'A': ['Palam Village Main', 'Palam Colony Block A', 'Sadh Nagar Pocket 1'],
    'B': ['Sadh Nagar Extension', 'Raj Nagar Part 1', 'Manglapuri Phase 1'],
    'C': ['Raj Nagar Part 2', 'Mahavir Enclave Part 1', 'Mahavir Enclave Part 2'],
}

def pick(items, weights):
    return R.choices(items, weights=weights)[0]

# Mark 5 representative visited shops as 'surveyed' (K001-K005)
SURV_SIZES = ['small', 'small', 'medium', 'medium', 'large']
SURV_CL = ['A', 'B', 'A', 'C', 'B']
for idx_s in range(5):
    sizes[idx_s] = SURV_SIZES[idx_s]
    cl[idx_s] = SURV_CL[idx_s]

for i in range(KIRANA_COUNT):
    size = sizes[i]
    c = cl[i]
    src = 'surveyed' if i < 5 else 'extended'
    if size == 'large':
        st = pick(['departmental_store', 'mini_mart', 'general_kirana', 'provision_store'], [40, 30, 20, 10])
    elif size == 'medium':
        st = pick(['general_kirana', 'provision_store', 'mini_mart', 'dairy_snacks_corner', 'departmental_store'], [35, 25, 15, 15, 10])
    else:
        st = pick(['general_kirana', 'provision_store', 'dairy_snacks_corner', 'mini_mart'], [45, 30, 17, 8])
    while True:
        nm = f"{R.choice(PRE)} {R.choice(SUF)}"
        if nm not in used:
            used.add(nm)
            break
    band = {'small': pick(['up_to_10k', '10k_to_25k'], [85, 15]), 'medium': pick(['10k_to_25k', 'up_to_10k', '25k_to_50k'], [75, 15, 10]), 'large': pick(['25k_to_50k', '10k_to_25k'], [70, 30])}[size]
    # Align payment mix with A084-A087 (~40% cash, ~10% upi/advance, ~50% credit)
    pay = pick(['cash', 'upi', 'credit'], {'small': [50, 12, 38], 'medium': [30, 10, 60], 'large': [15, 5, 80]}[size])
    cd = 0 if pay != 'credit' else pick([7, 10, 15, 21, 30, 40], {'small': [25, 25, 25, 10, 10, 5], 'medium': [10, 15, 20, 20, 25, 10], 'large': [0, 5, 10, 15, 40, 30]}[size])
    cyc = {'small': R.randint(16, 24), 'medium': R.randint(15, 20), 'large': R.randint(15, 18)}[size]
    gap = pick(['high_price', 'no_credit', 'late_delivery', 'frequent_stockouts', 'no_expiry_exchange', 'poor_quality', 'min_order_too_high', 'none_stated'], [24, 12, 14, 18, 10, 8, 6, 8])
    wants = dict(
        wants_lower_price=int(R.random() < 0.90),
        wants_credit=int(pay == 'credit' or R.random() < 0.25),
        wants_free_delivery=int(R.random() < 0.40),
        wants_small_orders=int(R.random() < (0.35 if size == 'small' else 0.15)),
        wants_good_quality=int(R.random() < 0.60),
        wants_on_time_delivery=int(R.random() < 0.65),
        wants_expiry_exchange=int(R.random() < 0.55),
        wants_fresh=int(R.random() < {'mini_mart': 0.50, 'dairy_snacks_corner': 0.45, 'departmental_store': 0.45}.get(st, 0.30)),
    )
    # Enforce 0 contradictions between supplier_gap and wants_* flags
    if gap == 'high_price': wants['wants_lower_price'] = 1
    if gap == 'no_credit': wants['wants_credit'] = 1
    if gap == 'late_delivery': wants['wants_on_time_delivery'] = 1
    if gap == 'no_expiry_exchange': wants['wants_expiry_exchange'] = 1
    if gap == 'poor_quality': wants['wants_good_quality'] = 1
    if gap == 'min_order_too_high': wants['wants_small_orders'] = 1
    if sum(wants.values()) == 0:
        wants['wants_lower_price'] = 1
    lo, hi = BANDS[c]
    K.append(dict(
        kirana_id=f"K{i+1:03d}",
        store_name=nm,
        locality=R.choice(LOCS[c]),
        distance_km=d2(rr(lo, hi)),
        route_cluster=c,
        store_type=st,
        shop_size_band=size,
        current_supplier=pick(['local_distributor', 'wholesale_market', 'local_distributor_plus_local_maker', 'wholesale_market_plus_local_maker'], [35, 30, 20, 15]),
        supplier_gap=gap,
        **wants,
        reorder_cycle_days=cyc,
        order_regularity=pick(['regular', 'semi_regular', 'irregular'], {'small': [15, 45, 40], 'medium': [35, 45, 20], 'large': [60, 30, 10]}[size]),
        basket_band=band,
        preferred_slot=pick(['morning_before_1130', 'midday_1130_1500', 'evening_after_1500'], [12, 70, 18]),
        payment_preference=pay,
        credit_days_taken=cd,
        data_source=src
    ))
D['kiranas'] = K

# ---------- 6. basket_templates (exclude dont_stock; ensure fresh items for wants_fresh kiranas) ----------
CW = {
    'general_kirana': dict(A=5, B=5, C=5, D=5, E=5, F=2, G=4, H=4, I=5, J=5, K=3, L=4, M=3, N=1, O=1, P=1, Q=.2, R=3, S=3, T=3, U=2),
    'provision_store': dict(A=7, B=7, C=7, D=6, E=6, F=3, G=5, H=4, I=3, J=3, K=2, L=2, M=1, N=.5, O=.5, P=.5, Q=0, R=2, S=2, T=2, U=1.5),
    'mini_mart': dict(A=2, B=2, C=2, D=2, E=3, F=3, G=3, H=4, I=5, J=6, K=5, L=6, M=5, N=4, O=2, P=3, Q=3, R=3, S=4, T=3, U=2),
    'departmental_store': dict(A=3, B=3, C=3, D=3, E=3, F=3, G=3, H=3, I=3, J=3, K=3, L=3, M=3, N=2, O=1, P=1, Q=1, R=2, S=5, T=5, U=4),
    'dairy_snacks_corner': dict(A=.5, B=.5, C=.5, D=1, E=1, F=2, G=1, H=3, I=6, J=7, K=4, L=7, M=6, N=6, O=3, P=5, Q=4, R=2, S=1, T=1, U=.5),
}
BAND = {'up_to_10k': (8200, 9950, (9, 14)), '10k_to_25k': (21000, 24900, (13, 19)), '25k_to_50k': (43000, 49800, (17, 25))}
pr = {p['product_id']: p for p in prods}
# Only stockable products ('keep' or 'small') appear in projected order baskets
stockable_pids = [p['product_id'] for p in prods if p['stock_decision'] != 'dont_stock']
fresh_stockable = [p['product_id'] for p in prods if p['is_fresh'] == 1 and p['stock_decision'] != 'dont_stock']

def cval(pid):
    return pr[pid]['price'] * META[pid]['carton']

def wsample(cands, wts, n):
    cands = list(cands)
    wts = list(wts)
    out = []
    while cands and len(out) < n:
        j = R.choices(range(len(cands)), weights=wts)[0]
        out.append(cands.pop(j))
        wts.pop(j)
    return out

def build_basket(kir, keep, n_lines, lo, hi):
    ok = [p for p in stockable_pids if (META[p]['code'] != 'R' or kir['wants_fresh']) and CW[kir['store_type']][META[p]['code']] > 0 and cval(p) <= hi * 0.22]
    wt = lambda p: CW[kir['store_type']][META[p]['code']] * (META[p]['speed'] / 3) ** 1.5
    lines = list(keep)
    # Guarantee at least 1-2 fresh items when kirana wants_fresh=1 so fresh-produce checks have clean signal
    if kir['wants_fresh'] and fresh_stockable and not any(pr[p]['is_fresh'] == 1 for p in lines):
        f_ok = [p for p in fresh_stockable if p in ok and p not in lines]
        if f_ok:
            lines += wsample(f_ok, [wt(p) for p in f_ok], min(2, max(1, n_lines - len(lines))))
    rest = [p for p in ok if p not in lines]
    lines += wsample(rest, [wt(p) for p in rest], max(0, n_lines - len(lines)))
    k = {p: 1 for p in lines}
    v = sum(cval(p) for p in lines)
    if v > hi:
        return None
    T = rr(lo + 0.15 * (hi - lo), hi - 0.10 * (hi - lo))
    for _ in range(400):
        if v >= T:
            break
        cand = [p for p in lines if v + cval(p) <= hi and k[p] < (10 if META[p]['speed'] >= 4 else 5)]
        if not cand:
            break
        p = R.choices(cand, weights=[wt(x) for x in cand])[0]
        k[p] += 1
        v += cval(p)
    if not (lo <= v <= hi):
        return None
    return {p: k[p] * META[p]['carton'] for p in lines}

BT = []
tn = 1
BASK = {}
for kir in K:
    lo, hi, (nl0, nl1) = BAND[kir['basket_band']]
    nb = R.choices([2, 3], weights=[55, 45])[0]
    made = []
    for b in range(nb):
        for attempt in range(300):
            n = R.randint(nl0, nl1)
            if not made:
                keep = []
            else:
                union = sorted({p for m_ in made for p in m_})
                keepn = max(1, round(n * rr(0.5, 0.7)))
                keep = R.sample(union, min(keepn, len(union), n))
            res = build_basket(kir, keep, n, lo, hi)
            if not res:
                continue
            ok = True
            for m_ in made:
                new = len([p for p in res if p not in m_]) / len(res)
                if not (0.30 <= new <= 0.50):
                    ok = False
            if ok:
                made.append(res)
                break
        else:
            break
    BASK[kir['kirana_id']] = made
    for bi, m_ in enumerate(made, 1):
        for p, q in m_.items():
            BT.append(dict(
                template_id=f"T{tn:05d}",
                kirana_id=kir['kirana_id'],
                basket_no=bi,
                product_id=p,
                qty_per_order=q,
                basket_source=kir['data_source']
            ))
            tn += 1
D['basket_templates'] = BT

# ---------- 7. seasonality ----------
PAT = {
    'flat': [1] * 12,
    'summer': [1.30, 1.55, 1.55, 1.15, 1.00, 0.95, 0.85, 0.75, 0.72, 0.72, 0.80, 1.05],
    'winter': [0.85, 0.78, 0.75, 0.82, 0.88, 1.0, 1.1, 1.25, 1.45, 1.5, 1.25, 1.0],
    'festival': [0.95, 0.92, 0.90, 0.95, 1.05, 1.10, 1.40, 1.20, 1.0, 0.95, 0.92, 1.05],
    'monsoon': [0.92, 0.9, 0.95, 1.2, 1.25, 1.15, 1.05, 0.95, 0.92, 0.9, 0.9, 0.95],
    'dairy': [1.1, 1.2, 1.2, 1.0, 0.95, 0.95, 0.95, 0.92, 0.9, 0.9, 0.95, 1.0],
    'eggs': [0.85, 0.78, 0.75, 0.8, 0.85, 0.95, 1.1, 1.25, 1.4, 1.45, 1.3, 1.1],
    'fresh': [0.95, 1.0, 1.05, 1.1, 1.05, 0.95, 0.9, 0.92, 1.0, 1.0, 0.98, 0.95],
    'mosq': [0.9, 1.0, 1.1, 1.4, 1.5, 1.4, 1.2, 0.8, 0.7, 0.7, 0.75, 0.85],
}
MONTHS = [f"2027-{m:02d}" for m in range(4, 13)] + [f"2028-{m:02d}" for m in range(1, 4)]
FX = {
    'Diwali': lambda c, n: (1.35, 1.6) if c in 'MJIEFDAG' else (1.2, 1.4) if c in 'LNH' else None,
    'Raksha Bandhan': lambda c, n: (1.3, 1.55) if c == 'M' else (1.1, 1.25) if c in 'JI' else None,
    'Holi': lambda c, n: (1.25, 1.5) if c in 'JML' else (1.1, 1.3) if c in 'NIE' else None,
    'Navratri begins': lambda c, n: (1.4, 1.6) if (n in ('Sabudana', 'Rock Salt (Sendha Namak)', 'Potato', 'Banana', 'Apple')) else (1.15, 1.3) if (c in 'NF') else None,
    'Karwa Chauth': lambda c, n: (1.2, 1.4) if c in 'MN' else None,
    'Eid-ul-Fitr': lambda c, n: (1.25, 1.5) if c in 'MNDFG' else None,
    'Christmas': lambda c, n: (1.2, 1.4) if c in 'IMP' else None,
    'Makar Sankranti': lambda c, n: (1.3, 1.5) if (n in ('Jaggery Powder',) or c in 'MF') else (1.15, 1.3) if c == 'J' else None,
    'Ganesh Chaturthi': lambda c, n: (1.15, 1.35) if c in 'MNF' else None,
    'Janmashtami': lambda c, n: (1.2, 1.4) if c in 'MN' else None,
    'Dussehra': lambda c, n: (1.1, 1.3) if c in 'MJ' else None,
    'Bhai Dooj': lambda c, n: (1.2, 1.4) if c == 'M' else None,
    'Eid-ul-Zuha (Bakrid)': lambda c, n: (1.1, 1.3) if c in 'GFND' else None,
    'Chhath Puja': lambda c, n: (1.2, 1.4) if c in 'RFD' else None,
    'Lohri': lambda c, n: (1.2, 1.35) if c in 'JMF' else None,
    'Maha Shivratri': lambda c, n: (1.15, 1.35) if c in 'NR' else None,
    'Govardhan Puja': lambda c, n: (1.15, 1.3) if c in 'MFN' else None,
    'Naraka Chaturdashi': lambda c, n: (1.2, 1.35) if c in 'MJE' else None,
    'Guru Nanak Jayanti': lambda c, n: (1.15, 1.3) if c in 'ABD' else None,
    'Mahavir Jayanti': lambda c, n: (1.1, 1.2) if c in 'MR' else None,
    'Buddha Purnima': lambda c, n: (1.1, 1.2) if c in 'MR' else None,
    'Muharram': lambda c, n: (1.1, 1.2) if c in 'BLN' else None,
}
S = []
sn = 1
for p in prods:
    mt = META[p['product_id']]
    pat = PAT['mosq'] if 'Mosquito' in mt['name'] else PAT[mt['pattern']]
    m = [max(0.7, min(1.6, v * (1 + R.gauss(0, 0.03)))) for v in pat]
    for _ in range(6):
        mean = sum(m) / 12
        m = [max(0.7, min(1.6, v / mean)) for v in m]
    m = [round(v, 2) for v in m]
    for per, v in zip(MONTHS, m):
        S.append(dict(season_id=f"SE{sn:05d}", product_id=p['product_id'], period_type='month', period=per, multiplier=v))
        sn += 1
    for f, fn in FX.items():
        r = fn(mt['code'], mt['name'])
        if r:
            S.append(dict(season_id=f"SE{sn:05d}", product_id=p['product_id'], period_type='festival', period=f, multiplier=round(rr(*r), 2)))
            sn += 1
D['seasonality'] = S

# ---------- 8. warehouse_zones, delivery_options, staff_plan, cost_plan, ramp_plan ----------
ZN = [('dry', 1300, 3600, 260, 'all'), ('cool_dry', 360, 900, 650, 'all'), ('cold', 200, 420, 930, 'cold_storage'), ('humidity_controlled', 140, 300, 500, 'all')]
ENERGY = 8.50 * 1.1794
FIXED_KW = 20 * 250
zones = []
elec_var = 0.0
for i, (t, a, cap, kwh, sw) in enumerate(ZN, 1):
    power_var = kwh * ENERGY
    power_fix = FIXED_KW * a / 2000
    elec_var += power_var
    zones.append(dict(zone_id=f"Z{i:02d}", storage_type=t, capacity_units=cap, area_sqft=a, monthly_cost=d2(30 * a + power_var + power_fix), applies_to_switch=sw))
D['warehouse_zones'] = zones
ELEC_VAR = d2(elec_var)
ELEC_FIX = d2(FIXED_KW)

DO = [
    ('own', 'Electric three-wheeler loader (500 kg)', 14500, 1.60, 0, 500, 1),
    ('own', 'CNG mini truck (900 kg)', 23000, 5.80, 0, 900, 1),
    ('own', 'Pickup truck (1200 kg)', 29500, 7.20, 0, 1200, 1),
    ('third_party', 'Third-party tempo trip, per order', 0, 0, 125, 750, 0),
    ('third_party', 'Third-party e-loader trip, per order', 0, 0, 85, 400, 0),
    ('third_party', 'Third-party mini truck trip, per order', 0, 0, 160, 1000, 0),
    ('hybrid', 'Own e-loader plus third-party overflow', 14500, 1.60, 95, 900, 1),
    ('hybrid', 'Own CNG mini truck plus third-party peak overflow', 23000, 5.80, 110, 1500, 1),
]
D['delivery_options'] = [dict(option_id=f"DL{i:03d}", mode=m, vehicle_type=v, fixed_cost_month=d2(f), cost_per_km=d2(k), per_order_fee=d2(fee), capacity_kg=c, needs_driver=nd) for i, (m, v, f, k, fee, c, nd) in enumerate(DO, 1)]

# Lean, realistic staffing aligned with order volume; driver tagged 'own_or_hybrid'
SP = [
    ('manager', 1, 32000, dt.date(2027, 4, 1), 'all'),
    ('office', 1, 25000, dt.date(2027, 4, 1), 'all'),
    ('packer', 1, 21000, dt.date(2027, 4, 1), 'all'),
    ('driver', 1, 23000, dt.date(2027, 4, 1), 'own_or_hybrid'),
    ('packer', 1, 21500, dt.date(2027, 8, 1), 'all'),
    ('packer', 1, 21500, dt.date(2027, 12, 1), 'all'),
]
D['staff_plan'] = [dict(staff_plan_id=f"SP{i:03d}", role=r, headcount=h, monthly_salary=d2(s), start_month=m, applies_to_switch=sw) for i, (r, h, s, m, sw) in enumerate(SP, 1)]

# Lean cost_plan with switch tags and realistic opening stock (~21 days M1/M2 stock = 180,000)
CP = [
    ('Rent', 'monthly', 60000, 'fixed', 'all'),
    ('Security deposit (3 months of rent)', 'one_time', 180000, 'fixed', 'all'),
    ('Electricity fixed demand charge (20 kVA)', 'monthly', ELEC_FIX, 'fixed', 'all'),
    ('Electricity energy and PPAC charge', 'monthly', ELEC_VAR, 'variable', 'all'),
    ('Racking and shelving', 'one_time', 180000, 'fixed', 'all'),
    ('Cold-storage equipment (walk-in cold room)', 'one_time', 350000, 'fixed', 'cold_storage'),
    ('Humidity control and dehumidifiers', 'one_time', 65000, 'fixed', 'all'),
    ('Own vehicles, down payment and registration', 'one_time', 160000, 'fixed', 'own_or_hybrid'),
    ('FSSAI, trade licence and fire NOC', 'one_time', 30000, 'fixed', 'all'),
    ('Opening stock (21-day launch buffer)', 'one_time', 180000, 'fixed', 'all'),
    ('Packaging materials', 'monthly', 6500, 'variable', 'all'),
    ('Software and billing', 'monthly', 3000, 'fixed', 'all'),
    ('Accountant retainer', 'monthly', 5000, 'fixed', 'all'),
    ('Stock insurance', 'monthly', 3000, 'fixed', 'all'),
    ('Vehicle insurance', 'monthly', 2500, 'fixed', 'own_or_hybrid'),
    ('Internet and phone', 'monthly', 1800, 'fixed', 'all'),
    ('Maintenance and repairs', 'monthly', 4000, 'variable', 'all'),
    ('Onboarding offers for new kiranas', 'monthly', 12000, 'variable', 'all'),
    ('Marketing and field visits', 'monthly', 8000, 'variable', 'all'),
    ('Security and CCTV service', 'monthly', 6000, 'fixed', 'all'),
    ('Pest control', 'monthly', 2000, 'fixed', 'all'),
    ('Cold-chain monitoring and AMC', 'monthly', 2500, 'fixed', 'cold_storage'),
]
D['cost_plan'] = [dict(cost_id=f"C{i:03d}", cost_item=n, cost_type=t, amount=d2(a), fixed_or_variable=f, start_month=OPENING, applies_to_switch=sw) for i, (n, t, a, f, sw) in enumerate(CP, 1)]

KA = [22, 36, 50, 64, 76, 86, 94, 100, 104, 107, 109, 110]
SW = [22.0, 25.0, 28.0, 31.0, 34.0, 36.5, 38.5, 40.0, 41.0, 41.5, 42.0, 42.0]
D['ramp_plan'] = [dict(month_no=i + 1, kiranas_active=min(KA[i], KIRANA_COUNT), share_of_wallet=d2(SW[i])) for i in range(12)]

# ---------- 9. assumptions (complete, payment sums to 100%, A018-A020 aligned with baskets) ----------
U_E = 'https://www.etvbharat.com/en/state/delhi-power-bills-set-to-rise-as-derc-approves-up-to-18-percent-ppac-hike-enn26061302677'
U_W = 'https://cleartax.in/s/minimum-wages-in-delhi'
J = 'judgment'; F = 'field'; B_ = 'benchmark'
A = []
def a(cat, name, unit, lo, ex, hi, tag, note, sw=None):
    A.append((cat, name, unit, lo, ex, hi, tag, note, sw))

# Demand (A009-A021) - A018-A020 total monthly spend aligned so ~35-40% wallet ≈ basket monthly spend
a('demand', 'Week 1 demand index (days 1 to 7)', 'index', 0.95, 1.00, 1.08, F, 'Survey: normal first week is average.')
a('demand', 'Week 2 demand index', 'index', 1.05, 1.15, 1.25, F, 'Survey: weeks 2 and 3 are strongest.')
a('demand', 'Week 3 demand index', 'index', 1.03, 1.12, 1.22, F, 'Survey: weeks 2 and 3 are strongest.')
a('demand', 'Week 4 demand index', 'index', 0.90, 0.96, 1.02, F, 'Survey: weeks 4 and 5 slightly lower.')
a('demand', 'Week 5 demand index', 'index', 0.85, 0.92, 1.00, F, 'Survey: weeks 4 and 5 slightly lower.')
a('demand', 'First-weekend demand uplift', 'index', 1.05, 1.10, 1.20, F, 'Survey: first weekend always rises.')
a('demand', 'Festival-week demand uplift', 'index', 1.15, 1.30, 1.50, F, 'Survey: festival weeks spike.')
a('demand', 'Salary-day uplift in days 1 to 7 (to be tested)', 'percent', -2, 0, 6, J, 'Not confirmed in field; kept near zero.')
a('demand', 'Orders per kirana per month', 'orders', 0.75, 1.15, 2.00, J, 'Derived from 15 to 40 day reorder cycle (30 / cycle).')
a('demand', 'Monthly purchase potential, small kirana (all suppliers)', 'INR', 28000, 40000, 58000, J, 'Aligned with basket_templates (~14k/mo at 42% share across ~2.5 suppliers).')
a('demand', 'Monthly purchase potential, medium kirana (all suppliers)', 'INR', 72000, 105000, 145000, J, 'Aligned with basket_templates (~42k/mo at 42% share across ~2.5 suppliers).')
a('demand', 'Monthly purchase potential, large kirana (all suppliers)', 'INR', 155000, 225000, 310000, J, 'Aligned with basket_templates (~90k/mo at 42% share across ~2.5 suppliers).')
a('demand', 'Kirana density in catchment', 'stores per sq km', 1.5, 6.1, 9.0, J, 'Low = 30+ seen / 19.6 sq km; expected = 120 / 19.6 sq km.')

# Recovery (A022-A029)
a('recovery', 'Priority delivery: cost per use', 'INR', 60, 95, 150, J, 'Extra trip or reshuffle cost.')
a('recovery', 'Priority delivery: retention effect', 'percentage points', 8, 15, 22, J, 'Retention uplift after 2 bad orders.')
a('recovery', 'Discount on next order: discount size', 'percent', 3, 5, 8, J, 'Policy choice.')
a('recovery', 'Discount on next order: retention effect', 'percentage points', 6, 12, 18, J, 'Retention uplift after 2 bad orders.')
a('recovery', 'Free item: cost per use', 'INR', 40, 80, 130, J, 'Low-cost item given free.')
a('recovery', 'Free item: retention effect', 'percentage points', 5, 10, 16, J, 'Retention uplift after 2 bad orders.')
a('recovery', 'Bad orders in a row that trigger recovery', 'count', 2, 2, 2, F, 'Recovery trigger definition: two bad orders in a row.')
a('recovery', 'Quiet kirana: multiple of usual reorder cycle', 'times', 2, 2, 2, F, 'Agreed definition: no order within 2x usual cycle.')

# Acquisition & Ramp (A030-A037)
a('acquisition', 'Acquisition cost per kirana: field visit', 'INR', 500, 900, 1500, J, 'Salesperson time and travel.')
a('acquisition', 'Acquisition cost per kirana: referral', 'INR', 250, 500, 900, J, 'Referral reward.')
a('acquisition', 'Acquisition cost per kirana: trial-order offer', 'INR', 600, 1100, 1800, J, 'First-order discount and delivery.')
a('acquisition', 'Acquisition cost per kirana: phone and WhatsApp outreach', 'INR', 300, 700, 1200, J, 'Staff time and offers.')
a('acquisition', '12-month kirana retention rate', 'percent', 60, 75, 88, J, 'Pre-launch planning rate.')
a('acquisition', 'Churn after two bad orders in a row, no recovery', 'percent', 12, 22, 35, J, 'Survey: late delivery often makes kiranas switch.')
a('acquisition', 'Kiranas who commit to a trial order when asked', 'percent', 15, 25, 40, J, 'Replace with real trial commitments.')
a('acquisition', 'Months to win half of target kiranas', 'months', 4, 6, 8, J, 'Matches ramp_plan (60 active by M6).')

# Holding & Inventory (A038-A048)
a('holding', 'Holding cost rate per month (storage, handling, money tied up)', 'percent of stock value', 1.0, 1.8, 2.8, J, 'Monthly inventory carry rate.')
a('holding', 'Cost of capital', 'percent per year', 10, 12, 16, J, 'Owner funding or loan rate.')
a('holding', 'Handling cost per unit packed', 'INR', 0.60, 1.10, 1.80, J, 'Packing and loading effort.')
a('holding', 'Days of stock held: dry goods', 'days', 10, 16, 25, J, 'Linked to reorder cycle and supplier lead time.')
a('holding', 'Days of stock held: cool-dry goods', 'days', 6, 9, 14, J, 'Shorter because of shelf life.')
a('holding', 'Days of stock held: cold-chain goods', 'days', 3, 5, 8, J, 'Cold room is small.')
a('holding', 'Days of stock held: fresh produce', 'days', 1, 2, 3, J, 'Short shelf life.')
a('holding', 'Demand variation (weekly coefficient of variation)', 'ratio', 0.15, 0.25, 0.40, J, 'Used for safety stock.')
a('holding', 'Target service level', 'percent', 90, 95, 98, J, 'Share of order lines filled.')
a('holding', 'Safety stock', 'days of sales', 2, 4, 7, J, 'Follows demand variation and lead time.')
a('holding', 'Opening stock', 'days of expected sales', 15, 21, 30, J, 'Aligned with C011 launch buffer (INR 180,000).')

# Spoilage & Slow stock (A049-A056)
a('spoilage', 'Spoilage: fresh produce', 'percent of purchased', 4, 7, 13, J, 'Pre-launch estimate.')
a('spoilage', 'Spoilage: dairy and cold chain', 'percent of purchased', 1, 2.0, 4.5, J, 'Pre-launch estimate.')
a('spoilage', 'Spoilage: bread and bakery', 'percent of purchased', 2.5, 5, 9, J, 'Pre-launch estimate.')
a('spoilage', 'Expiry loss: packaged dry goods', 'percent of purchased', 0.2, 0.5, 1.0, J, 'Pre-launch estimate.')
a('spoilage', 'Slow-stock share of inventory value', 'percent', 5, 9, 16, J, 'Pre-launch estimate.')
a('spoilage', 'Days without a sale before stock counts as slow', 'days', 30, 45, 60, J, 'Definition.')
a('spoilage', 'Clearance discount on slow stock', 'percent', 10, 20, 35, J, 'Policy choice.')
a('spoilage', 'Credit received when stock goes back to a supplier', 'percent of value', 60, 80, 100, J, 'Depends on supplier accepts_returns.')

# Cancellation & Delivery SLAs (A057-A065)
a('cancellation', 'Cancellation rate: stockout', 'percent of orders', 1.5, 3.0, 6.0, J, 'Survey: current suppliers out 40-60% of the time.')
a('cancellation', 'Cancellation rate: late delivery', 'percent of orders', 1.0, 2.5, 5.0, J, 'Survey: late delivery often causes cancellation.')
a('cancellation', 'Cancellation rate: price', 'percent of orders', 0.5, 1.2, 2.5, J, 'Judgment.')
a('cancellation', 'Cancellation rate: customer change', 'percent of orders', 0.8, 1.5, 3.0, J, 'Judgment.')
a('cancellation', 'Reorder drop after a late delivery', 'percent', 8, 15, 25, J, 'Survey: late delivery makes kiranas buy elsewhere.')
a('cancellation', 'Products out of stock at current supplier', 'percent of time', 40, 50, 60, F, 'Survey field pattern.')
a('cancellation', 'Preferred delivery window start', 'minute of day', 690, 690, 690, F, 'Survey: 11:30 am (minute 690).')
a('cancellation', 'Preferred delivery window end', 'minute of day', 900, 900, 900, F, 'Survey: 3:00 pm (minute 900).')
a('cancellation', 'Late delivery: minutes after the slot', 'minutes', 15, 30, 45, J, 'Definition of late delivery.')

# Damage & Near-expiry (A066-A073)
a('damage', 'Damaged items rate', 'percent of units delivered', 0.3, 0.8, 1.8, J, 'Pre-launch estimate.')
a('damage', 'Wrong-item rate', 'percent of units delivered', 0.2, 0.4, 1.0, J, 'Pre-launch estimate.')
a('damage', 'Share of damage loss borne by us', 'percent', 30, 45, 60, J, 'Damaged goods largely go back to suppliers.')
a('damage', 'Share of damage loss recovered from supplier', 'percent', 40, 55, 70, J, 'Depends on supplier return terms.')
a('damage', 'Share of wrong-item cost borne by us', 'percent', 70, 85, 100, J, 'Picking error.')
a('near_expiry', 'Near-expiry returns we accept', 'percent of requests', 20, 40, 60, J, 'Policy choice.')
a('near_expiry', 'Window before expiry in which returns are accepted', 'days', 15, 30, 45, J, 'Policy choice.')
a('near_expiry', 'Share of near-expiry loss borne by us', 'percent', 40, 60, 80, J, 'Policy choice.')

# Payment & Credit (A074-A088) - A084-A087 sum to EXACTLY 100% expected!
a('payment', 'Bad-debt rate: cash on delivery', 'percent of sales', 0.05, 0.20, 0.50, J, 'Projected credit/payment risk.')
a('payment', 'Bad-debt rate: advance payment', 'percent of sales', 0.0, 0.05, 0.15, J, 'Projected credit/payment risk.')
a('payment', 'Bad-debt rate: 15-day credit', 'percent of sales', 0.6, 1.5, 3.0, J, 'Projected credit/payment risk (S1_Q08 / S3_Q04).')
a('payment', 'Bad-debt rate: 30-day credit', 'percent of sales', 1.5, 3.5, 6.5, J, 'Projected credit/payment risk (S1_Q08 / S3_Q04).')
a('payment', 'Credit limit: small kirana', 'INR', 8000, 15000, 25000, J, 'Planned credit limit by shop size.')
a('payment', 'Credit limit: medium kirana', 'INR', 25000, 45000, 70000, J, 'Planned credit limit by shop size.')
a('payment', 'Credit limit: large kirana', 'INR', 70000, 120000, 180000, J, 'Planned credit limit by shop size.')
a('payment', 'Expected days to clear dues under 15-day terms (pre-launch)', 'days', 17, 22, 32, J, 'Projected ageing benchmark (no live dues yet).')
a('payment', 'Expected days to clear dues under 30-day terms (pre-launch)', 'days', 32, 42, 60, J, 'Projected ageing benchmark (no live dues yet).')
a('payment', 'Expected share of credit dues over 30 days overdue (pre-launch)', 'percent', 4, 8, 16, J, 'Projected ageing risk benchmark.')
a('payment', 'Share of kiranas choosing cash on delivery', 'percent', 30, 40, 50, J, 'Aligned with kiranas.csv (~40% cash; sums to 100%).')
a('payment', 'Share of kiranas choosing advance or UPI payment', 'percent', 5, 10, 15, J, 'Aligned with kiranas.csv (~10% UPI; sums to 100%).')
a('payment', 'Share of kiranas choosing 15-day credit', 'percent', 20, 30, 35, J, 'Aligned with kiranas.csv (sums to 100%).')
a('payment', 'Share of kiranas choosing 30-day credit', 'percent', 15, 20, 30, J, 'Aligned with kiranas.csv (sums to 100%).')
a('payment', 'Price premium kiranas accept for longer credit', 'percent', 0, 1.0, 2.0, J, 'Credit pricing sensitivity.')

# People & Delivery (A089-A096)
a('people', 'Orders packed per packer per day', 'orders', 20, 30, 42, J, 'Packing productivity.')
a('people', 'Deliveries per driver per day', 'deliveries', 8, 12, 16, J, 'Route productivity.')
a('people', 'Extra employer cost on salaries (PF, ESI, bonus)', 'percent', 12, 17, 22, J, 'Verify with accountant.')
a('people', 'Orders per delivery trip', 'orders', 4, 7, 10, J, 'Used in delivery cost per order & trip math.')
a('people', 'Expected next minimum wage revision', 'percent', 0, 3, 6, J, 'Delhi Apr/Oct revision.')
a('delivery', 'Average km per delivery stop, cluster A', 'km', 1.4, 2.0, 3.0, J, 'Round trip.')
a('delivery', 'Average km per delivery stop, cluster B', 'km', 2.8, 3.6, 4.8, J, 'Round trip.')
a('delivery', 'Average km per delivery stop, cluster C', 'km', 4.2, 5.4, 7.0, J, 'Round trip.')

# Tax & GST Policy (A097-A099)
a('tax', 'Income-tax rate on profit, partnership firm or LLP', 'percent', 20, 30, 30, J, 'Confirm business form with accountant.')
a('tax', 'Health and education cess on income tax', 'percent', 4, 4, 4, J, 'Statutory cess.')
a('tax', 'GST pricing rule (0 = skipped per owner rule for small/veg suppliers)', 'flag', 0, 0, 0, F, 'Owner rule: skip GST rules; pure price-to-price comparisons.')

# Pricing & Discounts (A100-A106)
a('pricing', 'Bulk discount tier 1: order value from', 'INR', 10000, 10000, 10000, J, 'Policy tier 1.')
a('pricing', 'Bulk discount tier 1: discount', 'percent', 0.5, 0.8, 1.2, J, 'Modest tier 1 bulk discount.')
a('pricing', 'Bulk discount tier 2: order value from', 'INR', 25000, 25000, 25000, J, 'Policy tier 2.')
a('pricing', 'Bulk discount tier 2: discount', 'percent', 0.8, 1.5, 2.0, J, 'Modest tier 2 bulk discount.')
a('pricing', 'Bulk discount tier 3: order value from', 'INR', 50000, 50000, 50000, J, 'Policy tier 3.')
a('pricing', 'Bulk discount tier 3: discount', 'percent', 1.2, 2.0, 2.8, J, 'Modest tier 3 bulk discount.')
a('pricing', 'Monthly-commitment discount we offer', 'percent', 0.5, 0.8, 1.5, J, 'Loyalty commitment discount.')

# Go Criteria, Shock, Switches, Benchmarks (A107-A127)
a('go_criteria', 'Go criterion 1: break-even orders per day / catchment orders per day max', 'ratio', 1, 1, 1, F, 'Agreed terms.')
a('go_criteria', 'Go criterion 2: starting money earned back within', 'months', 24, 24, 24, F, 'Agreed terms.')
a('go_criteria', 'Go criterion 3: months of 12 with rent and salaries paid in full', 'months', 12, 12, 12, F, 'Agreed terms.')
a('go_criteria', 'Go criterion 4: resilience score at least', 'score out of 100', 60, 60, 60, F, 'Agreed terms.')
a('shock', 'Worst case: sales below plan', 'percent', 30, 30, 30, F, 'Shock simulation worst-case drop.')
a('shock', 'Worst case: duration', 'months', 3, 3, 3, F, 'Shock simulation worst-case duration.')
a('switch', 'Switch: fresh produce (0 packaged only, 1 include fresh)', 'flag', 0, 1, 1, J, 'Assortment fresh_produce switch.', 'fresh_produce')
a('switch', 'Switch: delivery mode (1 own, 2 third party, 3 hybrid)', 'code', 1, 2, 3, J, 'Logistics delivery_mode switch.', 'delivery_mode')
a('switch', 'Switch: payment terms (1 COD, 2 advance, 3 credit 15 day, 4 credit 30 day)', 'code', 1, 3, 4, J, 'Working-capital payment_terms switch.', 'payment_terms')
a('benchmark', 'Delhi commercial energy charge, load above 3 kVA', 'INR per kVAh', 8.5, 8.5, 8.5, B_, 'Delhi commercial tariff. ' + U_E)
a('benchmark', 'Delhi commercial fixed charge', 'INR per kVA per month', 250, 250, 250, B_, 'Delhi commercial fixed charge. ' + U_E)
a('benchmark', 'PPAC surcharge approved for BRPL (June 2026)', 'percent', 10, 17.94, 17.94, B_, 'DERC BRPL PPAC. ' + U_E)
a('benchmark', 'Sanctioned electrical load for the warehouse', 'kVA', 15, 20, 30, J, 'Sized for lighting, cold room and 2 ACs.')
a('benchmark', 'Delhi minimum wage, unskilled', 'INR per month', 18456, 18456, 18456, B_, 'Apr 2025 Delhi notification. ' + U_W)
a('benchmark', 'Delhi minimum wage, semi-skilled', 'INR per month', 20371, 20371, 20371, B_, 'Apr 2025 Delhi notification. ' + U_W)
a('benchmark', 'Delhi minimum wage, skilled', 'INR per month', 22411, 22411, 22411, B_, 'Apr 2025 Delhi notification. ' + U_W)
a('benchmark', 'Delhi minimum wage, clerical graduate and above', 'INR per month', 24356, 24356, 24356, B_, 'Apr 2025 Delhi notification. ' + U_W)
a('benchmark', 'Rent per sq ft per month', 'INR', 27.5, 30, 33, F, 'Owner estimate 60,000 for 2,000 sq ft.')

# Additional cost, staff, delivery, and capex assumption ranges so ALL planning numbers appear in `assumptions`
a('cost_plan', 'Monthly fixed warehouse opex (excl rent, electricity, cold AMC, vehicle ins)', 'INR per month', 18000, 22800, 30000, J, 'Software, accountant, stock ins, internet, security, pest.')
a('cost_plan', 'Monthly variable opex (excl electricity)', 'INR per month', 22000, 30500, 42000, J, 'Packaging, maintenance, onboarding offers, marketing.')
a('cost_plan', 'One-time capex (racking, humidity, licences, cold room)', 'INR', 500000, 625000, 800000, J, 'Startup equipment and licensing excl deposit & opening stock.')
a('cost_plan', 'Monthly salary bill range (lean opening staff)', 'INR per month', 78000, 101000, 145000, J, 'Ranges across ramp months and delivery switch.')
a('delivery', 'Own e-loader monthly fixed vehicle cost', 'INR per month', 12000, 14500, 18000, J, 'EMI/lease + upkeep for 500 kg e-loader.')
a('delivery', 'Third-party per-order delivery fee', 'INR per order', 75, 105, 145, J, 'Range across e-loader (85), tempo (125), mini truck (160).')
a('pricing', 'Target wholesale gross margin (blended net price vs best quote)', 'percent', 12.0, 14.5, 17.5, J, 'Aligned with products & quotes tables.')
a('cost_plan', 'Working capital cash buffer at launch (above capex and opening stock)', 'INR', 400000, 550000, 750000, J, 'Day-1 cash reserve to cover early-month rent, salaries and credit gap.')

FIXA = [
    ('Catchment radius', 'km', 2.5, 2.5, 2.5, F, 'Owner field note.'),
    ('Catchment area', 'sq km', 19.6, 19.6, 19.6, F, 'Pi * 2.5^2.'),
    ('Store distance range from the warehouse', 'km', 0.3, 1.4, 2.5, F, 'Owner field note: 0.3 to 2.5 km.'),
    ('Warehouse area', 'sq ft', 2000, 2000, 2000, F, 'Owner estimate.'),
    ('Warehouse rent', 'INR per month', 55000, 60000, 66000, F, 'Owner estimate ~60,000.'),
    ('Reorder cycle', 'days', 15, 26, 40, F, 'Survey: each store reorders when old stock sells.'),
    ('Credit days requested by kiranas', 'days', 7, 20, 40, F, 'Survey: credit days preferred by credit kiranas (pre-launch).'),
    ('Kirana count in the catchment', 'stores', 30, KIRANA_COUNT, 160, J, 'Low = 30+ seen; expected = 120 planned.'),
]
base_a = []
for i, (n, u, l, e, h, t, note) in enumerate(FIXA, 1):
    base_a.append(dict(assumption_id=f"A{i:03d}", category='base', name=n, unit=u, low=l, expected=e, high=h, source_tag=t, source_note=note, switch_name=None))
D['assumptions'] = base_a + [
    dict(assumption_id=f"A{i:03d}", category=c, name=n, unit=u, low=lo, expected=ex, high=hi, source_tag=t, source_note=note[:400], switch_name=sw)
    for i, (c, n, u, lo, ex, hi, t, note, sw) in enumerate(A, len(base_a) + 1)
]

# ---------- 10. shock_library, chains, chain_steps, fixes ----------
SH = [
    ('natural', 'Heavy rain and waterlogging', 10, 25, 50, 1, 'delivery_cost'),
    ('natural', 'Heatwave (spoilage, staff and cold-room strain)', 2, 4, 8, 1, 'sales_pct'),
    ('natural', 'Winter pollution rules on goods vehicles (GRAP stages)', 5, 15, 35, 3, 'delivery_cost'),
    ('delivery', 'Traffic congestion', 5, 12, 25, 2, 'delivery_cost'),
    ('delivery', 'Vehicle breakdown', 3, 8, 20, 1, 'delivery_cost'),
    ('delivery', 'Driver absence', 4, 10, 22, 1, 'delivery_cost'),
    ('delivery', 'Late deliveries (consequence)', 1, 3, 7, 2, 'sales_pct'),
    ('delivery', 'Order cancellations (consequence)', 2, 4, 9, 2, 'sales_pct'),
    ('price', 'Staple price rise (wheat, rice, oil)', 3, 7, 14, 3, 'purchase_price'),
    ('price', 'Fuel price rise', 4, 9, 18, 3, 'delivery_cost'),
    ('price', 'Fresh produce price spike', 10, 25, 50, 1, 'purchase_price'),
    ('credit', 'Late payments by kiranas', 7, 15, 30, 2, 'collection_delay_days'),
    ('credit', 'A large kirana defaults', 0.5, 1.5, 3.5, 3, 'bad_debt_pct'),
    ('credit', 'Slower collections (consequence)', 10, 20, 40, 3, 'collection_delay_days'),
    ('delivery', 'Sales drop (consequence)', 5, 10, 18, 2, 'sales_pct'),
    ('delivery', 'Stockout of fast sellers (consequence)', 2, 5, 10, 1, 'sales_pct'),
    ('price', 'Market sales drop, 30 percent below plan (worst case)', 30, 30, 30, 3, 'sales_pct'),
]
D['shock_library'] = [dict(shock_id=f"SH{i:02d}", family=f, name=n, size_low=d2(lo), size_expected=d2(ex), size_high=d2(hi), duration_months=du, hits=h) for i, (f, n, lo, ex, hi, du, h) in enumerate(SH, 1)]

CH = [
    ('Rain to cash shortfall', [1, 4, 7, 8, 15, 14]),
    ('Winter pollution rules to lost sales', [3, 5, 6, 7, 16, 15]),
    ('Heatwave to spoilage and stockouts', [2, 11, 16, 8, 15]),
    ('Fuel and staple prices to late payments', [10, 9, 15, 12, 14]),
    ('Large kirana default to cash squeeze', [13, 12, 14, 9]),
    ('Driver absence to cancellations', [6, 7, 8, 15, 14]),
    ('Breakdown to lost orders', [5, 7, 8, 15]),
    ('Traffic and fuel to late deliveries', [4, 10, 7, 8, 15, 12]),
    ('Worst case: sales drop with credit stress', [17, 12, 14, 13, 9]),
]
chains = []
steps = []
sn_ = 1
for ci, (nm, seq) in enumerate(CH, 1):
    chains.append(dict(chain_id=f"CH{ci:02d}", chain_name=nm))
    lag = 0
    for oi, sh in enumerate(seq, 1):
        p = round(rr(0.15, 0.35), 2) if oi == 1 else round(rr(0.30, 0.70), 2)
        if oi > 1 and R.random() < 0.5:
            lag = min(3, lag + 1)
        steps.append(dict(step_id=f"ST{sn_:02d}", chain_id=f"CH{ci:02d}", shock_id=f"SH{sh:02d}", step_order=oi, trigger_probability=p, lag_months=lag))
        sn_ += 1
D['chains'] = chains
D['chain_steps'] = steps

def sid_(ch, sh):
    return next(s['step_id'] for s in steps if s['chain_id'] == f"CH{ch:02d}" and s['shock_id'] == f"SH{sh:02d}")

FXL = [
    ('Backup vehicle on standby', (7, 5), 40000, 4500, 'on_time_delivery_pct'),
    ('Third-party delivery standby contract', (1, 4), 0, 5000, 'on_time_delivery_pct'),
    ('Buffer stock for fast sellers', (2, 16), 90000, 3000, 'fill_rate_pct'),
    ('Credit limit cap and weekly dues review', (5, 13), 0, 2500, 'dues_over_30_days_pct'),
    ('Supplier price lock for staples', (4, 9), 0, 2000, 'purchase_cost_vs_plan_pct'),
    ('Backup power for the cold room', (3, 2), 75000, 1500, 'cold_room_temperature_alarms'),
    ('Driver backup pool', (6, 6), 0, 6000, 'on_time_delivery_pct'),
    ('Route rescheduling away from peak traffic', (8, 4), 0, 0, 'on_time_delivery_pct'),
    ('Covered loading bay for rain', (1, 1), 50000, 500, 'orders_packed_per_day'),
    ('Early dues reminders and follow-ups', (4, 14), 0, 3000, 'dues_over_30_days_pct'),
    ('Tighter credit limits and advance on new credit stores', (9, 17), 0, 2500, 'profit_per_order'),
]
fixes = []
for i, (n, (ch, sh), ot, mc, wm) in enumerate(FXL, 1):
    fixes.append(dict(fix_id=f"FX{i:02d}", breaks_step_id=sid_(ch, sh), name=n, one_time_cost=d2(ot), monthly_cost=d2(mc), watch_metric=wm))
D['fixes'] = fixes
D['scenario_runs'] = []
D['scenario_monthly_results'] = []
