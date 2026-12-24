"""Draw a warm, wordless cat-and-coffee mishap as a deterministic PNG."""
import os
import struct
import zlib

S = 2
W = H = 1024
SW = SH = W * S
BG = (246, 221, 180)
INK = (73, 48, 40)
CREAM = (255, 241, 211)
GOLD = (218, 157, 83)
RUST = (170, 99, 61)
COFFEE = (105, 57, 37)
PINK = (218, 139, 132)
canvas = bytearray(BG * (SW * SH))


def ellipse(cx, cy, rx, ry, color):
    """Rasterize an antialiased ellipse at the working scale."""
    cx, cy, rx, ry = (v * S for v in (cx, cy, rx, ry))
    x0, x1 = max(0, int(cx - rx - 1)), min(SW, int(cx + rx + 2))
    y0, y1 = max(0, int(cy - ry - 1)), min(SH, int(cy + ry + 2))
    rr = bytes(color)
    for y in range(y0, y1):
        dy = ((y + .5 - cy) / ry) ** 2
        for x in range(x0, x1):
            if ((x + .5 - cx) / rx) ** 2 + dy <= 1:
                i = (y * SW + x) * 3
                canvas[i:i + 3] = rr


def polygon(points, color):
    """Fill a polygon by scanline intersections."""
    pts = [(x * S, y * S) for x, y in points]
    rr = bytes(color)
    ymin = max(0, int(min(y for _, y in pts)))
    ymax = min(SH, int(max(y for _, y in pts)) + 1)
    for y in range(ymin, ymax):
        scan = y + .5
        xs = []
        for j, (x1, y1) in enumerate(pts):
            x2, y2 = pts[(j + 1) % len(pts)]
            if (y1 <= scan < y2) or (y2 <= scan < y1):
                xs.append(x1 + (scan - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for left, right in zip(xs[::2], xs[1::2]):
            a, b = max(0, int(left)), min(SW, int(right) + 1)
            for x in range(a, b):
                i = (y * SW + x) * 3
                canvas[i:i + 3] = rr


def line(points, color, width=5):
    """Draw rounded connected strokes as overlapping disks."""
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        dx, dy = bx - ax, by - ay
        steps = max(1, int(max(abs(dx), abs(dy)) * 1.5))
        for n in range(steps + 1):
            t = n / steps
            ellipse(ax + dx * t, ay + dy * t, width / 2, width / 2, color)


def round_rect(x0, y0, x1, y1, radius, color):
    """Fill a rounded rectangle with a clipped distance test."""
    rr = bytes(color)
    for y in range(max(0, int(y0 * S)), min(SH, int(y1 * S) + 1)):
        py = (y + .5) / S
        cy = min(max(py, y0 + radius), y1 - radius)
        for x in range(max(0, int(x0 * S)), min(SW, int(x1 * S) + 1)):
            px = (x + .5) / S
            cx = min(max(px, x0 + radius), x1 - radius)
            if (px - cx) ** 2 + (py - cy) ** 2 <= radius ** 2:
                i = (y * SW + x) * 3
                canvas[i:i + 3] = rr


def paw(cx, cy, scale=1):
    """A small unmistakable paw print."""
    ellipse(cx, cy + 5 * scale, 11 * scale, 8 * scale, COFFEE)
    for dx, dy in ((-10, -6), (-3, -12), (5, -12), (12, -5)):
        ellipse(cx + dx * scale, cy + dy * scale, 4 * scale, 5 * scale, COFFEE)


def paint_scene():
    # A quiet café-like wall, a sunlit window, and a broad honey wood tabletop.
    round_rect(55, 58, 969, 820, 36, (250, 232, 202))
    round_rect(86, 87, 318, 295, 16, (239, 204, 151))
    round_rect(99, 100, 305, 282, 8, (197, 220, 211))
    polygon([(194, 100), (207, 100), (207, 282), (194, 282)], CREAM)
    polygon([(99, 181), (305, 181), (305, 195), (99, 195)], CREAM)
    ellipse(267, 133, 17, 17, CREAM)
    round_rect(55, 742, 969, 820, 25, (192, 126, 77))
    polygon([(70, 761), (952, 761), (952, 774), (70, 774)], (218, 157, 99))
    line([(90, 797), (320, 797)], (166, 99, 62), 3)
    line([(715, 795), (923, 795)], (166, 99, 62), 3)

    # Soft grounding shadow beneath the seated cat.
    ellipse(494, 766, 265, 35, (178, 124, 82))
    ellipse(493, 623, 220, 244, GOLD)
    ellipse(493, 630, 190, 213, (235, 185, 119))
    ellipse(494, 700, 99, 130, CREAM)

    # Big soft ears, pink inner ears, and a round face framed in warm fur.
    polygon([(303, 364), (314, 174), (441, 287), (424, 414)], GOLD)
    polygon([(552, 286), (683, 176), (686, 363), (575, 415)], GOLD)
    polygon([(326, 333), (334, 220), (407, 292), (398, 365)], PINK)
    polygon([(579, 292), (660, 219), (666, 333), (594, 365)], PINK)
    ellipse(495, 390, 220, 202, GOLD)
    ellipse(494, 408, 193, 171, (242, 202, 145))

    # Eyebrows and huge round eyes sell a completely unconvincing alibi.
    line([(379, 359), (410, 348), (435, 356)], INK, 5)
    line([(550, 356), (582, 348), (610, 360)], INK, 5)
    ellipse(415, 408, 39, 51, CREAM)
    ellipse(571, 408, 39, 51, CREAM)
    ellipse(421, 416, 21, 31, (76, 133, 117))
    ellipse(565, 416, 21, 31, (76, 133, 117))
    ellipse(425, 421, 10, 18, INK)
    ellipse(561, 421, 10, 18, INK)
    ellipse(417, 402, 8, 9, (255, 255, 247))
    ellipse(557, 402, 8, 9, (255, 255, 247))

    # Muzzle, tiny nose, whiskers, and a very slight innocent smile.
    ellipse(453, 479, 46, 34, CREAM)
    ellipse(532, 479, 46, 34, CREAM)
    polygon([(481, 459), (505, 459), (493, 474)], PINK)
    line([(493, 473), (493, 485)], INK, 3)
    line([(493, 485), (478, 494), (464, 491)], INK, 3)
    line([(493, 485), (508, 494), (522, 491)], INK, 3)
    for yoff in (-7, 12):
        line([(444, 480 + yoff), (364, 467 + yoff)], INK, 2)
        line([(542, 480 + yoff), (622, 467 + yoff)], INK, 2)
    ellipse(392, 493, 19, 10, (226, 157, 119))
    ellipse(594, 493, 19, 10, (226, 157, 119))

    # Paws rest quietly on the tabletop, leaving clear space for the spill.
    ellipse(377, 754, 68, 34, (244, 203, 148))
    ellipse(548, 754, 68, 34, (244, 203, 148))
    for x in (355, 377, 399, 526, 548, 570):
        line([(x, 742), (x - 2, 757)], (204, 143, 91), 2)

    # Side-profile mug: long rounded body, with a thick C-shaped handle at right.
    line([(878, 622), (927, 622), (951, 646), (951, 694),
          (927, 718), (878, 718)], INK, 27)
    line([(878, 622), (927, 622), (951, 646), (951, 694),
          (927, 718), (878, 718)], (50, 116, 107), 14)
    round_rect(656, 596, 899, 744, 34, INK)
    round_rect(664, 604, 895, 736, 29, (48, 145, 137))
    line([(711, 621), (825, 612), (864, 616)], (102, 190, 177), 7)
    # The left-facing opening is a tall ellipse with a visible dark coffee fill.
    ellipse(669, 670, 61, 72, INK)
    ellipse(669, 670, 51, 62, CREAM)
    ellipse(669, 670, 42, 52, (168, 111, 76))
    ellipse(669, 668, 34, 43, COFFEE)
    ellipse(657, 651, 9, 6, (142, 82, 53))

    # Coffee spills directly from the opening into one broad tabletop puddle.
    ellipse(708, 779, 133, 29, COFFEE)
    ellipse(699, 778, 91, 19, (131, 76, 46))
    ellipse(792, 779, 42, 15, (131, 76, 46))
    polygon([(635, 703), (660, 700), (675, 738), (699, 758),
             (687, 775), (659, 758), (642, 733)], COFFEE)
    line([(650, 739), (631, 724), (621, 706)], COFFEE, 10)
    ellipse(620, 704, 8, 11, COFFEE)
    ellipse(602, 780, 9, 7, (124, 70, 43))
    ellipse(840, 789, 8, 6, (124, 70, 43))

    # Coffee-colored pawprints trail away across the tabletop.
    paw(912, 808, .58)
    paw(854, 829, .48)
    paw(956, 836, .42)

    # Tiny sparkle is a single friendly wink of light, with no lettering.
    line([(697, 321), (697, 347)], CREAM, 4)
    line([(685, 334), (709, 334)], CREAM, 4)


def png_chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)


def save_png(path):
    # Box-filter 2x supersampling into RGB rows (PNG filter type 0).
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        sy = y * S
        for x in range(W):
            sx = x * S
            i = (sy * SW + sx) * 3
            j = i + SW * 3
            k = i + 3
            m = j + 3
            raw.extend(((canvas[i] + canvas[k] + canvas[j] + canvas[m] + 2) // 4,
                        (canvas[i + 1] + canvas[k + 1] + canvas[j + 1] + canvas[m + 1] + 2) // 4,
                        (canvas[i + 2] + canvas[k + 2] + canvas[j + 2] + canvas[m + 2] + 2) // 4))
    data = (b"\x89PNG\r\n\x1a\n"
            + png_chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
            + png_chunk(b"IDAT", zlib.compress(raw, 9))
            + png_chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    paint_scene()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    save_png(os.path.join(out_dir, "entry.png"))

