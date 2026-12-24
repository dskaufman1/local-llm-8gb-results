# Benchmark results dashboard — requirements

Build a single self-contained `index.html` (inline CSS and JavaScript, no external libraries, fonts, images, or network calls) that lets a user explore local-LLM benchmark results.

## Input

- A textarea where the user pastes CSV data, plus a "Load sample data" button that fills it with the contents of `sample.csv` (embed that data in the page; do not fetch it).
- Expected CSV header: `model,config,prompt_tok_s,decode_tok_s,context_tokens`
- A "Parse" action that reads the textarea.

## Validation

- Empty input shows a clear message and does not crash or leave stale results.
- Rows with the wrong number of fields, empty model/config, or non-numeric / negative numeric values are rejected; the page reports how many rows were rejected and why (at least the first few reasons), while still using the valid rows.
- A missing or wrong header is reported as an error.

## Display and interaction

- A table of valid rows showing model, config, prompt tok/s, decode tok/s, and context tokens.
- Summary statistics: row count, average prompt tok/s, average decode tok/s, and best decode tok/s (with the model/config that achieved it).
- Percentage difference in average decode tok/s between the two models with the most rows (or a clear message if fewer than two models are present).
- Clicking a column header sorts by that column; clicking again reverses direction. Numeric columns sort numerically.
- A text filter that narrows the table to rows whose model or config contains the filter text (case-insensitive). Summary statistics must state whether they cover all rows or only filtered rows, and behave consistently.
- A bar chart of decode tok/s per row, drawn with inline SVG or canvas, with labels. No chart library.
- An "Export Markdown" button that produces a Markdown summary (table plus key statistics) the user can copy, e.g. shown in a readonly textarea or downloaded as a file.

## Quality

- Works by opening the file directly in a browser (file://), offline.
- Handles the sample data and malformed input without console errors.
- Readable layout, labeled controls, and visible focus states; usable at a narrow (phone) width without horizontal scrolling of the whole page.
- Escape user-supplied text when inserting it into the page (no HTML injection from CSV values).
