"""Register flat SVG labels from the exact local Markdown picture, never the spec.

The source element and preview are evidence addresses, not proof of visibility:
the reviewer must independently observe the quoted label in the registered render.
Unsupported SVG/CSS requires an ordinary candidate-text anchor.
"""
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET
import reader_value


def register(candidate, preview):
    if not candidate or not preview or Path(candidate).suffix.lower() != ".md":
        return {}
    targets = re.findall(r"^!\[[^\]\n]*\]\(([^()\s]+)\)\s*$", Path(candidate).read_text(), re.M)
    if len(targets) != 1:
        return {}
    uri = urlsplit(targets[0])
    if uri.scheme or uri.netloc or uri.query or uri.fragment or Path(uri.path).suffix.lower() != ".svg":
        return {}
    svg = (Path(candidate).resolve().parent / unquote(uri.path)).resolve()
    if not svg.is_file() or svg.parent != Path(candidate).resolve().parent:
        return {}
    root = ET.parse(svg).getroot()
    tag = "{http://www.w3.org/2000/svg}"
    if root.tag != tag+"svg" or set(root.attrib)-{"width","height","viewBox","version","role","aria-label"}:
        return {}
    # Deliberately restricted: no inherited styles, transforms, scripts, masks,
    # definitions, hidden ancestors or off-canvas origins. Reject, don't guess.
    if any(e.tag not in {tag + t for t in ("svg","text","rect","line","title","desc")} or
           any(k in e.attrib for k in ("style","class","opacity","display","visibility","mask","clip-path","transform")) for e in root.iter()):
        return {}
    try:
        left,top,w,h = map(float,root.attrib["viewBox"].split())
    except (KeyError, ValueError):
        return {}
    labels = []
    for i,e in enumerate(root):
        if e.tag != tag+"text" or len(e) or not (e.text or "").strip(): continue
        if set(e.attrib)-{"x","y","font-family","font-size","font-weight","fill","text-anchor"}: continue
        try:
            if not (left <= float(e.get("x")) < left+w and top < float(e.get("y")) <= top+h and float(e.get("font-size",16)) > 0): continue
        except (ValueError, TypeError):
            continue
        if not re.fullmatch(r"#[a-fA-F0-9]{6}",e.get("fill","#000000")): continue
        labels.append({"element":i,"label":e.text})
    if not labels: return {}
    ref = lambda p: {"path":str(Path(p).resolve()),"sha256":reader_value.sha256(p)}
    return {"candidate":ref(candidate),"svg":ref(svg),"preview":ref(preview),"labels":labels}


def matches(quote, anchor, registered):
    if not registered or not isinstance(anchor,dict) or not isinstance(quote,str) or not quote.strip(): return False
    return (anchor.get("render_sha256") == registered["preview"]["sha256"]
            and anchor.get("svg_sha256") == registered["svg"]["sha256"]
            and type(anchor.get("element")) is int
            and any(v["element"] == anchor["element"] and quote in v["label"] for v in registered["labels"]))


def fault(quote, anchor, registered):
    """Return the proven-bad leaf, never pick a similar label for the reviewer."""
    if not registered: return None
    if not isinstance(anchor,dict): return "/visual_anchor"
    for field,entry in (("render_sha256","preview"),("svg_sha256","svg")):
        if anchor.get(field) != registered[entry]["sha256"]: return "/visual_anchor/"+field
    labels=[v for v in registered["labels"] if type(anchor.get("element")) is int and v["element"]==anchor["element"]]
    if not labels: return "/visual_anchor/element"
    return "/quote" if not isinstance(quote,str) or not quote.strip() or quote not in labels[0]["label"] else None
