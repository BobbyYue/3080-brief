"""Synthetic evidence/transport regressions; no article drafts or reader scores."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import body_completion
import direct_expression as expr
import editorial_gate
import native_review_transport as transport
from expression_fixture import structural_expression
from scan_fixture import structural_scan
import reader_value
import test_checked_delivery_cli as full_fixture


FIRST = "仅限初次盘点"
CUT = "，不涉及初次之后的盘点"
OTHER = "复盘日期尚未确定"
TEXT = "这批签字记录" + FIRST + CUT + "；" + OTHER + "。"


def kept(q, role):
    return {"quote": q, "role": role}


def group(anchors, reason, cuts=()):
    return {"decision": "revise" if cuts else "keep", "kept": anchors,
            "cuts": [{"quote": q} for q in cuts], "reason": reason}


def duplicate():
    return group([kept(FIRST, "限定签字记录适用的盘点轮次。")], "去掉后半句，首次范围和待定日期仍清楚。", [CUT])


class LimitTests(unittest.TestCase):
    def validated(self, text, groups, stage="after"):
        r = structural_expression(text, stage)
        r["whole_text"]["limit_paragraphs"] = [dict(start=0, paragraph=text, groups=groups)]
        return expr.validate(r, text, stage)

    def test_mixed_paragraph_returns_only_the_confirmed_author_finding(self):
        for stage in ("during", "after"):
            errors = self.validated(TEXT, [duplicate(), group([kept(OTHER, "复盘安排仍未知。")], "删后会误读为已定日期。")], stage)
            self.assertEqual(len(errors), 1, errors)
            self.assertTrue(errors[0].finding)
            self.assertTrue(errors[0].path.endswith("/groups/0/decision"))

    def test_distinct_claims_and_constraints_survive(self):
        for a, b, ra, rb in [
            ("未发现样品破损", "不能确认封条完整", "交代抽检所见。", "封条是另一项检查。"),
            ("不能确认今天到账", "不能承诺明天退款", "到账状态未定。", "另有退款承诺边界。"),
            ("Only applies to returned units", "no guarantee of replacement", "Population.", "Separate service commitment.")]:
            text = a + "；" + b + "。"
            self.assertTrue(expr.limit_template(text))
            self.assertEqual(self.validated(text, [group([kept(a, ra), kept(b, rb)], ra + rb)]), [])

    def test_no_trigger_still_accepts_manual_discovery_and_requires_revision(self):
        a, b = "采样时段是凌晨", "，取样都在凌晨进行"
        text = a + b + "；白班另排。"
        self.assertFalse(expr.limit_template(text))
        for stage in ("during", "after"):
            errors = self.validated(text, [group([kept(a, "保留时段。")], "后半句未增加条件；白班安排仍保留。", [b])], stage)
            self.assertEqual(len(errors), 1, errors)
            self.assertTrue(errors[0].finding)
            self.assertEqual(expr.validate(structural_expression(a + "；白班另排。", stage), a + "；白班另排。", stage), [])

    def test_missing_v1_empty_pending_and_uncovered_cue_cannot_pass(self):
        r = structural_expression(TEXT)
        for mode in ("v1", "missing", "discard", "empty", "pending", "uncovered"):
            rec = copy.deepcopy(r)
            rows = rec["whole_text"]["limit_paragraphs"]
            if mode == "v1":
                rec["version"] = 1
            elif mode == "missing":
                del rec["whole_text"]["limit_paragraphs"]
            elif mode == "discard":
                rows.clear()
            elif mode in ("pending", "uncovered"):
                g = duplicate()
                if mode == "pending":
                    g["decision"] = "pending"
                rows[0]["groups"] = [g]
            errors = expr.validate(rec, TEXT)
            self.assertTrue(any(not getattr(e, "finding", False) for e in errors), mode)

    def test_stale_ambiguous_overlapping_and_absent_evidence(self):
        text = "仅限复核，仅限复核。"
        g = group([dict(kept("仅限复核", "保留操作范围。"), at=0)], "相同限定在同一段内重复。", ["仅限复核"])
        for at in (None, 0, 2, True, []):
            x = copy.deepcopy(g)
            if at is not None:
                x["cuts"][0]["at"] = at
            self.assertTrue(any(not e.finding for e in self.validated(text, [x])))
        g["cuts"][0]["at"] = 5
        self.assertTrue(all(e.finding for e in self.validated(text, [g])))
        for bad in ("仅限抽查", "另一入口写过。", ""):
            x = copy.deepcopy(g)
            x["kept"][0]["quote"] = bad
            self.assertTrue(any(not e.finding for e in self.validated(text, [x])))
        g["kept"] = []
        self.assertTrue(any(not e.finding for e in self.validated(text, [g])))

    def test_two_bare_cues_are_not_two_quoted_boundaries(self):
        text = "仅限复核报告，不涉及复核以外的报告。"
        g = group([kept("仅限", "范围。")], "第二处重复第一处。", ["不涉及"])
        self.assertTrue(any(not e.finding for e in self.validated(text, [g])))

    def test_two_nested_operators_can_qualify_one_indivisible_claim(self):
        text = "未必不能延期。"
        self.assertTrue(expr.limit_template(text))
        self.assertEqual(self.validated(text, [group(
            [kept("未必不能延期", "延期的可能性尚存。")], "删去未必就断定不能延期，删去不能则反转了所限定的命题。")]), [])

    def test_independent_entries_never_supply_each_others_evidence(self):
        text = "仅限首班。\n![仅限首班](chart.svg)\n| 谁入样？ | 仅限首班。 | 仅限有记录者。 |"
        self.assertEqual(expr.limit_template(text), [])
        self.assertTrue(expr.limit_errors([dict(start=0, paragraph=text, groups=[])], text))
        with tempfile.TemporaryDirectory() as tmp:
            for suffix in ("html", "xml"):
                path = Path(tmp) / ("brief." + suffix)
                path.write_text("<doc><p>仅限<b>首班</b>。</p><figure><text>仅限首班。</text></figure>"
                                "<table><tr><td>仅限首班。</td><td>仅限有记录者。</td></tr></table></doc>")
                surface = editorial_gate.expression_text({"body_candidate": body_completion.ref(path)})
                self.assertEqual(surface.splitlines(), ["仅限首班。", "仅限首班。", "仅限首班。", "仅限有记录者。"])
                self.assertFalse(expr.limit_template(surface))

    def test_native_fail_contains_both_anchors_for_original_author(self):
        import json
        import reader_answers
        fixture = full_fixture.CheckedDeliveryCLITests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        body = reader_answers.load(fixture.reviews[0])
        bundle = reader_answers.load(fixture.inputs_path)
        surface = editorial_gate.expression_text(bundle)
        # Existing native fixture, not production material. Use one source-free
        # synthetic insertion and regenerate only the direct-expression record.
        path = fixture.base / "limit-surface.txt"
        text = surface + "\n" + TEXT
        path.write_text(text)
        candidate = bundle.get("delivery_artifact") or bundle["body_candidate"]
        bundle["body_visible_text"] = dict(body_completion.ref(path), candidate_sha256=candidate["sha256"])
        owner = fixture.base / "limit-owner.json"
        owner.write_text(json.dumps(bundle))
        ex = structural_expression(text)
        ex["whole_text"]["limit_paragraphs"][-1]["groups"] = [
            duplicate(), group([kept(OTHER, "复盘排期未知。")], "日期和签名覆盖的对象不同。")]
        expression = body["reader_value"]["checks"]["expression"]
        expression["direct_expression"] = ex
        expression["scan_reading"] = structural_scan(text, reader_value.SCAN_PROFILE)
        body["verdict"] = "FAIL"
        diagnosis = transport.diagnose(body, fixture.base / "packets/review_packet_reader.md", owner, {})
        matches = [x for x in diagnosis["findings"] if "/limit_paragraphs/" in x["path"]]
        self.assertEqual(len(matches), 1, diagnosis)
        self.assertEqual(matches[0]["evidence"], duplicate())
        self.assertEqual(diagnosis["structural"], [])
