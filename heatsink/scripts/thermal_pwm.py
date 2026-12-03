from thermal_common import CFM_PER_M3S, solve

# 9RA1212P4G001: 100%: 4500rpm 130CFM 120Pa; 20%: 1250rpm 36CFM 9.2Pa
# 中间档按 Q∝rpm, P∝rpm^2 插值
RPM = {20: 1250, 40: 2350, 60: 3150, 80: 3900, 100: 4500}
SPL = {20: 15, 40: 24, 60: 32, 80: 40, 100: 47}


def solve_duty(gap, t, H, duty):
    r = RPM[duty] / 4500
    result = solve(gap, t, H, 130 / CFM_PER_M3S * r, 120 * r * r)
    return None if result is None else (result['dP'], result['cfm'], result['dT'])


print("9RA1212P4G001 x1, 75W, 鳍片 60x84 t=0.3mm")
print(f"{'H':>4} {'gap':>4} | " + " ".join(f"PWM{d}%({SPL[d]}dB)" for d in (20, 40, 60, 100)))
for H in (0.016, 0.026):
    for gmm in (1.2, 1.5, 2.0, 2.5, 3.0):
        row = []
        for d in (20, 40, 60, 100):
            r = solve_duty(gmm / 1000, 0.0003, H, d)
            row.append(f" {r[2]:5.1f}K" if r else "  不转 ")
        print(f"{H*1000:>4.0f} {gmm:>4.1f} | " + " ".join(row))

print("\n=== 定速候选 (n=1, 75W, t=0.3, pitch1.8/gap1.5) ===")
FANS = {
    "9S1212L401 (1500rpm/17dB)": (48.1, 14.9),
    "9S1212M401 (1850rpm/24dB)": (58.6, 22.7),
    "9RA1212M4001 (2200rpm/28dB)": (63.5, 29.0),
    "9S1212F401 (2200rpm/30dB)": (70.6, 30.0),
    "9RA1212F4001 (2700rpm/35dB)": (77.6, 43.0),
    "9S1212H401 (2700rpm/36dB)": (86.5, 45.2),
}


def solve_fan(gap, t, H, qmax_cfm, pmax):
    return solve(gap, t, H, qmax_cfm / CFM_PER_M3S, pmax)


for name, (cfm, pa) in FANS.items():
    dt16 = solve_fan(0.0015, 0.0003, 0.016, cfm, pa)['dT']
    dt26 = solve_fan(0.0015, 0.0003, 0.026, cfm, pa)['dT']
    print(f"{name:32s} H16 {dt16:5.1f}K -> {25+dt16:4.0f}C | H26 {dt26:5.1f}K -> {25+dt26:4.0f}C")
