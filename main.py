"""He Is The Ice Cream -- a snowman's first beach job.

One sight gag, readable at thumbnail size: the snowman ice-cream
seller has run out of stock, so he is scooping the ice cream out of
his own belly and serving it, proudly, to his first customer.
Pure standard library; writes a 1024x1024 PNG to /output/entry.png.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
buf = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    y = int(y)
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(y, cx - dx, cx + dx, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(pts, c):
    pts = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            span(y, a, b, c)


def capsule(x0, y0, x1, y1, r, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, c)


def arc(cx, cy, r, a0, a1, width, c):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width, c)


def drop(cx, cy, r, c):
    circle(cx, cy, r, c)
    poly([(cx - r * 0.75, cy - r * 0.3), (cx + r * 0.75, cy - r * 0.3),
          (cx, cy - r * 2.1)], c)


# palette
SKY_T, SKY_B = (86, 190, 240), (205, 242, 253)
SEA, SEA_D = (24, 168, 196), (16, 138, 172)
SAND, SAND_D = (250, 222, 158), (240, 203, 126)
SUN, SUN_R = (255, 205, 46), (255, 170, 30)
SNOW, SNOW_SH, SNOW_DP = (255, 255, 255), (214, 235, 250), (168, 208, 240)
INK = (38, 44, 64)
CARROT, RED, PINK = (245, 124, 32), (232, 64, 74), (255, 150, 170)
BROWN, WOOD = (122, 79, 46), (196, 138, 84)
TEAL, GOLD = (18, 160, 150), (255, 196, 48)


def background():
    for y in range(H):
        t = y / H
        if y < 560 * S:
            k = y / (560 * S)
            c = tuple(int(SKY_T[i] + (SKY_B[i] - SKY_T[i]) * k) for i in range(3))
        elif y < 705 * S:
            c = SEA if (y // (26 * S)) % 2 else SEA_D
        else:
            k = (y - 705 * S) / (H - 705 * S)
            c = tuple(int(SAND[i] + (SAND_D[i] - SAND[i]) * k) for i in range(3))
        span(y, 0, W - 1, c)
    # sun with rays, top right
    for i in range(12):
        a = i * math.pi / 6
        poly([(862 + 128 * math.cos(a - 0.09), 148 + 128 * math.sin(a - 0.09)),
              (862 + 128 * math.cos(a + 0.09), 148 + 128 * math.sin(a + 0.09)),
              (862 + 185 * math.cos(a), 148 + 185 * math.sin(a))], SUN_R)
    circle(862, 148, 122, SUN)
    circle(862, 148, 104, (255, 220, 92))
    # clouds
    for cx, cy, r in [(150, 130, 52), (215, 112, 66), (285, 135, 48),
                      (560, 92, 40), (618, 80, 52)]:
        ellipse(cx, cy, r * 1.5, r * 0.62, (255, 255, 255))
    # sea sparkle arcs
    for cx, cy in [(120, 620), (300, 660), (700, 625), (905, 668), (520, 640)]:
        arc(cx, cy, 34, math.pi * 1.08, math.pi * 1.92, 5, (190, 240, 250))
    # distant sailboat
    poly([(96, 585), (96, 520), (140, 585)], (255, 255, 255))
    poly([(88, 592), (150, 592), (138, 608), (100, 608)], RED)


def cart():
    # umbrella over the cart
    capsule(872, 640, 872, 452, 7, BROWN)
    for i, c in enumerate([RED, (255, 255, 255)] * 4):
        a0 = math.pi + i * math.pi / 8
        poly([(872, 450),
              (872 + 168 * math.cos(a0), 450 + 102 * math.sin(a0)),
              (872 + 168 * math.cos(a0 + math.pi / 8),
               450 + 102 * math.sin(a0 + math.pi / 8))], c)
    # cart body
    poly([(690, 700), (975, 700), (955, 855), (712, 855)], TEAL)
    poly([(690, 700), (975, 700), (970, 745), (695, 745)], (14, 128, 120))
    # three EMPTY tubs: the stock is gone, he is the stock
    for cx in (752, 833, 914):
        ellipse(cx, 692, 52, 20, (120, 140, 155))
        ellipse(cx, 688, 44, 15, (88, 108, 126))
    # wheels + handle
    circle(745, 878, 34, INK)
    circle(745, 878, 15, (200, 210, 220))
    circle(925, 878, 34, INK)
    circle(925, 878, 15, (200, 210, 220))
    capsule(690, 760, 640, 800, 8, BROWN)
    # little flag on the cart
    capsule(700, 700, 700, 610, 5, BROWN)
    poly([(700, 610), (762, 626), (700, 644)], GOLD)


def snowman():
    # his own melt puddle, glossy
    ellipse(372, 928, 315, 56, (140, 214, 245))
    ellipse(372, 920, 270, 42, (178, 231, 252))
    ellipse(255, 912, 90, 16, (225, 246, 255))
    # belly + head with soft shade and warm rim on the sun side
    ellipse(372, 688, 238, 248, SNOW_SH)
    ellipse(358, 676, 232, 242, SNOW)
    arc(372, 688, 240, -0.9, 0.75, 13, (255, 226, 170))
    circle(372, 372, 172, SNOW_SH)
    circle(360, 360, 168, SNOW)
    arc(372, 372, 172, -1.0, 0.55, 12, (255, 226, 170))
    # THE GAG: a scalloped scoop hollow carved out of his belly
    circle(478, 678, 106, (140, 190, 228))
    circle(478, 678, 96, (186, 220, 246))
    for cx, cy, r in [(400, 606, 32), (478, 582, 36), (552, 614, 32),
                      (572, 702, 30), (398, 722, 29), (478, 772, 30)]:
        circle(cx, cy, r, SNOW)          # scalloped rim bites
    circle(478, 678, 90, (186, 220, 246))
    arc(478, 678, 90, math.pi * 1.02, math.pi * 1.98, 17, (140, 190, 228))
    arc(478, 692, 62, math.pi * 1.1, math.pi * 1.9, 8, (150, 200, 235))
    arc(478, 716, 38, math.pi * 1.15, math.pi * 1.85, 7, (150, 200, 235))
    ellipse(478, 748, 52, 17, (226, 242, 253))  # light pooling in the hollow
    drop(478, 800, 15, (178, 231, 252))        # melt drip from the hollow
    drop(430, 838, 11, (178, 231, 252))
    # left stick arm waving hello
    capsule(205, 600, 108, 468, 13, BROWN)
    for dx, dy in [(-38, -52), (-4, -64), (30, -48)]:
        capsule(108, 468, 108 + dx, 468 + dy, 8, BROWN)
    # right stick arm presenting the cone he just scooped from himself
    capsule(545, 600, 640, 640, 13, BROWN)
    # cone with a perfect white scoop of himself, big and proud
    poly([(596, 612), (724, 612), (660, 792)], (222, 160, 92))
    for i in range(4):
        capsule(610 + i * 7, 640 + i * 34, 712 - i * 9, 640 + i * 34, 5,
                (196, 128, 66))
    circle(660, 548, 92, SNOW_SH)
    circle(648, 534, 88, SNOW)
    circle(596, 592, 40, SNOW)
    circle(724, 592, 38, SNOW)
    drop(724, 664, 15, SNOW)
    circle(648, 446, 20, RED)                  # cherry on top
    arc(648, 430, 23, -1.9, -0.4, 6, (90, 140, 60))
    for cx, cy, c in [(612, 516, PINK), (686, 498, TEAL), (656, 556, GOLD),
                      (704, 536, RED), (628, 470, TEAL)]:
        capsule(cx - 10, cy, cx + 10, cy + 8, 6, c)   # sprinkles
    # dotted trail from belly hollow to the scoop: where it came from
    for t in (0.18, 0.38, 0.58, 0.78):
        x = 515 + (612 - 515) * t
        y = 600 - 70 * math.sin(t * math.pi)
        circle(x, y, 9, (120, 200, 240))
    # face: brave grin, one coal eye sliding south, drooping carrot
    circle(300, 338, 17, INK)
    circle(306, 331, 6, (255, 255, 255))
    circle(428, 372, 17, INK)                  # the sliding eye
    circle(434, 365, 6, (255, 255, 255))
    capsule(428, 344, 428, 360, 6, (178, 231, 252))
    poly([(356, 378), (512, 418), (360, 420)], CARROT)
    capsule(420, 392, 428, 414, 5, (214, 96, 20))
    for i in range(7):                          # grin of coal dots
        a = math.pi * (0.18 + 0.11 * i)
        circle(356 + 88 * math.cos(a), 412 + 62 * math.sin(a), 10, INK)
    ellipse(252, 420, 34, 22, PINK)             # rosy cheeks
    ellipse(478, 438, 30, 20, PINK)
    # sweat drops flying off
    for cx, cy, r in [(168, 300, 15), (140, 392, 12), (566, 300, 14),
                      (596, 398, 11)]:
        drop(cx, cy, r, (120, 200, 240))
    # tilted paper seller hat + red bowtie + day-one badge
    poly([(282, 150), (462, 122), (452, 262), (292, 292)], (255, 255, 255))
    poly([(282, 150), (462, 122), (458, 168), (288, 194)], RED)
    poly([(292, 292), (452, 262), (448, 238), (298, 266)], SNOW_SH)
    poly([(372, 540), (312, 512), (312, 572)], RED)
    poly([(372, 540), (432, 512), (432, 572)], RED)
    circle(372, 540, 17, (196, 40, 52))
    circle(252, 596, 30, GOLD)
    circle(252, 596, 21, (255, 224, 120))


def crab():
    # first customer: a crab holding up one gold coin, eyes on the cone
    ellipse(700, 940, 62, 40, RED)
    ellipse(700, 930, 50, 30, (244, 96, 96))
    capsule(748, 918, 792, 862, 11, RED)
    circle(798, 850, 26, RED)
    circle(818, 838, 18, RED)                   # raised claw with the coin
    circle(806, 800, 24, GOLD)
    circle(806, 800, 16, (255, 224, 120))
    capsule(652, 928, 612, 962, 9, RED)
    circle(606, 966, 19, RED)
    for dx in (-46, -16, 18, 48):
        capsule(700 + dx, 972, 700 + dx * 1.5, 1000, 7, RED)
    capsule(682, 906, 676, 872, 6, RED)
    capsule(716, 906, 724, 872, 6, RED)
    circle(676, 864, 15, (255, 255, 255))
    circle(724, 864, 15, (255, 255, 255))
    circle(680, 858, 7, INK)                    # pupils up at the cone
    circle(728, 858, 7, INK)
    arc(700, 932, 22, 0.25, math.pi - 0.25, 6, INK)


def render():
    background()
    cart()
    snowman()
    crab()
    # downsample 2x box filter
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            i = ((2 * y) * W + 2 * x) * 3
            j = (y * 1024 + x) * 3
            for k in range(3):
                out[j + k] = (buf[i + k] + buf[i + 3 + k] +
                              buf[i + W * 3 + k] + buf[i + W * 3 + 3 + k]) // 4
    raw = b''.join(b'\x00' + bytes(out[y * 3072:(y + 1) * 3072])
                   for y in range(1024))

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = (b'\x89PNG\r\n\x1a\n' +
           chunk(b'IHDR', struct.pack('>IIBBBBB', 1024, 1024, 8, 2, 0, 0, 0)) +
           chunk(b'IDAT', zlib.compress(raw, 9)) +
           chunk(b'IEND', b''))
    os.makedirs('/output', exist_ok=True)
    with open('/output/entry.png', 'wb') as f:
        f.write(png)
    return len(png)


if __name__ == '__main__':
    print('entry.png bytes:', render())
