"""Transport must preserve genuine reader findings without waiving bad fields."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"scripts"),str(ROOT/"tests")]
import native_review_transport as transport
import review_repair
import scan_reading
import visual_anchors
import test_checked_delivery_cli as fixture


class MixedReturn(unittest.TestCase):
    def test_only_bad_leaves_are_repairable(self):
        f=fixture.CheckedDeliveryCLITests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        role=json.loads(f.reviews[0].read_text())
        packet=f.base/"packets/review_packet_reader.md"
        role["verdict"]="FAIL"
        rr=role["reader_value"]["checks"]["expression"]["scan_reading"]
        rr["checks"]["conditions"].update(status="fail",reason="The date is buried below the decision.")
        rr["detail_quote"]="invented quote absent from the candidate"
        role["body_completion"]["requirements"][0]["status"]="fail"
        role["body_completion"]["requirements"][0]["reason"]="The mapped paragraph omits the sample."
        d=transport.diagnose(role,packet,f.inputs_path,{})
        self.assertEqual([d["path"] for d in d["structural"]],["/reader_value/checks/expression/scan_reading/detail_quote"])
        self.assertIn("The mapped paragraph omits the sample.",json.dumps(d["findings"]))
        self.assertIn("The date is buried below the decision.",json.dumps(d["findings"]))
        rr["detail_quote"]=rr["cues"][0]["quote"]
        self.assertFalse(transport.diagnose(role,packet,f.inputs_path,{})["structural"])
        role["reader_value"]["checks"]["expression"]["action"]="invented"
        self.assertEqual(transport.diagnose(role,packet,f.inputs_path,{})["structural"][0]["path"],"/reader_value/checks/expression/action")


class VisualAnchor(unittest.TestCase):
    def test_registered_element_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); md=p/"article.md"; pic=p/"one.svg"; preview=p/"one.png"
            md.write_text("Initial report.\n![one picture](one.svg)\n");preview.write_bytes(b"fixture not live evidence")
            pic.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><text x="1" y="20">Shown label</text><desc>Hidden narration</desc></svg>')
            v=visual_anchors.register(md,preview); a=dict(element=0,svg_sha256=v["svg"]["sha256"],render_sha256=v["preview"]["sha256"])
            self.assertTrue(visual_anchors.matches("Shown label",a,v))
            for q,anchor in [("Hidden narration",a),("Shown label",dict(a,render_sha256="not-this-render")),("shown label",a)]:
                self.assertFalse(visual_anchors.matches(q,anchor,v))
            r=scan_reading.template(md.read_text(),"brief")
            r.update(cues=[dict(kind="visual-label",quote="Shown label",visual_anchor=a)],takeaway="The report names the label.",conditions=[dict(location="cue",cue_index=0,quote="label")],detail_quote="Initial report.")
            for check in r["checks"].values(): check.update(status="pass",reason="Fixture checks evidence binding only.")
            self.assertEqual(scan_reading.validate(r,md.read_text(),"brief",v),[])
            r["detail_quote"]="Shown label"
            self.assertTrue(scan_reading.validate(r,md.read_text(),"brief",v))
            pic.write_text(pic.read_text().replace('<text ','<text opacity="0" '))
            self.assertFalse(visual_anchors.register(md,preview))
