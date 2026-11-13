"""Regenerate the Source Data of Figure 1E and 1G of PMC12967895 from NumPy's legacy seed-42 stream.

Paper: Zorikova E.O., Chourasia S., Rosenhek-Goldian I., Cohen S.R., Nesterov S.V., Gross A.
"Bridging nanomechanics and bioenergetics of single mitochondria by atomic force microscopy".
Life Science Alliance 2026; 9(5): e202503602. https://doi.org/10.26508/lsa.202503602

Source data: LSA-2025-03602_SdataF1.2.xlsx (Figure 1E: N/T, Mal+Glut, Rot, CCCP) and
LSA-2025-03602_SdataF1.4.xlsx (Figure 1G: N/T, Succ+Rot, ADP, Anti A), transcribed to
source_data_fig1_2.csv and source_data_fig1_4.csv (sheet_row = spreadsheet row number).

The recipe (all published values are even multiples of 0.00001, i.e. 2 * round(x, 5)):

    np.random.seed(42)
    x = np.random.normal(m, 0.1 * m, 30)      # one block of 30 per column, in this order
    published = 2 * np.round(x, 5)

with m = 1.326 (N/T), 2.451 (Mal+Glut), 0.737 (Rot), 0.707 (CCCP) for Figure 1E, and
m = 1.235 (N/T) for Figure 1G.

A cell counts as reproduced when the published value equals 2 * round(x, 5) (tolerance 1e-9, far
below the 2e-5 grid). The generated column in compare.csv is the unrounded 2 * x, so the diff
column is the rounding step and is below 1e-5 for every reproduced cell. Cells that do not
reproduce are listed in NOT_REPRODUCED and printed with their difference; the script exits
non-zero if any other cell fails, or if one of the listed cells starts to reproduce or its
difference changes.

Run:  python replay.py      (needs only numpy)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sci = lambda d: "0" if d == 0 else f"{d:.2e}"   # published minus generated
N = 30

# --- the generating recipe ---------------------------------------------------------------
FIG_1E = [("N/T", 1.326), ("Mal+Glut", 2.451), ("Rot", 0.737), ("CCCP", 0.707)]
rs = np.random.RandomState(42)                  # np.random.seed(42)
gen_1e = {name: 2 * rs.normal(m, 0.1 * m, N) for name, m in FIG_1E}     # stream positions 0-119

rs = np.random.RandomState(42)                  # the second file starts from the same seed again
gen_1g_nt = 2 * rs.normal(1.235, 0.1235, N)     # stream positions 0-29

# Source Data cells that do not equal 2 * round(x, 5): (file, column) -> {sheet row: published - generated at 5 d.p.}
NOT_REPRODUCED = {
    ("F1.2", "N/T"): {29: -0.004},
    ("F1.2", "Mal+Glut"): {30: -0.31396, 31: +0.004},
    ("F1.4", "N/T"): {17: 0.00032, 18: -0.00012, 19: 0.00082, 20: 0.00312, 21: 0.00392, 22: -0.0014,
                      24: -0.00358, 25: 0.00378, 26: 0.0005, 27: -0.00314, 28: -0.00166, 29: 0.00416,
                      30: 0.0012, 31: 0.0024},
}

# --- compare with the published Source Data -----------------------------------------------
def load(name):
    rows = list(csv.DictReader(open(HERE / name, encoding="utf-8")))
    return [int(r["sheet_row"]) for r in rows], {k: [r[k] for r in rows] for k in rows[0] if k != "sheet_row"}

rows_2, pub_2 = load("source_data_fig1_2.csv")
rows_4, pub_4 = load("source_data_fig1_4.csv")
assert rows_2 == rows_4 == list(range(2, 2 + N))

columns = [("F1.2", n, pub_2[n], gen_1e[n]) for n, _ in FIG_1E] + [("F1.4", "N/T", pub_4["N/T"], gen_1g_nt)]
out = [{"sheet_row": r} for r in rows_2]
n_ok = n_claimed = 0
problems = []
for file, name, pub, gen in columns:
    ok_col = 0
    for i, row in enumerate(out):
        sheet_row = rows_2[i]
        p, g = float(pub[i]), float(gen[i])
        match = abs(p - 2 * round(g / 2, 5)) < 1e-9
        listed = sheet_row in NOT_REPRODUCED.get((file, name), {})
        if listed:
            expected = NOT_REPRODUCED[(file, name)][sheet_row]
            if match or abs((p - 2 * round(g / 2, 5)) - expected) > 1e-9:
                problems.append(f"{file} {name} row {sheet_row}: listed as not reproduced, but "
                                f"published - 2*round(x,5) = {p - 2 * round(g / 2, 5):+.5f}, expected {expected:+.5f}")
        else:
            n_claimed += 1
            n_ok += match
            ok_col += match
            if not match:
                problems.append(f"{file} {name} row {sheet_row}: published {pub[i]} != generated {2 * round(g / 2, 5)!r}")
        row[f"{file} {name}_published"] = pub[i]
        row[f"{file} {name}_generated"] = repr(g)
        row[f"{file} {name}_diff"] = sci(p - g)
    n_listed = len(NOT_REPRODUCED.get((file, name), {}))
    print(f"{file} {name:9s} {ok_col:2d} of {N - n_listed:2d} claimed cells reproduced"
          + (f"   ({n_listed} cell(s) listed as not reproduced)" if n_listed else ""))

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print("\nCells listed as not reproduced (published value, generated value rounded as printed, difference):")
for (file, name), cells in NOT_REPRODUCED.items():
    pub = {"F1.2": pub_2, "F1.4": pub_4}[file][name]
    gen = next(g for f_, n_, _, g in columns if (f_, n_) == (file, name))
    for r in cells:
        i = r - 2
        print(f"  {file} {name:9s} row {r}: published {pub[i]:>8s}   generated {2 * round(gen[i] / 2, 5):.5f}   "
              f"published - generated {float(pub[i]) - 2 * round(gen[i] / 2, 5):+.5f}")

for p in problems:
    print("PROBLEM:", p)
n_listed_total = sum(len(v) for v in NOT_REPRODUCED.values())
print(f"\n{n_ok} of {n_claimed} claimed cells reproduced ({n_listed_total} further cells in the same columns listed as not reproduced).")
sys.exit(0 if n_ok == n_claimed and not problems else 1)
