# Reproducing data in "Bridging nanomechanics and bioenergetics of single mitochondria by atomic force microscopy" with a random number generator

**Summary**

- 133 cells of the Source Data behind Figure 1E and Figure 1G (per-mitochondrion "integrated PSD (0-20 Hz)") are reproduced exactly: 117 of 120 cells of Figure 1E (N/T, Mal+Glut, Rot, CCCP) and 16 of 30 N/T cells of Figure 1G.
- Recipe: NumPy's legacy generator with seed 42, `np.random.normal(m, 0.1*m, 30)` once per column in sheet order, then `2 * round(x, 5)`. The means are m = 1.326, 2.451, 0.737 and 0.707; every column has a standard deviation of 10 % of its mean.
- The paper presents these values as measurements: "each point represent data for a single mitochondrion", n = 30 per condition. It does not mention simulation, random numbers or a seed.
- Every one of the 240 published values in the two sheets is an even multiple of 0.00001, which the recipe explains (the factor 2 after rounding to 5 decimals).
- Not reproduced: 3 cells of Figure 1E, 14 further N/T cells of Figure 1G (these differ from the recipe by less than 0.005) and the other three Figure 1G columns, which follow the same stream only approximately.

## Paper

Ekaterina O. Zorikova, Sabita Chourasia, Irit Rosenhek-Goldian, Sidney R. Cohen, Semen V. Nesterov, Atan Gross. "Bridging nanomechanics and bioenergetics of single mitochondria by atomic force microscopy". *Life Science Alliance* 2026, 9(5): e202503602. DOI: [10.26508/lsa.202503602](https://doi.org/10.26508/lsa.202503602). Europe PMC: [PMC12967895](https://europepmc.org/article/PMC/PMC12967895).

## Dataset

Source Data for Figure 1 (`LSA-2025-03602_SdataF1.2.xlsx` and `..._SdataF1.4.xlsx`, one sheet each, 30 rows x 4 columns). The Figure 1 legend says of panels E and G: "(each point represent data for a single mitochondrion)" and "Panels (E, G): per-mitochondrion scatter; n = 30 mitochondria per condition (three biological replicates)." It ends: "Source Data: per-mitochondrion values underlying all plots are provided in the accompanying Source Data file." The Methods (Fluctuation time series and PSD) state: "The integrated power over 0-20 Hz (trapezoidal rule) was used as the primary summary metric." The Data Availability statement reads: "All data supporting the findings of this study are available within the article and its supplementary information files."

Judging by their column names, sheet F1.2 holds Figure 1E (N/T, Mal+Glut, Rot, CCCP; the complex I-linked conditions of panel D) and F1.4 holds Figure 1G (N/T, Succ+Rot, ADP, Anti A; panel F). The plotted point clouds in the published figure (page 3 of the PDF) sit at the levels of these columns (about 2.5, 4-6, 1.5 and 1.4 for panel E; about 2.5, 4.4, 3.2 and 1.0 for panel G; read by eye). The values were transcribed to `source_data_fig1_2.csv` and `source_data_fig1_4.csv` (`sheet_row` is the spreadsheet row; "Anti A" has a non-breaking space in the spreadsheet).

## Finding

```python
import numpy as np
np.random.seed(42)                                   # Figure 1E, one block of 30 per column
nt   = 2 * np.round(np.random.normal(1.326, 0.1326, 30), 5)
mal  = 2 * np.round(np.random.normal(2.451, 0.2451, 30), 5)    # Mal+Glut
rot  = 2 * np.round(np.random.normal(0.737, 0.0737, 30), 5)
cccp = 2 * np.round(np.random.normal(0.707, 0.0707, 30), 5)
np.random.seed(42)                                   # Figure 1G, N/T only
nt_g = 2 * np.round(np.random.normal(1.235, 0.1235, 30), 5)
```

- **Distribution.** Normal, standard deviation equal to 10 % of the mean in every column. The means (1.326, 2.451, 0.737, 0.707) are half the level of the printed column; why the values are doubled after rounding (a unit, a sum of two quantities, the program itself) is not known.
- **Stream positions.** Figure 1E: N/T draws 0-29, Mal+Glut 30-59, Rot 60-89, CCCP 90-119 of one seeded stream, in the order of the sheet's columns. Figure 1G N/T uses draws 0-29 of the same seed, so its first 15 rows are a rescaled copy of the Figure 1E N/T column (ratio 1.235/1.326 in rows 2-16; check 5).
- **Reproduced.** Figure 1E: N/T 29 of 30 cells, Mal+Glut 28 of 30, Rot 30 of 30, CCCP 30 of 30. Figure 1G N/T: rows 2-16 and row 23 (16 of 30).
- **Paper's statement.** Nothing in the article text mentions simulated, random or synthetic values, a seed, or a generator.
- **Run.** `python replay.py` prints the per-column counts and ends with `133 of 133 claimed cells reproduced (17 further cells in the same columns listed as not reproduced).`

## Published vs generated values

Source Data F1.2 (Figure 1E), generated values rounded as printed. Cells marked † do not reproduce. Full columns and the unrounded generator output are in `compare.csv`.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">N/T</th><th colspan="2">Mal+Glut</th><th colspan="2">Rot</th><th colspan="2">CCCP</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>2.78372</td><td>2.78372</td><td>4.60704</td><td>4.60704</td><td>1.40336</td><td>1.40336</td><td>1.42772</td><td>1.42772</td></tr>
<tr><td>3</td><td>2.61534</td><td>2.61534</td><td>5.80998</td><td>5.80998</td><td>1.44664</td><td>1.44664</td><td>1.55096</td><td>1.55096</td></tr>
<tr><td>4</td><td>2.82376</td><td>2.82376</td><td>4.89538</td><td>4.89538</td><td>1.31092</td><td>1.31092</td><td>1.31472</td><td>1.31472</td></tr>
<tr><td colspan="9">…</td></tr>
<tr><td>28</td><td>2.34676</td><td>2.34676</td><td>4.49062</td><td>4.49062</td><td>1.60894</td><td>1.60894</td><td>1.4091</td><td>1.40910</td></tr>
<tr><td>29</td><td>2.74764†</td><td>2.75164</td><td>4.75042</td><td>4.75042</td><td>1.52246</td><td>1.52246</td><td>1.24874</td><td>1.24874</td></tr>
<tr><td>30</td><td>2.49272</td><td>2.49272</td><td>4.75042†</td><td>5.06438</td><td>1.39592</td><td>1.39592</td><td>1.5756</td><td>1.57560</td></tr>
<tr><td>31</td><td>2.57464</td><td>2.57464</td><td>5.38422†</td><td>5.38022</td><td>1.54966</td><td>1.54966</td><td>1.52032</td><td>1.52032</td></tr>
</table>
Source Data F1.4 (Figure 1G), N/T column (the only column of that sheet claimed; other rows are in `compare.csv`):

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">N/T</th></tr>
<tr><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>2.59268</td><td>2.59268</td></tr>
<tr><td>3</td><td>2.43584</td><td>2.43584</td></tr>
<tr><td colspan="3">…</td></tr>
<tr><td>15</td><td>1.99742</td><td>1.99742</td></tr>
<tr><td>16</td><td>2.04394</td><td>2.04394</td></tr>
<tr><td>17</td><td>2.33144†</td><td>2.33112</td></tr>
<tr><td>18</td><td>2.21972†</td><td>2.21984</td></tr>
<tr><td>19</td><td>2.54844†</td><td>2.54762</td></tr>
<tr><td colspan="3">…</td></tr>
<tr><td>23</td><td>2.41424</td><td>2.41424</td></tr>
<tr><td colspan="3">…</td></tr>
<tr><td>30</td><td>2.32284†</td><td>2.32164</td></tr>
<tr><td>31</td><td>2.40036†</td><td>2.39796</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Even last digits.** All 120 values of each sheet have 5 decimals and an even last digit (0 odd). Independent 5-decimal values would be odd about half the time.
2. **Spread.** SD/mean is 0.092, 0.094, 0.099 and 0.091 in Figure 1E and 0.092, 0.096, 0.091 and 0.116 in Figure 1G (N/T, Succ+Rot, ADP, Anti A), consistent with 10 % of the mean up to sampling noise.
3. **Statistics.** One-way ANOVA across the four columns gives F = 1015.1 (P = 4.7e-83) for Figure 1E and F = 759.7 (P = 4.6e-76) for Figure 1G; the exact P values the legend defers to are in Table S2, which is not in this repository.
4. **Repeated values.** 2.5899 appears in rows 6-7 of F1.2 N/T and 2.41216 in rows 6-7 of F1.4 N/T. The generator gives these pairs, because draws 4 and 5 of the stream are almost equal (-0.23415 and -0.23414). 4.75042 appears in rows 29-30 of F1.2 Mal+Glut, where only row 29 follows the generator.
5. **N/T copy.** F1.4 N/T divided by F1.2 N/T is 0.93137-0.93138 in rows 2-16 and 0.9300-0.9342 in rows 17-31.
6. **Cells next to the reproduced run.** F1.2 N/T row 29 is 0.00400 below the generated value and Mal+Glut row 31 is 0.00400 above it. In F1.4 N/T rows 17-31, 14 of 15 cells differ from the recipe by 0.00012-0.00416 (mean 0.00201, 0.086 % of the value); row 23 is equal.
7. **Other Figure 1G columns.** Pearson r with the stream blocks: Succ+Rot 0.9983 (draws 30-59), Anti A 0.9534 (60-89), ADP 0.9955 (90-119); in each case the best of 3,970 offsets is that block. At most 1 of 30 cells of any of these columns equals the best recipe of the form `2*round(m*(1+0.1z), 5)`, and the residual SD is 0.56 %, 3.61 % and 0.85 % of the column mean.

## Not explained

- F1.2 N/T row 29 (2.74764; recipe 2.75164) and Mal+Glut row 31 (5.38422; recipe 5.38022): each differs by exactly 0.004 from the recipe.
- F1.2 Mal+Glut row 30 (4.75042) repeats the value above it; the recipe gives 5.06438.
- F1.4 N/T rows 17-22 and 24-31, and the whole of F1.4 Succ+Rot, ADP and Anti A: close to the same stream (relative differences of 0.1 % to 4 %) but not equal. Possible explanations include later editing of the values, a different post-processing step, or a second program using the same seed; the files do not say.
- The factor 2 and the means (1.326, 2.451, 0.737, 0.707, 1.235) are fitted, not known. `rngdetect screen` on all columns of both sheets (`screen/`) reports only the four Figure 1E columns and the Figure 1G N/T column.
- Whether the plotted points in Figure 1E and 1G are drawn from these sheets was compared by eye only.

## Open checks

- The other Source Data files (F1.1, F1.3, F1.5-F1.8, FS2) and Tables S1-S3 were not examined here.
- Table S2's exact ANOVA and Tukey P values were not compared with the recomputed ANOVA.
- The raw AFM height traces behind the integrated power were not available ("Original data images are available from the corresponding author upon reasonable request").

## Technical notes

- The stream is `numpy_legacy:normal:even`: legacy `RandomState` polar-method normals, taken in blocks of 30 (even), so each block begins on a fresh pair and blocks are consecutive. `np.random.normal(m, s, n)` equals `m + s * standard_normal(n)`.
- A cell is counted as reproduced when published equals `2 * round(x, 5)` within 1e-9. `compare.csv` holds the unrounded `2 * x`, so its `diff` column is the 5-decimal rounding step (below 1e-5 for reproduced cells).
- The screen's replay kit fits `a + b * draw` to the printed values. Because the printed values lie on a 0.00002 grid, its best map misses the printed precision by 1.6-1.9 steps, and the kit (the "Generator details" table below) reproduces 74 of 127 claimed values at printed precision (53 more within one unit of the last digit). The recipe above, with rounding to 5 decimals and doubling, removes that gap for 133 cells.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | LSA-2025-03602_SdataF1.2.xlsx [Лист1], column 'Rot' | `np.random.seed(42)`, then `np.random.normal(1.4739996488855251, 0.14740056220943445, 90)` | — | 60–89 | 14 of 29 |
| F1B2 | LSA-2025-03602_SdataF1.2.xlsx [Лист1], column 'CCCP' | `np.random.seed(42)`, then `np.random.normal(1.4140001644016496, 0.14140247473396325, 120)` | — | 90–119 | 17 of 30 |
| F1B3 | LSA-2025-03602_SdataF1.2.xlsx [Лист1], column 'Mal+Glut' | `np.random.seed(42)`, then `np.random.normal(4.902002569060584, 0.49020163917683396, 58)` | — | 30–57 | 15 of 27 |
| F1B4 | LSA-2025-03602_SdataF1.2.xlsx [Лист1], column 'N/T' | `np.random.seed(42)`, then `np.random.normal(2.651998884494459, 0.26519967446462095, 27)` | — | 0–26 | 19 of 27 |
| F2B1 | LSA-2025-03602_SdataF1.4.xlsx [Лист1], column 'N/T' | `np.random.seed(42)`, then `np.random.normal(2.469999434065721, 0.24700020651245458, 15)` | — | 0–14 | 9 of 14 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `source_data_fig1_2.csv`, `source_data_fig1_4.csv` | the published Source Data (Figure 1E, 1G), transcribed |
| `replay.py` | regenerates the values with NumPy only, writes `compare.csv`, exits non-zero on any mismatch |
| `compare.csv` | published, generated (unrounded) and diff for the five columns |
| `checks.py` | the supporting observations above (needs numpy and scipy) |
| `screen/` | `rngdetect screen` input and output for all columns of both sheets |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated.** None in the article.

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
