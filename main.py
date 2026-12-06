"""Render a cute puppy portrait as a 1024x1024 PNG.

Standard library only. A floppy-eared puppy with oversized glossy
eyes, a happy tongue, one spotted ear and oversized front paws sits
in soft grass with small flowers.
"""

import math
import os  # MAKEFUN_OUTPUT_DIR overrides /output for local tests
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                blend(x, y, c, a)


def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def line(x1, y1, x2, y2, c, width=4, a=1.0):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    for i in range(steps + 1):
        x = int(x1 + (x2 - x1) * i / steps)
        y = int(y1 + (y2 - y1) * i / steps)
        circle(x, y, width, c, a)


# Sky-to-grass backdrop.
for y in range(H):
    for x in range(W):
        if y < 720:
            t = y / 720
            set_px(x, y, (int(196 + 40 * t), int(228 + 14 * t), int(246 - 30 * t)))
        else:
            t = (y - 720) / 304
            set_px(x, y, (int(150 - 30 * t), int(205 - 35 * t), int(120 - 25 * t)))
circle(845, 150, 62, (255, 236, 160))
for cx, cy in ((170, 150), (330, 110), (700, 120)):
    ellipse(cx, cy, 95, 34, (255, 255, 255), 0.85)
    ellipse(cx + 60, cy + 12, 70, 26, (255, 255, 255), 0.85)
ellipse(512, 905, 370, 62, (105, 160, 90), 0.6)

FUR = (250, 238, 220)
FUR_D = (232, 214, 186)
BROWN = (146, 96, 58)
BROWN_D = (112, 70, 40)
PINK = (246, 150, 165)

# Tail wagging behind.
line(760, 820, 880, 720, FUR, 26)
line(880, 720, 905, 660, FUR, 20)

# Floppy ears (one spotted).
ellipse(262, 470, 105, 210, BROWN)
ellipse(762, 470, 105, 210, FUR_D)
ellipse(762, 420, 70, 110, BROWN, 0.9)

# Body and head.
ellipse(512, 800, 285, 185, FUR)
ellipse(512, 500, 300, 262, FUR)
ellipse(512, 640, 165, 105, (255, 250, 240))
# Spot over one eye.
ellipse(640, 430, 105, 95, BROWN, 0.92)

# Big glossy eyes.
for cx in (395, 625):
    ellipse(cx, 505, 56, 70, (60, 42, 30))
    ellipse(cx, 505, 38, 54, (30, 20, 16))
    circle(cx - 15, 475, 15, (255, 255, 255))
    circle(cx + 13, 525, 7, (255, 255, 255), 0.9)
line(350, 415, 440, 405, BROWN_D, 7, 0.7)
line(585, 405, 672, 415, BROWN_D, 7, 0.7)
ellipse(325, 595, 42, 22, PINK, 0.4)
ellipse(699, 595, 42, 22, PINK, 0.4)

# Nose, smile, tongue.
ellipse(512, 605, 42, 30, (70, 48, 42))
circle(498, 594, 9, (255, 255, 255), 0.75)
line(512, 635, 512, 655, (120, 84, 66), 4)
line(512, 655, 472, 672, (120, 84, 66), 4)
line(512, 655, 552, 672, (120, 84, 66), 4)
ellipse(512, 695, 34, 30, PINK)
line(512, 672, 512, 712, (232, 120, 140), 3, 0.8)

# Collar with heart tag.
ellipse(512, 755, 190, 42, (226, 84, 96))
ellipse(512, 735, 190, 42, FUR)
circle(512, 775, 20, (246, 196, 84))

# Oversized front paws.
for cx in (330, 694):
    ellipse(cx, 885, 105, 58, (255, 250, 240))
    for dx in (-48, 0, 48):
        circle(cx + dx, 862, 14, PINK)

# Flowers.
for cx, cy, c in ((120, 880, (246, 150, 165)), (905, 905, (250, 200, 90)),
                  (180, 950, (190, 160, 235)), (860, 820, (246, 150, 165))):
    for dx, dy in ((-16, 0), (16, 0), (0, -16), (0, 16)):
        circle(cx + dx, cy + dy, 13, c)
    circle(cx, cy, 9, (255, 240, 170))


def chunk(kind, data):
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)


raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = (b'\x89PNG\r\n\x1a\n'
       + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
       + chunk(b'IDAT', zlib.compress(raw, 9))
       + chunk(b'IEND', b''))

out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'entry.png'), 'wb') as f:
    f.write(png)
