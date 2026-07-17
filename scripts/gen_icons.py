# Generates PWA icons from the baby pet sprite.
#
# The sprite is PARSED OUT OF js/ui/sprites.js rather than copied here. An
# earlier version kept its own duplicate of the pixel map and silently fell two
# redesigns behind the game; reading the real thing means the icon cannot drift
# again. Pure stdlib — writes valid PNGs with zlib.
#
# Usage: python3 scripts/gen_icons.py
import ast
import os
import re
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPRITES = os.path.join(ROOT, "js", "ui", "sprites.js")

BG = (0xAE, 0xE3, 0xF5, 255)
GROUND = (0xA8, 0xDD, 0x9C, 255)
BLUSH = (0xF7, 0xA8, 0xB8, 255)
MOUTH = (0xD9, 0x6A, 0x6A, 255)
SS = 4  # supersample factor per map pixel, so the projected face lands cleanly


def _src():
    with open(SPRITES, encoding="utf-8") as f:
        return f.read()


def parse_palette(src):
    block = re.search(r"export const PALETTE = \{(.*?)\n\};", src, re.S).group(1)
    pal = {}
    for key, hexcol in re.findall(r'(\w): "#([0-9a-fA-F]{6})"', block):
        pal[key] = tuple(int(hexcol[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    return pal


def parse_map(src, name):
    block = re.search(rf"const {name} = \[(.*?)\];", src, re.S).group(1)
    return re.findall(r'"([^"]*)"', block)


def parse_baby(src):
    """Pull STAGES.baby's scale, face and feet out of the JS object literal."""
    block = re.search(r"\n  baby: \{(.*?)\n  \},", src, re.S).group(1)
    face_src = re.search(r"face: \{(.*?)\},", block, re.S).group(1)
    face = {}
    for key, val in re.findall(r"(\w+): (\[[^\]]*\]|[\d.]+)", face_src):
        face[key] = ast.literal_eval(val)
    feet = ast.literal_eval(re.search(r"feet: (\[\[.*?\]\])", block, re.S).group(1))
    return face, feet


def render(size, pal, body, foot_near, foot_far, face, feet):
    img = [[BG for _ in range(size)] for _ in range(size)]
    ground_y = int(size * 0.82)
    for y in range(ground_y, size):
        for x in range(size):
            img[y][x] = GROUND

    radius = size // 5
    for y in range(size):
        for x in range(size):
            nx = min(x, size - 1 - x)
            ny = min(y, size - 1 - y)
            if nx < radius and ny < radius:
                dx, dy = radius - nx, radius - ny
                if dx * dx + dy * dy > radius * radius:
                    img[y][x] = (0, 0, 0, 0)

    rows, cols = len(body), len(body[0])
    ground_row = max([len(body)] + [fy + len(foot_near) for _, fy in feet])
    scale = max(1, int(size * 0.72) // cols)
    ox = (size - cols * scale) // 2
    oy = ground_y - ground_row * scale

    def put(x, y, color):
        if 0 <= y < size and 0 <= x < size and img[y][x][3] != 0:
            img[y][x] = color

    def blit(m, mx, my):
        for r, row in enumerate(m):
            for c, key in enumerate(row):
                if key == "." or key not in pal:
                    continue
                for dy in range(scale):
                    for dx in range(scale):
                        put(ox + round((mx + c) * scale) + dx, oy + round((my + r) * scale) + dy, pal[key])

    def rect(cx, cy, w, h, color):
        # snapped the same way drawFace() snaps, so the face stays crisp
        x0, y0 = ox + round(cx * scale), oy + round(cy * scale)
        x1, y1 = ox + round((cx + w) * scale), oy + round((cy + h) * scale)
        for y in range(y0, max(y1, y0 + 1)):
            for x in range(x0, max(x1, x0 + 1)):
                put(x, y, color)

    blit(foot_far, feet[1][0] - 2, feet[1][1])
    blit(body, 0, 0)

    # happy face, mirroring drawFace()'s arc eyes
    for key, sc in (("eyeFar", face["farScale"]), ("eyeNear", face["nearScale"])):
        ex, ey = face[key]
        rect(ex - 0.5 * sc, ey + 0.5, 0.5 * sc, 0.5, pal["K"])
        rect(ex, ey, 1 * sc, 0.5, pal["K"])
        rect(ex + 1 * sc, ey + 0.5, 0.5 * sc, 0.5, pal["K"])
    mx, my = face["mouth"]
    rect(mx - 1, my, 2.5, 0.5, pal["K"])
    rect(mx - 0.5, my + 0.5, 1.5, 0.75, MOUTH)
    rect(face["cheekFar"][0] - 0.5, face["cheekFar"][1], 1.2, 1, BLUSH)
    rect(face["cheekNear"][0] - 0.5, face["cheekNear"][1], 1.5, 1, BLUSH)

    blit(foot_near, feet[0][0] - 2, feet[0][1])
    return img


def write_png(path, img):
    size = len(img)
    raw = b""
    for row in img:
        raw += b"\x00" + b"".join(struct.pack("4B", *px) for px in row)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    print(f"wrote {path} ({size}x{size})")


if __name__ == "__main__":
    src = _src()
    pal = parse_palette(src)
    body = parse_map(src, "BABY")
    foot_near = parse_map(src, "FOOT_NEAR")
    foot_far = parse_map(src, "FOOT_FAR")
    face, feet = parse_baby(src)
    print(f"parsed baby from sprites.js: {len(body[0])}x{len(body)} map, feet={feet}")

    outdir = os.path.join(ROOT, "icons")
    os.makedirs(outdir, exist_ok=True)
    args = (pal, body, foot_near, foot_far, face, feet)
    write_png(os.path.join(outdir, "icon-192.png"), render(192, *args))
    write_png(os.path.join(outdir, "icon-512.png"), render(512, *args))
    write_png(os.path.join(outdir, "apple-touch-icon.png"), render(180, *args))
