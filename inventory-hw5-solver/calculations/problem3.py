import math
from scipy.optimize import brentq
from scipy.stats import norm


def loss(k):
    """Standard-normal expected-shortage loss function."""
    return float(norm.pdf(k) - k * norm.sf(k))


def solve_arborescent(R, J, B3, r, LRE, LW, xhat, sigma, sigma_bar, ips, sigma_j):
    """Solve the lecture's exact arborescent order-up-to rule and allocation rule.

    R and J are integer counts. In the lecture/book notation, sigma is
    sum_j sigma_j, while sigma_bar is sqrt(sum_j sigma_j**2), so that
    sigma_bar**2 is the system variance term used over the warehouse lead time.
    """
    vals = (R, J, B3, r, LRE, LW, xhat, sigma, sigma_bar, sigma_j)
    if not all(math.isfinite(float(v)) for v in vals):
        raise ValueError("All model inputs must be finite.")
    if int(R) != R or R < 1:
        raise ValueError("Review period R must be a positive integer number of periods.")
    if int(J) != J or J < 1:
        raise ValueError("Number of retailers J must be a positive integer.")
    R, J = int(R), int(J)
    if len(ips) != J:
        raise ValueError(f"Expected exactly {J} retailer inventory positions; received {len(ips)}.")
    if not all(math.isfinite(float(ip)) and ip >= 0 for ip in ips):
        raise ValueError("Inventory positions must be finite and nonnegative.")
    if B3 <= 0 or r < 0 or LRE < 0 or LW < 0 or xhat <= 0 or sigma <= 0 or sigma_bar <= 0 or sigma_j <= 0:
        raise ValueError("Require B3, demand and standard deviations to be positive; carrying charge and lead times must be nonnegative.")

    target = B3 / (B3 + r)
    variance_system = sigma_bar ** 2

    def decision_terms(S):
        terms = []
        for i in range(R):
            horizon = LRE + 1 + i
            mean = (LW + horizon) * xhat
            variance = horizon * sigma ** 2 + LW * variance_system
            if variance <= 0:
                raise ValueError("Demand variance over the protection horizon must be positive.")
            sd = math.sqrt(variance)
            k = (S - mean) / sd
            terms.append({"i": i, "horizon": horizon, "mean": mean,
                          "sd": sd, "k": k, "service": float(norm.cdf(k))})
        return terms

    def objective(S):
        return sum(t["service"] for t in decision_terms(S)) / R - target

    scale = math.sqrt((LRE + R) * sigma ** 2 + LW * variance_system)
    center = (LW + LRE + R) * xhat
    lo, hi = center - 2 * scale, center + 2 * scale
    for _ in range(60):
        if objective(lo) <= 0:
            break
        lo -= 2 * (hi - lo)
    for _ in range(60):
        if objective(hi) >= 0:
            break
        hi += 2 * (hi - lo)
    if objective(lo) > 0 or objective(hi) < 0:
        raise RuntimeError("Could not bracket the exact order-up-to solution.")
    S = float(brentq(objective, lo, hi))
    terms = decision_terms(S)

    k_approx = float(norm.ppf(target))
    S_approx = center + k_approx * scale

    # S is the total system-wide quantity to be allocated from the break-bulk
    # warehouse. Retailer inventory positions determine the split, not the total.
    available = max(S, 0.0)
    protection = (LRE + R) * (xhat / J)
    denom = math.sqrt(LRE + R) * sigma_j

    def alloc(c):
        return [max(c * denom + protection - float(ip), 0.0) for ip in ips]

    if available > 0:
        lo_c, hi_c = -1.0, 1.0
        for _ in range(100):
            if sum(alloc(lo_c)) <= available:
                break
            lo_c *= 2.0
        for _ in range(100):
            if sum(alloc(hi_c)) >= available:
                break
            hi_c *= 2.0
        if sum(alloc(lo_c)) > available or sum(alloc(hi_c)) < available:
            raise RuntimeError("Could not bracket the retailer allocation solution.")
        c = float(brentq(lambda z: sum(alloc(z)) - available, lo_c, hi_c))
        zs = alloc(c)
    else:
        c = 0.0
        zs = [0.0] * J

    return {
        "S": S, "S_approx": S_approx, "target": target,
        "decision_terms": terms, "available": available,
        "allocation_index": c,
        "allocation": [
            {"Retailer": i + 1, "Inventory position": float(ips[i]),
             "Allocation Z": zs[i], "Post-allocation IP": float(ips[i]) + zs[i]}
            for i in range(J)
        ]
    }
