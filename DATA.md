# Sources and population definitions

This analysis uses existing worm observations. The archives each have their own controls, dates, strain labels and measurement systems. There was no new experimental cohort. Previous analyses of these files reuse these observations. The two sources were selected for the contrast after screening eat-2 and glp-1 as well. No confirmatory sampling model is assumed.

## Oswal et al.

The [source paper](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010415) identifies QZ120 as daf-2(e1368). We use the [deposited archive](https://github.com/nstroustrup/2022_hierarchical_process_model/tree/ce9208276dc2fdaad860911da74a393b44d459ad/data) at revision ce9208276dc2fdaad860911da74a393b44d459ad. Of 23,585 distinct e_wrm rows, the experiment label `daf2_age1_25C` selects 906 QZ120 and 919 `wildtype live 25` records. Their event and censoring flags are one and zero, respectively. This gives no denominator prior to deposition.

* The printed [Table 1, p. 10](https://journals.plos.org/ploscompbiol/article/file?id=10.1371/journal.pcbi.1010415&type=printable#page=10) and the [archive metadata, entries 35–36](https://github.com/nstroustrup/2022_hierarchical_process_model/blob/ce9208276dc2fdaad860911da74a393b44d459ad/data/control_metadata.csv#L35-L36) both report 25 °C and live food for the comparison. The general methods description groups Figure 3 among experiments with UV-inactivated food at 20 °C. That discrepancy remains unresolved. No temperature or diet effect is estimated.
* We take raw `expansion` as the morphological death marker T and raw `slow_age` as V, the end of vigorous movement. The paper counts from the first day of adulthood. The alternate endpoint `movement_cessation` is analyzed separately on records with ordered dates. It is not the main death marker.
* The 15 zero movement ages are retained in the main population. Removing them gives 898 and 912, the counts in Table 1. The [figure analysis, lines 149–213](https://github.com/nstroustrup/2022_hierarchical_process_model/blob/ce9208276dc2fdaad860911da74a393b44d459ad/figure_2_and_3/calc_and_plot_fig_2_3.Rmd#L149-L213) treats nonpositive values during a plate adjustment. The [diagnostic function, line 24](https://github.com/nstroustrup/2022_hierarchical_process_model/blob/ce9208276dc2fdaad860911da74a393b44d459ad/shared_scripts/plot_fit_diagnostics.r#L24) removes zero dates before device adjustment. We use the raw archive values. Agreement on counts does not establish membership in any plotted risk set.
* Device and plate categories encode the nine device labels and the pairs (Device, Plate.Name). The 41 mutant and 46 control plates are distinct. We condition on these labels only in the specified linkage scenarios.

## Statzer et al.

The [source paper, Figure 1, Key resources and STAR Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC8924689/) gives the primary conditions of 15 °C, heat-killed food and 30-minute scans. [Table S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8924689.1/mmc2.xlsx) contains the public workbook. We use `Raw lifespan (incomplete incl)` with strain fields e1368 (DR1572) and N2. Lifespan T records irreversible cessation of movement. Healthspan V records the end of fast movement. We retain the ages in this workbook without aligning time origins across archives.

| Strain | Listed | Censored | Uncensored | Missing V among uncensored | Complete | Equal dates among complete |
|---|---:|---:|---:|---:|---:|---:|
| e1368 | 1,474 | 677 | 797 | 29 | 768 | 2 |
| N2 | 1,784 | 643 | 1,141 | 10 | 1,131 | 35 |

The inclusive raw sheet has 6,353 entries across all strains. The second has 3,688 entries, identical as a multiset to the uncensored rows in the first for the inspected fields. Excluded is zero and Frequency is one. Every censored record in the selected arms repeats the two dates. The 37 other repeated dates stay in the complete sample. The two completion models in Section 11.2 are sensitivity assumptions about unobserved outcomes. Neither is identified by equality of the two fields.

## Units and source keys

The local extraction step produces a table in integer microdays. After preparation, the two copies under `base/data` and `whole/data` are byte-identical. Records carry an archive, arm and original line number, with the header counted as line one. A movement date of −1 indicates a missing value. Device and plate codes of zero in S denote unavailable keys. The analysis excludes these codes from any blocking interpretation. X is the mutant arm and Y the comparison arm.

The 5,083 selected rows include flagged and incomplete observations. The balanced calculations use 3,724 complete rows. In the additional omission experiments every excluded control contributes neither of its original dates, and the two dates stay paired in the check of the full original list. Ties in the removal order are broken by V and then by the source line. One omission at the rounded Statzer weight uses the original control on workbook line 427.

## Precision

XML numbers are interpreted as exact decimal rationals in the source replay. At the reference rule, exactly one of 868,608 movement signs changes in S. The comparison is between inclusive-sheet lines 5252 and 4. Its lifespan sign remains −1.

* For the observed pairs, a 256-unit diagonal exchange preserves the recorded links and only changes cross-arm matches. The direct solver-free check is [recorded_xml.py](helpers/recorded_xml.py).
* For the older four-list construction, exchanging 512 units with the donor restores the three affected sign classes. See [decimal_check.py](base/code/decimal_check.py).
* All eight whole-link tables and all eleven inclusion-cap and recorded-link tables pass directly on literal decimals. The error contacts and censoring experiments are specified on normalized microdays. File precision gives no instrument error calibration.

Public source files retain their original rights. The Oswal article carries CC BY and the Statzer article carries CC BY-NC-ND 4.0. Consult the respective sources for reuse conditions. The software license does not apply to those works. The software contains calculated match weights, prices, aggregate results and selected numerical examples. The raw archives and row-level date table must be obtained or reconstructed separately. See [REPRODUCE.md](REPRODUCE.md) for the pinned checksums and exact commands.
