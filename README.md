# Dormouse research records

Research records from a single-GPU lab. Training runs used one 16 GB RTX 5070 Ti; the release
benchmark ran on one Xeon CPU thread. Every number on this page is traceable to a file in
`train/research/`. The front page lists only work whose numbers are current and defensible.
Superseded papers and plans are in `archive/` and are not linked as current work. Nothing has
been deleted.

## The fourteen negative results

These are the credibility asset. Each mechanism was implemented, measured, and found not to do
what it claimed. A negative result is a result; it closes a line of work instead of opening one.

| # | Mechanism | Claim | Measured result | Source |
|---|---|---|---|---|
| 1 | Depth beyond two passes | More passes add depth | Pass cosine is 0.978 from pass 1 to 2 and 0.999 by pass 4 to 5; the residual form saturates at 2 passes, and 6 passes diverge | `DEPTH-CLOSED.md` |
| 2 | Skip-free loop | A monotone pass curve without an identity path | Hidden state constant across positions, passes 2 to 12 differ by 6e-8, one token wins every position; after state normalisation BPB is 2.295 against 1.662 for the residual form | `TECHNOLOGIES.md` |
| 3 | Tape between passes | Carries intermediate state between passes | 0.03% of the state norm (700.8 against 2,027,484); pass cosine 0.999 | `DEPTH-CLOSED.md` |
| 4 | Additive anchor | Gives each pass a distinct role | 0.35% of the signal; loss change -0.00002 | `DEPTH-CLOSED.md`, `LOOP-FINAL.md` |
| 5 | Lambda per pass | Learns how to mix passes | Lambda did not move; 0 measured change, decorative | `DEPTH-CLOSED.md` |
| 6 | Scan as depth | More passes mean more depth | Scan gives depth 1 per token; 2,048 / 12 = 170.67, not a multiple of the KDA chunk 64, so the old path skipped the scan entirely. The paper is withdrawn | `SCAN-IS-CONTEXT.md`, `TECHNOLOGIES.md` |
| 7 | Token cascade | 5.8x speedup | 0x speedup; +0.057 BPB and -14% throughput | `BEST-CONFIG.md`, `WHAT-LIVES.md` |
| 8 | Token merge (25%) | 2 to 4x fewer FLOPs | +0.207 BPB, no speedup | `CHEAP-PRETRAIN.md`, `BEST-CONFIG.md` |
| 9 | Memory-FFN without load balancing | 1,600x capacity | Router collapses to 4 live rows of 100,000; 0.07% accuracy | `FACTS-IN-WEIGHTS.md`, `WHAT-LIVES.md` |
| 10 | Flip optimizer | Discrete training | -2 BPB (worse) | `AUDIT-IMPLEMENTED.md` |
| 11 | Novelty ordering | Curriculum by novelty | +0.174 BPB against web order | `BEST-CONFIG.md` |
| 12 | Verified data / 50 | One verified token equals 50 web tokens | About 1x: the 2% verified arm is +0.0041 +/- 0.0041 BPB against web-only, and 0/114 exact answers | `VERIFIED-DEAD.md` |
| 13 | Multi-token prediction | 1.7x data efficiency | Shared head +0.40 to +0.62 BPB; separate head within 0.0064 BPB at 2.4x slower; t+2 acceptance 10.84% against a 40% threshold | `MTP-DEAD.md` |
| 14 | 2:4 sparsity from trained weights | Convert a trained model to 2:4 | 33.2% zeros, 40.4% of groups qualify; conversion zeros 20% of the current nonzeros; file -37.5% but nonzero density only +1.12x | `CHEAP-PRETRAIN.md` |

## Measurement discipline

Six mechanisms looked enabled and were inert. Each one was caught by checking what actually ran,
not by reading the configuration. The checklist is publishable on its own.

| # | What looked enabled | What was actually happening | Guard |
|---|---|---|---|
| 1 | 13 loop fields | The configuration declared them; the parser read none | Round-trip parser test on every field |
| 2 | Skip-free form | `loop_form = "pure"` applied to pass 1 only; passes 2 to K called the residual block | Config round-trip plus a counter per pass |
| 3 | Scan | 2,048 / 12 = 170.67, not a multiple of the KDA chunk 64; the path skipped the scan | Load-time refusal when the window does not divide |
| 4 | 4 slot fields | Declared, never parsed | Round-trip parser test |
| 5 | nvfp4 | Measured a different function: the journal showed 6.1968, the true CE was 10.1807, 3.4157 nats apart | Eval under `autocast(enabled=False)` and a CPU/GPU parity test |
| 6 | `loop_loss_weight` | Set to 0.0; per-pass supervision was off | Counter or `MissingReport` abort |

The rule: a mechanism that is implemented and not enabled is indistinguishable from one that does
not exist. Every enabled mechanism increments a counter or the run aborts with `MissingReport`.
Depth is judged by pass cosine, not BPB. Sources: `FINAL-ACCOUNTING.md`,
`AUDIT-IMPLEMENTED.md`, `NVFP4-WAS-WRONG.md`.

## What currently stands

### Written facts

3.80 bytes per fact, 100.00% accuracy at 10^6 facts (43.1 MB), zero write FLOPs. In the FFN-row
form, 99.93% heldout accuracy with four candidates, 9,996 live rows per 100,000, and 0.8 MB of
row tags. Load balancing is required: without it the router collapses to 4 rows at 0.07%.

**Limit.** Storage and addressing are measured. The model's ability to form the query is not.
`FACTS-VS-NGRAM.md` calls the result "a warehouse without a door". The values are tokens, not
ternary weights; the ternary body cannot reconstruct the sequence without a trained decoder.
Sources: `CODED-FACTS-CORRECTION.md`, `FACTS-IN-WEIGHTS.md`, `FACTS-VS-NGRAM.md`.

### Context

KDA state is 2 MB at any length, including 4M tokens. The 4M dense KV is 3.6 GB, so the state
is 1,800x smaller. Memory is not retrieval: 2 MB of state compresses 256k tokens 1,800x, but it
carries gist, not retrieval. Exact needle extraction measures 0/20 at 256k, and 47.5% (19/40)
when the fact sits inside the window. Measured after we found our own harness was echoing the
answer: the old harness fed the answer token as input and read logits at its own position, so
deleting the fact left the logits identical (20.19 vs 20.19, 13.17 vs 13.17).

**Limit.** The 4M state is a fixed-size projection, not a measured NIAH run. Retrieval at 4M is
unproven. Training is at 2,048 tokens, so 4M is an inference capability. At 4M the scan is 4,096
sequential block applications, about 410 ms per document. Sources: `CONTEXT-4M.md`,
`REVOLUTION-ASSESSMENT.md`, `FOUR-MILLION.md`, `NIAH-INVALID.md`.

### Ternary density

Ternary stores 0.305 bytes per parameter (2.44 bits), about 122 MB at 400M parameters. On the
17.8M checkpoint, block 0 is 22% of the parameters and 48% of the quantisation damage; keeping it
at 4 bits adds 0.18 MB to 7.44 MB (7.62 MB) and removes that 48%. The top fifth of weights
carries 74% of the damage. The mechanism is in production as `hi_precision_blocks=1`.

**Limit.** The equal-file ternary/FP4 comparison is one configuration, and its FP4 arm also ran
4-bit activations, so the honest claim is "this FP4 configuration". Its BPB values predate the
denominator fix. The sensitivity mixed run reached BPB 0.953 at 28k steps against 1.470 at 24k
with the old denominator; report it as a direction, not a measured win. The damage map and the
0.18 MB cost are current. Sources: `SPEED-FIX-DENSE.md`, `SENSITIVITY-STATUS.md`;
[papers/sensitivity/](papers/sensitivity/) and [papers/quant/](papers/quant/).

### Release runtime

8.28 MB total: an 8,197,422-byte model plus an 84,832-byte C++17 binary. 469 tokens/s on one Xeon
thread with the host free, 337 tokens/s with the host training. Top-1 agreement with fp32 PyTorch
is 8/8; mean logit difference 0.049, maximum 0.267.

**Limit.** The released checkpoint is a 26M attention-only model. KDA export is refused, there is
no prefill batching, and the model continues web text, not code or chat. Source:
`RUNTIME-RELEASED.md`.

## Retractions and corrections

**Loop contraction.** The claim that the skip-free loop is contractive, with operator norm 1.001,
is withdrawn. The 1.001 came from finite differences over random directions, which under-sampled
the top singular direction by about 2.8x. Power iteration on the same trained weights gives 2.770
for the block map and 1.194 with the gate. Both are above one. Contraction is neither observed nor
required for the pass curve.

**Scan paper.** The scan paper is withdrawn, not corrected in place. The 2,048-token window
divided by twelve passes is 170.67, not a multiple of the KDA chunk of 64. The old scan path
skipped the scan when the window did not divide evenly, so every "scan" number measured twelve
passes over the same slice. No BPB, throughput or parity number from it should be quoted. The
carry probe is the only number that survives: replacing the first slice with noise moves the
later-slice loss by +0.576 under the carry against +5.296 for the one-pass control. That is a
probe of the carry, not a long-document result.

**NIAH 6/8 at 256k.** The old harness fed the answer token as input and read logits at that
token's own position. With the fact deleted the logits are identical (20.19 vs 20.19, 13.17 vs
13.17), so the fact contributed zero. Under the corrected protocol, `[filler, fact, question]`
scored at the next token with one needle, the result is 0/20 at 256k and 0/40 at 2k and 32k. A
local control with the fact inside the query window reaches 19/40 (47.5%), which proves the
readout is learnable and the failure is in the compressed state path. Three thousand steps of
cross-seam training plateaued at loss 5.95 with 0/40 exact everywhere. The compression and the
1,800x memory ratio stand; the retrieval claim does not.

**BPB denominator.** An earlier denominator assumed 4.23 bytes per token; the corpus measures
3.64. Every BPB computed with the old denominator is 14% low. A comparison between two arms that
share the denominator keeps its direction; the absolute values do not. The sensitivity mixed run
is one of those comparisons and has to be recalculated before its absolute value is quoted.

**Sensitivity cost estimate.** The paper's earlier 2.5 MB / 9.9 MB estimate is withdrawn inside
the paper because it assumed the wrong byte share for block 0. The current cost is 0.18 MB on
7.44 MB. That is a labelled correction, not a contradiction.

## Archive

These are research records, not current results. They are kept for provenance and are not linked
from the sections above.

- `archive/count-to-three/`: loop pass curve and equal-FLOPs comparison; depth beyond two passes is a negative result, and the contraction claim is retracted.
- `archive/scan/`: retracted; the run never scanned, and only the carry probe survives.
- `archive/tape/`: separate-GRU copy result (100% at 32, 82.4% at 64); the in-model tape contributed 0.03% of the state and is not a language-model win.
- `archive/experts/`: delta experts, one seed, 1,200 steps; not part of the current measured set.
- `archive/architecture/`: earlier 106M report; MMLU at chance and the withdrawn 1.001 claim.
- `archive/RESEARCH.md`: old seven-paper index, superseded by this page.
- `archive/ROADMAP.md`: forward plan tied to the archived loop, scan and tape papers.
- `archive/technologies.md`: earlier explainer; its current parts are folded into this page.

`make all` builds the two current papers and the archived records. `make clean` removes the aux
and log files.
