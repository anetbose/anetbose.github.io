# Sensitivity Analysis Results

Enforcement–circumvention balance score, run to the internal specification of August 2026, with the author's two clarifications applied. E10 is dropped from the r × a model and adoptability enters as a sampled variable, and the evidence discussion is keyed to the consolidated update memo of August 22, 2026. Reproduction code is `sensitivity.py`, figures are `figures.py`, raw output is `results.json`.

## 1. Baseline reproduction

Every figure in the specification's section 5.1 table reproduces exactly, as do the breakeven thresholds in 5.2 and the FedRAMP variant in 5.3.

| Model | Scenario | R_enf | R_circ | B | Spec |
|---|---|---|---|---|---|
| Relaxability only | strict | 0.385 | 0.409 | +0.024 | match |
| Relaxability only | central | 0.404 | 0.466 | +0.062 | match |
| Relaxability only | generous | 0.548 | 0.657 | +0.109 | match |
| r × a | strict | 0.104 | 0.307 | +0.203 | match |
| r × a | central | 0.193 | 0.418 | +0.225 | match |
| r × a | generous | 0.391 | 0.657 | +0.266 | match |

One discrepancy in the specification itself surfaced during reproduction and it is worth recording. The spec's Monte Carlo preview for the r × a model reports 49 parameters and a mean of +0.237 with a 5–95 range of [+0.169, +0.306], but the stated rules give 47 parameters, since dropping E10 removes its weight and relaxability terms and adoptability is sampled only for the eleven informational constraints. Re-running with E10 deliberately left in reproduces the preview to three decimals, 49 parameters and mean +0.237 with exactly that range, so the preview script kept E10 in the r × a model in contradiction of the spec's own double-counting rule. The corrected run, with E10 dropped as instructed, gives a mean of +0.227 and a 5–95 range of [+0.157, +0.298], with the probability of a positive score still indistinguishable from one, so nothing about the conclusion moves, but the appendix should quote the corrected numbers rather than the preview.

A second point bears on the decision to keep E10 in the relaxability-only model. If E10 is removed from both models rather than only from the r × a model, the strict scenario of the relaxability-only model goes marginally negative, B = −0.008, because E10 is the one enforcement constraint whose central relaxability is nonzero while its removal raises the enforcement average. The spec's placement rule, E10 in the r-only model and out of the r × a model, is therefore not just a bookkeeping preference but the thing that keeps the strict r-only case positive, and the appendix should say so before quoting any B_a figure, as the spec already directs.

## 2. Monte Carlo, uniform, N = 200,000

| Model | D | Mean | Median | 5th pct | 95th pct | Pr(B > 0) |
|---|---|---|---|---|---|---|
| Relaxability only | 38 | +0.067 | +0.067 | +0.009 | +0.125 | 97.2% |
| r × a, E10 dropped | 47 | +0.227 | +0.227 | +0.157 | +0.298 | 100.0% |

The relaxability-only run matches the spec's preview to three decimals. The r × a run is the corrected version described above. Bringing adoptability in roughly triples the central balance score, which remains the largest modelling choice in the document, and the distribution plot (`mc_distributions.png`) shows the two models' full sampled ranges against the zero line.

## 3. Breakeven thresholds

All else held at central. B is monotone in any single r, so a root in [0, 1] is exact.

| Parameter | Central r | Breakeven (r only) | Breakeven (r × a) | Gap |
|---|---|---|---|---|
| E5 Physical inspection | 0.00 | 0.538 | none in [0, 1] | 0.538 |
| E6 Legal authority | 0.00 | 0.538 | none in [0, 1] | 0.538 |
| E7 Jurisdictional barriers | 0.00 | 0.538 | none in [0, 1] | 0.538 |
| E8 Post-export visibility | 0.50 | none in [0, 1] | none in [0, 1] | — |
| E9 Interagency coordination | 0.00 | 0.807 | none in [0, 1] | 0.807 |
| C1 Documentation coherence | 0.75 | 0.295 | none in [0, 1] | 0.455 |
| C2 Multi-step coordination | 0.75 | 0.295 | none in [0, 1] | 0.455 |
| C3 Shell company creation | 0.75 | 0.295 | none in [0, 1] | 0.455 |
| C6 Counter-detection | 0.75 | 0.067 | none in [0, 1] | 0.683 |
| C7 KYC bypass | 0.50 | none in [0, 1] | none in [0, 1] | — |
| C8 Network reconstitution | 0.50 | none in [0, 1] | none in [0, 1] | — |

The spec's claims all verify. Flipping the sign in the r-only model requires calling physical inspection or legal authority about half informational, or dropping one of the three pivotal circumvention parameters below 0.29, and pushing E8 to 1.00 still leaves B at +0.004. In the r × a model no single parameter flips the sign at any value in [0, 1].

## 4. FedRAMP variant (spec 5.3)

Setting enforcement adoptability to 0.75 on the informational constraints gives R_a_enf = 0.312 and B_a = +0.105, matching the spec. Procurement reform cuts the balance score by more than half without flipping it.

## 5. Sobol indices (Saltelli, N = 2048, second order)

The relaxability-only problem runs 38 parameters over 159,744 evaluations, the r × a problem 47 parameters over 196,608. Full rankings are in `results.json` and the tornado diagram is `tornado.png`.

Top of the relaxability-only ranking, by total effect:

| Parameter | S1 | ST | ST − S1 |
|---|---|---|---|
| C2 relaxability | 0.290 | 0.293 | +0.002 |
| C5 relaxability | 0.074 | 0.073 | −0.001 |
| C1 relaxability | 0.073 | 0.073 | +0.000 |
| C3 relaxability | 0.074 | 0.073 | −0.001 |
| E6 relaxability | 0.052 | 0.052 | +0.000 |
| E8 relaxability | 0.051 | 0.052 | +0.001 |

Top of the r × a ranking:

| Parameter | S1 | ST | ST − S1 |
|---|---|---|---|
| E2 adoptability | 0.170 | 0.171 | +0.001 |
| E1 adoptability | 0.170 | 0.170 | +0.000 |
| C2 relaxability | 0.154 | 0.155 | +0.001 |
| C5 relaxability | 0.050 | 0.050 | +0.001 |
| E6 relaxability | 0.045 | 0.043 | −0.003 |
| C1 adoptability | 0.039 | 0.039 | −0.000 |

Interaction shares are negligible everywhere, with the largest |ST − S1| about 0.003, so the balance score behaves additively over these ranges and first-order effects tell the whole story.

The spec's two conditions for the conclusion holding both pass. The gated constraints E5, E6, E7, C4 and C5 stay low in the ranking despite their high weights, with a maximum ST of 0.073 in the r-only model and 0.050 in the r × a model against leading values of 0.293 and 0.171, so the sign comes from how the constraints were classified rather than from how they were weighted. And the breakeven gaps for the pivotal parameters sit at 0.538 for E5 and E6 and 0.455 for C1 through C3, all above the 0.4 threshold.

One result deserves a sentence in the paper rather than the appendix. In the r-only model the variance of B is dominated by C2, whose sampling range is wide because the strict and central readings of the coordination evidence disagree, but in the r × a model the two largest drivers are the adoptability of E1 and E2, the enforcement side's data and entity-resolution constraints. Once adoptability is in the model, the conclusion depends most on how quickly enforcement can deploy what AI already makes possible, which is the same lever the FedRAMP variant moves and the same margin the consolidated memo's item 31 shows narrowing as BIS scales up.

## 6. Memo-informed robustness variants

The scores in the specification were fixed before the consolidated update memo of August 22, 2026 verified several changes in the evidence base, so the variants below re-run the central point with one-step re-scores keyed to memo item numbers. They are exploratory rather than replacements for the audited scores.

| Variant | Memo basis | B (r only) | B_a (r × a) |
|---|---|---|---|
| Baseline, central | — | +0.062 | +0.225 |
| V1 C2 r to 1.00 | Items 15–16, SWE-bench Pro "below 25%" now wrong, frontier near 80% | +0.096 | +0.250 |
| V2 C1 r to 1.00 | Items 23, 38, 39, agent incidents supply the missing class (b)-adjacent evidence | +0.096 | +0.259 |
| V3 Enforcement a up 0.25 | Item 31, BIS FY2027 overhaul, $450M and 1,077 positions | +0.062 | +0.121 |
| V4 E6 r to 0.25 | Item 39, agent-driven forensic assembly at Hugging Face | +0.033 | +0.194 |
| V5 C2 and C3 r to 1.00 | Items 14 and 18, METR prediction verified, OSWorld at or above human baseline | +0.130 | +0.285 |
| V6 Enforcement a up 0.25 and C2, C3 r down 0.25 | Items 31 and 19 combined, adversarial | −0.006 | +0.061 |

The memo's verified updates mostly push the score up rather than down. The stale counter-evidence the spec relied on for its strict readings of C2, the SWE-bench Pro figure the memo's item 16 calls badly wrong, was holding the circumvention side's scores down, so correcting it strengthens the conclusion. The one genuine pressure point is V6, which combines the enforcement-side scaling of item 31 with the reward-hacking discount of item 19 applied to the benchmark-dependent circumvention scores, and under that combination the relaxability-only score goes marginally negative, −0.006, while the r × a score stays positive at +0.061. This is the closest any memo-supported re-scoring comes to flipping the sign, and it says the paper's conclusion in the r-only framing rests on the benchmark evidence for C2 and C3 surviving the reward-hacking critique, which is exactly why the spec's instruction to place the item 19 caveat before the benchmark numbers, rather than after them, is the right ordering.

## 7. What goes in the paper

The prediction the paper can now report as tested is that the sign of the balance score survives every perturbation the specification defines. It holds across all six scenario cells, across 200,000 uniform draws per model with the probability of a positive score at 97.2 percent for the relaxability-only model and effectively one for the r × a model, and against every single-parameter excursion in the r × a model. What the analysis adds beyond confirmation is a ranking of what the conclusion actually depends on, and the answer differs by model in a way the paper can use. The r-only conclusion leans on the coordination evidence behind C2, which the update memo both strengthens through the corrected SWE-bench and METR figures of items 14 through 16 and qualifies through the reward-hacking findings of item 19. The r × a conclusion leans on enforcement adoptability, which connects the quantitative result to the paper's own policy recommendation, since the FedRAMP variant and the memo's item 31 describe the same lever, and the model says that lever cuts the balance score by more than half without reversing it.
