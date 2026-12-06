# dormouse research notes

Four small, self-contained studies from the dormouse project. Each repository has a README,
a longer report in `research/REPORT.md`, a LaTeX paper in `paper/main.pdf`, an Apache-2.0
license, and a `CITATION.cff`.

They are measurements on small models, not product claims. Several report negative results.
Read the "what this does not show" section of each before quoting a number.

| repository | one-line result |
|---|---|
| [dormouse-loops](https://github.com/dormouse-ai/dormouse-loops) | More passes help a skip-free loop; the loop is not contractive, and an earlier contraction claim is retracted. |
| [dormouse-tape](https://github.com/dormouse-ai/dormouse-tape) | A one-layer GRU with a 256-cell tape copies at 4x its training length, and fails to reverse. |
| [dormouse-experts](https://github.com/dormouse-ai/dormouse-experts) | 32 rank-32 delta experts buy 0.164 loss for 4% more bytes, one seed. |
| [dormouse-quant](https://github.com/dormouse-ai/dormouse-quant) | At equal file size, 2-bit ternary beats 4-bit FP4 by 0.12 BPB. |

## dormouse-loops: depth sharing

A 12k-step skip-free checkpoint and a 4k-step residual checkpoint, held-out cross-entropy at
evaluation. The pass curve is the within-model comparison; the two forms are not step-matched.

| passes | 1 | 2 | 4 | 8 |
|---|---|---|---|---|
| skip-free | 5.2319 | 5.0165 | 4.8815 | **4.8424** |
| relative to 1 pass | - | -4.1% | -6.7% | -7.4% |
| residual | 5.3522 | **5.3001** | 5.3393 | not tested |

The skip-free form improves monotonically from one to eight passes. The residual form is best
at two passes and worse at four.

At equal FLOPs, stacking parameters wins: a 96-layer dense stack reaches 1.487 BPB against
1.507 BPB for an eight-pass loop over 12 layers at 5999 steps. The loop is a bytes trade, not
a compute efficiency. No equal-bytes quality comparison is reported.

### Correction: the loop is not contractive

An earlier version of this work claimed the skip-free loop had operator norm 1.001 and that
contraction explained the pass curve. **That claim is retracted.**

Finite differences over random directions under-sampled the top singular direction by about
2.8x. Power iteration on the same trained weights gives:

| measurement | norm of one pass |
|---|---|
| skip-free block map, power iteration | 2.770 |
| skip-free gated update, power iteration | 1.194 |
| skip-free block, random-probe finite difference (withdrawn) | 1.001 |

Both power-iteration values are above one. Contraction is neither observed nor required. What
survives is the pass curve and the equal-FLOPs comparison. Prior work on loop geometry and
convergence exists (Rotate the Loop, arXiv:2610.14030; Attractor Models, arXiv:2605.12466;
Loop-Count Schedules, arXiv:2611.29704); no novelty is claimed for contraction or for
convergence as a requirement.

## dormouse-tape: one-layer tape machine

A single GRU controller, a 256-cell tape, about 51k parameters. Copy task, greedy decoding,
exact match.

| length | 8 | 16 | 32 | 64 |
|---|---|---|---|---|
| curriculum 4-16 | 100% | 100% | **100%** | **82.4%** |
| trained on length 8 only | 100% | 39.5% | 0% | not tested |

The curriculum moves the horizon from 2x to 4x the largest training length. The negative
result is as important as the positive one:

| task | 8 | 16 | 32 | 64 |
|---|---|---|---|---|
| copy | 100% | 100% | 100% | 82.4% |
| reverse | 0% | 0% | 0% | 0% |

Reverse stays at zero under the same curriculum after 4000 steps. What generalised is a
scan-and-emit skill, not general tape reasoning. One seed, one task, one model size. The tape
and heads follow the Neural Turing Machine (arXiv:1410.5401).

## dormouse-experts: delta experts

Three shared blocks, twelve passes each, 1200 steps, same data, **one seed**:

| model | parameters | file at 2 bits | loss |
|---|---|---|---|
| dense | 18.3M | 4.6 MB | 6.290 |
| + 32 delta experts (rank 32) | 19.1M | 4.8 MB | **6.126** |

That is -0.164 loss for +4% bytes at unchanged compute, or 2.6% relative. A 1200-step run
measures convergence speed as much as final quality; a longer comparison may shrink the gap.
The mechanism does not buy speed (about 0.4% extra FLOPs), does not shrink the file, and cannot
add facts. The scaling table in the repository is arithmetic, not a measurement.

The work also documents a silent failure: the first "sparse" arm ran dense because the config
key was never parsed, and the loss difference was seed noise. A regression test now reads a
shipped config and asserts the expert count.

Prior art: mixture-of-experts routing (arXiv:1701.06538, arXiv:2101.03961) and low-rank
adaptation (arXiv:2106.09685). A per-token low-rank correction is close to a routed LoRA.

## dormouse-quant: ternary against FP4

Both arms trained from scratch, same data, same steps, equal file size to within 1%:

| arm | parameters | file | steps | BPB |
|---|---|---|---|---|
| ternary, dense FFN | 106.5M | 32.3 MB | 2599 | **1.7689** |
| FP4 E2M1, rank 256 FFN | 70.0M | 32.1 MB | 2599 | 1.9728 |
| ternary, dense FFN | 106.5M | 32.3 MB | 5199 | **1.4702** |
| FP4 E2M1, rank 256 FFN | 70.0M | 32.1 MB | 5199 | 1.6013 |
| ternary, dense FFN | 106.5M | 32.3 MB | 5999 | **1.3423** |
| FP4 E2M1, rank 256 FFN | 70.0M | 32.1 MB | 5999 | 1.4648 |

The gap narrows from 0.204 BPB at 2599 steps to 0.123 at 5999. Two bits per weight is half the
storage of four, so the same file holds more parameters. Per weight FP4 is more accurate:

| format | SQNR |
|---|---|
| ternary, BitNet threshold | 5.03 dB |
| ternary, MSE-optimal threshold | 6.45 dB |
| ternary, Lloyd-optimal | 6.53 dB |
| INT4, per-row | 18.32 dB |
| FP4 E2M1, group 32 | 19.90 dB |
| FP8 E4M3 | 31.50 dB |

This is an equal-file comparison, not an equal-parameter one. The FP4 arm also ran 4-bit
activations with Hadamard rotation, which the ternary arm did not; the claim is about this
configuration, not FP4 in general. Prior art: BitNet (arXiv:2310.11453), BitNet b1.58
(arXiv:2402.17764), precision scaling laws (arXiv:2411.04330), MXFP4 (arXiv:2310.10537).

## What none of these show

- Scale. The largest model here is about 106M parameters; none of the results is a
  billion-parameter claim.
- Statistical strength. Each study is one seed or one training run unless stated; no error
  bars.
- A compute-matched win for looping. At equal FLOPs, the dense stack wins in the loops study.
- General tape reasoning, general MoE superiority, or FP4-in-general claims. The negative
  results and confounds are part of the release.

## Reproducing

Each README has a short command. The loops toy and the tape/experts/quant modules run on CPU
with PyTorch. The trained checkpoints and the full training stack are not part of these
repositories, so the headline numbers are recorded in `research/REPORT.md` and the paper
rather than re-derived from a shipped checkpoint.
