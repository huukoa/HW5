import math
from scipy.stats import norm


def upper_tail(k):
    """Standard-normal upper-tail probability P(Z >= k)."""
    k = float(k)
    if not math.isfinite(k):
        raise ValueError('k must be finite.')
    return float(norm.sf(k))


def inverse_upper_tail(target):
    """Return k satisfying P(Z >= k) = target, as in textbook Eqs. 11.16/11.18."""
    target = float(target)
    if not math.isfinite(target) or not 0 < target < 1:
        raise ValueError('Upper-tail probability must be strictly between zero and one.')
    return float(norm.isf(target))


def solve_serial_reorder_points(mu, sd, LR, LW, vW, vR, r, B2, QR, tanker_batch=15000, truck_capacity=3000):
    """Two-stage serial-system reorder points using normal upper-tail factors.

    Daily demand is stationary normal with independent daily forecast errors.
    Lead times are deterministic; LR starts only after warehouse stock is available.
    QW/QR is the nested batch ratio implied by tanker delivery and truck capacity.
    """
    values = (mu, sd, LR, LW, vW, vR, r, B2, QR, tanker_batch, truck_capacity)
    if not all(math.isfinite(float(x)) for x in values):
        raise ValueError('All inputs must be finite.')
    if mu <= 0 or sd <= 0 or LR < 0 or LW < 0 or vW <= 0 or vR <= vW or r <= 0 or B2 <= 0 or QR <= 0 or tanker_batch <= 0 or truck_capacity <= 0:
        raise ValueError('Require positive demand, SD, values, carrying/shortage costs and quantities; vR must exceed vW; lead times must be nonnegative.')
    ratio = float(tanker_batch) / float(truck_capacity)
    if not math.isclose(ratio, round(ratio), abs_tol=1e-10):
        raise ValueError('Tanker batch must be an integer multiple of truck capacity for this nested policy.')
    n = int(round(ratio))
    D = float(mu) * 365.0
    pR = float(QR) * (float(vR) - float(vW)) * float(r) / (float(B2) * float(vR) * D)
    pW = float(QR) * (float(vR) + (n - 1) * float(vW)) * float(r) / (float(B2) * float(vR) * D)
    if not (0 < pR < 1 and 0 < pW < 1):
        raise ValueError('Normal upper-tail targets must lie strictly between zero and one; check costs and units.')
    kR, kW = inverse_upper_tail(pR), inverse_upper_tail(pW)
    meanR, sdR = float(mu) * LR, float(sd) * math.sqrt(LR)
    meanW, sdW = float(mu) * (LW + LR), float(sd) * math.sqrt(LW + LR)
    sR, sW = meanR + kR * sdR, meanW + kW * sdW
    return {'D': D, 'n': n, 'p_R': pR, 'p_W': pW, 'k_R': kR, 'k_W': kW,
            'mean_R': meanR, 'sd_R': sdR, 'mean_W': meanW, 'sd_W': sdW,
            's_R': sR, 's_W': sW}
