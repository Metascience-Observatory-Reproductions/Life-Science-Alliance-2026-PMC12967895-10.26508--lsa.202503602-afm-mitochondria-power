"""Consistency checks on the Figure 1E / 1G Source Data of PMC12967895 (run: python checks.py).

Checks 1-5 use only the published numbers. Checks 6-8 use NumPy's legacy seed-42 stream, only to
describe cells that replay.py does not claim. Needs numpy and scipy.
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent


def load(name):
    rows = list(csv.DictReader(open(HERE / name, encoding="utf-8")))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0] if k != "sheet_row"}


f12, f14 = load("source_data_fig1_2.csv"), load("source_data_fig1_4.csv")
files = {"F1.2 (Fig 1E)": f12, "F1.4 (Fig 1G)": f14}

print("1. Printed precision: every value has 5 decimals; is the last digit even?")
for fn, d in files.items():
    allv = np.concatenate(list(d.values()))
    steps = np.rint(allv * 1e5).astype(int)
    assert np.abs(steps / 1e5 - allv).max() < 1e-9
    print(f"   {fn}: {int((steps % 2 == 0).sum())} of {steps.size} values are even multiples of 0.00001 "
          f"(odd last digit: {int((steps % 2 == 1).sum())}; about half would be odd for independent 5-decimal values)")

print("\n2. Per-column summaries (n, mean, SD, SD/mean, SEM)")
for fn, d in files.items():
    for k, v in d.items():
        print(f"   {fn} {k:9s} n={v.size} mean={v.mean():.4f} SD={v.std(ddof=1):.4f} "
              f"SD/mean={v.std(ddof=1) / v.mean():.4f} SEM={stats.sem(v):.4f}")

print("\n3. One-way ANOVA across the four columns of each file (the test the legend names)")
for fn, d in files.items():
    F, p = stats.f_oneway(*d.values())
    print(f"   {fn}: F = {F:.1f}, P = {p:.2e}  (exact P values are in Table S2, not part of this repository)")

print("\n4. Repeated values within a column")
for fn, d in files.items():
    for k, v in d.items():
        vals, counts = np.unique(v, return_counts=True)
        for x in vals[counts > 1]:
            rows = [int(i) + 2 for i in np.where(v == x)[0]]
            print(f"   {fn} {k}: {x} appears {int((v == x).sum())} times, sheet rows {rows}")

print("\n5. N/T of Fig 1G divided by N/T of Fig 1E, row by row (Fig 1G N/T / Fig 1E N/T)")
ratio = f14["N/T"] / f12["N/T"]
print("   rows 2-16 :", f"min {ratio[:15].min():.5f}  max {ratio[:15].max():.5f}  (1.235 / 1.326 = {1.235 / 1.326:.5f})")
print("   rows 17-31:", f"min {ratio[15:].min():.5f}  max {ratio[15:].max():.5f}")
print("   ratio per row 17-31:", " ".join(f"{r:.4f}" for r in ratio[15:]))

# --- checks that use the seed-42 stream, to describe what replay.py does not claim ------------
z = np.random.RandomState(42).standard_normal(4000)

print("\n6. Cells next to a reproduced run (not claimed): published minus 2*round(x,5)")
rs = np.random.RandomState(42)
g12 = {k: 2 * np.round(rs.normal(m, 0.1 * m, 30), 5) for k, m in
       (("N/T", 1.326), ("Mal+Glut", 2.451), ("Rot", 0.737), ("CCCP", 0.707))}
g14 = 2 * np.round(np.random.RandomState(42).normal(1.235, 0.1235, 30), 5)
d = {("F1.2", "N/T"): f12["N/T"] - g12["N/T"], ("F1.2", "Mal+Glut"): f12["Mal+Glut"] - g12["Mal+Glut"],
     ("F1.4", "N/T"): f14["N/T"] - g14}
for (fn, k), diff in d.items():
    bad = np.where(np.abs(diff) > 1e-9)[0]
    print(f"   {fn} {k}: {bad.size} of 30 differ; sheet rows {[int(i) + 2 for i in bad]}")
    print("      differences:", " ".join(f"{diff[i]:+.5f}" for i in bad))
bad = np.abs(d[("F1.4", "N/T")][15:]) > 1e-9
print(f"   F1.4 N/T rows 17-31: {int(bad.sum())} of 15 differ, mean |difference| {np.abs(d[('F1.4', 'N/T')][15:]).mean():.5f}; "
      f"relative to the value {np.abs(d[('F1.4', 'N/T')][15:] / f14['N/T'][15:]).mean():.4%}")
print(f"   F1.2 Mal+Glut row 30 equals row 29 in the sheet: {f12['Mal+Glut'][28] == f12['Mal+Glut'][27]} "
      f"(published {f12['Mal+Glut'][28]}); the draw for that row gives {g12['Mal+Glut'][28]:.5f}")

print("\n7. The other three Fig 1G columns against the same stream (Pearson r with 30 consecutive draws)")
for k, off in (("Succ+Rot", 30), ("Anti A", 60), ("ADP", 90)):
    v = f14[k]
    r_at = np.corrcoef(z[off:off + 30], v)[0, 1]
    rs_ = [abs(np.corrcoef(z[o:o + 30], v)[0, 1]) for o in range(0, 3970)]
    best = int(np.argmax(rs_))
    zz = z[off:off + 30]
    best_n = max(int((np.abs(2 * np.round(m * (1 + 0.1 * zz), 5) - v) < 1e-9).sum())
                 for m in np.arange(0.2, 3.0, 0.001))
    x = 1 + 0.1 * zz
    res = v - (x @ v) / (x @ x) * x
    print(f"   {k:9s} stream positions {off}-{off + 29}: r = {r_at:.4f}; best of offsets 0-3969 is {best} "
          f"(|r| = {rs_[best]:.4f}); best recipe 2*round(m*(1+0.1z),5), m in 0.200-2.999: {best_n} of 30 cells equal; "
          f"residual SD {res.std() / v.mean():.2%} of the mean")

print("\n8. Column order vs stream order")
print("   Fig 1E sheet order N/T, Mal+Glut, Rot, CCCP = stream blocks 0, 30, 60, 90 (replay.py).")
print("   Fig 1G sheet order N/T, Succ+Rot, ADP, Anti A; correlations above put Anti A at 60 and ADP at 90.")
