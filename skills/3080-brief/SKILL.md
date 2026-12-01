---
name: 3080-brief
description: Create a new source-grounded decision brief in Feishu/Lark, Word/docx, Markdown or self-contained HTML; default to source format. Include a reader-fit Pyramid opening, one editable or auditable visual covering at least 80% of value-weighted non-appendix claims, and a key-question table. Supports Lite single-turn briefing for everyday fast synthesis and Standard/Strict audited pipelines. Use for 3080-brief, 3080 brief, 3080skill, 读者视角总结, 3080总结, 3080summary, 3080-onepager, or reader-perspective/cross-functional briefs requesting a 30-second takeaway and one-picture summary. Do not use for editing or polishing sources (use reader-seat), generic summary without a 3080/reader/visual requirement, short messages (use hit-send), standalone Word Tax scoring (use wordtax), or standalone whiteboard styling. Preserve the source and ground claims in it.
---

# 3080 Brief

**30-second judgment, 80% in one picture**

## Output Contract

Open with `TLDR`, containing exactly three core units:

1. **一句话 / one-sentence judgment**: one highest-level judgment on the first line, followed only when needed by 1–3 short evidence, action, or boundary lines; readable within 30 seconds.
2. **一张图 / one-picture summary**: one auditable visual covering at least 80% of value-weighted non-appendix claims (Feishu/Lark uses an editable whiteboard).
3. **一个表 / one key-question table**: 3–5 source-grounded questions with `问题 / 结论 / 为什么` or `Question / Conclusion / Why`.

Title the new artifact `3080 Brief｜原文标题`, with a compact source link near the top (no standalone source heading).

## Core Contract

Priority when goals conflict: `source truth → explicit user requirements → reader comprehension → 30-second judgment → one-picture 80% understanding → visual polish`.

- **Preserve source**: Create a new output. Never edit, overwrite, comment on, move, or change permissions on the source.
- **Format & language**: Match output type to input type unless overridden (Feishu → new Feishu doc; docx → new `.docx`; Markdown → new Markdown; HTML → new self-contained HTML). Use the source's primary language across title, TLDR, table, body, and visual unless explicitly overridden.
- **Evidence & exclusions**: Exclude appendix / 附录 unless explicitly included. Source-back every number, conclusion, risk, and recommendation with denominators, periods, samples, and scopes; mark gaps `原文未提供` / `not provided in the source` or `推断` / `inference`.
- **Reader-first narrative**: Put decision implications before implementation details (unless implementers are the audience); never compress mechanically. Every rendered brief must carry the mandatory `reading_path` contract in [reading-layout-contract.md](references/reading-layout-contract.md): lock visible answers, section questions, and density before prose.
- **Honest headings & clean prose**: Titles, headings, and leads name the object and supported fact, question, change, condition, tradeoff, or impact; keep decisive qualifiers nearby and record it in the existing object-action/result map without inventing outcomes. Keep prompts, internal process language, style names, and instruction echoes out ([context review](references/context-value.md#instructioncontent-boundary); machine rules in [config/3080-brief.json](config/3080-brief.json)).
- **Platform tools**: Use `lark-doc` for Feishu docs, `documents:documents` for Word, `lark-whiteboard` for live preview, and `beautiful-feishu-whiteboard` for Feishu style selection.

## Execution Modes

| Mode | When to use | What runs |
| --- | --- | --- |
| **`lite` (fast single-turn)** | Routine internal briefs & everyday speed synthesis | Source grounding + `reading_path` + 3-unit 3080 brief (≥80% visual coverage) + self-check (optional `wordtax lite-scan` for Word Tax); skips multi-session blind replays and heavy ledger/manifest scaffolding; disclose as Lite self-checked. |
| **`standard` (audited default for formal delivery)** | Cross-functional formal briefs, shared Feishu/HTML deliverables | Full claim ledger, 6 preflight/validation scripts, visual/reader replays, and 3-way independent audit (`Reader` / `Source` / `Visualization`). |
| **`strict` (high-stakes)** | Policy, causal claims, major resources, external rollout, or explicit rigor | Full `standard` pipeline + exact P0/P1 relation replay and reader escalation (see [review-loop.md](references/review-loop.md)). |

## Conditional Routing

Read references only when needed:

| Need | Read / run |
| --- | --- |
| Output format or Feishu dependencies | [output-format-rules.md](references/output-format-rules.md); run `scripts/check_dependencies.py --mode feishu --json` ([dependency-and-installation.md](references/dependency-and-installation.md) only on BLOCKED/FAIL) |
| Source inventory & claim ledger (Standard/Strict) | [source-inventory-template.md](references/source-inventory-template.md), [claim-ledger.schema.json](references/claim-ledger.schema.json), [evidence-and-risk-rules.md](references/evidence-and-risk-rules.md) |
| Opening answers & cross-section reading path | [required-reader-answers.md](references/required-reader-answers.md), [reading-layout-contract.md](references/reading-layout-contract.md) |
| Drafting & direct expression | [source-faithful-expression.md](references/source-faithful-expression.md), [direct-expression.md](references/direct-expression.md), [reader-optimization.md](references/reader-optimization.md), [expression-anti-patterns.md](references/expression-anti-patterns.md) |
| Brief & visual design | [brief.schema.json](references/brief.schema.json), [visual-spec.schema.json](references/visual-spec.schema.json), [visual-pattern-library.md](references/visual-pattern-library.md), [theme-selection.md](references/theme-selection.md), [semantic-color-system.md](references/semantic-color-system.md) |
| Target visuals (Feishu / HTML / Bitmap) | [whiteboard-patterns.md](references/whiteboard-patterns.md), [feishu-doc-output.md](references/feishu-doc-output.md), [html-visualization.md](references/html-visualization.md), [image2-auxiliary-rules.md](references/image2-auxiliary-rules.md) |
| Audits, replays & batch efficiency | [execution-efficiency.md](references/execution-efficiency.md), [visual-blind-replay.md](references/visual-blind-replay.md), [full-page-visual-replay.md](references/full-page-visual-replay.md), [blind-reader-replay.md](references/blind-reader-replay.md), [review-loop.md](references/review-loop.md), [scoped-revalidation.md](references/scoped-revalidation.md) |

## Runtime

1. **Route**: Fix source/output format, language, mode (`lite` / `standard` / `strict`), scope, and Feishu dependencies (installation/auth needs separate approval).
2. **Ground**: Inspect material non-appendix evidence first. In `lite`, extract P0/P1 claims and boundaries directly; in `standard`/`strict`, build `source_inventory.md`, `source_non_appendix.md`, and `claim_ledger.json`, and initialize a `functional` run ([writing-lifecycle.md](references/writing-lifecycle.md)).
3. **Clarify**: Ask up to 3 blocking questions only when ambiguity changes the main conclusion, metric scope, risk boundary, audience, or next action; otherwise label gaps explicitly and keep thin sources short.
4. **Draft**: Structure `brief.json` ([brief.schema.json](references/brief.schema.json)) and create its mandatory `reading_path` (one reader decision, question, and density per section). Use a Pyramid opening, judgment headings, and concise direct prose without repeated caveats.
5. **Visualize**: Map visual blocks to claims before drawing, select one content-fit relationship and allowed theme, cover ≥80% weighted value (100% of P0), and use quantitative encoding when ≥3 numeric claims drive the conclusion. HTML uses `html_design.json` + native-SVG fallback.
6. **Gate & verify**:
   - **Lite**: Self-check source grounding, 80% visual coverage, `reading_path`, and optional `wordtax lite-scan` expression health; inspect live preview and deliver with a clear Lite disclosure.
   - **Standard / Strict**: Run the 6 gate scripts (`validate_claim_ledger.py`, `preflight_check.py`, `check_expression_quality.py`, `check_coverage.py`, `validate_visual_spec.py`, `validate_brief.py`) plus `validate_whiteboard.sh` or `validate_html_output.py` / `build_html_brief.py`.

### 7. Stabilize Comprehension Before Audit

In **Standard / Strict** modes, complete visual & blind-reader replays before audit ([visual-blind-replay.md](references/visual-blind-replay.md), HTML [full-page-visual-replay.md](references/full-page-visual-replay.md), [blind-reader-replay.md](references/blind-reader-replay.md)) plus [scan-reading](references/scan-reading.md), [defensive-expression](references/defensive-expression.md), and [context v5](references/context-value.md#answer-selection-and-ending); then dispatch `Reader` + `Source` + `Visualization` audits (max 3 batches; reuse PASS via `plan_review_scope.py`), and deliver via [writing-execution.md](references/writing-execution.md), [checked-delivery.md](references/checked-delivery.md), and [host-integration.md](references/host-integration.md).

## Delivery

Return artifact links, key limits, and (in `lite`) explicit self-check disclosure; keep review narration private and put CLI notices last.
