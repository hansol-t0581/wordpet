#!/usr/bin/env python3
"""Paste gen_pet_sprites.py output into js/ui/sprites.js.

Rewrites the four body-map literals and each stage's `face:` block in place,
leaving legs, anchors, feet and the drawing code alone. Run it after editing the
geometry in gen_pet_sprites.py:

    python3 design/tools/sync_sprites.py && python3 design/tools/sync_sprites.py --check

Keeping this a script rather than a hand-copy matters: the face coordinates are
derived from each stage's head blob, so moving a head in the generator and not
re-deriving the face silently slides the eyes off the skull.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPRITES = ROOT / "js/ui/sprites.js"
GEN = ROOT / "design/tools/gen_pet_sprites.py"


def generated():
    out = subprocess.run([sys.executable, str(GEN)], capture_output=True, text=True, cwd=ROOT)
    if out.returncode:
        sys.exit(f"generator failed:\n{out.stderr}")
    maps = dict(re.findall(r"const (\w+) = \[\n(.*?)\n\];", out.stdout, re.S))
    faces = {}
    for name, blob in re.findall(r"// (\w+) face: (\{.*?\})\n", out.stdout):
        faces[name] = eval(blob)  # our own generator's output, not third-party data
    return maps, faces


def face_js(f):
    return (
        f"    face: {{\n"
        f"      eyeFar: [{f['eyeFar'][0]}, {f['eyeFar'][1]}], eyeNear: [{f['eyeNear'][0]}, {f['eyeNear'][1]}], "
        f"farScale: {f['farScale']}, nearScale: {f['nearScale']},\n"
        f"      eyeW: {f['eyeW']}, eyeH: {f['eyeH']},\n"
        f"      beak: [{f['beak'][0]}, {f['beak'][1]}], beakW: {f['beakW']}, beakH: {f['beakH']},\n"
        f"      cheek: {f['cheek']}, cheekFar: [{f['cheekFar'][0]}, {f['cheekFar'][1]}], "
        f"cheekNear: [{f['cheekNear'][0]}, {f['cheekNear'][1]}],\n"
        f"    }},"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="exit 1 if sprites.js is stale")
    args = ap.parse_args()

    maps, faces = generated()
    src = SPRITES.read_text()
    out = src

    for name, body in maps.items():
        out = re.sub(rf"const {name} = \[\n.*?\n\];", f"const {name} = [\n{body}\n];", out, flags=re.S)

    for stage, f in faces.items():
        # the face block belonging to this stage: from its key to its `legs:` line
        pat = rf"(  {stage}: \{{\n    scale: [\d.]+,\n    map: {stage.upper()},\n)    face: \{{.*?\n    \}},"
        if not re.search(pat, out, re.S):
            sys.exit(f"could not find {stage}'s face block in sprites.js")
        out = re.sub(pat, lambda m: m.group(1) + face_js(f), out, flags=re.S)

    if args.check:
        if out != src:
            sys.exit("sprites.js is stale — run: python3 design/tools/sync_sprites.py")
        print("sprites.js matches the generator")
        return
    if out == src:
        print("sprites.js already up to date")
        return
    SPRITES.write_text(out)
    print(f"updated {', '.join(maps)} maps + {', '.join(faces)} faces in js/ui/sprites.js")


if __name__ == "__main__":
    main()
