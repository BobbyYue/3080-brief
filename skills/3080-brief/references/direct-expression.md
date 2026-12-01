# Direct Expression

Lead with the source-supported answer. Compare a corrective sentence with an
equally accurate direct alternative, not only with deletion. Necessary
prohibitions, refusals, negative findings and uncertainty remain explicit.
"不是……而是……", "不能", "不按" and English equivalents are attention signals,
not banned words or automatic rewrite rules.

## Use The Existing Workflow

1. **Before prose:** add `expression_plan` to the existing required-answer plan.
   Select leading answer IDs, an opening move with its reason, and placements
   for essential limits. `reader_answers.py lock` requires it;
   `lifecycle_delivery.py` derives the same plan rather than accepting a second
   author-edited copy. See [required answers](required-reader-answers.md).
2. **While writing:** prepare the comparison for each complete unit with
   `direct_expression.py prepare --text UNIT --stage during --output REVIEW`.
   Fill that record as `expression_review` in the existing unit checkpoint.
   The lifecycle requires current text, a direct alternative or a justified
   protected original, and contextual keep/revise decisions.
3. **After writing:** the existing Reader independently completes
   `reader_value.checks.expression.direct_expression` for the full candidate,
   without the author's keep rationales. Inspect the title, takeaway, picture
   labels, question table and body together. Existing aggregation and delivery
   reject missing, stale or unresolved records. Source review still owns
   fidelity; Visualization still owns rendered reading. No fourth reviewer,
   additional round or visible checklist is added.

Use the script-generated templates for exact fields. Standard and Strict use
the existing independent Reader; explicit Fast uses the same record as a
disclosed self-check. Scoped updates retain unaffected review evidence and
check current expression through the existing editorial receipt. A pending
or revise decision cannot become PASS by changing only a status label.

## Compare Meaning And Reading Effort

- Identify the answer and any actual misconception. A real reader concern can
  justify correction; generic fear of misunderstanding is insufficient.
- Preserve subject, polarity, scope, conditions, confidence, responsibility,
  action and attribution. "No evidence of improvement" differs from "evidence
  of no improvement." A direct sentence can itself be negative.
- Explain the alternative's concrete benefit or retain the already-clear
  original. Alternatives are private comparison evidence, not extra versions
  the user must choose between.
- Review repeated warnings and labels as a group, including their placement.
  Each local caveat may have a reason while their accumulation still obscures
  the result. Conversely, overview/detail repetition may support separate
  entry points and the distinct jobs of the three required TLDR units.
- Keep interpretation-changing conditions beside their claims. A common scope
  can sit at a section entrance if relevant readers still encounter it; only
  background that does not change local decisions belongs in method notes.

Counts select candidates for inspection, not pass/fail thresholds. Identical
sentences share one comparison with all occurrence positions; the existing
final Reader owns cross-unit burden. The scanner does not establish semantic
quality. Reviewers must add missed wording and evaluate whole-text effort.
All-keep is acceptable when the comparisons support it.

For 3080, direct-expression records use the exact delivered candidate's reading
surface once, preferring its already-bound rendered text for HTML. Supporting
TLDR/body excerpts and visual specifications remain evidence, not extra visible
occurrences. Reuse the existing render snapshot; no new screenshot pass is added.
Actual repeated labels across the takeaway, visual and body remain in scope.

## Synthetic Examples

### 段内重复设限

作者完成一个单元时、Reader 独立读终稿时，都在既有的 `whole_text` 里读完整段，包括没有词表命中的段落。
先问每处在限制哪个对象、哪种推断、哪个时段或行动。若要删，从原文圈出最小可独立删除的半句，再指出同段留下的哪句已经说清同一界限。
接起来读：结论、依据和适用条件还在吗？同一意思只提一组返修；作者修改原文后，用新文本重做受影响的记录。
若各有作用，逐处引用并写明删去会损失什么。暂难判断时说清缺的语境，不能通过，也不能假设有可删字数。

用既有 `whole_text.reading_effect` 写实际观察；`limit_paragraphs` 预列同段多处信号，评审主动补录无提示的重复。
每条定位到当前可见文字的 `start` 和 `paragraph`，段内按意思填 `groups`：
`decision=keep` 时，`kept` 逐处给出原文 `quote` 和独特作用 `role`，`cuts=[]`；
`decision=revise` 时，`kept` 只引一处仍保留的边界，`cuts` 引可删半句，每组 `reason` 解释删后效果。
相同引文在本段出现多次时用 `at` 区分位置（段内从零起的字符偏移）。多个提示指向同一处时不要求每个词单独建项。
作者检查和 Reader 均可补项；开头、图和问题表是独立入口，不得用另一入口的条件为本处删句举证。
脚本核对原文、位置、定位覆盖和未决状态，不评定语义或按数目扣分。

| 合成段落或场景 | 处理 |
| --- | --- |
| 本次核验仅限夜班记录，白班另行抽取；本轮覆盖的时段是夜班。 | 留“本次核验仅限夜班记录”；删“；本轮覆盖的时段是夜班”。“白班另行抽取”是后续动作，要留。 |
| 抽检的是纸质凭证，所取材料全是纸本。 | 两处都可能没有信号。若上下文说的是同一批材料，删“，所取材料全是纸本”；留“抽检的是纸质凭证”。 |
| 未发现账实差异，不能确认月底余额。 | 前者是抽检结果，后者限制可确认的时间对象。分别保留，不因两个否定而返修。 |
| 开头和图注都写“仅限夜班记录”，问题表单列时也要交代分母。 | 分开使用时，每处都应能解释自己的结果；跨入口重现不是段内重复。 |

The following invented cases illustrate choices, not fixed replacements.

| Original | Candidate or decision | Meaning to protect |
| --- | --- | --- |
| 这次调整不是增加审批，而是把现有审批移到提交前。 | 这次调整把现有审批移到提交前，审批数量不变。 | The timing changes; the number does not. Keep correction if added approval is the reader's actual concern. |
| 不能省略的工作：核对分母。不能省略的工作：标注时间范围。 | 核对分母，并标注时间范围。 | Both required actions remain. Useful section-entry reminders may still recur. |
| 不按工单数量判断效果，而看问题是否解决。 | 以问题是否解决判断效果，工单数量不作为效果依据。 | Preserve the excluded criterion; do not invent another reporting requirement. |
| 禁止将未脱敏日志发到外部群。 | Keep the prohibition. | A vague reminder about safety weakens the restriction. |
| 本轮未发现错误率下降，样本不足以排除小幅变化。 | Keep the finding and limit. | "质量稳定" or "方案无效" would add unsupported certainty. |
| This is not proof of a rollout benefit, but a pilot result. | The result covers this pilot; rollout benefits remain untested. | Use only when both scope and untested status are source-supported. |

## Upgrade And Verification

Skill v43 uses direct-expression v2 inside reader-value v6. Regenerate old
comparison records on the bound text; do not backfill empty paragraph reviews.
Old records without direct comparisons and
old functional plans/units without expression evidence need regeneration, not
automatic PASS backfill. Ongoing runs retain their original engine evidence;
an engine change blocks silent resume. Keep failed records and cumulative retry
budgets during any explicitly reviewed migration.

Use synthetic regression cases to verify record enforcement. A passing unit
test is not evidence that a real reader preferred a rewrite. The independent
review checks proposed alternatives; the Source role checks whether any actual
edit preserves evidence. This feature applies to the cooperating workflow and
does not automatically rewrite previously published articles.
