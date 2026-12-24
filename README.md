# Local LLMs on an 8GB GPU: measured results

Measured single-stream results for running local LLMs on an 8GB consumer GPU,
starting with Qwen4-35B-A3B under Basalt, with a small scored benchmark suite so the numbers can be checked
rather than taken on faith. Speed alone doesn't tell you if the work got done,
so every configuration here was judged on finished, scored tasks first and
tokens/second second.

## Hardware

- GPU: NVIDIA RTX 5060, 8GB VRAM (drives two monitors)
- CPU: Intel Core Ultra 5 225F
- RAM: 32GB DDR5-6000, XMP enabled
- Storage: single 1TB NVMe SSD
- OS: Windows 11

## Configurations tested

| Role | Engine | Model | Context | Notes |
|---|---|---|---|---|
| Primary | Basalt v0.8.0 (pinned) | Qwen4-35B-A3B, Basalt-project NVFP4 pack (34GB) | 64K | int8 KV, DFlash2 drafter, `--ple-io direct`, vision off, reasoning low, 960-token reasoning budget, localhost only |
| Light option | llama.cpp | Inkling-2-Mini GSQ-RCO IQ3_S (11.4GB) | 32K | Tuned expert offload, q8_0 KV, Flash Attention |
| Superseded | llama.cpp | Qwen4-35B-A3B UD-IQ4_XS | 64K | Deleted after Basalt verified; no fallback kept |
| Rejected | Basalt v0.8.0 | Inkling-2-Mini Basalt pack | 32K/64K | See `results/basalt-inkling-negative-result.md` |

One model runs at a time. Nothing auto-starts. Both engines serve an
OpenAI-compatible API on `127.0.0.1:1234` for OpenCode and AnythingLLM.

## Speed (single stream, real prompts)

Basalt Qwen4 at 64K:

- Prefill: 5,032 tok/s (10.6K prompt), 5,757 tok/s (28.3K), 4,304 tok/s (57K dossier)
- Decode: 88.8–104 tok/s on coding tasks, ~70 tok/s on a real document review
- Model load: ~20 seconds

llama.cpp Inkling at 32K, for comparison: ~34 tok/s decode, ~346 tok/s prefill.
llama.cpp Qwen4 prefill was roughly 11x slower than Basalt on the same prompts.

## Scored results

Suite in `benchmark/`: five tasks, 100 points, speed and stability recorded
separately. A quality gap over 5 points wins unless the winner is unusably
slow; repeated human rescue loses.

| Task | Basalt Qwen4 64K | llama.cpp Inkling 32K | llama.cpp Qwen4 |
|---|---|---|---|
| Task 1, coding repair (tests) | 14/14, twice, 38.5s / 57.8s | — | 105.5s |
| Task 3, document review /20 | 18 and 17, ~40–44s | 17, 119s | 18.5, 520s |
| Task 4, long-context /20 | 19, 32.1s, no compaction | 17, 161.5s | 18, 758s |

Stability: 24-request soak with zero hangs, zero HTTP errors, and well-formed
tool calls throughout. Since adoption, the Basalt setup has built most of a
real web game through OpenCode, milestone by milestone, which is the test that
matters most here.

## Costs, honestly

- RAM headroom while Basalt Qwen runs: ~2.4–3.6 GiB free. CPU at 100% during
  generation. Browsers stay closed during long coding sessions.
- The pack hash was verified against the publisher, the server was checked for
  outbound connections (none), and it binds to localhost only.
- Pinned on Basalt v0.8.0. Newer releases get evaluated as candidates in their
  own folder against the same suite, never updated in place.

## Repository layout

- `benchmark/` — prompts, task files, scoring rubric, results template
- `results/` — write-ups, including the Basalt Inkling negative result
- `configs/` — example engine/OpenCode configuration, paths scrubbed

## Reproducing

Run the prompts in `benchmark/prompts/` against your own setup with identical
caps, and record speed, wall time, context depth, tool failures, VRAM/RAM,
truncation, and first-attempt correctness. Score with `benchmark/scoring/`.
Answer keys are intentionally not published, so the suite stays usable as a
held-out test; the rubric describes what full marks require.

## Adding future results

New engines, models, and versions get a dated file in `results/`
(for example `results/2026-12-17-basalt-qwen4.md`) using
`benchmark/results-template.md`, plus a row in the tables above.
The benchmark suite stays fixed so results remain comparable over time;
answer keys stay private so the suite remains a held-out test.
