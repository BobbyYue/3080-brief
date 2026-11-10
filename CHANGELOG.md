# Changelog

All notable changes to this project are documented here. The project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.19.0] - 2026-11-10

- Require context-review version 5 judgments for answer delivery, selection and ending across the existing brief review, including explicit Fast mode.
- Keep supported conclusions and decisive conditions together. Reject unresolved empty answers or padded content even when lexical checks find no candidates; retain useful explanation and genuine unknowns.
- Add paired synthetic cases and regression tests through actual aggregation. Synchronize configuration revision 41; preserve source checks, coverage requirements, reviewer counts and published examples.

## [0.18.0] - 2026-11-01

- Add scan-reading checks across the TLDR judgment, main visual and key-question table. Preserve decisive conditions beside the answers and sufficient explanation in the body; retain P0 and weighted visual coverage requirements.
- Require exact-text `scan_reading` evidence in `reader_value` version 6 through existing full, scoped and explicit Fast review paths. Reject missing, stale, unanchored, incomplete or failed records. Record buried or missing conditions as failures without fabricating candidate text.
- Synchronize configuration revision 40 and add synthetic cases, evidence-binding tests and malformed-record regressions. Keep existing reviewer counts, rounds and actual-render checks; this editorial simulation is separate from human reading tests.
- Expand Chinese defensive-expression candidates and paired-contrast detection while preserving offsets, contextual judgment and useful limits. Regenerate affected reviews or retain the pinned runtime for ongoing work. Published examples are unchanged.

## [0.17.0] - 2026-10-28

- Add candidate C, confirmed excess D and excess-character R metrics for defensive expressions in the existing contextual review. Assess actual reader impact, direct alternatives and whole-text repetition, including the three TLDR units and visual labels.
- Require context-review version 4 on the actual visible brief. Missing, stale and unresolved records block checked completion, including the explicit Fast self-check route; necessary source limits remain intact.
- Record candidates during unit checkpoints and whole-document measurement. Add paired synthetic cases and regressions for semantic-review records, exact spans, counting and protected negative findings.
- Synchronize configuration revision 39. Keep reviewer counts, retry limits, source preservation, public examples and their provenance unchanged. Regenerate affected reviews or continue existing work with its pinned runtime.

## [0.16.0] - 2026-10-25

- Bind checked delivery to the actual evidence files and current caller context. Reject changed evidence, conflicting references, stale tasks and output-option abbreviations that could bypass a blocked delivery.
- Add `scripts/host_delivery.py` for applications to validate and consume the exact checked output. This supplies an integration point; it does not install an interceptor or deploy any application.
- Separate writing instructions from final-reader content in the existing contextual review, including paraphrased instruction echoes. Preserve useful methodology, disclosures, genuine recipient instructions and quoted material.
- Add `scripts/evaluate_judgments.py` and a synthetic format example for frozen reviewer-calibration results, with missing/error/abstention accounting. No real human benchmark or semantic-quality certification is claimed.
- Synchronize installed configuration revision 38. Keep the existing report examples and their historical provenance unchanged; this release adds no reviewer or review round.

## [0.15.0] - 2026-10-23

- Require direct-expression planning, text-bound unit comparisons and a final whole-document check in the existing Reader review. Compare corrective or cautionary wording with equally accurate direct alternatives, while preserving necessary prohibitions, refusals, negative findings and uncertainty.
- Check cumulative effort across titles, the takeaway, visual labels, the question table and body. Pattern counts select inspection candidates; they are not word bans or automatic rewrite thresholds. Useful repetition across the three TLDR units remains valid.
- Use the actual candidate's reading surface once, including its existing bound rendered-text snapshot where needed. Supporting excerpts and visual-specification metadata do not create artificial duplicate occurrences or another rendering pass.
- Reject missing, stale and unresolved comparison evidence in full, scoped and explicit Fast delivery. Treat an adequately recorded request for revision as a content failure, not a transport error; preserve the three-round labeled-draft exit.
- Upgrade: add `expression_plan` to the locked required-answer plan, `expression_review` to complete-unit records and version 5 `reader_value` evidence to existing reviews. Regenerate affected records without silently resetting ongoing runs or backfilling PASS. See [direct expression](skills/3080-brief/references/direct-expression.md).
- Internal configuration advances from 35 to 36. The entrypoint remains 92 lines, with no additional reviewer or review round. The offline suite contains 382 unit tests, including synthetic keep/fix, meaning-preservation and workflow regressions; it does not establish measured reader preference or guaranteed writing quality.
- Retain the existing Claude Code example and its v0.14.0 generation provenance. This release updates the Skill and documentation, not the article's reviewed HTML.

## [0.14.0] - 2026-10-23

- Require a source-grounded body plan before prose. Map planned reader questions to visible explanations and check them during rendering, review readiness and checked delivery. Empty bodies, heading-only bodies, overview-only answers, stale plans and hidden-only explanations no longer pass as complete articles.
- Keep full explanatory bodies as the default. Summary-only output requires an explicit user request and reviewed exclusions; thin sources may still have concise bodies. There is no minimum word or section count, extra reviewer or extra review round.
- Add managed task identity, original review-return capture, bounded recovery and checked full, scoped, Fast and three-round draft exits. Preserve independent review evidence and bind the final output to the bytes actually checked; Fast remains a disclosed self-check.
- Add contextual content-value and source-attribution checks to existing reviews. Reuse unchanged measurements, compact repeated transport context and release dependent review work when its input is ready. These changes do not establish measured speedups or human comprehension.
- Publish the complete English Claude Code example with six explanatory body sections; both README editions link to the same online article. Its example-specific rendering repairs remain separate from the installable package.
- Pin CI to Ubuntu 24.04 so the existing Python 3.9, 3.11 and 3.12 matrix can run. All public test fixtures are synthetic; task-local review records and source material are excluded.
- Upgrade: initialize a managed lifecycle before writing; lock the body plan against the request, sources and claim ledger; supply the current brief and visible-body evidence where required. Old review bundles cannot be retroactively labeled as managed acceptance. See [managed execution](skills/3080-brief/references/writing-execution.md) and [body completeness](skills/3080-brief/references/reading-layout-contract.md).
- Internal configuration advances from 29 to 35; repository version is 0.14.0. Enforcement applies to the cooperating workflow, not every host action. A working review backend is required for independent acceptance; no new host-wide integration or semantic-quality guarantee is claimed.

## [0.13.0] - 2026-10-10

- Strengthen source-shaped openings, natural syntax, necessary caveats and distinct jobs for the judgment, picture and table. Keep every P0 claim and the existing weighted coverage requirement.
- Add a checked-delivery CLI for standard and scoped review paths. Bind the actual local delivery file during readiness and review, then return its exact checked bytes rather than a regenerated copy.
- Require scoped final files to belong to reviewed content/render layers; detect visible-content changes even when labeled layout-only. Retain and revalidate original reused review records without restarting valid full audits.
- Bind delivery to the digest actually consumed by verification, closing the reproduced A-to-B-to-A file-change race. Add missing/stale-review, detached-file, exact-output and valid-reuse regressions.
- Upgrade: include `--delivery-artifact` in readiness, review packets and before/after scope snapshots; include the same file in an appropriate layer. Regenerate affected plans. Internal configuration advances to 29; repository version is 0.13.0.
- Fast, repair-exhausted drafts and live/native publishing retain their existing policies and are not newly enforced by this wrapper. No extra reviewer or retry round is added. Offline tests do not certify model judgments or host integration.

## [0.12.0] - 2026-09-30

- Select the decisive comparison, condition or tradeoff and its evidence before compressing the takeaway; keep all P0 claims and interpretation-changing limits on the relevant reading surface.
- Judge passage selection and whole-piece progression in existing reviews. An edit needs a concrete reader benefit, not merely shorter or smoother prose; retain clear originals and useful repetition.
- Add conditionally loaded writing-method cases, complete fictional examples, and fix/keep/fidelity regression cases. Examples are not additional source evidence or a new body template.
- Preserve the three TLDR units, weighted visual coverage, source-only scope, version 2 review fields and existing review/retry paths. No new reviewer, field or style-only loop.
- Internal configuration advances from 24 to 26; the repository release version is 0.12.0. Offline and writing-fragment verification does not certify every live host or publishing path.

## [0.11.0] - 2026-09-22

- Add anchored detail, progression and reading-flow checks to existing editorial reviews, with source support for specificity.
- Require version 2 review records in full, scoped and explicit Fast paths; old records must be regenerated.
- Preserve all three TLDR units, coverage, source-only scope and review limits. Thin sources are not expanded with invented scenes.
- Add fictional writing examples and fix/keep/fidelity cases with negative contract tests.

## [0.10.0] - 2026-09-22

- Make expression, content necessity, source fidelity, visible reading order, and distinct jobs for the three TLDR units mandatory evidence in the existing reviews.
- Reject missing or stale evidence, unrelated-file substitutions, hidden-only anchors, and scoped updates that omit changed content. Preserve P0 coverage, weighted coverage, all three units, and existing review limits.
- Require `--reader-value-inputs` for review aggregation. Final verification reopens the reviewed files and validates their relationship to the delivered artifact.
- Fast mode uses explicit, artifact-bound self-check records and cannot be presented as independent review. Scoped updates also require current editorial evidence.
- Add synthetic negative and valid-control regression tests. Internal configuration advances from 22 to 23.
- Upgrade: regenerate review records using the updated packets. Normal output formats are unchanged; this release does not certify all host integrations or repair the JavaScript-disabled fallback renderer's annotation layout.

## [0.9.1] - 2026-09-16

- Add contextual expression review to the existing source-faithful draft pass and Reader, Source, and Visualization reviewer packets.
- Require concrete reader impact, the smallest fix, and protected meaning instead of declaring prose "AI-like" or banning particular words.
- Preserve the mandatory one-sentence judgment, one-picture summary, and key-question table; useful repeated information and parallel layouts are not defects by themselves.
- Keep existing review roles, retry limits, and scoped revalidation. Style preference alone cannot trigger another round.
- Add synthetic keep/fix/fidelity cases and packet/hash regression tests. Internal configuration advances from 21 to 22.
- Verification is offline and component-scoped; this release does not claim new live-host or publishing certification.

## [0.9.0] - 2026-09-15

### Added

- Source-backed required-reader answers for the opening, including the intended audience, decision, necessary facts, and material conditions.
- An opening-only replay receipt checked by review readiness, reviewer packets, and final artifact verification. Expected answers and source content are not exposed to the blind reader.
- Per-claim visual comprehension checks: every non-appendix P0 claim must be recoverable from the picture, not only its dominant anchor.
- Unit and regression checks for omitted answers, incomplete comparisons, stale replay evidence, and missing core visual claims.

### Changed

- Reuse existing reader roles and review limits; retain 80% value-weighted visual coverage and scoped revalidation.
- Internal configuration advances from 20 to 21. The repository release version is 0.9.0.

### Upgrade notes

- Previous review bundles without the opening answer receipt or per-claim visual replay evidence must be regenerated before final verification can pass.
- Offline checks do not certify a host's live Feishu behavior. No new live-host certification is claimed by this release.

## [0.8.1] - 2026-09-07

### Changed

- Express the source-supported fact or key relationship in titles, leads, and visuals without forcing an outcome, contrast, or slogan.
- Keep decisive conditions beside the claim, preserve already-clear facts, and reject invented comparisons, winners, and causal conclusions in existing reviews.
- Reuse the current review roles and round limits; shorter wording or symmetry alone does not justify another revision.

### Added

- Added five expression regression cases covering repetition, tradeoffs, causal uncertainty, unchanged clear facts, and material conditions, with structural coverage checks.

## [0.8.0] - 2026-08-27

### Added

- Added four reader outcomes to the existing TLDR, heading readback, Blind Reader, and audit flow: readers must be able to access, find, understand, and use task-critical information.
- Added mutable-source metadata to the source inventory, including actual observation time and only source-visible publication, update, or version markers.
- Added a proximity-hierarchy gate to the existing full-page replay so labels, captions, sources, and major reader questions remain visibly grouped.

### Changed

- Treat sentence relationship load, paragraph topic drift, prose measure, and preferred typography values as contextual risk signals rather than automatic rewrite or release failures.
- Kept the existing three reviewers and repair limit; the new checks reuse current review packets and full-page replay without adding another agent pass or review round.

## [0.7.0] - 2026-08-21

### Added

- Added layer-hashed scoped revalidation for source, content, core visual, desktop layout, and mobile layout.
- Added `plan_review_scope.py` with `snapshot`, `plan`, and `verify` commands so later revisions preserve unaffected PASS results and stop when the required scope passes.
- Added regression coverage proving that mobile-only repairs require only target validation, mobile geometry, and mobile visual review, while source or content changes still restart the complete audit.

### Changed

- Replaced the global package-hash reset with change-impact review planning after the first complete audit.
- Removed the arbitrary limit on supporting blocks; one dominant anchor remains required, while support count now follows evidence value and rendered readability.
- Neutral categories now use distinct theme accents without implying favorable, unfavorable, warning, or unknown meaning.

### Fixed

- Made key-question and body tables readable at 390 px by rendering labeled vertical rows instead of hiding decision-critical columns behind horizontal interaction.
- Extended HTML geometry validation to key-question tables, table cells, and full-document horizontal overflow on desktop and mobile.
- Kept observed actor shares semantically neutral while applying favorable styling consistently to source-supported task-value increases.

## [0.6.0] - 2026-08-20

### Added

- Added a signed canonical HTML composer contract, input hashes, and a build receipt so hand-authored or post-build-modified HTML cannot reuse a passing review state.
- Added browser geometry evidence and an isolated Full-page Visual Replay covering title hierarchy, TLDR distinction, heading narrative, page rhythm, one-picture dominance, overlap, and clipping.
- Added an `HTMLPAGE-01` capability contract and regression coverage that locks full-page evidence into review readiness, reviewer packets, and final artifact verification.

### Changed

- Reworked the HTML shell into a report-level composition with a stronger title field, readable prose measure, deliberate section rhythm, integrated figures, and layout families that materially affect the page.
- Updated Standard and Strict flow documentation to run applicable visual replays and Blind Reader Replay before the final three-reviewer audit.
- Public CI now executes the canonical offline suite directly instead of maintaining a second runtime implementation.

### Removed

- Removed the obsolete public-only `run_3080.py` state-machine wrapper and its duplicate acceptance/runtime tests; canonical skill scripts are now the only behavior source.

## [0.5.0] - 2026-08-20

### Added

- Added a mandatory execution-efficiency contract that completes source and review inputs before rendering, keeps multiple briefs in isolated lanes, and reruns deterministic checks by change impact.
- Added a hash-bound review-readiness validator; incomplete or changed source, draft, render, or validation inputs now block independent review packet creation.

### Changed

- Moved full-artifact Blind Reader Replay before the final three-reviewer audit so known comprehension problems are resolved before an expensive audit batch.
- The normal path now uses one complete parallel audit batch per stable artifact. When it fails, all feedback is merged into one revision before the next hash-locked batch.

## [0.4.0] - 2026-08-20

### Added

- Added a mandatory reading-path contract to every generated brief, including the reader decision, the question each section answers, and a declared density level for each section.
- Added permanent regression cases for missing reading paths, incomplete section maps, and consecutive dense evidence blocks without an explanatory bridge.

### Changed

- HTML generation now carries the validated reading path into section attributes and stable light, balanced, or dense spacing classes.
- Brief and HTML validation now block evidence-first sections, incomplete reading paths, and unregistered dense-block sequences instead of treating layout as optional guidance.

## [0.3.0] - 2026-08-20

### Added

- Bundled an offline HTML Design Kit with local fonts, ECharts, Mermaid, semantic HTML, and a native-SVG fallback; self-contained HTML no longer depends on external runtime assets.
- Added an isolated one-picture Visual Blind Replay before audit review, including a hash-bound replay packet, validator, schema, and regression coverage.
- Added a public Standard-profile state-machine smoke test that exercises HTML generation, stage ordering, review, reader replay, and final delivery receipts.

### Changed

- Expanded the shared visual specification and HTML renderer so Feishu and HTML use the same composition, theme, semantic colors, visible values, metric scope, and evidence mapping.
- Enforced the runtime order `visual replay → three audit reviewers → Blind Reader Replay`; the public runner now blocks reader replay before audit PASS and records Fast-mode omissions explicitly.
- Added content-fit HTML layout, typography, density, renderer, anchor, and fallback planning with deterministic validation.
- Extended acceptance receipts to require Visual Blind Replay and Blind Reader Replay PASS for Standard host certification.

### Fixed

- Replaced sparse or text-heavy HTML one-picture layouts with richer quantitative and structural encodings when the source supports them.
- Aligned the public resumable runner with the current validator CLIs, HTML design plan, one-picture preview, reviewer packet hashes, and conditional reader escalation.

## [0.2.2] - 2026-08-19

### Fixed

- Enforced source-language parity across the title, TLDR, table, body, and one-picture visual unless the user explicitly requests a different language.

## [0.2.1] - 2026-08-19

### Fixed

- Aligned HTML one-picture output with the Feishu visual contract: both now require one explicit composition, render every declared label/value, reject title-only or overly tall sparse visuals, and use a compact stage-story layout for multi-stage processes.

## [0.2.0] - 2026-08-18

### Added

- Added a source-linked Claude Code article example with a 30-second judgment, one-picture summary, key-question table, storyline, and evidence boundary.
- Added an explicit original-article versus 3080-output comparison built from a real webpage screenshot.

### Changed

- Reworked the runtime into a resumable, fail-closed state machine: source grounding, preflight, review-draft creation, review, and final delivery are ordered checkpoints, and success requires a machine-generated PASS delivery receipt.
- Added source-before/source-after hash verification, live Feishu document and whiteboard evidence, native-whiteboard enforcement, and automatic invalidation when frozen artifacts change.
- Added distinct reviewer execution IDs; Standard/Strict reject three reports from one execution context, while explicitly selected Fast retains three structured role-separated self-checks.
- Added source-relation, evidence-ceiling, thin-source, and contextual expression checks without introducing blanket style bans.
- Added a simulated end-to-end state-machine test covering native whiteboard delivery, plus failure cases for image substitution and non-independent review.
- Added executable host-capability gates for `lark-doc` and `lark-whiteboard`; loading Skill specifications no longer counts as Feishu runtime readiness, and a run cannot complete without a real new-document link.
- Replaced the Codex-only installation flow with agent-agnostic GitHub, manual-folder, and upload instructions for Agent Skills-compatible clients.
- Replaced the Codex-only `beautiful-feishu-whiteboard` dependency installer with a verified GitHub archive installer for hosts that explicitly expose a persistent Skill registry.
- Stopped inferring a host Skill registry from the script path; managed agents now request native registration unless a persistent registry root is explicitly provided, and file installation remains pending until a runtime recheck passes.
- Added an installation-time approval bundle so one explicit user approval covers every displayed missing Feishu dependency and companion-Skill registration action, without repeated per-item prompts.
- Made the English README fully English, including its language link and natural-language trigger example.
- Reorganized both READMEs around value, real output, and a two-step quick start; moved detailed installation and dependency guidance into expandable sections.
- Expanded repository wording for discovery through AI Agent Skill, executive summary, decision brief, visual summary, one-pager, and document summarization use cases.

### Removed

- Removed the ambiguous synthetic evaluation graphic from both READMEs and deleted its unused asset.

## [0.1.0] - 2026-07-13

### Added

- Unified brand subtitle: `30-second judgment, 80% in one picture`.
- Reader-first 3080 brief workflow with a three-unit TLDR contract.
- Value-weighted source claim ledger and 80% visual coverage gate.
- Feishu/Lark, Word, and Markdown output routing.
- Deterministic preflight, three-role review packets, and blind-reader replay protocol.
- Balanced trigger evaluation fixtures and offline self-test.
- Approval-gated dependency diagnostics for Feishu CLIs and `beautiful-feishu-whiteboard`.
- Bilingual project documentation and GitHub community files.

### Changed

- Defined “一句话” as one primary judgment sentence plus 1–3 evidence/action/boundary support lines, and connected that contract to Markdown/XML preflight fixtures.
- Replaced three mandatory runtime documents with one compact `SKILL.md` execution kernel and conditional reference routing.
- Added a 12-capability single-owner contract plus CI-enforced 15KB/200-line context budget.
- Retired the duplicated `runtime-core` and user-supplement synchronization chain after migrating their unique rules.
