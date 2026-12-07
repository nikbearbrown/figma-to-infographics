---
name: figma-to-infographics
description: Design source-backed infographics from prose, notes, or data and build editable Figma designs. Use for visual explainers, annotated mechanisms, comparisons, process graphics, timelines, stat stories, and posters; use a dashboard skill for monitoring interfaces.
---

# Figma to Infographics

Make one idea immediately legible, then give the reader just enough evidence and context to inspect it. Keep the content separate from how it looks.

1. **Write the brief.** Identify the audience, where the graphic will appear, the question and one plain-language takeaway. Inventory significant claims, data definitions, denominators, units, dates and exact source locators. Label synthetic or unverified material. A design asset is not a source for a factual claim.
2. **Pick the relation before the style.** Sequence → process or timeline; two choices → aligned comparison; magnitude → common-scale chart; spatial mechanism → diagram or cutaway. Suggest two genuinely different ways to frame the same information when the choice is consequential. Reject filler icons and fake motion; use a distinct silhouette or meaningful object when it clarifies the idea. Use the numbered [rulebook](references/rulebook.md) to identify the tradeoff and check the result.
3. **Design with evidence visible.** Write a title that answers the question. Put units and denominators beside values. Make source and caveats readable. For a hand-inked isometric mechanism, use Colorfigures only when spatial structure explains something a flat view can't. Keep typography, labels, graph geometry and claims out of generated art; use optional illustrations as separate assets.
4. **Build.** For a simple process, timeline, comparison or nonnegative rate chart, run the [CLI](README.md) on an evidence spec and generate SVG and native Figma JavaScript. For richer graphics use Figma MCP directly: scope edits to an authorized frame or new page, reuse existing tokens and components, and keep text, connectors, bars and labels native and editable. Never flatten a whole infographic into a screenshot. Do not run a write body twice after an uncertain result; inspect the target first.
5. **Check and hand off.** Read the result at actual display size. Ask a cold reader to state the point and find the source. Run the CLI audit for coded checks, then use the numbered rulebook for human checks. Recompute numbers independently and compare the actual rendered and exported text. Verify contrast, reading order, no color-only encodings, and a text alternative. Report what was inspected, which checks remain, and any Figma file/node IDs actually returned. CLI validation is not a guarantee of accuracy or accessibility.

Return the evidence spec, the editable design (or clearly marked Figma script if not run), the preview, the text alternative, and a short list of checks and limitations.
