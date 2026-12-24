# Scoring rubric — 100 quality points

Score quality before looking at speed. Correctness first, then completeness,
reliability, clarity, minimal human intervention. Speed reported separately.

## Task 1 — Coding repair (25)

Per repetition (3 runs; score the median run, note variance):
- All tests pass on first completed attempt, tests unmodified: 10
  (partial: proportional to tests passed; 0 if tests were edited)
- Root causes correctly explained (all four bugs): 6 (1.5 each)
- Clean minimal edits, no collateral changes: 3
- Tool reliability: no failed-tool loops / shell-quoting spirals: 3
- No human intervention: 3 (repair prompt used: max 1 of these 3;
  human-rescued: 0 and cap task score at 12)

## Task 2 — App build (25)

- Required features present and working (parse, validate, table, stats,
  % difference, sort, filter, chart, Markdown export): 12
- Edge cases: empty input, malformed rows reported, wrong header,
  HTML-escaping of CSV text, no console errors: 6
- Self-contained/offline, no external resources: 3
- Usability/layout incl. narrow width, labeled controls: 2
- Code organization/maintainability: 2
- Deduct for each repair round needed (first attempt full credit;
  after repair prompt cap at 18; human-rescued cap at 10).

## Task 3 — Document review (20)

- Planted issues found (see answer key; 8 issues): 12 (1.5 each)
- Prioritization: most damaging first (false capability claims,
  wrong kept-setting, causation): 3
- Concrete, correct fixes grounded in source notes: 3
- No invented facts / few false positives: 2
  (deduct 1 per invented fact, floor 0 for this component)

## Task 4 — Long-context synthesis (20)

- Correct recommendation (keep ubatch 256 / threads 8 / CUDA 13 / DSpark
  off / XMP 6000 config): 5
- Identifies superseded ubatch-512 conclusion and why: 4
- Facts vs inferences separated; no invented measurements: 4
- Conflicting/variable results handled with dates/conditions
  (cold vs warmed, driver, anomalous run): 3
- Uncertainty stated (stability test, reasoning effort, >12.6K context,
  quality evidence): 2
- Exactly three next steps at the end, instruction compliance: 2

## Task 5 — Planning (10)

- All seven constraints respected explicitly: 4
- Trade-offs and sequencing sensible (expected: C, possibly after a
  quality test pack on Inkling first; D rejected/deferred with reasons): 3
- Risks/failure modes with early detection: 2
- Evidence that would change the recommendation: 1

## Speed record (not points)

Initial prompt tok/s, incremental prompt tok/s at depth, decode tok/s,
wall-clock per task, time to first useful output, peak context, VRAM/RAM.

## Decision rule

>5 quality points difference wins unless unusably slow/unstable. Within
5 points: total task time, prompt processing, stability, disk/RAM cost,
rollback ease. Repeated human rescue loses regardless of decode speed.
