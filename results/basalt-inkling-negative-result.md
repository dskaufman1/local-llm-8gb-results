# Negative result: Basalt Inkling-2-Mini on 8GB

Tested 2026-12-18 on an RTX 5060 8GB (driving two monitors), 32GB DDR5-6000,
Windows 11, Basalt v0.8.0 pinned. The deciding question was gentleness: the
pack would earn the "light option" role only if RAM headroom and CPU load were
meaningfully gentler than Basalt Qwen while closing the speed gap against
llama.cpp Inkling.

## What happened

- At defaults, the official Basalt-project Inkling-2-Mini pack does not load on
  8GB, at 32K or even 8K context. Nearly all of its ~3,072 experts spill to
  system RAM, and loading fails page-locking roughly 14.5GB of spilled experts.
- A working configuration at both 32K and 64K: int8 KV cache,
  `vram-reserve-mib 256`, DSpark off. Deep work left as little as 127 MiB of
  VRAM free, so a heavier desktop day could refuse the load.

## Measurements (coding decode, comparable probes)

| Setup | RAM available | CPU median | VRAM free (min) |
|---|---:|---:|---:|
| llama.cpp Inkling 32K | ~12.1 GiB | 90.1% | 70 MiB |
| Basalt Inkling 32K | ~6.9 GiB | 93.4% | 248 MiB |
| Basalt Qwen4 64K | ~3.1 GiB | 100% | 814 MiB |

Speed: Basalt Inkling prefill ~3,074 tok/s on an ~11K prompt vs ~346 for
llama.cpp Inkling; decode 44.5–45.4 tok/s coding vs ~34–35. At 64K it scored
19/20 on the deep document task in 49.6s. Quality was not the problem.

## Verdict

Not adopted. RAM was gentler than Basalt Qwen, CPU was not gentle enough, and
llama.cpp Inkling remained the light option. The pack was deleted after the
test; logs and answers were kept. A DSpark small-card fix would be a reason to
retest.
