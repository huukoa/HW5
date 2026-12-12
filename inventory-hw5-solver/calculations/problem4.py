import math


def solve_po2(nodes, base_weeks, weeks_per_year):
    """Choose a PO2 interval for each node using its supplied echelon holding cost.

    The caller supplies incremental echelon holding cost for retailer nodes and
    the warehouse holding cost for the central node.
    """
    base, year = float(base_weeks), float(weeks_per_year)
    if not math.isfinite(base) or base <= 0 or not math.isfinite(year) or year <= 0:
        raise ValueError('Base planning period and weeks per year must be positive and finite.')
    out = []
    for n in nodes:
        D, A, Dv, rate = (float(n[k]) for k in ('D', 'A', 'Dv', 'rate'))
        if not all(math.isfinite(x) for x in (D, A, Dv, rate)) or min(D, A, Dv, rate) <= 0:
            raise ValueError(f"{n.get('name', 'Node')}: demand, order cost, unit value and holding rate must be positive and finite.")
        h = float(n.get('holding_cost', rate * Dv))
        purchase_value = float(n.get('purchase_value', Dv))
        if not math.isfinite(h) or h <= 0 or not math.isfinite(purchase_value) or purchase_value < 0:
            raise ValueError(f"{n.get('name', 'Node')}: echelon holding cost must be positive and finite.")
        g = 0.5 * h * D
        Tstar = math.sqrt(A / g) * year
        kstar = math.log2(Tstar / base)
        k0 = max(0, math.floor(kstar))
        exponents = sorted(set((k0, k0 + 1)))
        def annual(t):
            years = t / year
            return A / years + g * years + purchase_value * D
        candidates = [{'Exponent k': e, 'Interval (weeks)': base * (2 ** e),
                       'Annual cost ($/year)': annual(base * (2 ** e))} for e in exponents]
        best = min(candidates, key=lambda x: x['Annual cost ($/year)'])
        T, k = best['Interval (weeks)'], best['Exponent k']
        years = T / year
        order = A / years
        holding = g * years
        purchase = purchase_value * D
        out.append({'Node': n['name'], 'Annual demand': D, 'Order cost ($)': A,
                    'Unit value Dv ($)': Dv, 'Purchase unit value ($)': purchase_value, 'Holding rate': rate,
                    'Holding cost h ($/unit/year)': h, 'g = hD/2': g,
                    'EOQ interval T* (weeks)': Tstar, 'PO2 exponent k': k,
                    'Selected PO2 interval (weeks)': T,
                    'PO2 candidates': candidates,
                    'Order quantity (units)': D * years,
                    'Ordering cost ($/year)': order,
                    'Cycle-stock holding ($/year)': holding,
                    'Purchase cost ($/year)': purchase,
                    'Total annual cost ($/year)': order + holding + purchase})
    return out
