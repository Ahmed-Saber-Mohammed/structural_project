# Experimental vs. predicted structure of adenylate kinase

## Summary

The AlphaFold model of *E. coli* adenylate kinase was compared with two crystal structures of the same protein.

- Against the open, ligand-free structure (4AKE), the Cα RMSD is **7.20 Å**.
- Against the closed, inhibitor-bound structure (1AKE), it is **0.75 Å**.

The large RMSD is therefore not caused by a wrong fold. AlphaFold predicted the closed conformation, and 4AKE shows the open one. Two domains, NMP and LID, sit in different positions while keeping nearly the same internal shape.

## 1. Protein and structures

Adenylate kinase catalyses ATP + AMP ⇌ 2 ADP. It has a rigid CORE and two mobile domains that close over the substrates: NMP binds AMP and LID covers ATP. It was chosen because both states are in the PDB, which makes it possible to test whether a difference comes from the prediction or from protein motion.

| Structure | Source | State | Role |
|---|---|---|---|
| 4AKE, chain A | X-ray, 2.2 Å | Open, no ligand | Main experimental structure |
| 4AKE, chain B | Same crystal | Open, no ligand | Shows normal experimental variation |
| 1AKE, chain A | X-ray, 2.0 Å | Closed, inhibitor Ap5A bound | Tests the conformational explanation |
| AF-P69441-F1, v6 | AlphaFold DB | Predicted, mean pLDDT 95.9 | Predicted structure |

## 2. Method

1. **Preparation.** Water, ligands, hydrogens and alternate conformers were removed, and one protein chain was kept from each file.
2. **Residue matching.** Residues were paired by local sequence alignment. All 214 residues are present in every chain with 100% identity, so residues 1–214 were compared without trimming.
3. **Superposition.** The Kabsch algorithm gives the rotation and translation with the lowest RMSD. Two fits were made:
   - **Global fit:** uses all 214 Cα atoms. This is the standard RMSD.
   - **Core fit:** repeatedly refits on Cα pairs closer than 2 Å, so moving domains do not affect the result. It selected 111 residues for 4AKE chain A.
4. **Other measures.** RMSD per domain, lDDT-Cα (compares internal distances, needs no superposition) and TM-score (less sensitive to large local errors). The TM-score is the better of the two fits, so it is a lower bound on the value from the TM-score program.
5. **Regions of difference.** Runs of at least three residues more than 3 Å apart after the core fit.

The domain boundaries are NMP 30–59, LID 122–159 and CORE for the rest. Published boundaries vary by a few residues.

## 3. Results

### 3.1 Overall similarity

| Comparison | Cα RMSD (Å) | Backbone RMSD (Å) | All-atom RMSD (Å) | lDDT-Cα | TM-score |
|---|---|---|---|---|---|
| **AlphaFold vs 4AKE:A (open)** | **7.20** | 7.23 | 7.27 | 0.851 | 0.685 |
| AlphaFold vs 4AKE:B (open) | 6.95 | 6.98 | 7.04 | 0.854 | 0.689 |
| **AlphaFold vs 1AKE:A (closed)** | **0.75** | 0.76 | 1.17 | 0.952 | 0.983 |
| 4AKE:B vs 4AKE:A (experiment vs experiment) | 0.61 | 0.63 | 0.89 | 0.983 | 0.988 |
| 1AKE:A vs 4AKE:A (experiment vs experiment) | 7.13 | 7.15 | 7.19 | 0.844 | 0.680 |

The last two rows give the scale. Two copies in the same crystal differ by 0.61 Å, so 0.75 Å is close to normal experimental variation. The two experimental states differ from each other by 7.13 Å, about as much as AlphaFold differs from 4AKE.

### 3.2 Aligned structures

Experimental structures are blue and the AlphaFold model is orange.

| AlphaFold on 4AKE (open), core fit | AlphaFold on 1AKE (closed), global fit |
|---|---|
| ![AlphaFold on 4AKE](results/figures/overlay_4AKE_A_core_fit.png) | ![AlphaFold on 1AKE](results/figures/overlay_1AKE_A_global_fit.png) |

On the left the cores overlap, but the LID (right side) and NMP (bottom) are folded inwards in the prediction. On the right the two structures almost coincide.

The next image colours the model by its Cα distance from 4AKE after the core fit: grey is 0 Å, orange about 7.5 Å, and dark red 15 Å or more. The pale transparent structure is 4AKE.

![Deviation from 4AKE](results/figures/deviation_4AKE_A.png)

### 3.3 Where the structures differ

![Per-residue deviation](results/figures/per_residue_deviation.png)

Two regions differ from 4AKE by more than 3 Å:

| Region | Domain | Mean deviation (Å) | Maximum (Å) |
|---|---|---|---|
| 32–67 | NMP and its hinge | 10.1 | 18.1 (residue 55) |
| 118–164 | LID and its hinges | 13.1 | 24.5 (residue 149) |

Against 1AKE, only residues 45–47, a short loop in NMP, exceed 3 Å (maximum 4.0 Å).

### 3.4 Movement or wrong shape?

![RMSD per domain](results/figures/domain_rmsd.png)

| Domain | RMSD after core fit (Å) | RMSD when fitted alone (Å) | Extra rotation needed |
|---|---|---|---|
| CORE | 1.96 | 1.88 | 2.1° |
| NMP | 11.90 | 1.13 | 50.6° |
| LID | 15.99 | 0.62 | 53.0° |

NMP and LID are far from their 4AKE positions but match well when fitted alone. They move as nearly rigid bodies, each rotated by about 50°. The CORE value of about 1.9 Å is raised by the hinge residues at the domain edges (60–67, 118–121 and 160–164), which move with the neighbouring domains.

### 3.5 Did AlphaFold signal the difference?

| Confidence per residue (pLDDT) | Confidence between domains (PAE) |
|---|---|
| ![pLDDT against deviation](results/figures/plddt_vs_deviation.png) | ![PAE](results/figures/pae.png) |

Only weakly. The 48 residues more than 10 Å from 4AKE still have a mean pLDDT of 95.1, and no residue in the protein is below 87. The rank correlation between pLDDT and deviation is −0.38. The mean predicted aligned error rises from about 1.7 Å within NMP or LID to 3.3–4.9 Å between domains, which is slightly less certain but still counts as confident. Neither score says that a second conformation exists.

## 4. Factors that may explain the differences

- **Conformational state (main cause).** The same prediction fits 1AKE and not 4AKE, and the two experimental structures differ from each other in the same regions.
- **Ligand binding.** 1AKE contains Ap5A, an inhibitor that mimics both substrates and holds the enzyme closed; 4AKE has no ligand. AlphaFold DB models contain no ligand, yet this one resembles the bound state.
- **One model per sequence.** The database gives a single structure, while the real enzyme moves between states.
- **Training data.** Both crystal structures were released long before AlphaFold was trained, so this is not a blind test. Closed structures of related proteins may have favoured the closed state, but this analysis cannot prove that.
- **Crystal conditions and coordinate error.** Crystal packing can select or shift flexible parts. The 0.61 Å between the two 4AKE chains shows the size of these effects here, far too small to explain 7 Å.

## 5. Limitations of RMSD

- **Large deviations dominate.** Distances are squared. After the core fit, the two moving regions are 39% of the residues but 98% of the total squared deviation.
- **It gives no location or cause.** A value of 7.20 Å alone could mean a wrong fold. Only the per-domain analysis shows a correct fold with moved domains.
- **It depends on the superposition.** The global fit spreads the error over the whole protein: outside the two regions, the RMSD is 3.59 Å after the global fit but 1.34 Å after the core fit.
- **It depends on the selection.** The same pair gives 7.20 Å for all Cα atoms and 0.94 Å for the 111 core residues. The core value is low by construction, because only pairs within 2 Å are kept, so it must be reported with its residue count.
- **It depends on protein length**, so values for different proteins are not directly comparable. TM-score corrects for this.
- **It treats every atom as equally reliable**, ignoring B-factors and flexible loops.

lDDT is less affected by domain motion: it is 0.851 against 4AKE because most local distances are correct.

## 6. Limitations of this study

- Only one protein was studied, and it was chosen because it is known to move. The result does not measure AlphaFold's general accuracy.
- The 2 Å core cutoff and the 3 Å region threshold are choices. Other values would shift the region edges.
- Side-chain placement was only assessed through the all-atom RMSD.

## 7. Conclusion

AlphaFold predicted the fold of adenylate kinase accurately, but in the closed state. The 7.20 Å RMSD from 4AKE measures a real movement of the NMP and LID domains rather than a folding error. RMSD should be reported together with per-residue and per-domain analysis, and a prediction should be compared with every available experimental state.

## References

1. Müller CW, Schlauderer GJ, Reinstein J, Schulz GE (1996). Adenylate kinase motions during catalysis. *Structure* 4:147–156. (4AKE)
2. Müller CW, Schulz GE (1992). Structure of the complex between adenylate kinase from *Escherichia coli* and the inhibitor Ap5A. *J Mol Biol* 224:159–177. (1AKE)
3. Jumper J et al. (2021). Highly accurate protein structure prediction with AlphaFold. *Nature* 596:583–589.
4. Varadi M et al. (2022). AlphaFold Protein Structure Database. *Nucleic Acids Res* 50:D439–D444.
5. Kabsch W (1976). A solution for the best rotation to relate two sets of vectors. *Acta Cryst A* 32:922–923.
6. Zhang Y, Skolnick J (2004). Scoring function for automated assessment of protein structure template quality. *Proteins* 57:702–710.
7. Mariani V et al. (2013). lDDT: a local superposition-free score. *Bioinformatics* 29:2722–2728.
