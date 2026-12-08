# Think Twice: a 106M stack on one 16 GB GPU

Status: archived. This is the earlier architecture report. It contains the withdrawn 1.001
contraction claim; the correction is in the loop paper and in the root README.

## What the model is

A 106M-parameter decoder-only stack: 18 layers of width 576, 14 KDA layers and 4 GQA layers,
plus a second pass over layers 5-14 with a learned write gate. The second pass raises effective
depth from 18 to 28 block evaluations without adding a layer. A separate 640-wide bench tests
MoD (route the top half of tokens through every second block) and MoR (route the second pass).

## Systems results

- Whole-step throughput on one RTX 5070 Ti: 18,805 tok/s eager, 21,948 tok/s under a captured
  CUDA graph, a 1.17x gain. The gain is host-launch overhead; the kernels and arithmetic are the
  same.
- Block-wise 8-bit AdamW stores optimizer moments in 2.00 bytes per parameter against 8.00 for
  fp32, a 4.0x reduction. This is a memory result, not a throughput result.
- FP8 did not speed the step (14,282 against 15,291 tok/s for bf16) and cost 0.0025 BPB.
- Three seeded 200-step runs put Muon 0.0168 BPB behind AdamW at its best learning rate, so
  AdamW remains the optimizer.

## Eight-arm bench

At one 18-layer, width-640 geometry, batch 1, sequence 8,192, 20 steps per arm:

| arm | tokens/s | relative |
|---|---|---|
| plain | 29,905 | 1.00x |
| fused | 31,652 | 1.06x |
| loop2 | 23,240 | 0.78x |
| kda+gqa | 24,868 | 0.83x |
| mod | 38,860 | 1.30x |
| mor | 21,019 | 0.70x |
| mod+loop | 28,620 | 0.96x |
| kda+loop | 18,443 | 0.62x |

MoD is the only arm that gains throughput. Loop2 costs 22.3%; the full hybrid with loop2 costs
38.3%. The BPB column in the paper is a 20-step parity check on identical random batches, not a
quality ranking.

## Quality and its limits

After 894M tokens of pretraining and one SFT epoch the model writes in the assistant slot and
the requested language (masked-stream BPB 0.734), but scores 17% on MMLU, at chance. The pilot
corpus was 60% synthetic data drawn from 58k source articles; a rebalanced corpus and 2.86B
tokens under the same weights are the response. The loop2 flagship run reached held-out BPB
1.429 at 42.6M tokens seen. The BPB values predate the denominator correction (4.23 assumed,
3.64 measured) and are 14% low in absolute terms.

## The correction

The paper's contraction discussion reports 1.001 from finite differences over random directions.
That estimate under-sampled the top singular direction by about 2.8x. Power iteration on the same
trained weights gives 2.770 for the block map and 1.194 with the gate, both above one.
Contraction is neither observed nor required for the pass curve. The 1.001 should not be quoted.

## What is not measured

No completed 2B-token held-out result for the hybrid, no downstream evaluation beyond the
at-chance MMLU number, no multi-GPU run, and no 127M run of the ternary TSCT variant. The paper
lists these as missing evidence rather than filling them in.
