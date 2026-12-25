#!/usr/bin/env python3
"""Draw the shopfront of MOTH & MOONLIGHT, No. 23 -- lamps for night owls.

The shop is a giant glowing paper lantern standing on a pavement: ribbed
amber walls, a cream sign band, two round windows with lamps for sale
inside, an arched door with its number, and moths circling the light.
Writes a 600x800 portrait PNG to /output/entry.png. If Pillow is not
available in the sandbox, the bundled shopfront.png (drawn by this same
program) is copied out instead.
"""

import math
import os
import random
import shutil
import sys

W, H = 600, 800
S = 3  # supersampling factor, downscaled at the end for smooth edges

INK = (43, 30, 58)
CREAM = (255, 243, 214)
AMBER = (255, 176, 84)
CORAL = (240, 102, 84)
TEAL = (23, 92, 99)
PLUM = (74, 42, 84)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def font(size, serif=True):
    from PIL import ImageFont

    names = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"]
        if serif else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
    )
    for path in names:
        if os.path.exists(path):
            return ImageFont.truetype(path, sc(size))
    return ImageFont.load_default()


def centred_text(d, cx, y, text, fnt, fill, tracking=0):
    if tracking:
        widths = [d.textlength(ch, font=fnt) for ch in text]
        total = sum(widths) + sc(tracking) * (len(text) - 1)
        x = sc(cx) - total / 2
        for ch, w in zip(text, widths):
            d.text((x, sc(y)), ch, font=fnt, fill=fill)
            x += w + sc(tracking)
    else:
        d.text((sc(cx), sc(y)), text, font=fnt, fill=fill, anchor="ma")


def lantern_outline(cx, cy, rx, ry, bulge=0.82):
    """Points of a plump lantern silhouette (superellipse-ish)."""
    pts = []
    for i in range(181):
        t = 2 * math.pi * i / 180
        c, s = math.cos(t), math.sin(t)
        x = cx + rx * math.copysign(abs(c) ** bulge, c)
        y = cy + ry * math.copysign(abs(s) ** 0.92, s)
        pts.append((sc(x), sc(y)))
    return pts


def draw_moth(base, cx, cy, size, angle, wing, spot):
    from PIL import Image, ImageDraw

    layer = Image.new("RGBA", (sc(size * 3), sc(size * 3)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    c = size * 1.5
    for side in (-1, 1):
        # upper wing and lower wing: wide, flat, sweeping out from the body
        x_in = c + side * size * 0.08
        x_out = c + side * size * 1.28
        d.ellipse(box(min(x_in, x_out), c - size * 0.72, max(x_in, x_out), c + size * 0.04),
                  fill=wing + (255,), outline=INK + (255,), width=sc(2.5))
        x_out2 = c + side * size * 0.98
        d.ellipse(box(min(x_in, x_out2), c - size * 0.02, max(x_in, x_out2), c + size * 0.60),
                  fill=wing + (235,), outline=INK + (255,), width=sc(2.5))
        # eyespot on each upper wing
        ex = c + side * size * 0.82
        d.ellipse(box(ex - size * 0.16, c - size * 0.52, ex + size * 0.16, c - size * 0.20),
                  fill=spot + (255,))
        d.ellipse(box(ex - size * 0.06, c - size * 0.42, ex + size * 0.06, c - size * 0.30),
                  fill=INK + (255,))
    # fuzzy body, head, antennae
    d.ellipse(box(c - size * 0.16, c - size * 0.62, c + size * 0.16, c + size * 0.66),
              fill=PLUM + (255,), outline=INK + (255,), width=sc(2.5))
    d.ellipse(box(c - size * 0.20, c - size * 0.92, c + size * 0.20, c - size * 0.52),
              fill=PLUM + (255,), outline=INK + (255,), width=sc(2.5))
    for side in (-1, 1):
        d.line([sc(c + side * size * 0.08), sc(c - size * 0.88),
                sc(c + side * size * 0.40), sc(c - size * 1.14)],
               fill=CREAM + (255,), width=sc(3))
        d.ellipse(box(c + side * size * 0.40 - 3.5, c - size * 1.14 - 3.5,
                      c + side * size * 0.40 + 3.5, c - size * 1.14 + 3.5), fill=CREAM + (255,))
    layer = layer.rotate(angle, resample=Image.BICUBIC, center=(sc(c), sc(c)))
    base.alpha_composite(layer, (sc(cx - c), sc(cy - c)))


def draw_lamp_in_window(d, cx, cy, kind):
    """A little lamp for sale, silhouetted against window glow."""
    if kind == 0:  # table lamp with a trapezoid shade
        d.polygon([(sc(cx - 26), sc(cy + 6)), (sc(cx - 15), sc(cy - 30)),
                   (sc(cx + 15), sc(cy - 30)), (sc(cx + 26), sc(cy + 6))],
                  fill=CORAL, outline=INK, width=sc(3))
        d.line([sc(cx), sc(cy + 6), sc(cx), sc(cy + 34)], fill=INK, width=sc(5))
        d.line([sc(cx - 18), sc(cy + 36), sc(cx + 18), sc(cy + 36)], fill=INK, width=sc(6))
    else:  # hanging pendant lamp: cord, cone shade, glowing bulb
        d.line([sc(cx), sc(cy - 50), sc(cx), sc(cy - 26)], fill=INK, width=sc(4))
        d.polygon([(sc(cx - 30), sc(cy + 8)), (sc(cx - 10), sc(cy - 28)),
                   (sc(cx + 10), sc(cy - 28)), (sc(cx + 30), sc(cy + 8))],
                  fill=TEAL, outline=INK, width=sc(3))
        d.ellipse(box(cx - 13, cy + 6, cx + 13, cy + 32), fill=(255, 196, 86),
                  outline=INK, width=sc(3))
        for dx in (-24, 0, 24):
            d.line([sc(cx + dx), sc(cy + 22), sc(cx + dx * 1.25), sc(cy + 36)],
                   fill=CORAL, width=sc(3))


def render():
    from PIL import Image, ImageDraw, ImageFilter

    rng = random.Random(23)
    img = Image.new("RGB", (sc(W), sc(H)), (20, 34, 66))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- night sky gradient, stars, moon ----
    top, bottom = (18, 30, 68), (31, 96, 104)
    for y in range(H):
        d.line([0, sc(y), sc(W), sc(y + 1)], fill=lerp(top, bottom, y / H))
    for _ in range(110):
        x, y = rng.uniform(6, W - 6), rng.uniform(6, 430)
        r = rng.choice([1.2, 1.6, 2.2])
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 246, 205, rng.randint(90, 220)))
    # crescent moon, top right
    d.ellipse(box(492, 34, 566, 108), fill=(255, 238, 178))
    d.ellipse(box(516, 22, 584, 96), fill=lerp(top, bottom, 0.08))

    # ---- warm glow behind the lantern ----
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(40, 90, 560, 700), fill=(255, 166, 66, 120))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(sc(38)))).convert("RGB"),
              (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- strings of little lanterns from the top corners ----
    for sx, ex, sag in ((0, 210, 66), (600, 392, 66)):
        pts = []
        for i in range(41):
            t = i / 40
            x = sx + (ex - sx) * t
            y = 6 + sag * math.sin(math.pi * t) + 26 * t
            pts.append((sc(x), sc(y)))
        d.line(pts, fill=(255, 226, 170, 200), width=sc(2))
        for t in (0.18, 0.42, 0.66, 0.88):
            x = sx + (ex - sx) * t
            y = 6 + sag * math.sin(math.pi * t) + 26 * t
            col = [CORAL, (255, 196, 86), (94, 196, 182), (244, 143, 177)][int(t * 10) % 4]
            d.ellipse(box(x - 13, y + 4, x + 13, y + 36), fill=col, outline=INK, width=sc(2.5))
            d.line([sc(x), sc(y + 36), sc(x), sc(y + 46)], fill=CREAM, width=sc(3))

    # ---- the lantern building ----
    cx, cy, rx, ry = 300, 408, 212, 262
    outline = lantern_outline(cx, cy, rx, ry)
    # body with a vertical amber gradient, clipped to the silhouette
    body = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    for y in range(int(cy - ry), int(cy + ry)):
        t = (y - (cy - ry)) / (2 * ry)
        col = lerp((255, 214, 118), (246, 132, 74), t)
        bd.rectangle(box(cx - rx, y, cx + rx, y + 1.2), fill=col + (255,))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(outline, fill=255)
    img.paste(body, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")

    # ribs: vertical curves following the lantern's plumpness
    for k in range(-5, 6):
        if k == 0:
            continue
        pts = []
        for i in range(61):
            t = -1 + 2 * i / 60
            y = cy + ry * math.copysign(abs(t) ** 0.92, t)
            half = rx * (max(0.0, 1 - abs(t) ** 2.4)) ** 0.42
            x = cx + (k / 5.6) * half
            pts.append((sc(x), sc(y)))
        d.line(pts, fill=(190, 84, 52, 150), width=sc(3))
    d.line(outline + [outline[0]], fill=INK, width=sc(5))

    # top cap, finial ring, bottom cap
    d.rounded_rectangle(box(232, 128, 368, 168), radius=sc(14), fill=TEAL, outline=INK, width=sc(4))
    for x in range(248, 360, 16):
        d.line([sc(x), sc(134), sc(x), sc(162)], fill=(255, 214, 110), width=sc(4))
    d.ellipse(box(284, 96, 316, 128), outline=CREAM, width=sc(6))
    d.line([sc(300), sc(84), sc(300), sc(98)], fill=CREAM, width=sc(5))
    d.rounded_rectangle(box(240, 648, 360, 682), radius=sc(12), fill=TEAL, outline=INK, width=sc(4))

    # ---- sign band with the shop's name ----
    d.rounded_rectangle(box(104, 196, 496, 318), radius=sc(26), fill=CREAM, outline=INK, width=sc(5))
    d.rounded_rectangle(box(116, 208, 484, 306), radius=sc(20), outline=CORAL, width=sc(3))
    centred_text(d, 300, 212, "MOTH &", font(32), PLUM, tracking=6)
    centred_text(d, 300, 248, "MOONLIGHT", font(42), INK, tracking=1)
    # subtitle ribbon under the sign
    d.polygon([(sc(150), sc(322)), (sc(450), sc(322)), (sc(468), sc(342)),
               (sc(450), sc(362)), (sc(150), sc(362)), (sc(132), sc(342))],
              fill=PLUM, outline=INK, width=sc(3))
    centred_text(d, 300, 331, "LAMPS FOR NIGHT OWLS", font(17, serif=False), CREAM, tracking=1)

    # a small owl perched on the sign, awake for the night shoppers
    ox, oy = 152, 168
    d.ellipse(box(ox - 24, oy - 30, ox + 24, oy + 30), fill=(122, 84, 140), outline=INK, width=sc(4))
    d.ellipse(box(ox - 15, oy - 2, ox + 15, oy + 26), fill=CREAM)
    for side in (-1, 1):
        d.polygon([(sc(ox + side * 10), sc(oy - 28)), (sc(ox + side * 24), sc(oy - 42)),
                   (sc(ox + side * 26), sc(oy - 20))], fill=(122, 84, 140), outline=INK, width=sc(3))
        d.ellipse(box(ox + side * 11 - 10, oy - 24, ox + side * 11 + 10, oy - 4), fill=(255, 255, 255))
        d.ellipse(box(ox + side * 11 - 4.5, oy - 19, ox + side * 11 + 4.5, oy - 10), fill=INK)
        d.line([sc(ox + side * 8), sc(oy + 30), sc(ox + side * 8), sc(oy + 37)], fill=(255, 196, 86), width=sc(4))
    d.polygon([(sc(ox - 5), sc(oy - 6)), (sc(ox + 5), sc(oy - 6)), (sc(ox), sc(oy + 2))],
              fill=(255, 160, 60), outline=INK, width=sc(2))

    # ---- round windows with lamps inside ----
    for wx, kind in ((176, 0), (424, 1)):
        d.ellipse(box(wx - 62, 404, wx + 62, 528), fill=TEAL, outline=INK, width=sc(5))
        d.ellipse(box(wx - 50, 416, wx + 50, 516), fill=(255, 226, 150), outline=INK, width=sc(3))
        draw_lamp_in_window(d, wx, 472, kind)
        d.arc(box(wx - 50, 416, wx + 50, 516), start=200, end=320, fill=(255, 255, 255, 160), width=sc(6))

    # ---- arched door with its number ----
    d.pieslice(box(238, 452, 362, 576), start=180, end=360, fill=TEAL, outline=INK, width=sc(5))
    d.rectangle(box(238, 514, 362, 676), fill=TEAL)
    d.line([sc(238), sc(514), sc(238), sc(676)], fill=INK, width=sc(5))
    d.line([sc(362), sc(514), sc(362), sc(676)], fill=INK, width=sc(5))
    d.line([sc(238), sc(676), sc(362), sc(676)], fill=INK, width=sc(5))
    for x in (262, 286, 314, 338):
        d.line([sc(x), sc(500), sc(x), sc(668)], fill=(16, 66, 72), width=sc(3))
    # round window in the door, glowing
    d.ellipse(box(272, 478, 328, 534), fill=(255, 226, 150), outline=INK, width=sc(4))
    d.line([sc(300), sc(478), sc(300), sc(534)], fill=INK, width=sc(3))
    d.line([sc(272), sc(506), sc(328), sc(506)], fill=INK, width=sc(3))
    # number plaque on the door
    d.rounded_rectangle(box(248, 552, 352, 612), radius=sc(12), fill=CREAM, outline=INK, width=sc(4))
    centred_text(d, 300, 564, "No. 23", font(27), INK)
    d.ellipse(box(338, 622, 352, 636), fill=(255, 214, 110), outline=INK, width=sc(3))

    # scalloped canopy over the door
    for i in range(6):
        x0 = 222 + i * 26
        col = CORAL if i % 2 == 0 else CREAM
        d.pieslice(box(x0, 424, x0 + 26, 462), start=0, end=180, fill=col, outline=INK, width=sc(3))

    # ---- pavement, cobbles, warm pool of light ----
    d.rectangle(box(0, 682, 600, 800), fill=(52, 48, 84))
    d.rectangle(box(0, 682, 600, 694), fill=(84, 78, 120))
    pool = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(pool).ellipse(box(110, 676, 490, 782), fill=(255, 170, 80, 110))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    pool.filter(ImageFilter.GaussianBlur(sc(16)))).convert("RGB"),
              (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    for row, y in enumerate((706, 734, 764)):
        offset = 26 if row % 2 else 0
        for x in range(-20 + offset, 620, 52):
            d.arc(box(x, y, x + 46, y + 22), start=0, end=180, fill=(120, 112, 160, 170), width=sc(3))
    # doorstep
    d.rounded_rectangle(box(232, 676, 368, 694), radius=sc(6), fill=(96, 88, 132), outline=INK, width=sc(3))

    # potted plants flanking the door
    for px in (128, 472):
        d.polygon([(sc(px - 26), sc(646)), (sc(px + 26), sc(646)),
                   (sc(px + 19), sc(690)), (sc(px - 19), sc(690))],
                  fill=CORAL, outline=INK, width=sc(4))
        for dx, dy, r in ((-20, -26, 17), (0, -40, 20), (20, -26, 17), (-8, -14, 15), (10, -14, 15)):
            d.ellipse(box(px + dx - r, 646 + dy - r, px + dx + r, 646 + dy + r),
                      fill=(46, 140, 110), outline=INK, width=sc(3))
        for dx, dy in ((-14, -34), (12, -44), (2, -20)):
            d.ellipse(box(px + dx - 5, 646 + dy - 5, px + dx + 5, 646 + dy + 5), fill=(255, 214, 110))

    # ---- moths circling the light, with dotted trails ----
    rgba = img.convert("RGBA")
    for (mx, my, size, angle, wing, spot) in (
        (78, 372, 30, 22, (244, 143, 177), (255, 226, 150)),
        (524, 392, 27, -24, (140, 200, 230), (255, 180, 120)),
        (492, 566, 21, -12, (196, 168, 240), (255, 226, 150)),
    ):
        for i in range(7):
            tx = mx - (i + 1) * 13 * (1 if mx < 300 else -1)
            ty = my + 26 + i * 9
            d.ellipse(box(tx - 3, ty - 3, tx + 3, ty + 3), fill=(255, 240, 200, 190 - i * 22))
        draw_moth(rgba, mx, my, size, angle, wing, spot)
    img = rgba.convert("RGB")

    return img.resize((W, H), Image.LANCZOS)


def main():
    out_dir = "/output" if os.path.isdir("/output") or os.access("/", os.W_OK) else "output"
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    try:
        image = render()
        image.save(dest, "PNG", optimize=True)
    except ImportError:
        bundled = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shopfront.png")
        shutil.copyfile(bundled, dest)
    print(f"wrote {dest} ({os.path.getsize(dest)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
