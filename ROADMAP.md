# Roadmap

The collection has more mechanisms than measurements. This file lists the measurements that
would change a conclusion, in the order they should run. Nothing here is a promise, and a
negative result closes an item rather than opening a new one.

## The metric

Not MMLU. The constraint is a 7.44 MB file on one 16 GB GPU, so the metric is quality per
megabyte at a stated compute budget. Every experiment below reports held-out BPB, file size,
tokens per second and the step budget together. A BPB without its denominator and its byte
count is not a result.

## 1. Re-score every BPB with the corrected denominator

The denominator assumed 4.23 bytes per token; the corpus measures 3.64. Every earlier BPB is
14% low. Recompute the tables in the ternary/FP4, sensitivity and architecture papers from the
recorded nats and token counts, publish the old and new values side by side, and state which
comparisons survive. This is bookkeeping, not a new run, and it comes first because every
other BPB result inherits the error.

**Done when:** every BPB in the collection has one denominator, named in the paper, and the
README table carries corrected absolute values where a comparison is quoted.

## 2. The post-fix pass curve

The published pass curve predates the parser fix and describes the residual loop. Run one
converged checkpoint at 1, 2, 4, 8 and 12 passes after the fix, with the round-trip parser
test and the mechanism counters enabled. Report the skip-free form and the residual form as
separate arms, step-matched. This is the experiment that decides whether the pass curve is a
property of the loop or of the residual block that actually ran.

**Done when:** both forms have a monotone-or-not curve at the same step count, and the
per-pass counters show every pass ran.

## 3. Scan recall on a document longer than the window

Place a fact at the start of a 16,384-token document, ask for it at the end, and compare scan
against truncation, a KV cache and a one-pass model. Report answer accuracy, BPB on the
document, and peak memory. The scan paper stays withdrawn until this exists. The carry probe
(+0.576 against +5.296) says information crosses the slice boundary; it does not say the model
can use it for recall.

**Done when:** scan beats truncation on recall at equal memory, or the mechanism is recorded
as a negative result.

## 4. Sensitivity: a step-matched mixed run

The mixed run reached BPB 0.953 at 28k steps against 1.470 at 24k, with the old denominator.
Run both arms to the same step count and the same token budget, score both with 3.64 bytes per
token, and use at least two seeds. The file cost is already measured: block 0 is 22% of the
parameters and the four-bit block adds 0.18 MB.

**Done when:** the mixed arm has a step-matched, denominator-correct comparison against
uniform ternary, or the recipe is recorded as unproven.

## 5. Equal bytes, not equal FLOPs

At equal FLOPs, stacked depth wins (1.487 against 1.507 BPB). The open question is the other
axis: at a fixed byte budget, how far does shared depth go before stacked depth catches up?
The one-seed, 1200-step pilot suggests 3 blocks x 12 passes beats 18 blocks x 2 passes at 2.5x
fewer parameters. That pilot measures convergence speed as much as final quality.

The design: one axis, four arms, three seeds, equal tokens and equal compute per token.

| arm | blocks | passes | block applications | file at 2 bits |
|---|---|---|---|---|
| A | 18 | 2 | 28 | 11.7 MB |
| B | 6 | 6 | 36 | 6.0 MB |
| C | 3 | 12 | 36 | 4.6 MB |
| D | 1 | 36 | 36 | 3.6 MB |

**Done when:** the per-byte curve has error bars and a measured crossover, or the pilot does
not survive three seeds.

## 6. Tape at four times the training length, and in the model

The copy result is 100% at 32 and 82.4% at 64 after a 4-16 curriculum, with reverse at 0%.
Repeat it on sort and addition, and then wire the tape into a language-model run with the
mechanism counter on. The current tape is off by default and has no language-model quality
number.

**Done when:** a second task generalises, or the tape is recorded as a copy-specific skill.

## 7. Multi-seed the experts

Delta experts buy -0.164 loss for +4% bytes at 1200 steps, one seed. The first "sparse" arm
ran dense because the config key was never parsed, so the effect needs a clean multi-seed
replication before it is quoted as a mechanism result.

**Done when:** three seeds agree on the sign and the interval excludes zero, or the effect is
recorded as seed noise.

## What would make the collection wrong

- A post-fix pass curve that is flat or reversed at a converged checkpoint. The loop keeps its
  bytes argument only if the curve survives the fix.
- Scan recall at or below truncation. The mechanism then has a carry probe and no use case.
- A step-matched sensitivity run where the four-bit block does not beat uniform ternary. The
  allocation rule is arithmetic; the recipe would remain unproven.
- An equal-bytes sweep where stacked depth wins at every size. The project's central claim
  would narrow to ternary storage and the architecture report.
- A denominator-corrected rerun that reverses a published comparison. The comparison, not just
  the absolute number, would be retracted.
