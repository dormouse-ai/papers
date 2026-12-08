# Loop scan: withdrawn

Status: **withdrawn**. This report replaces the earlier one. It does not restore the earlier
numbers.

## What was claimed

That cutting a 2,048-token window into twelve slices, one per pass, and carrying the KDA state
across passes matches a one-pass model on BPB while running faster, and that the carry is real
because replacing the first slice with noise hurts scan less than it hurts a one-pass control.

## Why it is withdrawn

The run did not scan. Twelve passes do not divide 2,048 tokens into slices that are a multiple
of the KDA chunk of 64: 2048 / 12 = 170.67. The old scan path treated a window that did not
divide evenly as a reason to skip the scan. It returned the input unchanged, the loop ran
twelve passes over the whole window, and the configuration still said `loop_scan = true`.

The BPB parity in the old table was the parity of a twelve-pass loop with a one-pass model. The
throughput came from the slice-shaped kernel configuration, not from carrying a document. Every
number in the old table belongs to a run that did not execute the mechanism, so there is no
subset to keep.

## What is true now

The mechanism is implemented in `scan.py` and validated at load time:

- `seq_len / loop_passes` must be a positive multiple of `kda_chunk`; a configuration that
  cannot be sliced is refused before the first step.
- A window that does not divide evenly gives the remainder to the last slice.
- The halo is rounded up to a whole chunk. A requested halo of 32 with a chunk of 64 used to
  round down to zero.
- The scan refuses the per-pass objective, self-distillation, the log pass loss, the halting
  head, the tape, pass attention, depth sampling and the mixing variants until that path is
  rewritten.
- The scan counts `loop_scan` and `loop_fwd`; a run that enables the loop counter and counts
  nothing aborts with `MissingReport`.

These are code and load-time properties, not quality results.

## The one surviving number

Replacing the first slice with noise moves the later-slice loss by +0.576 under the scan carry
and +5.296 under the one-pass control. The control loses almost everything because its whole
context is that slice; the scan loses less because part of the document is in the state. This is
the only number from the earlier paper that survives, and it is a probe of the carry, not a
long-document quality result.

## What would replace this report

A recall task on a 16,384-token document: a fact at the start, the question at the end, scan
against truncation, a KV cache and a one-pass model. Report answer accuracy, BPB and peak
memory. Until that exists, the scan has a specification, a load-time contract and one carry
probe.

## Prior art

Transformer-XL (arXiv:1901.02860), Compressive Transformer (arXiv:1911.05507), Block-Recurrent
Transformers (arXiv:2203.07852), Mamba (arXiv:2312.00752), Gated Delta Networks
(arXiv:2412.06464). No novelty is claimed for carrying state across segments.
