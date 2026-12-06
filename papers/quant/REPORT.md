# Ternary against FP4 at equal file size

2026-12-05.

## Protocol

Two arms, from scratch, same corpus, same token budget, equal file size to within 1%:

| | ternary | FP4 |
|---|---|---|
| weights | ternary, straight-through | E2M1, group-32 scale |
| FFN | dense | low-rank 256 |
| parameters | 106.5M | 70.0M |
| file at the stored widths | 32.3 MB | 32.1 MB |
| context, batch | 8192, 1 | 8192, 1 |
| optimizer | AdamW | AdamW |

## Result

BPB 1.7689 / 1.4702 / 1.3423 at 2599 / 5199 / 5999 steps for ternary against 1.9728 /
1.6013 / 1.4648 for FP4. The gap narrows from 0.2039 BPB at the first checkpoint to 0.1225 at
the last.

## Known confound

The FP4 arm also ran 4-bit activations with Hadamard rotation (`hbit_bits=4`), which the
ternary arm did not. A follow-up with `hbit_bits=0` would separate weight precision from
activation quantisation. Until that runs, the honest claim is "this FP4 configuration", not
"FP4 in general".

## What the per-weight numbers say

FP4 E2M1 at group 32 gives 19.90 dB SQNR on live weights against 6.45 dB for a
MSE-optimal ternary. Per weight FP4 is far more accurate. The equal-file result is not a
contradiction: it says that at a 32 MB budget, the parameter count that 2 bits buys is worth
more than the per-weight precision that 4 bits buys, at 100M parameters.

## What would change the answer

- A larger model, where per-weight precision matters more than count.
- A task where precision matters more than coverage (long arithmetic, exact copying).
- Removing the activation-quantisation confound above.

## Prior art

Ternary and low-bit formats have a long literature. BitNet (Wang et al., 2023,
arXiv:2310.11453) and BitNet b1.58 (Ma et al., 2024, arXiv:2402.17764) establish ternary
training; the precision scaling laws of Kumar et al. (2024, arXiv:2411.04330) frame the
bits-per-parameter trade; the MXFP4 format is specified by Rouhani et al. (2023,
arXiv:2310.10537). This report measures one equal-file comparison, not a new format.

## Reproduction

The two configs are in the training repository and are not part of this release. 6000 steps
each, context 8192, batch 1.
