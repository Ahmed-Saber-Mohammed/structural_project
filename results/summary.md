# Adenylate kinase (E. coli): numerical results

AlphaFold DB P69441 v6, mean pLDDT 95.9. All distances in Å.

| Comparison | Residues | Cα RMSD | Backbone | All atoms | Core Cα RMSD (residues) | lDDT-Cα | TM-score |
|---|---|---|---|---|---|---|---|
| AlphaFold vs 4AKE:A | 214 | 7.20 | 7.23 | 7.27 | 0.94 (111) | 0.851 | 0.685 |
| AlphaFold vs 4AKE:B | 214 | 6.95 | 6.98 | 7.04 | 0.97 (112) | 0.854 | 0.689 |
| AlphaFold vs 1AKE:A | 214 | 0.75 | 0.76 | 1.17 | 0.57 (209) | 0.952 | 0.983 |
| 4AKE:B vs 4AKE:A | 214 | 0.61 | 0.63 | 0.89 | 0.57 (212) | 0.983 | 0.988 |
| 1AKE:A vs 4AKE:A | 214 | 7.13 | 7.15 | 7.19 | 1.08 (112) | 0.844 | 0.680 |

| Comparison | Domain | Residues | RMSD, own fit | RMSD after core fit | Extra rotation |
|---|---|---|---|---|---|
| AlphaFold vs 4AKE:A | CORE | 146 | 1.88 | 1.96 | 2.1° |
| AlphaFold vs 4AKE:A | NMP | 30 | 1.13 | 11.90 | 50.6° |
| AlphaFold vs 4AKE:A | LID | 38 | 0.62 | 15.99 | 53.0° |
| AlphaFold vs 4AKE:B | CORE | 146 | 1.89 | 1.96 | 1.9° |
| AlphaFold vs 4AKE:B | NMP | 30 | 1.25 | 11.49 | 48.6° |
| AlphaFold vs 4AKE:B | LID | 38 | 0.82 | 15.19 | 52.4° |
| AlphaFold vs 1AKE:A | CORE | 146 | 0.49 | 0.51 | 0.7° |
| AlphaFold vs 1AKE:A | NMP | 30 | 1.11 | 1.46 | 5.6° |
| AlphaFold vs 1AKE:A | LID | 38 | 0.51 | 0.75 | 3.8° |
| 4AKE:B vs 4AKE:A | CORE | 146 | 0.25 | 0.39 | 1.3° |
| 4AKE:B vs 4AKE:A | NMP | 30 | 0.34 | 0.81 | 4.7° |
| 4AKE:B vs 4AKE:A | LID | 38 | 0.46 | 0.99 | 6.2° |
| 1AKE:A vs 4AKE:A | CORE | 146 | 1.98 | 2.08 | 2.5° |
| 1AKE:A vs 4AKE:A | NMP | 30 | 1.58 | 11.19 | 44.7° |
| 1AKE:A vs 4AKE:A | LID | 38 | 0.47 | 16.34 | 54.2° |

Regions deviating by more than 3 Å after the core fit (AlphaFold vs 4AKE:A):

- 32–67: mean 10.1, max 18.1 at residue 55
- 118–164: mean 13.1, max 24.5 at residue 149
