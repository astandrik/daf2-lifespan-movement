# Whole-record matching bounds for lifespan and movement in daf-2 worms

Research software for Anton Standrik, *What paired dates tell us about lifespan and movement in daf-2 worms*.

[Preprint](https://www.alphaxiv.org/abs/2612.daf2-lifespan-movement) · [Article DOI](https://doi.org/10.83249/rs6d-c253) · [Software DOI](https://doi.org/10.5281/zenodo.25696474) · [Reproduction guide](REPRODUCE.md) · [AI disclosure](NOTICE.md)

How much does a comparison of lifespan and movement depend on which dates belong to the same animal? This repository gives exact bounds, assignments keyed by public source rows, independent checks and a seven-record counterexample. It uses complete records from two published comparisons of daf-2(e1368) and wild-type worms. It keeps the studies separate.

## Check the mathematical example

Run from a clean copy with Python 3.11 or later. These commands require only the standard library and no data downloads.

```sh
python3 -B helpers/fraction_curve.py
python3 -B whole/code/counterexample.py
```

The example locates a single internal link that can reverse the sign of an optimized comparison. The programs verify all four price inequalities, four attaining tables and the exact sign interval, with an additional enumeration over 29,880 assignments.

## Reproduce the empirical results

The first step fetches two public files with pinned digests. You may also obtain them separately from [the original sources](DATA.md). The second needs openpyxl and creates a new local working copy with the normalized inputs. Use empty sibling paths and keep that copy out of version control.

```sh
python3 -B base/code/fetch.py ../raw
python3 -B prepare.py ../raw ../analysis
cd ../analysis
python3 -B helpers/check.py --raw ../raw
```

The [full instructions](REPRODUCE.md) include the independent R checks, C++ search, exact price and plan checks, Lean 4.37.1 replay and manuscript build. The [offline Russian illustration](rounds.html) runs locally after download. Its rounds reuse the same animals.

## Reading the result

For the complete Statzer lists, the minimum crosses zero at weight 288978/312985 on the mean of the two endpoint signs when chronology is preserved and every animal has equal weight within its group. Whole within-group permutations achieve that bound. Under the mean rule and equal reweighting after adverse control exclusions, a deficit first becomes possible with 128 omissions if the retained dates may be relinked and 150 if the recorded pairs stay fixed.

These are finite-sample sensitivity calculations. The weight is a scoring parameter. Neither it nor the difference of 22 controls measures a lifespan gain or an individual causal effect. The biological sources use different endpoints and have different inclusion rules.

## Evidence and credit

* [Recorded and whole-link comparisons](whole/cert) and [selection bounds](cap/cert) include feasible tables. [Recorded-pair prices](cap/observed) certify the separate recorded-link cutoff.
* [Base](base/formal), [whole-link](whole/formal) and [selection](cap/formal) Lean sources cover selected mathematical statements, including the seven-record construction for rational masses. The manuscript's real-valued arguments, extraction of observations and empirical optimality checks extend beyond these formal components.
* Anton Standrik posed and directed the study, checked the proofs, results, code and figures and takes responsibility. OpenAI GPT-6 in Codex and GPT-6.3 Astra in OpenResearch contributed to mathematics, code, analysis, checks, graphics, writing and revision. See [NOTICE.md](NOTICE.md) for roles, limitations and license scope.

Original software is available under [MIT](LICENSE). The scientific articles and third-party inputs retain their respective rights.
