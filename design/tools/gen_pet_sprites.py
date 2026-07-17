#!/usr/bin/env python3
"""Generate the pet body maps in js/ui/sprites.js.

The pet is one species across three stages, so the stages are not drawn
independently — they are the same blob vocabulary (head, crest, neck, body,
tail, wing) re-proportioned. That is what makes the progression read as one
creature growing up rather than three unrelated sprites, and it is why this
generator exists instead of hand-placed pixels.

Shading follows the rule the sprites already lived by: tones come from lighting
each blob's own surface (up / right / front), not from a fixed sun. The lit side
is therefore whichever side faces the camera, and mirroring the sprite to walk
left stays honest.

Usage:
    python3 design/tools/gen_pet_sprites.py            # print JS map literals
    python3 design/tools/gen_pet_sprites.py --preview out.png   # PNG contact sheet

Paste the printed literals into js/ui/sprites.js. Colours are PALETTE keys, so
the teacher's petcolor swatches in MASTER-DESIGN.pptx keep driving the art.
"""
import argparse
import math

# ---- palette ramps, dark -> light (keys index js/ui/sprites.js PALETTE) ----
CREAM = ["d", "g", "G", "H", "m"]  # plumage
LAV = ["u", "u", "U", "V", "V"]    # underside / tail tips
BROWN = ["n", "n", "N", "E", "E"]  # face mask, crest, wing bar
GOLD = ["y", "y", "Y", "Y", "Y"]   # beak, talons
SHELL = ["v", "v", "w", "W", "X"]  # egg

OUTLINE = "K"
EMPTY = "."

# Light from up / right / front, in map space (x right, y down, z toward camera).
LIGHT = (0.62, -0.58, 0.53)
AMBIENT = 0.28
DIFFUSE = 0.92


def _norm(v):
    m = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / m for c in v)


LIGHT = _norm(LIGHT)


class Blob:
    """A lit mass. `zbias` decides who owns a pixel where blobs overlap (higher
    = nearer the camera); `shade` nudges the whole blob along its ramp, which is
    how the far-side limbs sit back without a second palette.

    `edge` asks for an outline where this blob abuts a *different* blob, not just
    where it meets background. Overlapping feathers need it — without it a crest
    of three plumes fuses into one brown slab."""

    def __init__(self, ramp, zbias=0.0, shade=0.0, edge=False):
        self.ramp = ramp
        self.zbias = zbias
        self.shade = shade
        self.edge = edge

    def sample(self, x, y):
        """-> (z, normal) if (x, y) is inside, else None."""
        raise NotImplementedError


class Sphere(Blob):
    def __init__(self, cx, cy, rx, ry=None, **kw):
        super().__init__(**kw)
        self.cx, self.cy = cx, cy
        self.rx = rx
        self.ry = ry if ry is not None else rx

    def sample(self, x, y):
        dx = (x - self.cx) / self.rx
        dy = (y - self.cy) / self.ry
        t = dx * dx + dy * dy
        if t > 1.0:
            return None
        z = math.sqrt(max(0.0, 1.0 - t))
        return z, _norm((dx, dy, z))


class Ovoid(Blob):
    """A sphere whose waist slides down its own axis — i.e. an egg. `taper`
    is how far: 0 is a plain ellipsoid, higher values pull the wide point
    toward the bottom and narrow the crown."""

    def __init__(self, cx, cy, rx, ry, taper=0.22, **kw):
        super().__init__(**kw)
        self.cx, self.cy, self.rx, self.ry, self.taper = cx, cy, rx, ry, taper

    def sample(self, x, y):
        ny = (y - self.cy) / self.ry
        if abs(ny) > 1.0:
            return None
        hw = self.rx * math.sqrt(max(0.0, 1.0 - ny * ny)) * (1.0 + self.taper * ny)
        if hw <= 0 or abs(x - self.cx) > hw:
            return None
        # scale x into the sphere's cross-section so the normal stays unit-ish
        nx = (x - self.cx) / hw * math.sqrt(max(0.0, 1.0 - ny * ny))
        z = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
        return z, _norm((nx, ny, z))


class Capsule(Blob):
    """Round-ended cylinder — necks, legs, crest feathers, tail plumes."""

    def __init__(self, x0, y0, x1, y1, r, r1=None, **kw):
        super().__init__(**kw)
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.r0 = r
        self.r1 = r1 if r1 is not None else r

    def sample(self, x, y):
        vx, vy = self.x1 - self.x0, self.y1 - self.y0
        L2 = vx * vx + vy * vy or 1e-6
        t = ((x - self.x0) * vx + (y - self.y0) * vy) / L2
        t = max(0.0, min(1.0, t))
        px, py = self.x0 + vx * t, self.y0 + vy * t
        r = self.r0 + (self.r1 - self.r0) * t
        ox, oy = x - px, y - py
        d = math.sqrt(ox * ox + oy * oy) / r
        if d > 1.0:
            return None
        z = math.sqrt(max(0.0, 1.0 - d * d))
        return z, _norm((ox / r, oy / r, z))


class Region:
    """Re-ramps pixels inside an ellipse (mask, belly, wing bar) without
    changing the silhouette — the form keeps its own shading, just in a
    different set of tones."""

    def __init__(self, cx, cy, rx, ry, ramp, shade=0.0, rot=0.0):
        self.cx, self.cy, self.rx, self.ry = cx, cy, rx, ry
        self.ramp = ramp
        self.shade = shade
        self.rot = rot

    def covers(self, x, y):
        dx, dy = x - self.cx, y - self.cy
        if self.rot:
            c, s = math.cos(-self.rot), math.sin(-self.rot)
            dx, dy = dx * c - dy * s, dx * s + dy * c
        return (dx / self.rx) ** 2 + (dy / self.ry) ** 2 <= 1.0


class Band(Region):
    """Everything below a row, inside the silhouette — the lavender underside."""

    def __init__(self, y, ramp, shade=0.0):
        self.y = y
        self.ramp = ramp
        self.shade = shade

    def covers(self, x, y):
        return y >= self.y


def build(stage):
    w, h = stage["w"], stage["h"]
    blobs = stage["blobs"]
    regions = stage.get("regions", [])

    # 1. ownership + shading
    grid = [[None] * w for _ in range(h)]
    own = [[None] * w for _ in range(h)]
    for row in range(h):
        for col in range(w):
            x, y = col + 0.5, row + 0.5
            best = None
            for b in blobs:
                hit = b.sample(x, y)
                if hit is None:
                    continue
                z, n = hit
                key = z + b.zbias
                if best is None or key > best[0]:
                    best = (key, n, b)
            if best is None:
                continue
            _, n, b = best
            ramp, shade = b.ramp, b.shade
            for r in regions:
                if r.covers(x, y):
                    ramp, shade = r.ramp, r.shade + b.shade
            lit = AMBIENT + DIFFUSE * max(0.0, sum(a * c for a, c in zip(n, LIGHT)))
            idx = lit * (len(ramp) - 1) + shade
            idx = max(0, min(len(ramp) - 1, int(round(idx))))
            grid[row][col] = ramp[idx]
            own[row][col] = b

    # 2. carve the outline out of the silhouette's outer ring, the way the
    #    original maps do (K sits *on* the edge, it is not added around it)
    out = [[EMPTY] * w for _ in range(h)]
    for row in range(h):
        for col in range(w):
            if grid[row][col] is None:
                continue
            b = own[row][col]
            edge = False
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                r2, c2 = row + dr, col + dc
                if not (0 <= r2 < h and 0 <= c2 < w) or grid[r2][c2] is None:
                    edge = True
                    break
                # Only the blob *behind* takes the line, so an overlap costs one
                # pixel instead of two and the nearer feather keeps a clean edge.
                nb = own[r2][c2]
                if nb is not b and (b.edge or nb.edge) and nb.zbias > b.zbias:
                    edge = True
                    break
            out[row][col] = OUTLINE if edge else grid[row][col]
    return ["".join(r) for r in out]


# ---------------------------------------------------------------------------
# The species. Facing screen-right, three-quarter turn.
#
# baby  — the fluffball from the concept art: one round mass, ear tufts, a big
#         brown facial disc, lavender underside, tiny talons.
# teen  — the mass splits: a head over a body, a short neck between them, the
#         tufts sweep back into a crest, the disc shrinks to a bandit mask.
# adult — chocobo build: small head on a long neck, deep round body carried high
#         on long legs, three-plume crest, fan tail. Same mask, same tufts, same
#         underside — grown up.
# ---------------------------------------------------------------------------

EGG = {
    "w": 24, "h": 28,
    "blobs": [Ovoid(11.8, 15.0, 9.6, 12.6, taper=0.24, ramp=SHELL)],
    "regions": [],
}

BABY = {
    "w": 28, "h": 30,
    "head": (13.2, 17.2, 12.8),   # cx, cy, rx -> face projection
    "eye_y": 13.0,
    "eye_k": 0.40,                # big-eyed chick; the ratio shrinks as it grows
    "blobs": [
        # ear tufts (far one reads back via zbias + shade)
        Capsule(9.2, 10.0, 3.6, 1.6, 3.2, 1.8, ramp=BROWN, zbias=-0.5, shade=-0.9),
        Capsule(18.4, 9.6, 23.8, 1.0, 3.4, 1.9, ramp=BROWN, zbias=-0.4, shade=0.0),
        Sphere(13.2, 17.2, 12.8, 11.6, ramp=CREAM, zbias=0.6),
    ],
    "regions": [
        Region(13.2, 26.0, 11.0, 6.4, LAV),               # underside
        Region(16.0, 13.4, 7.4, 6.2, BROWN),              # facial disc
        Region(3.8, 24.8, 3.0, 2.4, BROWN, shade=-1.2),   # far wingtip
        Region(23.4, 24.4, 3.4, 2.6, BROWN, shade=-0.6),  # near wingtip
    ],
}

TEEN = {
    "w": 32, "h": 38,
    "head": (18.4, 9.6, 7.4),
    "eye_y": 8.6,
    "eye_k": 0.34,
    "blobs": [
        # tufts fan apart — parallel plumes just stack into one slab
        Capsule(17.8, 5.0, 13.5, 1.0, 3.0, 2.2, ramp=BROWN, zbias=-0.5, shade=0.2),
        Capsule(17.0, 6.2, 11.0, 3.5, 2.7, 2.0, ramp=BROWN, zbias=-0.6, shade=-0.9),
        # tail plumes
        Capsule(6.4, 26.0, 2.6, 20.5, 4.0, 2.8, ramp=CREAM, zbias=-0.7, shade=-0.7),
        Capsule(7.0, 27.2, 3.8, 23.0, 3.4, 2.6, ramp=CREAM, zbias=-0.6, shade=-0.2),
        Capsule(17.8, 15.4, 15.8, 21.6, 3.6, 4.2, ramp=CREAM, zbias=0.2),  # neck
        Sphere(14.2, 28.6, 11.0, 9.2, ramp=CREAM, zbias=0.4),              # body
        Sphere(18.4, 9.6, 7.4, ramp=CREAM, zbias=0.8),                     # head
    ],
    "regions": [
        Region(14.2, 34.0, 9.0, 5.0, LAV),                          # underside
        Region(19.8, 8.8, 4.8, 3.0, BROWN),                         # bandit mask
        Region(19.2, 29.0, 4.4, 5.6, CREAM, shade=-1.4, rot=0.25),  # wing
        Region(2.6, 20.8, 2.2, 2.0, LAV),                           # tail tip
    ],
}

ADULT = {
    "w": 36, "h": 41,
    "head": (25.6, 8.4, 5.8),
    "eye_y": 7.6,
    "eye_k": 0.30,
    "blobs": [
        # three-plume crest, fanned from one point on the skull the way a
        # chocobo's is — grown out of the baby's two tufts
        Capsule(24.0, 5.0, 19.5, 0.8, 2.6, 1.7, ramp=BROWN, zbias=-0.5, shade=0.4),
        Capsule(23.0, 6.0, 16.5, 2.0, 2.6, 1.7, ramp=BROWN, zbias=-0.6, shade=-0.4),
        Capsule(22.3, 7.2, 14.5, 5.0, 2.4, 1.6, ramp=BROWN, zbias=-0.7, shade=-1.1),
        # Fan tail. It has to clear the body's silhouette up and to the back —
        # a tail tucked inside the body's own outline is just a shading patch.
        Capsule(8.0, 27.0, 3.5, 17.0, 3.4, 2.6, ramp=CREAM, zbias=-0.7, shade=-0.2),
        Capsule(7.5, 28.0, 3.0, 18.5, 4.0, 3.0, ramp=CREAM, zbias=-0.75, shade=-0.7),
        Capsule(7.0, 29.5, 1.0, 21.5, 3.8, 2.8, ramp=CREAM, zbias=-0.8, shade=-1.2),
        # neck, two segments so it curves; slimmer than the skull and short
        # enough that the body stays the biggest mass — that is the chocobo read
        Capsule(24.8, 13.0, 22.8, 18.0, 2.7, 3.0, ramp=CREAM, zbias=0.2),
        Capsule(22.8, 18.0, 20.0, 23.0, 3.0, 4.0, ramp=CREAM, zbias=0.3),
        Sphere(15.0, 30.5, 11.8, 9.8, ramp=CREAM, zbias=0.5),  # body
        Sphere(25.6, 8.4, 5.8, ramp=CREAM, zbias=0.9),         # head
    ],
    "regions": [
        Region(15.0, 37.0, 10.0, 5.4, LAV),                         # underside
        Region(26.6, 7.6, 4.4, 2.7, BROWN),                         # mask
        Region(20.4, 31.0, 4.8, 6.0, CREAM, shade=-1.5, rot=0.2),   # wing
        Region(3.6, 18.0, 2.4, 2.2, LAV),                           # tail tips
        Region(3.2, 19.5, 2.2, 2.0, LAV),
        Region(1.4, 22.0, 2.2, 2.0, LAV),
    ],
}

STAGES = {"egg": EGG, "baby": BABY, "teen": TEEN, "adult": ADULT}

# ---- face projection ------------------------------------------------------
# Unchanged from the mint sprites: the head turns 18 degrees, the eyes sit 28
# degrees either side of that axis. The near eye wraps toward the silhouette and
# compresses; the far eye sits near centre at full width. Deriving these from
# each stage's head blob is what keeps the turn consistent as the head shrinks.
TURN = math.radians(18)
SEP = math.radians(28)
CHEEK_FAR = math.radians(-27)
CHEEK_NEAR = math.radians(53)


def face(stage):
    """Face geometry for a stage, all in map-pixel units.

    Sizes are expressed as fractions of the head radius rather than fixed pixel
    counts, because the head shrinks relative to the body across the stages —
    a fixed eye would swallow the adult's skull. `eye_k` falls off deliberately:
    the chick is all eyes, the adult is not.
    """
    cx, cy, rx = stage["head"]
    ey = stage["eye_y"]
    at = lambda a: cx + rx * math.sin(a)
    eye = stage["eye_k"] * rx
    return {
        "eyeFar": (round(at(TURN - SEP), 2), ey),
        "eyeNear": (round(at(TURN + SEP), 2), ey),
        "farScale": round(math.cos(TURN - SEP), 2),
        "nearScale": round(math.cos(TURN + SEP), 2),
        "eyeW": round(eye, 2),
        "eyeH": round(eye * 1.05, 2),
        "beak": (round(at(TURN), 2), round(ey + 0.42 * rx, 2)),
        "beakW": round(0.42 * rx, 2),
        "beakH": round(0.40 * rx, 2),
        "cheek": round(0.30 * rx, 2),
        "cheekFar": (round(at(CHEEK_FAR), 2), round(ey + 0.34 * rx, 2)),
        "cheekNear": (round(at(CHEEK_NEAR), 2), round(ey + 0.34 * rx, 2)),
    }


def js(name, rows):
    body = "\n".join(f'  "{r}",' for r in rows)
    return f"const {name} = [\n{body}\n];\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", metavar="PNG", help="write a contact sheet")
    args = ap.parse_args()

    maps = {k: build(v) for k, v in STAGES.items()}
    for k in ("egg", "baby", "teen", "adult"):
        print(js(k.upper(), maps[k]))
    for k in ("baby", "teen", "adult"):
        f = face(STAGES[k])
        print(f"// {k} face: {f}")

    if args.preview:
        from PIL import Image
        import json
        import re
        src = open("js/ui/sprites.js").read()
        block = re.search(r"export const PALETTE = \{(.*?)\n\};", src, re.S).group(1)
        pal = dict(re.findall(r'(\w+): "(#[0-9a-fA-F]{6})"', block))
        # keys this generator introduces may not be in sprites.js yet
        pal.setdefault("V", "#e6e0f0")
        pal.setdefault("U", "#c9bedd")
        pal.setdefault("u", "#a698bf")
        pal.setdefault("E", "#a8896a")
        pal.setdefault("n", "#66503a")
        Z = 14
        cols = [maps[k] for k in ("egg", "baby", "teen", "adult")]
        W = sum((len(c[0]) + 2) for c in cols) * Z
        H = max(len(c) for c in cols) * Z + Z
        img = Image.new("RGB", (W, H), (245, 245, 240))
        ox = Z
        for c in cols:
            for r, line in enumerate(c):
                for i, ch in enumerate(line):
                    if ch == ".":
                        continue
                    col = pal.get(ch, "#ff00ff")
                    rgb = tuple(int(col[j:j + 2], 16) for j in (1, 3, 5))
                    for yy in range(Z):
                        for xx in range(Z):
                            img.putpixel((ox + i * Z + xx, Z // 2 + r * Z + yy), rgb)
            ox += (len(c[0]) + 2) * Z
        img.save(args.preview)
        print(f"wrote {args.preview}")


if __name__ == "__main__":
    main()
