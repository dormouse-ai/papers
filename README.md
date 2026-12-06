# Dormouse papers

Dormouse is a lab building a small local language model: 17.8M ternary parameters in a
7.44 MB file, trained on one 16 GB consumer GPU. This repository collects the papers behind
that work. Each paper states what was measured, what was only implemented, and what failed.
The collection is deliberately smaller than the list of mechanisms: a withdrawn paper, a
retracted contraction claim, and a set of negative results are part of the record.

## Papers

| Paper | Question it answers | Headline number | Status |
|---|---|---|---|
| [Count to Three](papers/count-to-three/) | Does looping three shared blocks improve held-out loss with more passes, and does the loop beat a dense stack at equal FLOPs? | Cross-entropy 5.2319 / 5.0165 / 4.8815 / 4.8424 at 1 / 2 / 4 / 8 passes. At equal FLOPs, 96 layers reach 1.487 BPB against 1.507 for 12 layers x 8 passes. | Published; contraction claim retracted; pass curve predates the parser fix |
| [Scan](papers/scan/) | Does a document longer than the window survive a pass-per-slice scan? | Withdrawn. The only surviving number is the carry probe: +0.576 under scan against +5.296 for the one-pass control. | Withdrawn; the run did not scan |
| [Sensitivity](papers/sensitivity/) | Where does quantisation damage live, and what does it cost to protect that part? | Block 0 is 22% of parameters and 48% of the damage; the top fifth of weights carries 74%. Keeping block 0 at four bits costs 0.18 MB on 7.44 MB. | Published; mixed run predates the BPB denominator fix |
| [Tape](papers/tape/) | Can a one-layer controller with a 256-cell tape copy strings longer than its training lengths? | 100% exact copy at length 32 and 82.4% at length 64 after a 4-16 curriculum; reverse is 0% at every length. | Published; one seed |
| [Delta Experts](papers/experts/) | Do per-token low-rank corrections add capacity without adding per-token compute? | Loss 6.126 against 6.290, a change of -0.164 for +4% bytes. | Published; one seed |
| [Ternary against FP4](papers/quant/) | At equal file size, do 2-bit ternary weights with more parameters beat 4-bit FP4 weights with fewer? | Dense ternary reaches 1.3423 BPB against 1.4648 for FP4 at equal file size. | Published; one configuration; BPB predates the denominator fix |
| [Think Twice](papers/architecture/) | Which architecture and systems choices let a 106M-parameter model train and run on one 16 GB GPU? | 18,805 tok/s eager and 21,948 tok/s under a captured graph; held-out BPB 1.429 at 42.6M tokens; MMLU 17%, at chance. | Archived; earlier paper; contains the withdrawn 1.001 claim |

## Retractions and corrections

**Loop contraction.** The claim that the skip-free loop is contractive, with operator norm
1.001, is withdrawn. The 1.001 came from finite differences over random directions, which
under-sampled the top singular direction by about 2.8x. Power iteration on the same trained
weights gives 2.770 for the block map and 1.194 with the gate. Both are above one. Contraction
is neither observed nor required for the pass curve.

**Scan paper.** The scan paper is withdrawn, not corrected in place. The 2,048-token window
divided by twelve passes is 170.67, not a multiple of the KDA chunk of 64. The old scan path
skipped the scan when the window did not divide evenly, so every "scan" number in that paper
measured twelve passes over the same slice. No BPB, throughput or parity number from it should
be quoted. The carry probe is the only number that survives: replacing the first slice with
noise moves the later-slice loss by +0.576 under the carry against +5.296 for the one-pass
control. That is a probe of the carry, not a long-document result.

**BPB denominator.** An earlier denominator assumed 4.23 bytes per token. The corpus measures
3.64. Every BPB computed with the old denominator is 14% low: the equal-FLOPs comparison, the
ternary-against-FP4 comparison, and the scan numbers before the paper was withdrawn. A
comparison between two arms that share the denominator keeps its direction; the absolute
values do not. The mixed-precision run in the sensitivity paper (BPB 0.953 at 28k steps against
1.470 at 24k) predates the correction and is reported as a direction, not a measured win.

A fourth class is not a retraction but a defect record: five audit waves found twelve defects
in the loop work, ten of them mechanisms that were implemented and never enabled. A mechanism
that is implemented and not enabled is indistinguishable from one that does not exist. The
list and the guards are in [Count to Three](papers/count-to-three/) and in
[technologies.md](technologies.md).

## How to reproduce

```sh
make all
```

This runs `pdflatex -interaction=nonstopmode -halt-on-error` twice on every `main.tex` (and on
the count-to-three technical note). Each PDF lands next to its source. `make clean` removes
the aux/log files.

The build needs a TeX Live installation with `geometry`, `mathptmx`, `microtype`, `amsmath`,
`booktabs`, `graphicx`, `xcolor`, `tikz`, `natbib`, `hyperref`, `caption`, `placeins` and
`enumitem`. No GPU and no Python are needed for the PDFs: the PNGs are committed.

To regenerate a figure:

```sh
python3 papers/count-to-three/figures/make.py
python3 papers/scan/figures/make.py
python3 papers/sensitivity/figures/make.py
python3 papers/tape/figures/make.py
python3 papers/experts/figures/make.py
python3 papers/quant/figures/make.py
python3 papers/architecture/figures/make.py
```

The scripts need matplotlib. The root `figures/` directory holds a copy of every paper figure
as `<paper>-<name>.png`.

## What is not here

- No cluster-scale results. Every run used one 16 GB RTX 5070 Ti.
- Single seeds for most results; the tape, experts and sensitivity studies are one training
  run each. There are no error bars.
- No long-document recall measurement. The scan paper is withdrawn and the recall experiment
  has not been run.
- No equal-bytes quality comparison for the loop. The measured equal-FLOPs comparison goes
  the other way.
- No checkpoints and no training stack. The headline numbers are recorded in the papers and
  reports rather than re-derived from shipped weights.
- No claim of beating a named model. The architecture paper's MMLU result is at chance, and
  it says so.
