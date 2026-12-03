import math

K_AIR, K_CU = 0.027, 390.0
MU, RHO, CP, PR = 1.9e-5, 1.1, 1005.0, 0.71
P_LOAD, R_OTHER = 75.0, 0.10
CFM_PER_M3S = 2118.88


def fan_q(qmax, pmax, dP):
    return max(0.0, qmax * (1 - dP / pmax))


def solve(gap, t, H, qmax, pmax, L=0.060, W=0.084, hi=200.0, N=None):
    if N is None:
        N = int(W / (gap + t))
    A_ch = N * gap * H
    Dh = 2 * gap * H / (gap + H)

    def dp_of_q(q):
        v = q / A_ch
        f = 96.0 / (RHO * v * Dh / MU)
        return f * (L / Dh) * RHO * v**2 / 2 + 1.5 * RHO * v**2 / 2

    lo = 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        q = fan_q(qmax, pmax, mid)
        if q > 0 and dp_of_q(q) > mid:
            lo = mid
        else:
            hi = mid

    dP = (lo + hi) / 2
    q = fan_q(qmax, pmax, dP)
    if q <= 1e-9:
        return None

    v = q / A_ch
    Re = RHO * v * Dh / MU
    Nu = (7.54**3 + (1.86 * (Re * PR * Dh / L) ** (1 / 3)) ** 3) ** (1 / 3)
    h = Nu * K_AIR / Dh
    A = N * 2 * L * H
    m = math.sqrt(2 * h / (K_CU * t))
    eta = math.tanh(m * H) / (m * H)
    R = 1 / (h * A * eta) + 1 / (2 * RHO * q * CP) + R_OTHER
    return dict(N=N, dP=dP, cfm=q * CFM_PER_M3S, R=R, dT=P_LOAD * R, h=h, eta=eta)


def solve_fixed_N(L, W, H, N, t, qmax, pmax):
    gap = W / N - t
    return solve(gap, t, H, qmax, pmax, L=L, W=W, N=N)
