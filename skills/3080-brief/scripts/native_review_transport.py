"""Separate recorded author work from field repair on the registered 3080 packet."""
import json
from pathlib import Path
import re
import editorial_gate
from review_evidence import Diagnostic


def diagnose(body, packet_path, owner_path, dependencies):
    structural, findings = [], []
    def collect(errors):
        for e in errors:
            entry = {"path":getattr(e,"path",None),"message":str(e)}
            if getattr(e,"finding",False):
                cursor = body
                for token in entry["path"].strip("/").split("/"):
                    parent=cursor
                    cursor=cursor[int(token)] if isinstance(cursor,list) else cursor[token]
                # Retain actual reviewer language for author triage, not a generated diagnosis.
                entry["evidence"] = (parent if isinstance(parent,dict) and isinstance(cursor,str)
                                     and token in {"status","decision","result","classification"} else cursor)
                findings.append(entry)
            else:
                structural.append(entry)
    try:
        packet=Path(packet_path).read_text()
        if not isinstance(body,dict):
            raise ValueError("Expected native review object")
        if body.get("reviewer_role") not in editorial_gate.AXES:
            collect([Diagnostic("Unknown role","/reviewer_role")])
        if body.get("verdict") not in ("PASS","FAIL"):
            collect([Diagnostic("Expected PASS or FAIL","/verdict")])
        if "## Mandatory Editorial Evidence" in packet:
            if not owner_path:
                raise ValueError("Missing registered editorial owner")
            bundle=json.loads(Path(owner_path).read_text())
            collect(editorial_gate.validate(body,bundle))
            # New packets require every assigned gate; legacy packets retain their checks.
            gates=re.findall(r"^- (G\d+): ",packet.split("## Role-Specific PASS Gates\n",1)[-1].split("\n## ",1)[0],re.M)
            if gates and isinstance(body.get("checks"),list):
                checked=[]
                for i,c in enumerate(body["checks"]):
                    if not isinstance(c,dict): continue
                    gate=str(c.get("name","")).split(":",1)[0]
                    if gate not in gates or gate in checked:
                        collect([Diagnostic("Check name must identify one unique assigned gate",f"/checks/{i}/name")])
                    checked.append(gate)
                for n,gate in enumerate(g for g in gates if g not in checked):
                    collect([Diagnostic(f"Missing check for {gate}; supply its name, result and specific evidence",f"/checks/{len(checked)+n}")])
        else:
            # The transport suite exercises tiny packets. They are never a
            # basis for full native delivery; do not read unrelated owner data.
            for key in ("checks","blocking_issues","unsupported_claims","missing_coverage","required_fixes"):
                if not isinstance(body.get(key),list):
                    collect([Diagnostic("Expected an array","/"+key)])
            for i,c in enumerate(body.get("checks",[]) if isinstance(body.get("checks"),list) else []):
                if isinstance(c,dict) and c.get("result")=="FAIL":
                    collect([Diagnostic(c.get("reason") or "Failed check",f"/checks/{i}/result",True)])
    except (OSError, ValueError, TypeError, AttributeError, KeyError, IndexError) as exc:
        structural.append({"path":None,"message":"Invalid registered review evidence: "+str(exc)})
    return {"structural":structural,"findings":findings}
