# Read MASTER-DESIGN.pptx and report what the teacher changed.
#
#   python3 design/tools/extract_design.py            # dump all synced shapes as JSON
#   python3 design/tools/extract_design.py --diff     # compare against design/manifest.json baselines
#
# Stdlib only (zipfile + ElementTree, read-only) so it runs on a bare Mac.
# Shape names are the sync keys; note:*/ref:* and unnamed shapes are ignored.
# After Claude applies a sync, it updates the manifest baselines so the next
# diff starts clean (see design/PROTOCOL.md).

import argparse
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # design/
PROJECT = os.path.dirname(ROOT)
PPTX = os.path.join(PROJECT, "MASTER-DESIGN.pptx")
MANIFEST = os.path.join(ROOT, "manifest.json")

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
EMU_PER_PT = 12700.0


def q(tag):
    pfx, local = tag.split(":")
    return f"{{{NS[pfx]}}}{local}"


def shape_text(el):
    paras = []
    for p in el.iter(q("a:p")):
        runs = [t.text or "" for t in p.iter(q("a:t"))]
        paras.append("".join(runs))
    return "\n".join(paras).strip()


def solid_fill(props):
    """First solidFill directly under spPr (not inside a line)."""
    if props is None:
        return None
    for child in props:
        if child.tag == q("a:solidFill"):
            clr = child.find(q("a:srgbClr"))
            if clr is not None:
                return clr.get("val")
    return None


def line_fill(props):
    ln = props.find(q("a:ln")) if props is not None else None
    if ln is None:
        return None
    sf = ln.find(q("a:solidFill"))
    if sf is not None:
        clr = sf.find(q("a:srgbClr"))
        if clr is not None:
            return clr.get("val")
    return None


def walk(container, out, slide_name, dx=0.0, dy=0.0):
    for el in container:
        tag = el.tag
        if tag == q("p:grpSp"):
            gpr = el.find(q("p:grpSpPr"))
            xfrm = gpr.find(q("a:xfrm")) if gpr is not None else None
            gdx, gdy = dx, dy
            if xfrm is not None:
                off = xfrm.find(q("a:off"))
                ch = xfrm.find(q("a:chOff"))
                if off is not None and ch is not None:
                    gdx += (float(off.get("x")) - float(ch.get("x"))) / EMU_PER_PT
                    gdy += (float(off.get("y")) - float(ch.get("y"))) / EMU_PER_PT
            walk(el, out, slide_name, gdx, gdy)
            continue
        if tag not in (q("p:sp"), q("p:pic")):
            continue
        nv = el.find(".//" + q("p:cNvPr"))
        if nv is None:
            continue
        name = nv.get("name") or ""
        if ":" not in name or name.split(":")[0] in ("note", "ref"):
            continue
        spPr = el.find(q("p:spPr"))
        xfrm = spPr.find(q("a:xfrm")) if spPr is not None else None
        rec = {"slide": slide_name, "kind": "picture" if tag == q("p:pic") else "shape"}
        if xfrm is not None:
            off, ext = xfrm.find(q("a:off")), xfrm.find(q("a:ext"))
            if off is not None:
                rec["x"] = round(float(off.get("x")) / EMU_PER_PT + dx, 1)
                rec["y"] = round(float(off.get("y")) / EMU_PER_PT + dy, 1)
            if ext is not None:
                rec["w"] = round(float(ext.get("cx")) / EMU_PER_PT, 1)
                rec["h"] = round(float(ext.get("cy")) / EMU_PER_PT, 1)
        fill = solid_fill(spPr)
        if fill:
            rec["fill"] = fill
        line = line_fill(spPr)
        if line:
            rec["line"] = line
        txt = shape_text(el)
        if txt:
            rec["text"] = txt[:120]
        if tag == q("p:pic"):
            blip = el.find(".//" + q("a:blip"))
            if blip is not None:
                rec["imageRel"] = blip.get(q("r:embed"))
        if name in out:
            # duplicate names would make a sync ambiguous — surface loudly
            rec["DUPLICATE_NAME"] = True
        out[name] = rec


def read_deck(path):
    shapes = {}
    with zipfile.ZipFile(path) as z:
        pres = ET.fromstring(z.read("ppt/presentation.xml"))
        rels = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
        rel_map = {r.get("Id"): r.get("Target") for r in rels}
        sldIds = pres.find(q("p:sldIdLst"))
        order = [rel_map[s.get(q("r:id"))].replace("slides/", "") for s in sldIds]
        media = {n: z.getinfo(n).CRC for n in z.namelist() if n.startswith("ppt/media/")}
        for i, fname in enumerate(order, 1):
            xml = ET.fromstring(z.read(f"ppt/slides/{fname}"))
            csld = xml.find(q("p:cSld"))
            slide_name = csld.get("name") or f"slide{i}"
            tree = csld.find(q("p:spTree"))
            # map image rels for this slide so image swaps are detectable
            relp = f"ppt/slides/_rels/{fname}.rels"
            img_rels = {}
            if relp in z.namelist():
                srels = ET.fromstring(z.read(relp))
                for rel in srels:
                    tgt = rel.get("Target").replace("../media/", "ppt/media/")
                    img_rels[rel.get("Id")] = {"file": tgt, "crc": media.get(tgt)}
            before = set(shapes)
            walk(tree, shapes, slide_name)
            for name in set(shapes) - before:
                rel = shapes[name].pop("imageRel", None)
                if rel and rel in img_rels:
                    shapes[name]["image"] = os.path.basename(img_rels[rel]["file"])
                    shapes[name]["imageCrc"] = img_rels[rel]["crc"]
    return shapes


def load_manifest():
    with open(MANIFEST) as f:
        return json.load(f)


def apply_stage_origin(shapes, manifest):
    """LAYOUT-* slides carry the stage frame; report stage-relative coords so
    1 pt = 1 game px keeps holding for layout shapes."""
    stage = (manifest or {}).get("stage")
    if not stage:
        return
    ox, oy = stage["origin"]
    prefix = stage.get("slidePrefix", "LAYOUT-")
    for rec in shapes.values():
        if rec.get("slide", "").startswith(prefix):
            if "x" in rec:
                rec["x"] = round(rec["x"] - ox, 1)
            if "y" in rec:
                rec["y"] = round(rec["y"] - oy, 1)


def diff(shapes, manifest, tol=0.75):
    base = manifest["shapes"]
    report = {"moved": [], "resized": [], "restyled": [], "retexted": [],
              "new": [], "missing": [], "imageSwapped": [], "duplicates": [],
              "oversized": []}
    for name, rec in shapes.items():
        if rec.get("DUPLICATE_NAME"):
            report["duplicates"].append(name)
        b = base.get(name)
        if not b:
            report["new"].append({"name": name, **{k: rec.get(k) for k in ("slide", "x", "y", "w", "h", "text", "fill")}})
            continue
        bl = b.get("baseline")
        if not bl:  # binding registered but never baselined — treat as new
            report["new"].append({"name": name, **{k: rec.get(k) for k in ("slide", "x", "y", "w", "h")}})
            continue
        if all(k in rec for k in ("x", "y")) and (abs(rec["x"] - bl["x"]) > tol or abs(rec["y"] - bl["y"]) > tol):
            report["moved"].append({"name": name, "from": [bl["x"], bl["y"]], "to": [rec["x"], rec["y"]],
                                    "delta": [round(rec["x"] - bl["x"], 1), round(rec["y"] - bl["y"], 1)],
                                    "binds": b.get("binds"), "sync": b.get("sync")})
        if all(k in rec for k in ("w", "h")) and (abs(rec["w"] - bl["w"]) > tol or abs(rec["h"] - bl["h"]) > tol):
            report["resized"].append({"name": name, "from": [bl["w"], bl["h"]], "to": [rec["w"], rec["h"]],
                                      "binds": b.get("binds"), "sync": b.get("sync")})
        if "fill" in rec and bl.get("fill") and rec["fill"] != bl["fill"]:
            report["restyled"].append({"name": name, "fill": {"from": bl["fill"], "to": rec["fill"]},
                                       "binds": b.get("binds"), "sync": b.get("sync")})
        if "text" in rec and "text" in bl:
            a = re.sub(r"\s+", " ", rec["text"]).strip()
            c = re.sub(r"\s+", " ", bl["text"].replace(" | ", "\n")).strip()
            if a and c and a != c:
                report["retexted"].append({"name": name, "from": c[:60], "to": a[:60],
                                           "binds": b.get("binds"), "sync": b.get("sync")})
        if "imageCrc" in rec:
            if bl.get("imageCrc") and bl["imageCrc"] != rec["imageCrc"]:
                report["imageSwapped"].append({"name": name, "binds": b.get("binds"), "sync": b.get("sync")})
        bounds = b.get("bounds")
        if bounds and all(k in rec for k in ("w", "h")):
            if rec["w"] > bounds["w"] + tol or rec["h"] > bounds["h"] + tol:
                report["oversized"].append({"name": name, "size": [rec["w"], rec["h"]],
                                            "bounds": [bounds["w"], bounds["h"]],
                                            "note": bounds.get("note", "exceeds its allowed boundary")})
    for name, b in base.items():
        if name not in shapes:
            report["missing"].append({"name": name, "slide": b.get("slide")})
    return {k: v for k, v in report.items() if v}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pptx", default=PPTX)
    ap.add_argument("--diff", action="store_true")
    ap.add_argument("--update-baselines", action="store_true",
                    help="after a sync is applied: write current deck state into manifest baselines")
    args = ap.parse_args()

    shapes = read_deck(args.pptx)
    try:
        manifest = load_manifest()
    except FileNotFoundError:
        manifest = None
    apply_stage_origin(shapes, manifest)
    if args.update_baselines:
        for name, rec in shapes.items():
            entry = manifest["shapes"].setdefault(name, {"slide": rec.get("slide")})
            entry["baseline"] = {k: rec[k] for k in ("x", "y", "w", "h", "text", "fill", "imageCrc") if k in rec}
        # drop baselines for shapes deleted from the deck
        for name in [n for n in manifest["shapes"] if n not in shapes]:
            del manifest["shapes"][name]
        with open(MANIFEST, "w") as f:
            json.dump(manifest, f, indent=1, ensure_ascii=False)
        print(f"baselines updated for {len(shapes)} shapes")
        return
    if args.diff:
        report = diff(shapes, load_manifest())
        if not report:
            print("NO CHANGES — deck matches the last-synced baselines.")
            return
        json.dump(report, sys.stdout, indent=1, ensure_ascii=False)
        print()
    else:
        json.dump(shapes, sys.stdout, indent=1, ensure_ascii=False)
        print()


if __name__ == "__main__":
    main()
