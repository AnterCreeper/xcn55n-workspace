from thermal_common import CFM_PER_M3S, solve_fixed_N

RPM = {20: 1250, 40: 2350, 60: 3150, 100: 4500}


def solve_duty(L, W, H, N, t, duty):
    r = RPM[duty] / 4500
    result = solve_fixed_N(L, W, H, N, t, 130 / CFM_PER_M3S * r, 120 * r * r)
    return None if result is None else (result['dP'], result['cfm'], result['dT'])


print("60(气流)x80(串宽)x22高, 63齿, 75W, 9RA P4G")
print(f"{'t':>4} {'gap':>5} {'pitch':>5} | {'20%(15dB)':>9} {'40%(24dB)':>9} {'60%(32dB)':>9} {'100%':>8}")
for t in (0.0002, 0.0003):
    W, N = 0.080, 63
    row = []
    for d in (20, 40, 60, 100):
        r = solve_duty(0.060, W, 0.022, N, t, d)
        row.append(f"{r[2]:8.1f}K" if r else "     X  ")
    print(f"{t*1000:>4.1f} {(W/N-t)*1000:>5.2f} {W/N*1000:>5.2f} | " + " ".join(row))
