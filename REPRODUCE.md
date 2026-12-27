# Reproducing the lifespan and movement analysis

Run from the distribution root with Python 3.11 or newer. Keep assertions enabled. Do not place the downloaded data or generated input tables under version control.

## Before using the empirical checks

The open distribution includes computed results, matching witnesses, proof and paper sources. It omits the source files and both copies of the row-level date table. Fetch the pinned public versions from the two publishers in section 2 or put matching files in a sibling folder named raw. The first command below is optional and is the only one making external requests. The second uses openpyxl, reads the files locally and verifies the reconstructed input digest before any empirical checks. Use a new sibling folder for the analysis copy.

```sh
python3 -B base/code/fetch.py ../raw
python3 -B prepare.py ../raw ../analysis
cd ../analysis
```

Use --xlsx-python with prepare.py if openpyxl is in another interpreter. In this guide, run the remaining commands from the new analysis folder. Run the fetch and preparation commands from the distribution. The synthetic example can also be checked directly from the unprepared distribution with Python's standard library.

```sh
python3 -B helpers/fraction_curve.py
python3 -B whole/code/counterexample.py
```

## 1. Verify the saved evidence

Python 3.11 or newer, standard library only. The first command checks all paths in the root manifest. The second also checks those hashes, then runs the short independent checks. On Linux, `sha256sum -c SHA256SUMS` is equivalent to the first command.

```sh
shasum -a 256 -c SHA256SUMS
python3 -B helpers/check.py
```

To inspect individual stages, the following commands use only the standard library. The combined check also runs exact small examples and corrupted-copy tests.

```sh
python3 -B helpers/claims.py
python3 -B helpers/fraction_curve.py
python3 -B helpers/check_grid.py
python3 -B helpers/latest.py
python3 -B base/code/check_saved.py
python3 -B whole/code/verify.py whole/cert whole/data/input.csv
python3 -B whole/code/recorded_check.py whole/cert/recorded whole/data/input.csv
python3 -B whole/code/censor_check.py whole/cert/censored whole/data/input.csv
python3 -B whole/code/counterexample.py
python3 -B whole/code/review_checks.py whole/cert whole/data/input.csv
python3 -B cap/code/verify.py
python3 -B cap/code/observed.py
python3 -B cap/code/negative.py
```

| Claim | Evidence and scope |
|---|---|
| Reversal and small examples | `helpers/claims.py` tests the three-row example and counts chronological violations of opposite ranks. The full two-level sweep uses SciPy in level 3. |
| Original within-arm permutations | `whole/code/verify.py` checks price counts and eight pairs of permutations with row keys, all weights, orders, totals and two schedules. The balanced S totals are 43430, −19423, −144489 on 289536 units. |
| Subsets and recorded links | `whole/code/recorded_check.py` checks the two distinct injection optima for fixed recorded pairs. The single-round and balanced problems use different constraints. |
| Schedules and seven entries | `whole/code/review_checks.py` verifies the two rounds in source order and the seven-cell witness with fixed controls. `helpers/fraction_curve.py` checks the four prices and four witnesses as printed, including the exact interval of negative values. The separate `counterexample.py` uses an alternate pair of mixed-score cuts and another divisible optimizer for the same unrestricted endpoint, with an enumeration of 29,880 whole-link assignments. |
| Inclusion cap and uniform sampling | `cap/code/verify.py` reads `cap/cert`, reconstructs scalar prices and joint counts, and checks seven tables. The two endpoints of each affine interval share one links file. It also evaluates the exact multivariate hypergeometric sum. `negative.py` rejects altered copies. |
| Recorded versus reassembled rows | `cap/code/observed.py` checks four additional tables with all 868,608 inequalities for the prices in `cap/observed`. In the unknown-link variants the three archived subsets also allow omission of both dates of each excluded source key before relinking. At q = 1,130 omit source line 427. For q = 1,004, 1,003, 982 and 981 omit the first 1,131 − q rows in increasing (T, V, source line) order on microdays. |
| Censoring | Six archived scenarios and the favorable budget calculation are checked by `whole/code/censor_check.py`. The newest 284 flagged dates as ranked by date and then line, both descending, use `grid/latest284.csv` and `helpers/latest.py` at both closed ceilings. |
| Error and rule grids | `grid/grid.json.gz` covers `base/cert/hours.csv` and `rules.csv`. The check validates both directions for 99 entries in 90 distinct parameter settings. Nine contact triplets are in `base/cert/limits.csv` and `stress/`. Two of the nine contacts in the table exclude the zero movement dates and are outside the plot. R checks the triplets. |
| Earlier divisible four-date solution | `base/code/check_saved.py` alone checks consistency and profiles, not all 114 price pairs. The raw-data option in level 3 is needed for the R checks. The network option is separate. |
| Literal precision | With public sources, `helpers/recorded_xml.py` checks four lines, five knots, the recorded zero and the free witness. The 256-unit recorded exchange and the older 512-unit four-date exchange, checked by `base/code/decimal_check.py`, have different indices. |

In the local analysis copy the input table is shared byte for byte at `base/data/input.csv` and `whole/data/input.csv`. Its SHA-256 is `92b88ec31ef48f6a82a7f369be9b9ebb5418d163a1cc7b2067f2a77bf08a2e18`. Of 5,083 lines of data 3,724 are complete. Keys are the one-based source lines including the header, interpreted within archive and arm. X denotes the mutant, Y the wild type. T and V are integer microdays. A missing date is coded −1. Zero is a date. S uses the inclusive raw lifespan worksheet and the censor flag. O uses raw expansion and slow_age. The two experiments are not pooled.

In `whole/cert`, folders ending in full and inject contain whole-date permutations and between-arm matches. Suffixes alt and support indicate additional solutions. In each, `links.csv` pairs a T key with a V key. `pairs.csv` refers to T keys with positive integer weights. The same indexing is used in `cap/cert`. In contrast, the saved four-date atoms under `base/cert/chronology` use zero-based indices in sorted distinct supports. The recorded pairs under `base/cert/path` use zero-based positions in the filtered source order. Rounds in `whole/cert/S_full/rounds.csv.gz` are unsorted, unlike the plot. Round IDs 1 and 23 for mutant 5533 use controls 354 and 562.

## 2. Original public inputs and literal checks

The raw files are not bundled. Use the sibling directory `../raw`. Only the optional fetch command at the start of this guide requests public data. It never uploads the manuscript. Hash checks run before extraction. With matching files already present the command checks their hashes locally.

| Local input | Public version | SHA-256 |
|---|---|---|
| all_spans.csv.gz | [Oswal et al., pinned data](https://raw.githubusercontent.com/nstroustrup/2022_hierarchical_process_model/ce9208276dc2fdaad860911da74a393b44d459ad/data/all_spans.csv.gz) | `628bc048979e90d65bbde632604e10db9f8e8955ef7638054dce0cfb04ade98f` |
| 8924689.xlsx | [Statzer et al., Table S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8924689.1/mmc2.xlsx) | `643807d9c8676edf72e9debdae5302ea4fb4c3bc33dd130fc27bdcb89987bc23` |

```sh
python3 -B helpers/check.py --raw ../raw
```

The direct XML and CSV path uses only the standard library. Neither literal-token replay nor agreement with the extraction calibrates biological measurement error.

## 3. Independent and optional checks

The local numerical environment used Python 3.13.18 with NumPy 2.4.6, SciPy 1.17.1 and Matplotlib 3.11.2. Workbook export used Python 3.12.14 with openpyxl 3.1.5. R was 4.6.2 with jsonlite 2.0.0 for the JSON checks. Use your corresponding interpreter at each step. The extraction and numerical packages may be in a single environment.

```sh
python3 -B whole/code/weak.py
python3 -B base/code/check_saved.py --networks
python3 -B base/code/check_saved.py --raw ../raw --rscript Rscript
python3 -B whole/code/xlsx_for_r.py ../raw/8924689.xlsx fresh-S.csv
Rscript --vanilla whole/code/independent.R whole/cert fresh-S.csv ../raw/all_spans.csv.gz
Rscript --vanilla whole/code/censor_check.R whole/cert/censored fresh-S.csv
Rscript --vanilla cap/code/independent.R cap/cert fresh-S.csv
Rscript --vanilla cap/code/observed.R cap/observed fresh-S.csv
```

The first step checks 69,300 equalities with a numerical assignment solver. The second checks eight finite flows and six separate interval certificates. The third uses the original files and R for 114 base plan–price pairs. The cap R scripts recompute both sets of scores and give a floating-point conditional hypergeometric check. The corresponding Python bound uses exact integer binomial coefficients.

### Formal components

Provide the absolute root of the Lean 4.37.1 SDK containing `bin/lean` and `bin/leanchecker`. No mathlib imports are needed. The directories have separate modules named Contracts and must be compiled separately. The scripts do so inside fresh temporary directories.

```sh
SDK=/absolute/path/to/lean-4.37.1
python3 -B base/code/lean_audit.py "$SDK"
python3 -B base/code/reject.py lean "$SDK"
python3 -B whole/code/lean_audit.py "$SDK"
python3 -B whole/code/lean_negative.py "$SDK"
python3 -B whole/code/link_negative.py "$SDK"
python3 -B cap/code/lean_audit.py "$SDK"
python3 -B cap/code/lean_negative.py "$SDK"
```

The audits check 22, 43 and 8 theorem declarations respectively, with 8, 16 and 5 examples using explicit types. They inspect axioms and replay the modules from an empty kernel. Incorrect statements must fail. The claims concern selected discrete steps, the small example's price tests, integer aggregation, all four examples and interpolation at all rational masses and conditional arithmetic. The programs do not formally verify the source data, real-valued arguments or all statements in the article.

## 4. Optional search from the original files

The extra tools are a C++17 compiler (tested with Apple Clang 17) and the preceding numerical and R environments. Use a fresh output name on each run. Set `XLSX_PYTHON` to the interpreter containing openpyxl. Passing `--lean-sdk "$SDK"` to each of the first two scripts additionally runs its own formal checks. The cap checks in level 3 remain separate.

```sh
XLSX_PYTHON=python3
python3 -B base/code/reproduce.py --out fresh-base --raw ../raw --xlsx-python "$XLSX_PYTHON" --rscript Rscript --search-contact
python3 -B whole/code/replay.py --out fresh-whole --raw ../raw --xlsx-python "$XLSX_PYTHON" --rscript Rscript --search
python3 -B cap/code/build.py fresh-cap
python3 -B cap/code/observed.py fresh-observed --generate fresh-base/tmp/primal --raw ../raw
python3 -B helpers/grid.py fresh-base/tmp/primal fresh-grid.json.gz
python3 -B helpers/check_grid.py fresh-grid.json.gz
python3 -B helpers/latest.py fresh-late.csv --generate fresh-base/tmp/primal
```

The base driver compares every regenerated CSV to the archived versions. The whole-record driver compares source-key optima and constraints and regenerates its summary from the saved witnesses. The cap search starts from one saved full-support solution and the greedy ranks. Claims about existence use supplied certificates, independently of random-search success on other platforms. The grid generator solves the archived 99 settings with the rebuilt binary and checks its values against the archived CSVs. Different optimal plans are possible. Precision repairs and round IDs refer to specific archived solutions.

## 5. Rebuild the manuscript

The prepared analysis copy includes the required regenerated inputs. With a local Tectonic TeX bundle and the numerical Python from level 3, run the following. No document builder fetches files automatically. The test machine used Tectonic 0.17.0 with its resources cached.

```sh
python3 -B helpers/rebuild.py fresh-document
```

The script rebuilds the 17 tabular and plotting inputs, including the four rows of Table 8 reconstructed directly from `cap/observed` by `cap/code/summary.py`. It checks all inputs byte for byte against `paper/tables`, regenerates the round explorer and ten figures, then runs Tectonic with untrusted TeX and cached files only. It reports the resulting PDF digest and compares figures and the new PDF with the supplied figure files and expected PDF digest. Add `--exact` to require byte identity on a matching environment. The main outputs are `fresh-document/daf2-lifespan-movement.pdf` and `fresh-document/rounds.html`. The HTML is an offline illustration. The CSV records, exact checks and proofs are the audit evidence.
