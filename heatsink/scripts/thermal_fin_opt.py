from thermal_common import solve

# ---- 风扇 9S1212F401: Pmax=30Pa, Qmax=2.0 m3/min, 线性P-Q近似, n台并联 ----
PMAX, QMAX = 30.0, 2.0 / 60.0   # Pa, m3/s 每台风扇


def fin_stack(gap, t, H, n_fan):
    return solve(gap, t, H, n_fan * QMAX, PMAX, hi=PMAX)


print("75W, 鳍片区 60(X流道) x 84(Y) mm, R_other=0.10 K/W, 进风25C")
print(f"{'风扇':>3} {'H':>4} {'t':>4} {'gap':>4} {'pitch':>5} {'N':>3} {'dP':>5} {'CFM':>5} {'eta':>4} {'dT(K)':>6}")
best = None
for n_fan in (1, 2, 3):
    for H in (0.0155, 0.020, 0.026):
        for t in (0.0002, 0.0003, 0.0004):
            for gmm in (0.8, 1.0, 1.2, 1.5, 2.0, 2.5, 3.0):
                r = fin_stack(gmm / 1000, t, H, n_fan)
                if r is None:
                    continue
                if best is None or r['dT'] < best[0]:
                    best = (r['dT'], n_fan, H, gmm, t, r)
                if (H in (0.0155, 0.026)) and t == 0.0003:
                    print(f"{n_fan:>3} {H*1000:>4.0f} {t*1000:>4.1f} {gmm:>4.1f} {gmm+t*1000:>5.1f} {r['N']:>3} {r['dP']:>5.1f} {r['cfm']:>5.1f} {r['eta']:>4.2f} {r['dT']:>6.1f}")
dT, n, H, g, t, r = best
print(f"\n最优: {n}风扇 H={H*1000:.0f}mm gap={g}mm t={t*1000:.1f}mm -> dT={dT:.1f}K (die~{25+dT:.0f}C), {r['cfm']:.1f}CFM, dP={r['dP']:.1f}Pa, N={r['N']}")
