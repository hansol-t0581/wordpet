# Generates PWA icons from the baby pet sprite (same pixel map as
# js/ui/sprites.js). Pure stdlib — writes valid PNGs with zlib.
# Usage: python3 scripts/gen_icons.py
import os
import struct
import zlib

PALETTE = {
    "K": (0x3B, 0x36, 0x48, 255),
    "G": (0x8F, 0xD9, 0xA8, 255),
    "g": (0x6F, 0xBF, 0x8C, 255),
    "H": (0xAE, 0xE8, 0xC2, 255),
    "X": (0xFF, 0xFF, 0xFF, 255),
}

BABY = [
    "...KKKKKKK...",
    "..KGGGGGGGK..",
    ".KGHGGGGGGGK.",
    ".KGGGGGGGGGK.",
    "KGGGGGGGGGGGK",
    "KGGGGGGGGGGGK",
    "KGGGGGGGGGGGK",
    ".KGGGGGGGGgK.",
    "..KGGGGGGgK..",
    "...KKKKKKK...",
    "..KgK...KgK..",
    "...K.....K...",
]

BG = (0xAE, 0xE3, 0xF5, 255)
GROUND = (0xA8, 0xDD, 0x9C, 255)


def face_pixels():
    # eyes (2x2 + white glint), mouth, cheeks — mirrors drawFace(okay)
    px = {}
    for ex in (3, 8):
        for dx in range(2):
            for dy in range(2):
                px[(ex + dx, 4 + dy)] = PALETTE["K"]
        px[(ex + 1, 4)] = PALETTE["X"]
    px[(6, 6)] = PALETTE["K"]
    px[(2, 6)] = (0xF7, 0xA8, 0xB8, 255)
    px[(10, 6)] = (0xF7, 0xA8, 0xB8, 255)
    return px


def render(size):
    img = [[BG for _ in range(size)] for _ in range(size)]
    # ground band
    ground_y = int(size * 0.82)
    for y in range(ground_y, size):
        for x in range(size):
            img[y][x] = GROUND
    # rounded corners → transparent
    radius = size // 5
    for cy, cx in ((radius, radius), (radius, size - 1 - radius),
                   (size - 1 - radius, radius), (size - 1 - radius, size - 1 - radius)):
        pass
    for y in range(size):
        for x in range(size):
            # corner check
            nx = min(x, size - 1 - x)
            ny = min(y, size - 1 - y)
            if nx < radius and ny < radius:
                dx = radius - nx
                dy = radius - ny
                if dx * dx + dy * dy > radius * radius:
                    img[y][x] = (0, 0, 0, 0)

    # sprite centered
    rows = len(BABY)
    cols = len(BABY[0])
    scale = max(1, int(size * 0.72) // cols)
    ox = (size - cols * scale) // 2
    oy = ground_y - rows * scale + scale  # feet on the ground line
    face = face_pixels()
    for r in range(rows):
        for c in range(cols):
            key = BABY[r][c]
            color = face.get((c, r)) if (c, r) in face and BABY[r][c] == "G" else None
            if color is None:
                if key == ".":
                    continue
                color = PALETTE.get(key)
                if color is None:
                    continue
            for dy in range(scale):
                for dx in range(scale):
                    yy = oy + r * scale + dy
                    xx = ox + c * scale + dx
                    if 0 <= yy < size and 0 <= xx < size and img[yy][xx][3] != 0:
                        img[yy][xx] = color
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
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    outdir = os.path.join(root, "icons")
    os.makedirs(outdir, exist_ok=True)
    write_png(os.path.join(outdir, "icon-192.png"), render(192))
    write_png(os.path.join(outdir, "icon-512.png"), render(512))
    write_png(os.path.join(outdir, "apple-touch-icon.png"), render(180))
