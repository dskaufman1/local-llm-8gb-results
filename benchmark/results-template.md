# Benchmark results — <MODEL>

- Date:
- Model / quant / file:
- Runtime + version (LM Studio backend / llama.cpp build):
- Configuration (context, ubatch, threads, expert placement, cache, other flags):
- Sampling / reasoning settings:
- OpenCode version:
- Hardware state (RAM speed, driver, desktop load):

## Per-task record

| Task | Attempt | Status (pass/fail/rescued) | Wall time | Time to 1st useful output | Prompt tok/s (initial/incremental) | Decode tok/s | Peak context | Tool calls / failed | Human interventions | VRAM/RAM peak | Truncated? |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 coding repair | 1 | | | | | | | | | | |
| 1 coding repair | 2 | | | | | | | | | | |
| 1 coding repair | 3 | | | | | | | | | | |
| 2 app build | 1 | | | | | | | | | | |
| 3 document review | 1 | | | | | | | | | | |
| 4 long context | 1 | | | | | | | | | | |
| 5 planning | 1 | | | | | | | | | | |

## Quality scores (see scoring/rubric.md)

| Task | Score | Max | Notes (what was wrong/missed) |
|---|---:|---:|---|
| 1 coding repair (median run) | | 25 | |
| 2 app build | | 25 | |
| 3 document review | | 20 | |
| 4 long context | | 20 | |
| 5 planning | | 10 | |
| **Total** | | **100** | |

## Observations

- Tool-call reliability:
- Recovery after repair prompt:
- Failure modes / loops:
- Anything surprising:
