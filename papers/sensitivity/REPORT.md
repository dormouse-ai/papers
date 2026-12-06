# Where the quantisation damage lives

2026-12-06. Corrected after the file-cost arithmetic and the BPB denominator were re-checked.

## Claim

Quantisation damage is concentrated. On a 17.8M-parameter ternary model, block 0 carries 48% of
the total cross-entropy damage while holding 22% of the parameters. The most sensitive fifth of
the weights carries 74%. Half the model is below +0.03 nats of damage.

The recipe follows: keep block 0 at four bits and the rest ternary. The measured cost is
0.18 MB on a 7.44 MB file, so 7.62 MB. An earlier estimate said 2.5 MB and 9.9 MB; that
estimate assumed a much larger byte share for block 0 and is withdrawn.

## The measurement

The model is three shared blocks at d=768 with 12 loop passes, a factored table at rank 128 and
ternary weights trained from scratch. Quantise one block at a time to two bits, restore it, and
record the change in heldout cross-entropy against the unquantised model. Block 0 moves the loss
far more than the other two combined.

A second measurement sorts individual tensors by damage. The worst fifth explains 74% of the
total; half the model is below +0.03 nats.

## Why this shape is expected

A quantisation error at layer i reaches the output multiplied by the gain of everything after
it. With per-weight error proportional to 2^-2b and amplification A_i, minimising the total
under a bit budget gives

    b_i = 1/2 log2(A_i / lambda)

Bits grow logarithmically with amplification. A layer ten times more consequential deserves one
more bit, not ten times the precision. Uniform allocation spends most of the file on weights
that do not need it.

## The cost, corrected

Block 0 holds 22% of the parameters. Moving that share from two to four bits adds 0.18 MB to the
7.44 MB file, so 7.62 MB. The earlier 2.5 MB figure treated block 0 as a much larger share of
the stored bytes than it is. At two bits per weight the file is dominated by the body and the
factored table, and the first block is a fifth of the parameters.

## The mixed run

One mixed run reached BPB 0.953 at 28k steps. The uniform ternary arm reached 1.470 at 24k
steps. The arms are not step-matched. The BPB denominator was corrected after both runs: the old
denominator assumed 4.23 bytes per token, the corpus measures 3.64, so both values are 14% low
in absolute terms. Report the pair as a direction, not as a measured win.

| arm | block 0 bits | steps | BPB (pre-fix denominator) |
|---|---|---|---|
| uniform ternary | 2 | 24k | 1.470 |
| block 0 at four bits | 4 | 28k | 0.953 |

## What is measured and what is not

Measured: the sensitivity map, the 48%/74% split, the 22% parameter share. Arithmetic on a
measured input: the 0.18 MB cost. Not measured: a step-matched, multi-seed, denominator-correct
comparison against uniform ternary. The mixed run is one configuration, one seed, and not
step-matched.

## The defect

The mixed-precision switch existed in the code and was set to zero in every configuration, so
the measurement that motivated it never reached a training run. A mechanism that is implemented
and not enabled is indistinguishable from one that does not exist. The guard is a configuration
test that asserts the block-0 bit width reaches the builder, plus a file-size check that fails
when the bytes do not move.

## Prior art

BitNet (arXiv:2310.11453), BitNet b1.58 (arXiv:2402.17764), ParetoQ (arXiv:2502.02631), GPTQ
(arXiv:2210.17323), AWQ (arXiv:2306.00978).
