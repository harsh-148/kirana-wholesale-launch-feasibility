import datetime as dt
from collections import defaultdict

def run_simulations(D):
    prods = {p['product_id']: p for p in D['products']}
    quotes_by_p = defaultdict(list)
    for q in D['product_supplier_prices']:
        quotes_by_p[q['product_id']].append(q['quote'])

    b_rev = 0.0
    b_cogs = 0.0
    b_fresh_rev = 0.0
    for b in D['basket_templates']:
        p = prods[b['product_id']]
        qty = b['qty_per_order']
        rev_line = p['price'] * qty
        cogs_line = min(quotes_by_p[b['product_id']]) * qty
        b_rev += rev_line
        b_cogs += cogs_line
        if p['is_fresh']:
            b_fresh_rev += rev_line
    base_gm_pct = (b_rev - b_cogs) / b_rev
    fresh_share = b_fresh_rev / b_rev

    # Weighted average supplier credit days (blended across manufacturers/distributors/markets)
    avg_sup_credit_days = sum(s['credit_days'] for s in D['suppliers']) / len(D['suppliers'])

    amap_name = {a['name']: a for a in D['assumptions']}
    amap_id = {a['assumption_id']: a for a in D['assumptions']}

    def aval(name, case='expected'):
        return float(amap_name[name][case])

    aid_small = amap_name['Monthly purchase potential, small kirana (all suppliers)']['assumption_id']
    aid_med = amap_name['Monthly purchase potential, medium kirana (all suppliers)']['assumption_id']
    aid_large = amap_name['Monthly purchase potential, large kirana (all suppliers)']['assumption_id']
    aid_rent = amap_name['Warehouse rent']['assumption_id']
    aid_gm = amap_name['Target wholesale gross margin (blended net price vs best quote)']['assumption_id']
    aid_ramp = amap_name['Months to win half of target kiranas']['assumption_id']

    sz_cnt = defaultdict(int)
    for k in D['kiranas']:
        sz_cnt[k['shop_size_band']] += 1
    tot_k = len(D['kiranas'])

    def weighted_pot(case='expected', flexed=None):
        p_s = float(amap_id[aid_small][case if flexed == aid_small else 'expected'])
        p_m = float(amap_id[aid_med][case if flexed == aid_med else 'expected'])
        p_l = float(amap_id[aid_large][case if flexed == aid_large else 'expected'])
        return (sz_cnt['small'] * p_s + sz_cnt['medium'] * p_m + sz_cnt['large'] * p_l) / tot_k

    avg_orders_per_kirana = sum(30.0 / k['reorder_cycle_days'] for k in D['kiranas']) / tot_k
    cl_cnt = defaultdict(int)
    for k in D['kiranas']:
        cl_cnt[k['route_cluster']] += 1
    avg_km_stop = (
        cl_cnt['A'] * aval('Average km per delivery stop, cluster A') +
        cl_cnt['B'] * aval('Average km per delivery stop, cluster B') +
        cl_cnt['C'] * aval('Average km per delivery stop, cluster C')
    ) / tot_k

    shocks = {s['shock_id']: s for s in D['shock_library']}
    steps_by_chain = defaultdict(list)
    for st in D['chain_steps']:
        steps_by_chain[st['chain_id']].append(st)
    for cid in steps_by_chain:
        steps_by_chain[cid].sort(key=lambda x: x['step_order'])
    fixes = {f['fix_id']: f for f in D['fixes']}

    MONTH_STARTS = [dt.date(2027, m, 1) for m in range(4, 13)] + [dt.date(2028, m, 1) for m in range(1, 4)]

    def simulate(run_id, chain_id=None, fix_id=None, flexed_aid=None, size_case='expected',
                 includes_30pct_drop=0, delivery_mode='third_party', payment_term='credit_15', fresh_yes_no=1,
                 baseline_profit=None):
        flex_case = size_case
        pot_avg = weighted_pot(flex_case, flexed_aid)

        def get_a(name, default_case='expected'):
            row = amap_name[name]
            c = flex_case if flexed_aid == row['assumption_id'] else default_case
            return float(row[c])

        def switch_ok(sw):
            if sw == 'all':
                return True
            if sw == 'own_or_hybrid':
                return delivery_mode in ('own', 'hybrid')
            if sw == 'cold_storage':
                return True
            return True

        cash = get_a('Working capital cash buffer at launch (above capex and opening stock)')
        if fix_id:
            cash -= fixes[fix_id]['one_time_cost']

        pf_mult = 1.0 + get_a('Extra employer cost on salaries (PF, ESI, bonus)') / 100.0
        bad_debt_map = {
            'cod': get_a('Bad-debt rate: cash on delivery') / 100.0,
            'advance': get_a('Bad-debt rate: advance payment') / 100.0,
            'credit_15': get_a('Bad-debt rate: 15-day credit') / 100.0,
            'credit_30': get_a('Bad-debt rate: 30-day credit') / 100.0,
        }
        lag_days_map = {
            'cod': 1.0,
            'advance': 0.0,
            'credit_15': get_a('Expected days to clear dues under 15-day terms (pre-launch)'),
            'credit_30': get_a('Expected days to clear dues under 30-day terms (pre-launch)'),
        }
        term_vol_mult = {'cod': 0.96, 'advance': 0.85, 'credit_15': 1.00, 'credit_30': 1.05}[payment_term]

        sales_drop_m = [0.0] * 12
        deliv_rise_m = [0.0] * 12
        purch_rise_m = [0.0] * 12
        delay_days_m = [0.0] * 12
        bad_debt_add_m = [0.0] * 12

        if chain_id:
            start_m = 4
            broken_order = 999
            if fix_id:
                bk_st = fixes[fix_id]['breaks_step_id']
                for st in steps_by_chain[chain_id]:
                    if st['step_id'] == bk_st:
                        broken_order = st['step_order']
                        break
            for st in steps_by_chain[chain_id]:
                if st['step_order'] >= broken_order:
                    break
                prob = st['trigger_probability']
                sh = shocks[st['shock_id']]
                sz = float(sh[f"size_{size_case}"])
                eff = sz * (1.0 if st['step_order'] == 1 or chain_id == 'CH09' else max(0.45, prob))
                m0 = start_m + st['lag_months'] - 1
                for dm in range(sh['duration_months']):
                    mi = m0 + dm
                    if 0 <= mi < 12:
                        if sh['hits'] == 'sales_pct':
                            sales_drop_m[mi] = min(0.65, sales_drop_m[mi] + eff / 100.0)
                        elif sh['hits'] == 'delivery_cost':
                            deliv_rise_m[mi] += eff / 100.0
                        elif sh['hits'] == 'purchase_price':
                            purch_rise_m[mi] += eff / 100.0
                        elif sh['hits'] == 'collection_delay_days':
                            delay_days_m[mi] += eff
                        elif sh['hits'] == 'bad_debt_pct':
                            bad_debt_add_m[mi] += eff / 100.0

        if includes_30pct_drop:
            for mi in (4, 5, 6):
                sales_drop_m[mi] = max(sales_drop_m[mi], 0.30)

        results = []
        tot_net_profit = 0.0
        paid_months = 0
        prev_ar = 0.0
        prev_ap = 0.0
        fixed_monthly_ref = 0.0

        for mi in range(12):
            m_no = mi + 1
            m_date = MONTH_STARTS[mi]
            rp = D['ramp_plan'][mi]
            active_k = rp['kiranas_active']
            wallet = rp['share_of_wallet'] / 100.0
            if flexed_aid == aid_ramp:
                shift = 1.15 if flex_case == 'low' else 0.85 if flex_case == 'high' else 1.0
                wallet = min(0.50, wallet * shift)

            fresh_mult = 1.0 if fresh_yes_no else (1.0 - fresh_share)
            rev = active_k * pot_avg * wallet * fresh_mult * term_vol_mult * (1.0 - sales_drop_m[mi])
            orders = active_k * avg_orders_per_kirana * term_vol_mult * (1.0 - sales_drop_m[mi])

            disc_drag = 0.011
            spoil_drag = 0.011 if fresh_yes_no else 0.007
            gm_rate = base_gm_pct - disc_drag - spoil_drag - purch_rise_m[mi] * (1.0 - base_gm_pct)
            if flexed_aid == aid_gm:
                gm_rate += (0.030 if flex_case == 'high' else -0.025 if flex_case == 'low' else 0.0)
            gross_profit = rev * gm_rate

            if delivery_mode == 'third_party':
                deliv_var = orders * 95.0
                deliv_fix = 0.0
            elif delivery_mode == 'own':
                deliv_fix = 14500.0
                trips = orders / get_a('Orders per delivery trip')
                deliv_var = trips * (avg_km_stop * 7.0 * 1.60)
            else:
                deliv_fix = 14500.0
                base_cap = 55.0
                overflow = max(0.0, orders - base_cap)
                trips = min(orders, base_cap) / get_a('Orders per delivery trip')
                deliv_var = trips * (avg_km_stop * 7.0 * 1.60) + overflow * 95.0
            deliv_cost = (deliv_fix + deliv_var) * (1.0 + deliv_rise_m[mi])

            staff_cost = sum(s['headcount'] * s['monthly_salary'] for s in D['staff_plan'] if s['start_month'] <= m_date and switch_ok(s['applies_to_switch'])) * pf_mult
            cp_fixed = sum(c['amount'] for c in D['cost_plan'] if c['cost_type'] == 'monthly' and c['fixed_or_variable'] == 'fixed' and switch_ok(c['applies_to_switch']))
            cp_var = sum(c['amount'] for c in D['cost_plan'] if c['cost_type'] == 'monthly' and c['fixed_or_variable'] == 'variable' and switch_ok(c['applies_to_switch']))
            if flexed_aid == aid_rent:
                cp_fixed += get_a('Warehouse rent') - 60000.0
            fix_mo_cost = fixes[fix_id]['monthly_cost'] if fix_id else 0.0
            bad_debt_cost = rev * (bad_debt_map[payment_term] + bad_debt_add_m[mi])

            total_opex = staff_cost + cp_fixed + cp_var + deliv_cost + bad_debt_cost + fix_mo_cost
            net_profit = gross_profit - total_opex
            tot_net_profit += net_profit
            fixed_monthly_ref = cp_fixed + staff_cost + deliv_fix

            eff_lag = min(65.0, lag_days_map[payment_term] + delay_days_m[mi])
            ar_end = rev * (eff_lag / 30.0)
            cogs = rev - gross_profit
            ap_end = cogs * (avg_sup_credit_days / 30.0)

            cash_in = rev + prev_ar - ar_end - bad_debt_cost
            cash_out_cogs = cogs + prev_ap - ap_end
            prev_ar = ar_end
            prev_ap = ap_end

            cash += cash_in - cash_out_cogs - (total_opex - bad_debt_cost)
            rent_sal_paid = int(cash >= 0)
            paid_months += rent_sal_paid

            results.append(dict(
                run_id=run_id,
                month_no=m_no,
                revenue=round(rev, 2),
                gross_profit=round(gross_profit, 2),
                net_profit=round(net_profit, 2),
                cash_balance=round(cash, 2),
                rent_and_salaries_paid=rent_sal_paid
            ))

        s_paid = 50.0 * (paid_months / 12.0)
        ref_prof = baseline_profit if (baseline_profit and baseline_profit > 0) else max(tot_net_profit, 1.0)
        if tot_net_profit <= 0 and baseline_profit and baseline_profit <= 0:
            prof_ratio = max(0.0, min(1.0, 1.0 - abs(tot_net_profit - baseline_profit) / max(abs(baseline_profit), 1.0)))
        else:
            prof_ratio = max(0.0, min(1.0, tot_net_profit / ref_prof)) if tot_net_profit > 0 else 0.0
        s_prof = 30.0 * prof_ratio
        buf_months = max(0.0, min(3.0, cash / max(fixed_monthly_ref, 1.0)))
        s_buf = 20.0 * (buf_months / 3.0)
        res_score = round(s_paid + s_prof + s_buf, 2)

        run_row = dict(
            run_id=run_id,
            chain_id=chain_id,
            fix_id=fix_id,
            flexed_assumption_id=flexed_aid,
            size_case=size_case,
            includes_30pct_drop=includes_30pct_drop,
            delivery_mode=delivery_mode,
            payment_term=payment_term,
            fresh_yes_no=fresh_yes_no,
            resilience_score=res_score
        )
        return run_row, results, tot_net_profit

    runs = []
    mres = []
    rn = 1

    base_profits = {}
    for fresh in (1, 0):
        for dmode in ('third_party', 'own', 'hybrid'):
            for pterm in ('cod', 'advance', 'credit_15', 'credit_30'):
                rid = f"R{rn:03d}"; rn += 1
                rr_, mr_, tp_ = simulate(rid, delivery_mode=dmode, payment_term=pterm, fresh_yes_no=fresh)
                base_profits[(fresh, dmode, pterm)] = tp_
                runs.append(rr_); mres.extend(mr_)

    # Primary recommended launch setting: fresh=1, third_party, cod (best Go-criteria baseline)
    rec_pay = 'cod'
    rec_base_prof = base_profits[(1, 'third_party', rec_pay)]

    worst_cid = None
    worst_prof = 1e18
    for ch in D['chains']:
        cid = ch['chain_id']
        rid = f"R{rn:03d}"; rn += 1
        rr_, mr_, tp_ = simulate(rid, chain_id=cid, size_case='expected',
                                 includes_30pct_drop=int(cid == 'CH09'),
                                 delivery_mode='third_party', payment_term=rec_pay, fresh_yes_no=1,
                                 baseline_profit=rec_base_prof)
        runs.append(rr_); mres.extend(mr_)
        if tp_ < worst_prof:
            worst_prof = tp_
            worst_cid = cid

    rid = f"R{rn:03d}"; rn += 1
    rr_, mr_, _ = simulate(rid, includes_30pct_drop=1, delivery_mode='third_party', payment_term=rec_pay, fresh_yes_no=1, baseline_profit=rec_base_prof)
    runs.append(rr_); mres.extend(mr_)

    for dmode in ('own', 'hybrid'):
        rid = f"R{rn:03d}"; rn += 1
        rr_, mr_, _ = simulate(rid, chain_id=worst_cid, includes_30pct_drop=1, delivery_mode=dmode, payment_term=rec_pay, fresh_yes_no=1, baseline_profit=base_profits[(1, dmode, rec_pay)])
        runs.append(rr_); mres.extend(mr_)
    for pterm in ('credit_15', 'credit_30'):
        rid = f"R{rn:03d}"; rn += 1
        rr_, mr_, _ = simulate(rid, chain_id=worst_cid, includes_30pct_drop=1, delivery_mode='third_party', payment_term=pterm, fresh_yes_no=1, baseline_profit=base_profits[(1, 'third_party', pterm)])
        runs.append(rr_); mres.extend(mr_)
    for scase in ('low', 'high'):
        rid = f"R{rn:03d}"; rn += 1
        rr_, mr_, _ = simulate(rid, chain_id=worst_cid, size_case=scase, includes_30pct_drop=1, delivery_mode='third_party', payment_term=rec_pay, fresh_yes_no=1, baseline_profit=rec_base_prof)
        runs.append(rr_); mres.extend(mr_)

    step_to_chain = {s['step_id']: s['chain_id'] for s in D['chain_steps']}
    for fx in D['fixes']:
        cid = step_to_chain[fx['breaks_step_id']]
        rid = f"R{rn:03d}"; rn += 1
        rr_, mr_, _ = simulate(rid, chain_id=cid, fix_id=fx['fix_id'], includes_30pct_drop=int(cid == 'CH09'),
                               delivery_mode='third_party', payment_term=rec_pay, fresh_yes_no=1,
                               baseline_profit=rec_base_prof)
        runs.append(rr_); mres.extend(mr_)

    for aid in (aid_small, aid_med, aid_large, aid_rent, aid_gm, aid_ramp):
        for scase in ('low', 'high'):
            rid = f"R{rn:03d}"; rn += 1
            rr_, mr_, _ = simulate(rid, flexed_aid=aid, size_case=scase, delivery_mode='third_party', payment_term=rec_pay, fresh_yes_no=1, baseline_profit=rec_base_prof)
            runs.append(rr_); mres.extend(mr_)

    D['scenario_runs'] = runs
    D['scenario_monthly_results'] = mres
    return runs, mres
