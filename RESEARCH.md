# Dormouse research notes

Seven studies, one collection. Each entry states the question, the number that exists, and
the reason not to over-read it. The status vocabulary is the one the papers use: **measured**
means a number and a protocol; **implemented** means the code runs and no quality number
exists; **withdrawn** means the paper reported a mechanism that was not running.

| study | question | result | status |
|---|---|---|---|
| [Count to Three](papers/count-to-three/) | does shared depth help, and does it beat stacked depth at equal FLOPs? | CE 5.2319 -> 4.8424 from 1 to 8 passes; 1.487 BPB for 96 layers against 1.507 for 12 x 8 | measured, one seed; contraction retracted |
| [Scan](papers/scan/) | does a document longer than the window survive a pass-per-slice scan? | carry probe +0.576 against +5.296; no quality number | withdrawn |
| [Sensitivity](papers/sensitivity/) | where does quantisation damage live? | block 0: 22% of parameters, 48% of damage; top fifth: 74%; fixed cost 0.18 MB | measured map; mixed run pre-fix |
| [Tape](papers/tape/) | can a tape copy beyond the training length? | 100% at 32, 82.4% at 64; 0% reverse | measured, one seed |
| [Delta Experts](papers/experts/) | does routing low-rank corrections buy capacity per byte? | loss 6.126 against 6.290, -0.164 for +4% bytes | measured, one seed |
| [Ternary against FP4](papers/quant/) | at equal file size, more 2-bit weights or fewer 4-bit weights? | 1.3423 against 1.4648 BPB | measured, one configuration |
| [Think Twice](papers/architecture/) | what fits and runs on one 16 GB GPU? | 18,805 tok/s eager, 21,948 graph; BPB 1.429; MMLU 17% | archived systems report |

## Count to Three: depth sharing

The model holds three blocks and applies them up to twelve times. The measured pass curve is
a held-out cross-entropy sweep on one checkpoint:

| passes | 1 | 2 | 4 | 8 |
|---|---|---|---|---|
| cross-entropy | 5.2319 | 5.0165 | 4.8815 | **4.8424** |
| relative to one pass | - | -4.1% | -6.7% | -7.4% |

Diminishing returns, but no reversal. A residual comparison is best at two passes (5.3001)
and worse at four (5.3393); the two forms are not step-matched, so the within-model curve is
the comparison.

At equal FLOPs, stacking wins: a 96-layer dense stack reached 1.487 BPB against 1.507 for 12
layers applied eight times at 5999 steps. The loop is a trade of compute for bytes. No
equal-bytes quality comparison is measured.

The pass curve predates the configuration parser fix. It was configured skip-free and ran the
residual block, because the loop-form field was one of thirteen that the parser did not read.
The numbers are a measurement of the loop that ran; the skip-free label is not established.
No post-fix pass-curve rerun exists.

### The contraction claim is retracted

The earlier claim that the skip-free loop is contractive, with operator norm 1.001, came from
finite differences over random directions. That estimator under-samples the top singular
direction. Power iteration on Jacobian-vector products gives 2.770 for the block map and 1.194
with the gate. Both are above one. Contraction is neither observed nor required for the pass
curve.

### Twelve defects from five audit waves

Five audit passes over the loop work found twelve defects: ten mechanisms that were declared
and never enabled, plus two measurement errors. The enablement list includes thirteen unparsed
configuration fields, `loop_form` applied only to the first pass, per-pass losses summed
instead of averaged, an unapplied spectral cap, untrained self-distillation, unread stagger and
stopping fields, a scan skipped when the window did not divide, a halo rounded to zero, and a
mixed-precision switch set to zero in every configuration. The measurement errors are the
1.001 contraction probe and the BPB denominator.

The lesson is the one sentence the paper keeps: a mechanism that is implemented and not
enabled is indistinguishable from one that does not exist. The guards are mechanical: a
round-trip parser test, unknown-key refusal, a counter that aborts with `MissingReport`, and
load-time refusal of scan combinations that the loop path owns.

## Scan: withdrawn

The scan paper described a pass-per-slice mechanism and reported BPB parity and a throughput
gain. The experiment behind it ran without the scan. The 2,048-token window divided by twelve
passes is 170.67, not a multiple of the KDA chunk of 64, and the old scan path skipped the scan
when the window did not divide evenly. Every "scan" number measured twelve passes over the same
slice. The paper is withdrawn; none of those numbers is restored here.

What is true now: the scan is implemented, it validates at load time that the slice width is a
positive multiple of the KDA chunk, it gives the remainder to the last slice, it rounds the
halo up to a whole chunk, it counts `loop_scan` and `loop_fwd`, and it refuses the per-pass
objective, self-distillation, the halting head, the tape, pass attention, depth sampling and
the mixing variants until that path is rewritten. Those are code properties, not quality
results.

The carry probe is the only surviving number. Replacing the first slice with noise moves the
later-slice loss by +0.576 under the scan carry and +5.296 under the one-pass control. The
carry is real and partial. It is not a long-document recall result.

## Sensitivity: where the damage lives

Quantising one block at a time to two bits shows that block 0 carries 48% of the total
cross-entropy damage. Sorting individual tensors by damage shows that the top fifth carries
74%, and half the model is below +0.03 nats. Block 0 holds 22% of the parameters.

The recipe is therefore to keep block 0 at four bits and the rest ternary. The measured cost
is 0.18 MB on a 7.44 MB file, so 7.62 MB. An earlier estimate said 2.5 MB and 9.9 MB; that
estimate assumed a much larger byte share for block 0 and is withdrawn. The 0.18 MB figure is
arithmetic on the measured 22% parameter share and the two bit widths.

The mixed run reached BPB 0.953 at 28k steps against 1.470 for the uniform arm at 24k. The arms
are not step-matched, and the BPB denominator was corrected after the runs (4.23 assumed, 3.64
measured, every earlier BPB 14% low). Both numbers predate the fix. The comparison is a
direction, not a measured win.

## Tape: one layer and 256 cells

A single GRU controller with a 256-cell tape, about 51k parameters, copies strings with greedy
decoding:

| length | 8 | 16 | 32 | 64 |
|---|---|---|---|---|
| curriculum 4-16 | 100% | 100% | 100% | 82.4% |
| trained on length 8 only | 100% | 39.5% | 0% | not tested |

The curriculum moves the horizon from 2x to 4x the largest training length. Reverse stays at
0% at every length after 4000 steps. What generalised is a scan-and-emit skill, not general
tape reasoning. One seed, one task, one model size. The mechanism is in the language model and
off by default; no language-model quality number exists for it.

## Delta experts: capacity for bytes

Three shared blocks, twelve passes, 1200 steps, one seed:

| model | parameters | file at 2 bits | loss |
|---|---|---|---|
| dense | 18.3M | 4.6 MB | 6.290 |
| + 32 delta experts (rank 32) | 19.1M | 4.8 MB | **6.126** |

That is -0.164 loss for +4% bytes at unchanged compute, or 2.6% relative. A 1200-step run
measures convergence speed as much as final quality; a longer comparison may shrink the gap.
The first "sparse" arm ran dense because the config key was never parsed, and the apparent
difference was seed noise; that failure is documented, and a regression test now reads a
shipped config and asserts the expert count.

## Ternary against FP4: equal file, different parameter counts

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
ternary SQNR is 6.45 dB with an MSE-optimal threshold, 5.03 dB with BitNet's mean-absolute
threshold, and 6.53 dB at the Lloyd bound; INT4 per-row is 18.32 dB, FP4 E2M1 group 32 is
19.90 dB, FP8 E4M3 is 31.50 dB. This is an equal-file comparison, not an equal-parameter one;
the FP4 arm also ran 4-bit activations with Hadamard rotation. The BPB values predate the
denominator fix and are 14% low in absolute terms.

## Think Twice: the earlier 106M stack

The archived architecture paper describes 18 layers of width 576: 14 KDA layers and 4 GQA
layers, plus a second pass over layers 5-14 with a learned write gate. On one RTX 5070 Ti a
whole training step sustains 18,805 tok/s eagerly and 21,948 tok/s under a captured CUDA graph,
a 1.17x gain. The loop2 flagship run holds a held-out BPB of 1.429 at 42.6M tokens seen. After
SFT the model writes in the assistant slot and the requested language (masked-stream BPB 0.734)
but scores 17% on MMLU, at chance, because the pilot corpus was 60% synthetic. The paper also
contains the withdrawn 1.001 contraction claim; the correction is in the loop paper and in the
README. Its BPB values use the old denominator.

## What none of these show

- Scale. The largest model here is about 106M parameters; none of this is a billion-parameter
  claim.
- Statistical strength. Each study is one seed or one training run unless stated. No error
  bars.
- A compute-matched win for looping. At equal FLOPs the dense stack wins.
- Long-document quality for scan. The paper is withdrawn and the recall experiment has not run.
- General tape reasoning, general MoE superiority, or FP4-in-general claims.
- Knowledge. MMLU at chance is the measured result for the SFT model, and the papers say so.

## Reproducing

`make all` builds every PDF. The figure scripts are committed with their PNGs and run on CPU
with matplotlib. The trained checkpoints and the full training stack are not part of this
repository, so the headline numbers are recorded in the papers and reports rather than
re-derived from shipped weights.
