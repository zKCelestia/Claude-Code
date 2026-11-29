"""China PPI Nov 2026 prep: map the NBS PMI output-price sub-index to the NBS PPI m/m change.
Usage: python delphi/prep/china_ppi.py <Nov PMI output price index> [<Nov PMI main raw material purchase price index>]
Data, all from NBS English press releases (stats.gov.cn/english/PressRelease):
  PPI m/m from the monthly 'Industrial Producer Price Indexes' tables; PMI sub-indexes from the
  PMI release of 3 Nov 2026 (t20261103_1965735), Table 2 (seasonally adjusted).
"""
import sys
# month: (PMI producer(output) price index, PMI main raw materials purchase price index, NBS PPI m/m %)
D = {
 "2025-11": (48.2, 53.6, 0.1), "2025-12": (48.9, 53.1, 0.2), "2026-01": (50.6, 56.1, 0.4),
 "2026-02": (50.6, 54.8, 0.4), "2026-03": (55.4, 63.9, 1.0), "2026-04": (55.1, 63.7, 1.7),
 "2026-05": (51.9, 60.5, 0.5), "2026-06": (48.2, 54.2, -0.3), "2026-07": (47.8, 53.2, -0.7),
 "2026-08": (50.4, 56.6, 0.4), "2026-09": (54.0, 60.8, 1.2), "2026-10": (51.7, 56.8, 0.7),
}
OCT26_YOY, NOV25_MM = 5.7, 0.1   # NBS Oct 2026 PPI y/y; NBS Nov 2025 PPI m/m

def fit(xs, ys):
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    b = sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / sum((x-mx)**2 for x in xs)
    a = my - b*mx
    res = [y-(a+b*x) for x, y in zip(xs, ys)]
    sd = (sum(r*r for r in res)/(n-2))**0.5
    r2 = 1 - sum(r*r for r in res)/sum((y-my)**2 for y in ys)
    return a, b, sd, r2

def needed_mm(oct_yoy=OCT26_YOY):
    # Nov y/y ~= (1+Oct y/y)*(1+Nov26 m/m)/(1+Nov25 m/m) - 1 ; published >=6.0 needs unrounded >=5.95
    return ((1.0595)*(1+NOV25_MM/100)/(1+oct_yoy/100) - 1)*100

if __name__ == "__main__":
    xs = [v[0] for v in D.values()]; ys = [v[2] for v in D.values()]
    a, b, sd, r2 = fit(xs, ys)
    print(f"fit output-price: PPI m/m = {a:.2f} + {b:.3f} x index ; resid SD {sd:.2f} pp ; R2 {r2:.2f} ; n={len(xs)}")
    xs2 = [v[1] for v in D.values()]; a2, b2, sd2, r22 = fit(xs2, ys)
    print(f"fit raw-material: PPI m/m = {a2:.2f} + {b2:.3f} x index ; resid SD {sd2:.2f} pp ; R2 {r22:.2f}")
    lo, mid, hi = needed_mm(5.75), needed_mm(), needed_mm(5.65)
    print(f"Nov m/m needed for >=6.0% y/y: {mid:.2f}% (range {lo:.2f}-{hi:.2f} given Oct y/y rounding)")
    print(f"output-price index needed (central): {(mid-a)/b:.1f}")
    if len(sys.argv) > 1:
        x = float(sys.argv[1]); p = a + b*x
        print(f"Nov PMI output price {x} -> predicted PPI m/m {p:.2f}% (+/-{sd:.2f}); implied y/y {(1+OCT26_YOY/100)*(1+p/100)/(1+NOV25_MM/100)*100-100:.2f}%")
        from math import erf, sqrt
        z = (p - mid)/sd; print(f"P(m/m >= needed) under normal residuals ~ {0.5*(1+erf(z/sqrt(2))):.0%}")
    if len(sys.argv) > 2:
        x2 = float(sys.argv[2]); p2 = a2 + b2*x2
        print(f"Nov PMI raw-material {x2} -> predicted PPI m/m {p2:.2f}% (+/-{sd2:.2f})")
