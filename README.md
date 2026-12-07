# Figma to Infographics

An agent skill and small offline command-line toolkit for turning an evidence-backed idea into an editable infographic. It is for a single visual explanation, not a multi-metric dashboard.

Open this folder in Claude Code or Codex and ask it to read **SKILL.md**. Start with “Make an editable infographic from these sources. Give me two structures, tell me which you prefer, and show me how to check it.”

## Examples

All four previews use original synthetic fixtures. Every example can generate the corresponding native Figma execution body, plain-text equivalent, SVG and audit.

| Layout | Example |
|---|---|
| Rates | [Higher rate, fewer completions](examples/previews/completion-rates.png) · [spec](examples/completion-rates.json) |
| Process | [Find the link before calling it fixed](examples/previews/design-review.png) · [spec](examples/design-review.json) |
| Timeline | [A revision needs a before and after](examples/previews/review-timeline.png) · [spec](examples/review-timeline.json) |
| Comparison | [Pick the workflow by the output you need](examples/previews/workflow-comparison.png) · [spec](examples/workflow-comparison.json) |

## Run the offline starter

Python 3.10+; no external packages or API keys.

```sh
./fti check examples/completion-rates.json
./fti svg examples/completion-rates.json --out output/completion-rates.svg
./fti figma examples/completion-rates.json --out output/completion-rates.js
./fti text examples/completion-rates.json --out output/completion-rates.txt
./fti audit examples/completion-rates.json
./fti table examples/completion-rates.json --out output/completion-rates.csv
```

The SVG is a preview, not the Figma source. The JavaScript is an execution body for an authorized Figma MCP editor that supports Plugin API execution. It creates native shapes and text on a new page and returns node IDs. Inspect the Figma result before using it. The CLI never connects to Figma or uploads the input itself.

The JSON contract is illustrated in [examples](examples/): `layout` (`process`, `timeline`, `comparison`, or `rate`), `title`, `takeaway`, `source`, and `items` with `label` and `detail`. Timelines require a `date` label. Rates require count fields `numerator` and `denominator`; `null` numerator is explicitly unreported and still needs a known positive denominator. The starter supports English or similarly spaced text; inspect wraps and glyphs before handoff. [Source inventory](references/sources.md) · [Editorial checks](references/editorial.md).

Read the [16 numbered rules](references/rulebook.md) for the evidence basis, source crosswalk, and human checks. The CLI audit checks brief/date presence and modeled contrast; it marks untested reader and verification checks pending. Add optional `audience`, `question`, `primary_outcome` (accuracy, takeaway, recall, engagement), and `source_date` (YYYY-MM-DD). The companion rate CSV includes explicit reported/unreported status, counts and source. It does not replace the upstream data.

## Verification

Run `python3 -m unittest discover -s tests -v`. The previews have been checked in Chromium; generated Figma bodies were exercised with a local Plugin API test double. A live Figma round-trip is not verified.
