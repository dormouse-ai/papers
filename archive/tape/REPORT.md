# A one-layer tape machine generalises beyond its training length

2026-12-05. The controller is a single GRU cell (one layer), the memory is a 256-cell tape
with read/write heads, and the task is copying a random string.

## Results

Trained on a curriculum of lengths 4-16, evaluated greedy on exact match:

| length | exact match |
|---|---|
| 8 | 100% |
| 16 | 100% |
| 32 | 100% |
| 64 | 82.4% |

Without the curriculum, trained only on length 8: 100% / 39.5% / 0% at 8 / 16 / 32.
The curriculum moved the horizon from 2x to 4x, and the 32 result is exact.

## Why this matters

A transformer with fixed depth and a fixed window cannot copy a string longer than its
window at any parameter count: the computation is bounded. A tape removes the bound, and
this is the first measurement on our stack where a one-layer model beats what depth alone
can do.

It is also the smallest model in the project: one GRU cell, a 256-cell tape, about 51k
parameters in total.

## What is not shown

- One task (copy), one seed. Sort, reverse and arithmetic are untested.
- The controller is a GRU, not a block from our stack; nothing here says the tape helps
  language modelling.
- 64 is 4x the largest training length, not unbounded.
- No comparison against a transformer at matched parameters.

## Negative results, same curriculum

| task | 8 | 16 | 32 | 64 |
|---|---|---|---|---|
| copy | 100% | 100% | 100% | 82.4% |
| reverse | 0% | 0% | 0% | 0% |

Reversal needs a direction switch the copy task never requires, and 4000 steps did not learn
it. The result above is therefore task-specific: what generalised is a scan-and-emit loop,
not a general purpose tape computer.

## Prior art

The tape and heads follow the Neural Turing Machine (Graves et al., 2014, arXiv:1410.5401).
The differentiability, soft read and write are from that line of work; this report is a small
reproduction on a copy task, not a new architecture.

## Reproduction

`python src/turing.py --train 16 --test 8 16 32 64 --steps 6000 --curriculum --device cpu`
