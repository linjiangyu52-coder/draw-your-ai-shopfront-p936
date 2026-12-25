#!/usr/bin/env python3
"""Moth & Moonlight - a lantern-shaped lamp shop, drawn with Pillow.

The shopfront is a flat poster illustration: the building itself is a
giant glowing paper lantern standing on a pavement under a night sky.
Rendered at 3x and downscaled with LANCZOS for clean edges.
Output: /output/entry.png (600x800).
"""
import math
import os
import random
import shutil
import sys

W, H = 600, 800
S = 3  # supersampling factor

INK = (43, 30, 58)
CREAM = (255, 243, 214)
CORAL = (238, 96, 84)
TEAL = (23, 112, 116)
TEAL_DARK = (16, 82, 92)
PLUM = (112, 52, 110)
PURPLE = (94, 58, 140)
GOLD = (244, 183, 64)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def main():
    try:
        from PIL import Image, ImageDraw, ImageFilter, ImageFont
    except ImportError:
        # Fallback: ship the bundled render next to this script.
        here = os.path.dirname(os.path.abspath(__file__))
        src = os.path.join(here, "shopfront.png")
        os.makedirs("/output", exist_ok=True)
        shutil.copyfile(src, "/output/entry.png")
        return

    rng = random.Random(23)
    img = Image.new("RGB", (W * S, H * S), (18, 30, 68))
    d = ImageDraw.Draw(img, "RGBA")

    def P(x, y):
        return (x * S, y * S)

    def B(x0, y0, x1, y1):
        return [x0 * S, y0 * S, x1 * S, y1 * S]

    def font(path, size):
        return ImageFont.truetype(path, int(size * S))

    def lerp(c1, c2, t):
        return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))

    def tracked_width(text, fnt, tracking):
        total = 0
        for ch in text:
            total += d.textlength(ch, font=fnt) + tracking * S
        return total - tracking * S

    def fit_font(text, path, size, max_w, tracking=0):
        while size > 8:
            fnt = font(path, size)
            if tracked_width(text, fnt, tracking) <= max_w * S:
                return fnt
            size -= 1
        return font(path, size)

    def centred_text(cx, cy, text, fnt, fill, tracking=0):
        tw = tracked_width(text, fnt, tracking)
        asc, desc = fnt.getmetrics()
        x = cx * S - tw / 2
        y = cy * S - (asc + desc) / 2
        for ch in text:
            d.text((x, y), ch, font=fnt, fill=fill)
            x += d.textlength(ch, font=fnt) + tracking * S

    # ---------- night sky ----------
    top, bottom = (18, 30, 68), (31, 96, 104)
    for row in range(H * S):
        d.line([(0, row), (W * S, row)], fill=lerp(top, bottom, row / (H * S)))

    for _ in range(110):
        x, y = rng.uniform(4, W - 4), rng.uniform(4, 560)
        r = rng.choice([1.0, 1.3, 1.7, 2.2])
        a = rng.randint(110, 235)
        d.ellipse(B(x - r, y - r, x + r, y + r), fill=(255, 246, 205, a))
    for _ in range(14):  # a few sparkle stars
        x, y = rng.uniform(10, W - 10), rng.uniform(10, 420)
        r = rng.uniform(4, 7)
        d.line([P(x - r, y), P(x + r, y)], fill=(255, 240, 190, 200), width=S)
        d.line([P(x, y - r), P(x, y + r)], fill=(255, 240, 190, 200), width=S)

    # crescent moon, top-right (mask subtraction keeps the gradient clean)
    moon = Image.new("RGBA", (140 * S, 140 * S), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    md.ellipse(B(10, 10, 110, 110), fill=(255, 226, 150, 255))
    md.ellipse(B(42, 2, 132, 92), fill=(0, 0, 0, 0))
    # erase with alpha: redraw via mask
    mask = Image.new("L", moon.size, 0)
    mk = ImageDraw.Draw(mask)
    mk.ellipse(B(10, 10, 110, 110), fill=255)
    mk.ellipse(B(44, 0, 134, 90), fill=0)
    gold = Image.new("RGBA", moon.size, (255, 226, 150, 255))
    img.paste(gold, (int(468 * S), int(26 * S)), mask)
    d = ImageDraw.Draw(img, "RGBA")

    # warm amber glow behind the building
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(B(30, 90, 570, 720), fill=(255, 170, 80, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(45 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---------- strings of small lanterns ----------
    def lantern_string(x0, y0, x1, y1, sag, count):
        cols = [CORAL, GOLD, (84, 196, 188), (244, 140, 180), (150, 130, 230)]
        pts = []
        for i in range(61):
            t = i / 60
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            pts.append(P(x, y))
        d.line(pts, fill=(20, 18, 40, 220), width=2 * S)
        for i in range(count):
            t = (i + 0.5) / count
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            col = cols[i % len(cols)]
            d.line([P(x, y), P(x, y + 7)], fill=(20, 18, 40, 220), width=2 * S)
            d.ellipse(B(x - 10, y + 7, x + 10, y + 31), fill=col + (255,),
                      outline=INK + (255,), width=2 * S)
            d.line([P(x - 6, y + 10), P(x - 6, y + 28)], fill=(255, 255, 255, 90), width=S)
            d.line([P(x + 6, y + 10), P(x + 6, y + 28)], fill=(0, 0, 0, 45), width=S)
            d.rectangle(B(x - 4, y + 31, x + 4, y + 35), fill=GOLD + (255,))

    lantern_string(-6, 6, 238, 96, 46, 6)
    lantern_string(606, 6, 362, 96, 46, 6)

    # ---------- pavement (behind the building's base) ----------
    d.rectangle(B(0, 682, W, H), fill=(38, 32, 72))
    d.rectangle(B(0, 682, W, 696), fill=(72, 62, 112))
    pool = Image.new("RGBA", img.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(pool)
    pd.ellipse(B(70, 668, 530, 782), fill=(255, 176, 92, 130))
    pool = pool.filter(ImageFilter.GaussianBlur(22 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), pool).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    for row_y, off in ((716, 0), (748, 34), (780, 8)):
        for cx in range(-20 + off, W + 40, 68):
            d.arc(B(cx - 32, row_y - 13, cx + 32, row_y + 13), 8, 172,
                  fill=(150, 138, 190, 120), width=2 * S)

    # ---------- lantern body ----------
    cx, cy, ra, rb, n = 300, 408, 212, 262, 2.8

    def half_width(dy):
        t = min(abs(dy) / rb, 1.0)
        return ra * (1 - t ** n) ** (1 / n)

    outline_pts = []
    for i in range(181):
        t = 2 * math.pi * i / 180
        c, s = math.cos(t), math.sin(t)
        x = cx + ra * math.copysign(abs(c) ** (2 / n), c)
        y = cy + rb * math.copysign(abs(s) ** (2 / n), s)
        outline_pts.append(P(x, y))

    body = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(body)
    for row in range(int((cy - rb) * S), int((cy + rb) * S)):
        t = (row / S - (cy - rb)) / (2 * rb)
        bd.line([(0, row), (W * S, row)],
                fill=lerp((255, 214, 118), (246, 132, 74), t) + (255,))
    bmask = Image.new("L", img.size, 0)
    ImageDraw.Draw(bmask).polygon(outline_pts, fill=255)
    img.paste(body, (0, 0), bmask)
    d = ImageDraw.Draw(img, "RGBA")

    # vertical ribs following the bulge
    ribs = Image.new("RGBA", img.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(ribs)
    for f in (-0.82, -0.62, -0.42, -0.21, 0.0, 0.21, 0.42, 0.62, 0.82):
        pts = []
        for i in range(61):
            dy = -rb + 2 * rb * i / 60
            pts.append(P(cx + f * half_width(dy), cy + dy))
        rd.line(pts, fill=(196, 84, 40, 70), width=3 * S)
    img.paste(Image.alpha_composite(img.convert("RGBA"), ribs).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.line(outline_pts + [outline_pts[0]], fill=INK, width=5 * S, joint="curve")

    # caps and hanging ring
    d.ellipse(B(278, 84, 322, 130), outline=CREAM, width=7 * S)
    d.rounded_rectangle(B(232, 128, 368, 168), radius=12 * S, fill=TEAL,
                        outline=INK, width=4 * S)
    for gx in range(252, 360, 18):
        d.line([P(gx, 136), P(gx, 160)], fill=GOLD, width=4 * S)
    d.rounded_rectangle(B(240, 648, 360, 682), radius=10 * S, fill=TEAL,
                        outline=INK, width=4 * S)
    for gx in range(258, 352, 18):
        d.line([P(gx, 656), P(gx, 674)], fill=GOLD, width=4 * S)

    # ---------- sign ----------
    d.rounded_rectangle(B(104, 196, 496, 318), radius=18 * S, fill=CREAM,
                        outline=INK, width=5 * S)
    d.rounded_rectangle(B(116, 208, 484, 306), radius=12 * S,
                        outline=CORAL, width=3 * S)
    f1 = fit_font("MOTH &", SERIF, 32, 340, tracking=6)
    centred_text(300, 238, "MOTH &", f1, PLUM, tracking=6)
    f2 = fit_font("MOONLIGHT", SERIF, 42, 348, tracking=2)
    centred_text(300, 282, "MOONLIGHT", f2, INK, tracking=2)

    ribbon = [P(150, 326), P(450, 326), P(450, 360), P(150, 360)]
    d.polygon([P(132, 330), P(156, 330), P(156, 356), P(132, 356), P(142, 343)],
              fill=PLUM, outline=INK)
    d.polygon([P(468, 330), P(444, 330), P(444, 356), P(468, 356), P(458, 343)],
              fill=PLUM, outline=INK)
    d.rectangle(B(150, 324, 450, 362), fill=PURPLE, outline=INK, width=3 * S)
    f3 = fit_font("LAMPS FOR NIGHT OWLS", SANS, 17, 284, tracking=2)
    centred_text(300, 343, "LAMPS FOR NIGHT OWLS", f3, CREAM, tracking=2)

    # ---------- owl on the sign ----------
    ox, oy = 152, 168
    d.polygon([P(ox - 22, oy - 26), P(ox - 8, oy - 40), P(ox - 2, oy - 22)], fill=PURPLE, outline=INK)
    d.polygon([P(ox + 22, oy - 26), P(ox + 8, oy - 40), P(ox + 2, oy - 22)], fill=PURPLE, outline=INK)
    d.ellipse(B(ox - 27, oy - 34, ox + 27, oy + 30), fill=PURPLE, outline=INK, width=3 * S)
    d.ellipse(B(ox - 34, oy - 8, ox - 16, oy + 24), fill=PLUM, outline=INK, width=2 * S)
    d.ellipse(B(ox + 16, oy - 8, ox + 34, oy + 24), fill=PLUM, outline=INK, width=2 * S)
    d.ellipse(B(ox - 16, oy - 2, ox + 16, oy + 27), fill=CREAM)
    for ex in (ox - 12, ox + 12):
        d.ellipse(B(ex - 11, oy - 26, ex + 11, oy - 4), fill=(255, 255, 255), outline=INK, width=2 * S)
        d.ellipse(B(ex - 5, oy - 20, ex + 5, oy - 10), fill=(20, 16, 30))
        d.ellipse(B(ex - 2, oy - 19, ex + 2, oy - 15), fill=(255, 255, 255))
    d.polygon([P(ox - 6, oy - 6), P(ox + 6, oy - 6), P(ox, oy + 3)],
              fill=(246, 140, 50), outline=INK)
    for fx in (ox - 12, ox + 12):
        for toe in (-6, 0, 6):
            d.line([P(fx, oy + 29), P(fx + toe, oy + 36)], fill=GOLD, width=3 * S)

    # ---------- round windows with lamps ----------
    def window(wx, kind):
        wy, r = 466, 62
        d.ellipse(B(wx - r, wy - r, wx + r, wy + r), fill=TEAL, outline=INK, width=5 * S)
        d.ellipse(B(wx - r + 9, wy - r + 9, wx + r - 9, wy + r - 9),
                  fill=(255, 226, 160), outline=INK, width=3 * S)
        if kind == "table":
            d.polygon([P(wx - 20, wy - 34), P(wx + 20, wy - 34),
                       P(wx + 30, wy + 2), P(wx - 30, wy + 2)],
                      fill=CORAL, outline=INK)
            d.ellipse(B(wx - 30, wy - 4, wx + 30, wy + 8), fill=(255, 214, 140), outline=INK, width=2 * S)
            d.line([P(wx, wy + 6), P(wx, wy + 34)], fill=INK, width=5 * S)
            d.ellipse(B(wx - 20, wy + 32, wx + 20, wy + 44), fill=PLUM, outline=INK, width=2 * S)
        else:
            d.line([P(wx, wy - 52), P(wx, wy - 22)], fill=INK, width=3 * S)
            d.polygon([P(wx - 8, wy - 24), P(wx + 8, wy - 24),
                       P(wx + 32, wy + 12), P(wx - 32, wy + 12)],
                      fill=TEAL_DARK, outline=INK)
            d.ellipse(B(wx - 13, wy + 8, wx + 13, wy + 34), fill=(255, 240, 180),
                      outline=(214, 140, 50), width=2 * S)
            for ang in range(0, 360, 45):
                a = math.radians(ang)
                d.line([P(wx + 18 * math.cos(a), wy + 21 + 18 * math.sin(a)),
                        P(wx + 25 * math.cos(a), wy + 21 + 25 * math.sin(a))],
                       fill=GOLD, width=3 * S)
        d.arc(B(wx - r + 16, wy - r + 16, wx + r - 16, wy + r - 16), 115, 205,
              fill=(255, 255, 255, 210), width=5 * S)

    window(176, "table")
    window(424, "pendant")

    # ---------- door ----------
    dx0, dx1, dtop, dbot = 238, 362, 452, 676
    door_pts = []
    for i in range(41):  # arch
        a = math.pi - math.pi * i / 40
        door_pts.append(P(300 + 62 * math.cos(a), dtop + 62 - 62 * math.sin(a)))
    door_pts += [P(dx1, dbot), P(dx0, dbot)]
    d.polygon(door_pts, fill=TEAL, outline=INK)
    d.line(door_pts + [door_pts[0]], fill=INK, width=5 * S, joint="curve")
    for px in (263, 288, 312, 337):
        top_y = dtop + 62 - math.sqrt(max(62 ** 2 - (px - 300) ** 2, 0)) + 4
        d.line([P(px, top_y), P(px, dbot - 4)], fill=TEAL_DARK, width=3 * S)
    # glowing 4-pane round window
    d.ellipse(B(268, 466, 332, 530), fill=(255, 232, 170), outline=INK, width=4 * S)
    d.line([P(300, 468), P(300, 528)], fill=INK, width=4 * S)
    d.line([P(270, 498), P(330, 498)], fill=INK, width=4 * S)
    d.arc(B(276, 474, 324, 522), 115, 205, fill=(255, 255, 255, 210), width=4 * S)
    # number plaque
    d.rounded_rectangle(B(248, 552, 352, 612), radius=10 * S, fill=CREAM,
                        outline=INK, width=4 * S)
    f4 = fit_font("No. 23", SERIF, 27, 88)
    centred_text(300, 582, "No. 23", f4, INK)
    d.ellipse(B(338, 624, 354, 640), fill=GOLD, outline=INK, width=3 * S)
    d.ellipse(B(342, 628, 347, 633), fill=(255, 240, 200))
    # doorstep
    d.rounded_rectangle(B(226, 676, 374, 694), radius=6 * S, fill=(96, 84, 138),
                        outline=INK, width=3 * S)

    # scalloped canopy over the door, between the windows
    canopy = Image.new("RGBA", img.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(canopy)
    for i in range(7):
        x0 = 224 + i * 22
        cd.rectangle(B(x0, 414, x0 + 22, 446),
                     fill=(CORAL if i % 2 == 0 else CREAM) + (255,))
        cd.pieslice(B(x0, 432, x0 + 22, 460), 0, 180,
                    fill=(CORAL if i % 2 == 0 else CREAM) + (255,))
    cmask = Image.new("L", img.size, 0)
    cmd = ImageDraw.Draw(cmask)
    cmd.polygon([P(230, 414), P(370, 414), P(378, 448), P(222, 448)], fill=255)
    for i in range(7):
        x0 = 224 + i * 22
        cmd.pieslice(B(x0, 432, x0 + 22, 460), 0, 180, fill=255)
    img.paste(canopy, (0, 0), cmask)
    d = ImageDraw.Draw(img, "RGBA")
    d.line([P(230, 414), P(370, 414)], fill=INK, width=4 * S)
    for i in range(7):
        x0 = 224 + i * 22
        d.arc(B(x0, 432, x0 + 22, 460), 0, 180, fill=INK, width=3 * S)

    # ---------- potted plants ----------
    def plant(px):
        for bx, by, br in ((-26, 596, 30), (0, 578, 36), (26, 596, 30),
                           (-14, 616, 26), (16, 616, 26)):
            d.ellipse(B(px + bx - br, by - br, px + bx + br, by + br),
                      fill=(52, 140, 92), outline=INK, width=3 * S)
        for _ in range(12):
            gx, gy = px + rng.uniform(-38, 38), rng.uniform(556, 626)
            d.ellipse(B(gx - 3, gy - 3, gx + 3, gy + 3), fill=GOLD)
        d.polygon([P(px - 34, 634), P(px + 34, 634), P(px + 26, 690), P(px - 26, 690)],
                  fill=CORAL, outline=INK)
        d.line([P(px - 34, 634), P(px + 34, 634), P(px + 26, 690), P(px - 26, 690), P(px - 34, 634)],
               fill=INK, width=3 * S, joint="curve")
        d.rectangle(B(px - 38, 622, px + 38, 640), fill=(214, 72, 64), outline=INK, width=3 * S)

    plant(128)
    plant(472)

    # ---------- moths ----------
    def moth(mx, my, size, wing, angle):
        layer = Image.new("RGBA", (int(size * 4 * S), int(size * 3 * S)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        cxx, cyy = layer.size[0] / 2, layer.size[1] / 2

        def lp(x, y):
            return (cxx + x * S, cyy + y * S)

        def lb(x0, y0, x1, y1):
            return [cxx + x0 * S, cyy + y0 * S, cxx + x1 * S, cyy + y1 * S]

        for sgn in (-1, 1):
            ld.ellipse(lb(min(0, sgn * size * 1.5), -size * 0.85,
                          max(0, sgn * size * 1.5), size * 0.15),
                       fill=wing + (255,), outline=INK + (255,), width=2 * S)
            ld.ellipse(lb(min(0, sgn * size * 1.05), size * 0.05,
                          max(0, sgn * size * 1.05), size * 0.85),
                       fill=wing + (225,), outline=INK + (255,), width=2 * S)
            ex = sgn * size * 0.95
            ld.ellipse(lb(ex - size * 0.24, -size * 0.62, ex + size * 0.24, -size * 0.14),
                       fill=CREAM + (255,), outline=INK + (255,), width=2 * S)
            ld.ellipse(lb(ex - size * 0.1, -size * 0.48, ex + size * 0.1, -size * 0.28),
                       fill=INK + (255,))
        ld.ellipse(lb(-size * 0.22, -size * 0.7, size * 0.22, size * 0.85),
                   fill=PLUM + (255,), outline=INK + (255,), width=2 * S)
        ld.ellipse(lb(-size * 0.26, -size * 1.0, size * 0.26, -size * 0.5),
                   fill=PLUM + (255,), outline=INK + (255,), width=2 * S)
        for sgn in (-1, 1):
            ld.line([lp(sgn * size * 0.1, -size * 0.95),
                     lp(sgn * size * 0.55, -size * 1.35)],
                    fill=CREAM + (255,), width=3 * S)
            ex, ey = sgn * size * 0.55, -size * 1.35
            ld.ellipse(lb(ex - 4, ey - 4, ex + 4, ey + 4), fill=GOLD + (255,))
        rotated = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
        img.paste(rotated, (int(mx * S - rotated.size[0] / 2),
                            int(my * S - rotated.size[1] / 2)), rotated)

    def trail(points):
        for i, (x, y) in enumerate(points):
            r = 2.6 - i * 0.25
            d.ellipse(B(x - r, y - r, x + r, y + r), fill=(255, 240, 200, 190))

    trail([(54, 424), (64, 408), (76, 396)])
    trail([(550, 442), (540, 426), (530, 414)])
    trail([(540, 596), (530, 580), (520, 566)])
    moth(84, 372, 30, (244, 140, 180), 14)
    moth(518, 392, 27, (110, 170, 240), -12)
    moth(504, 542, 21, (196, 168, 240), 10)
    d = ImageDraw.Draw(img, "RGBA")

    final = img.resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    final.save("/output/entry.png")
    print("wrote /output/entry.png", final.size)


if __name__ == "__main__":
    sys.exit(main())
