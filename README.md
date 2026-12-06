# Dormouse papers

Dormouse is a lab building a small local language model, and this repository collects the
research documents behind it: the papers, the longer reports, the figures, and the ledger of
which mechanisms were measured, which only run, and which remain design. The work is
published with its negative results, including a withdrawn contraction claim, a task on which
the tape model scores zero, and comparisons where the proposed mechanism loses.

## Papers

| Paper | Question it answers | Headline number | Status |
|---|---|---|---|
| [Count to Three](papers/count-to-three/) | Does looping three shared blocks improve held-out loss with more passes, and does the loop beat a dense stack at equal FLOPs? | Held-out cross-entropy 5.2319 / 5.0165 / 4.8815 / 4.8424 at 1 / 2 / 4 / 8 passes; at equal FLOPs the loop reaches 1.507 BPB against 1.487 for the dense stack. | Published; contraction claim retracted |
| `papers/scan/` | does a document longer than the window survive? | scan matches one pass on BPB (1.663 vs 1.647) and runs at 32 150 tok/s against 24 253; the carry moves the loss by +0.576 against +5.296 | measured |
| [Tape](papers/tape/) | Can a one-layer controller with a 256-cell tape copy strings longer than its training lengths? | 100% exact copy at length 32 and 82.4% at length 64 after a 4-16 curriculum; reverse is 0% at every length. | Published; one seed |
| [Delta Experts](papers/experts/) | Do per-token low-rank corrections add capacity without adding per-token compute? | Loss 6.126 against 6.290, a change of -0.164 for +4% bytes, at one seed. | Published; one seed |
| [Ternary against FP4](papers/quant/) | At equal file size, do 2-bit ternary weights with more parameters beat 4-bit FP4 weights with fewer? | Dense ternary reaches 1.3423 BPB against 1.4648 for FP4 at equal file size. | Published; one configuration |
| [Think Twice](papers/architecture/) | Which architecture and systems choices let a 106M-parameter model train and run on one 16 GB GPU? | No single headline number; the paper reports architecture, throughput, memory and training curves. | Archived; earlier paper, contains the withdrawn 1.001 claim |

## What each document is

- `papers/count-to-three/`: the main paper (`main.tex`, `main.pdf`) and a technical report
  (`technical.tex`, `technical.pdf`) on depth sharing and the loop pass curve, plus the long
  report (`REPORT.md`) and the figure script.
- `papers/tape/`: the paper and long report on a one-layer GRU controller with a 256-cell
  tape, plus its figure script.
- `papers/experts/`: the paper and long report on 32 rank-32 delta experts, plus its figure
  script.
- `papers/quant/`: the paper and long report on ternary and FP4 training at equal file size,
  plus its figure script.
- `papers/architecture/`: the earlier 106M-parameter architecture paper, with source, PDF,
  bibliography and figures.
- `RESEARCH.md`: the release overview of the four studies, with the short result for each and
  the limits that apply to all of them.
- `technologies.md`: the mechanism ledger. Each entry is marked measured, implemented or
  design, with the number that exists and the limitation that comes with it.
- `figures/`: every figure as a PNG, named `<paper>-<name>.png` so the source paper is
  visible from the filename.

## Retractions and corrections

The operator-norm 1.001 contraction claim in the loops work and in the earlier architecture
paper is withdrawn. Power iteration on the same trained weights gives 2.770 for the block map
and 1.194 with the gate, both above one. Contraction is neither observed nor required for the
pass curve.

Every loop number in this collection predates the configuration-parser fix described in
`technologies.md`. Before that fix, thirteen `ModelConfig` fields had no parser and the model
trained without them, so the skip-free label on the pass curve is not established. The
numbers are kept as measurements of the residual form that actually ran.

## How to reproduce

```sh
make all
```

This runs `pdflatex -interaction=nonstopmode -halt-on-error` twice on every paper. Each PDF
lands next to its source:

- `papers/count-to-three/main.pdf` and `papers/count-to-three/technical.pdf`
- `papers/tape/main.pdf`
- `papers/experts/main.pdf`
- `papers/quant/main.pdf`
- `papers/architecture/main.pdf`

The build needs a TeX Live installation with the packages the preambles use (`geometry`,
`mathptmx`, `microtype`, `amsmath`, `booktabs`, `graphicx`, `xcolor`, `tikz`, `natbib`,
`hyperref`, `caption`, `placeins`) and no GPU. The figure scripts need Python with
matplotlib, but the PNGs are committed, so the papers build without running them.

## What is not here

- No cluster-scale results. Every run used one GPU, a 16 GB RTX 5070 Ti.
- Single seeds for the experts result, and most studies here are one training run. There are
  no error bars.
- No claim of beating any named model. The comparisons are within this project, or against a
  dense stack and a different quantization format under stated conditions.
- No checkpoints and no training stack. The headline numbers are recorded in the papers and
  reports rather than re-derived from shipped weights.
