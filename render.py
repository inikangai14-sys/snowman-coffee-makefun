#!/usr/bin/env python3
"""Render artwork.png: a giant snowman patiently queuing for hot coffee.

Drawn fresh with PIL at 3x supersampling, downscaled to 1024x1024.
Wordless scene: scale contrast (giant snowman, tiny queue-mates),
a barista offering an oversized steaming cup, heart-shaped steam,
and one small melt drip + puddle as the quiet joke.
"""
from PIL import Image, ImageDraw, ImageFilter
import math

S = 3                      # supersample factor
W = H = 1024 * S


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------- palette ----------
WALL_TOP = (58, 84, 96)        # deep teal cafe wall
WALL_BOT = (96, 110, 104)
WARM_GLOW = (255, 196, 110)
FLOOR_A = (146, 96, 58)
FLOOR_B = (112, 70, 40)
SNOW = (250, 252, 255)
SNOW_SHADE = (198, 220, 242)   # pale blue crescent
SNOW_DEEP = (168, 198, 232)
OUTLINE = (52, 66, 82)
SCARF = (206, 48, 52)
SCARF_DK = (160, 32, 40)
CARROT = (240, 122, 32)
COAL = (38, 42, 54)
WOOD = (128, 82, 48)
WOOD_DK = (94, 58, 34)
CREAM = (255, 240, 214)


def vertical_gradient(top, bottom, y0=0, y1=1024):
    img = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(img)
    for y in range(int(sc(y0)), int(sc(y1))):
        t = (y - sc(y0)) / max(1, sc(y1) - sc(y0))
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, t))
    return img


def soft_ellipse(base, cx, cy, rx, ry, color, blur=18, alpha=255):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(sc(blur)))
    base.alpha_composite(layer)


def thick_line(d, pts, fill, width, joint="curve"):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=int(sc(width)), joint=joint)
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def snowball(img, cx, cy, r, squash=1.0):
    """White ball with a soft pale-blue crescent shade and warm rim light."""
    ry = r * squash
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse(box(cx - r, cy - ry, cx + r, cy + ry), fill=255)
    ball = Image.new("RGBA", (W, H), SNOW + (255,))
    # blue crescent: shadow mass pushed to lower-left, blurred, clipped
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse(box(cx - r * 1.02, cy - ry * 0.55, cx + r * 0.30, cy + ry * 1.05),
               fill=SNOW_SHADE + (165,))
    sd.ellipse(box(cx - r * 1.0, cy + ry * 0.35, cx + r * 0.02, cy + ry * 1.05),
               fill=SNOW_DEEP + (105,))
    shade = shade.filter(ImageFilter.GaussianBlur(sc(18)))
    ball.alpha_composite(shade)
    # warm rim from the cafe lights on the right edge
    rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rd.ellipse(box(cx + r * 0.55, cy - ry * 0.95, cx + r * 1.05, cy + ry * 0.75),
               fill=(255, 220, 170, 80))
    rim = rim.filter(ImageFilter.GaussianBlur(sc(20)))
    ball.alpha_composite(rim)
    # sparkle flecks
    fd = ImageDraw.Draw(ball)
    for i in range(26):
        ang = i * 2.399963
        rad = r * (0.25 + 0.65 * ((i * 37) % 10) / 10)
        x, y = cx + rad * math.cos(ang), cy + rad * squash * math.sin(ang) * 0.9
        fd.ellipse(box(x - 2.2, y - 2.2, x + 2.2, y + 2.2), fill=(255, 255, 255, 200))
    img.paste(ball, (0, 0), mask)
    d = ImageDraw.Draw(img)
    d.ellipse(box(cx - r, cy - ry, cx + r, cy + ry), outline=OUTLINE + (255,),
              width=int(sc(5)))


def draw_background(img):
    d = ImageDraw.Draw(img, "RGBA")
    # back wall panel lines
    for x in range(90, 1024, 150):
        d.line([(sc(x), 0), (sc(x), sc(700))], fill=(255, 255, 255, 22), width=int(sc(3)))
    # arched window, left, snowy night outside
    d.rounded_rectangle(box(46, 92, 252, 452), radius=sc(96), fill=(30, 52, 78, 255),
                        outline=(212, 164, 102, 255), width=int(sc(10)))
    d.line([(sc(149), sc(104)), (sc(149), sc(452))], fill=(212, 164, 102, 255), width=int(sc(7)))
    d.line([(sc(52), sc(292)), (sc(246), sc(292))], fill=(212, 164, 102, 255), width=int(sc(7)))
    for i in range(46):
        x = 62 + (i * 53) % 176
        y = 116 + (i * 71) % 316
        r = 2.5 + (i % 3)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 255, 255, 210))
    d.ellipse(box(176, 128, 222, 174), fill=(250, 240, 205, 255))  # moon
    d.ellipse(box(162, 120, 206, 164), fill=(30, 52, 78, 255))
    # floor
    for i in range(9):
        y0 = 700 + i * 40
        d.rectangle(box(0, y0, 1024, y0 + 40), fill=lerp(FLOOR_A, FLOOR_B, i / 8) + (255,))
        d.line([(0, sc(y0)), (W, sc(y0))], fill=(70, 44, 26, 160), width=int(sc(3)))
    for i, x in enumerate(range(-200, 1200, 170)):
        d.line([(sc(x), sc(700)), (sc(x - 130), sc(1024))], fill=(70, 44, 26, 110),
               width=int(sc(3)))
    # pendant lamps with warm glow
    for cx in (330, 560, 800):
        soft_ellipse(img, cx, 168, 150, 120, WARM_GLOW, blur=42, alpha=90)
        d = ImageDraw.Draw(img, "RGBA")
        d.line([(sc(cx), 0), (sc(cx), sc(108))], fill=(40, 34, 30, 255), width=int(sc(5)))
        d.polygon([(sc(cx - 52), sc(162)), (sc(cx + 52), sc(162)), (sc(cx + 24), sc(104)),
                   (sc(cx - 24), sc(104))], fill=(196, 84, 52, 255), outline=(90, 44, 30, 255))
        d.ellipse(box(cx - 17, 150, cx + 17, 184), fill=(255, 226, 160, 255))
    # menu board (wordless chalk squiggles + cup doodle)
    d.rounded_rectangle(box(742, 84, 986, 268), radius=sc(16), fill=(44, 58, 60, 255),
                        outline=(212, 164, 102, 255), width=int(sc(8)))
    for i, wdt in enumerate((150, 110, 118, 92)):
        y = 122 + i * 36
        d.rounded_rectangle(box(772, y, 772 + wdt, y + 11), radius=sc(5),
                            fill=(240, 236, 220, 190))
    d.rounded_rectangle(box(918, 196, 958, 232), radius=sc(6), outline=(255, 214, 150, 255),
                        width=int(sc(5)))
    d.arc(box(950, 202, 978, 228), start=-70, end=80, fill=(255, 214, 150, 255), width=int(sc(5)))


def draw_counter(img):
    d = ImageDraw.Draw(img, "RGBA")
    # espresso machine silhouette behind counter
    d.rounded_rectangle(box(884, 356, 1012, 540), radius=sc(18), fill=(70, 78, 92, 255),
                        outline=(40, 46, 60, 255), width=int(sc(5)))
    d.rounded_rectangle(box(902, 378, 994, 428), radius=sc(10), fill=(150, 168, 190, 255))
    d.rectangle(box(928, 452, 968, 486), fill=(44, 50, 64, 255))
    d.ellipse(box(938, 496, 958, 516), fill=(240, 122, 32, 255))
    # counter body
    d.rectangle(box(690, 576, 1024, 948), fill=WOOD + (255,))
    for x in range(726, 1024, 74):
        d.line([(sc(x), sc(600)), (sc(x), sc(948))], fill=WOOD_DK + (255,), width=int(sc(5)))
    d.rectangle(box(690, 576, 1024, 616), fill=WOOD_DK + (255,))
    d.rounded_rectangle(box(664, 540, 1024, 590), radius=sc(14), fill=(238, 214, 178, 255),
                        outline=(120, 84, 50, 255), width=int(sc(5)))
    # pastry plate + stacked cups on the counter
    d.ellipse(box(918, 524, 1002, 548), fill=(238, 228, 210, 255), outline=(150, 116, 78, 255),
              width=int(sc(4)))
    d.ellipse(box(934, 500, 986, 532), fill=(222, 150, 80, 255), outline=(160, 104, 52, 255),
              width=int(sc(4)))
    d.ellipse(box(948, 488, 976, 512), fill=(244, 186, 110, 255))
    # a single spare cup waiting on the counter, clear of the offered cup
    d.polygon([(sc(758), sc(506)), (sc(796), sc(506)), (sc(790), sc(540)), (sc(764), sc(540))],
              fill=CREAM + (255,), outline=(150, 116, 78, 255))


def cup(d, cx, cy, w, h, body=(255, 250, 240), sleeve=(196, 96, 52)):
    """Takeaway cup centred at cx,cy."""
    d.polygon([(sc(cx - w / 2), sc(cy - h / 2)), (sc(cx + w / 2), sc(cy - h / 2)),
               (sc(cx + w * 0.36), sc(cy + h / 2)), (sc(cx - w * 0.36), sc(cy + h / 2))],
              fill=body + (255,), outline=(110, 80, 58, 255))
    d.polygon([(sc(cx - w * 0.45), sc(cy - h * 0.08)), (sc(cx + w * 0.45), sc(cy - h * 0.08)),
               (sc(cx + w * 0.40), sc(cy + h * 0.30)), (sc(cx - w * 0.40), sc(cy + h * 0.30))],
              fill=sleeve + (255,))
    d.rounded_rectangle(box(cx - w * 0.56, cy - h / 2 - h * 0.13, cx + w * 0.56, cy - h / 2 + 4),
                        radius=sc(6), fill=(96, 64, 44, 255))
    # little heart on the sleeve
    hx, hy, r = cx, cy + h * 0.10, w * 0.11
    d.ellipse(box(hx - r, hy - r * 0.8, hx, hy + r * 0.4), fill=(255, 240, 220, 255))
    d.ellipse(box(hx, hy - r * 0.8, hx + r, hy + r * 0.4), fill=(255, 240, 220, 255))
    d.polygon([(sc(hx - r * 0.92), sc(hy)), (sc(hx + r * 0.92), sc(hy)), (sc(hx), sc(hy + r * 1.25))],
              fill=(255, 240, 220, 255))


def steam_heart(img, cx, cy, scale=1.0):
    """Steam curls rising into a heart outline."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for off, alpha in ((-34, 150), (0, 210), (34, 150)):
        pts = []
        for i in range(41):
            t = i / 40
            x = cx + off * scale + math.sin(t * math.pi * 2.1 + off) * 13 * scale * (0.4 + t)
            y = cy - t * 92 * scale
            pts.append((x, y))
        thick_line(d, pts, (255, 255, 255, alpha), 9 * scale)
    # heart at the top of the steam
    hx, hy, r = cx, cy - 128 * scale, 30 * scale
    pts = []
    for i in range(81):
        t = i / 80 * 2 * math.pi
        x = hx + r * 1.05 * (16 * math.sin(t) ** 3) / 16
        y = hy - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t)
                      - math.cos(4 * t)) / 16
        pts.append((x, y))
    thick_line(d, pts + [pts[0]], (255, 255, 255, 235), 10 * scale)
    layer = layer.filter(ImageFilter.GaussianBlur(sc(2.2)))
    img.alpha_composite(layer)


def small_customer(img, cx, ground, h, coat, hat, skin, flip=False):
    """Tiny queue-mate holding a cup, looking up at the snowman."""
    d = ImageDraw.Draw(img, "RGBA")
    soft_ellipse(img, cx, ground + 6, h * 0.34, 12, (60, 36, 20), blur=8, alpha=110)
    d = ImageDraw.Draw(img, "RGBA")
    body_top = ground - h * 0.62
    d.rounded_rectangle(box(cx - h * 0.24, body_top, cx + h * 0.24, ground - h * 0.10),
                        radius=sc(h * 0.16), fill=coat + (255,), outline=OUTLINE + (255,),
                        width=int(sc(4)))
    # legs / boots
    for sgn in (-1, 1):
        d.rounded_rectangle(box(cx + sgn * h * 0.16 - h * 0.07, ground - h * 0.14,
                                cx + sgn * h * 0.16 + h * 0.07, ground),
                            radius=sc(6), fill=(52, 48, 60, 255))
    # head tilted up
    hy = body_top - h * 0.17
    d.ellipse(box(cx - h * 0.19, hy - h * 0.19, cx + h * 0.19, hy + h * 0.19),
              fill=skin + (255,), outline=OUTLINE + (255,), width=int(sc(4)))
    d.pieslice(box(cx - h * 0.21, hy - h * 0.26, cx + h * 0.21, hy + h * 0.10),
               start=180, end=360, fill=hat + (255,), outline=OUTLINE + (255,), width=int(sc(4)))
    d.ellipse(box(cx - h * 0.06, hy - h * 0.33, cx + h * 0.06, hy - h * 0.21), fill=CREAM + (255,))
    look = -1 if flip else 1
    for sgn in (-1, 1):
        ex = cx + sgn * h * 0.08 + look * h * 0.03
        d.ellipse(box(ex - 3.4, hy - h * 0.07, ex + 3.4, hy - h * 0.07 + 6.8), fill=COAL + (255,))
    d.arc(box(cx - h * 0.07, hy + h * 0.01, cx + h * 0.07, hy + h * 0.12), start=15, end=165,
          fill=COAL + (255,), width=int(sc(3.4)))
    for sgn in (-1, 1):
        d.ellipse(box(cx + sgn * h * 0.13 - 7, hy + h * 0.02, cx + sgn * h * 0.13 + 7,
                      hy + h * 0.02 + 11), fill=(244, 150, 140, 170))
    # arms cradling a cup
    cupx, cupy = cx + look * h * 0.10, body_top + h * 0.26
    thick_line(d, [(cx - h * 0.22, body_top + h * 0.12), (cupx - h * 0.10, cupy + h * 0.05)],
               coat + (255,), h * 0.11)
    thick_line(d, [(cx + h * 0.22, body_top + h * 0.12), (cupx + h * 0.10, cupy + h * 0.05)],
               coat + (255,), h * 0.11)
    cup(d, cupx, cupy, h * 0.30, h * 0.38)


def barista(img):
    d = ImageDraw.Draw(img, "RGBA")
    cx, head_y = 838, 392
    # torso + apron behind counter
    d.rounded_rectangle(box(cx - 72, 452, cx + 72, 580), radius=sc(30), fill=(64, 110, 104, 255),
                        outline=OUTLINE + (255,), width=int(sc(5)))
    d.rounded_rectangle(box(cx - 46, 478, cx + 46, 580), radius=sc(14), fill=(240, 228, 204, 255))
    d.rectangle(box(cx - 46, 478, cx + 46, 500), fill=(196, 96, 52, 255))
    # head, bun, cap
    d.ellipse(box(cx - 52, head_y - 56, cx + 52, head_y + 56), fill=(244, 196, 160, 255),
              outline=OUTLINE + (255,), width=int(sc(5)))
    d.ellipse(box(cx + 30, head_y - 88, cx + 78, head_y - 40), fill=(84, 52, 36, 255),
              outline=OUTLINE + (255,), width=int(sc(4)))
    d.pieslice(box(cx - 56, head_y - 72, cx + 56, head_y + 6), start=180, end=360,
               fill=(196, 84, 52, 255), outline=OUTLINE + (255,), width=int(sc(4)))
    d.rounded_rectangle(box(cx - 62, head_y - 34, cx + 30, head_y - 18), radius=sc(8),
                        fill=(160, 64, 40, 255))
    # warm expression, glancing at the snowman
    for sgn in (-1, 1):
        ex = cx + sgn * 20 - 8
        d.ellipse(box(ex - 5, head_y - 6, ex + 5, head_y + 8), fill=COAL + (255,))
        d.ellipse(box(ex - 2, head_y - 4, ex + 2, head_y), fill=(255, 255, 255, 255))
    d.arc(box(cx - 20, head_y + 8, cx + 16, head_y + 38), start=10, end=170,
          fill=(140, 70, 50, 255), width=int(sc(5)))
    for sgn in (-1, 1):
        d.ellipse(box(cx + sgn * 34 - 10, head_y + 12, cx + sgn * 34 + 10, head_y + 26),
                  fill=(244, 150, 140, 170))
    # extended arm offering the giant cup toward the snowman
    thick_line(d, [(cx - 58, 492), (730, 516), (682, 492)], (64, 110, 104, 255), 34)
    # other arm resting on counter
    thick_line(d, [(cx + 58, 492), (918, 540)], (64, 110, 104, 255), 34)
    d.ellipse(box(900, 522, 942, 562), fill=(244, 196, 160, 255), outline=OUTLINE + (255,),
              width=int(sc(4)))
    # the oversized steaming cup, hand gripping its sleeve
    cup(d, 636, 452, 118, 150)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(666, 468, 712, 514), fill=(244, 196, 160, 255), outline=OUTLINE + (255,),
              width=int(sc(4)))
    for i in range(3):
        d.arc(box(674, 474 + i * 12, 706, 492 + i * 12), start=300, end=80,
              fill=(190, 130, 96, 255), width=int(sc(3.4)))
    steam_heart(img, 636, 356, scale=1.0)


def snowman(img):
    d = ImageDraw.Draw(img, "RGBA")
    cx = 352
    # melt puddle + soft shadow first
    soft_ellipse(img, cx + 10, 952, 250, 42, (52, 34, 20), blur=14, alpha=130)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse(box(cx - 238, 912, cx + 262, 986), fill=(168, 205, 238, 235),
               outline=(120, 168, 216, 255), width=int(sc(4)))
    d.ellipse(box(cx - 170, 928, cx + 60, 962), fill=(214, 236, 252, 220))
    d.ellipse(box(cx + 110, 938, cx + 186, 954), fill=(255, 232, 196, 150))
    # queue floor dots leading from the door to the counter
    for qx, qy in ((92, 900), (196, 884), (560, 884), (640, 868)):
        d.ellipse(box(qx - 17, qy - 6, qx + 17, qy + 6), fill=(255, 214, 150, 120))
    # snowy footprints trailing in from the left
    for i, (fx, fy) in enumerate(((58, 962), (118, 938), (176, 966))):
        d.ellipse(box(fx - 26, fy - 10, fx + 26, fy + 10), fill=(226, 238, 250, 200))
    # three balls, leaning a touch toward the counter
    snowball(img, cx, 782, 208, squash=0.86)
    snowball(img, cx + 22, 548, 152, squash=0.92)
    snowball(img, cx + 48, 338, 112, squash=0.96)
    d = ImageDraw.Draw(img, "RGBA")
    hx, hy = cx + 48, 338
    # coal buttons
    for by in (512, 574, 636):
        bx = cx + 34 + (by - 512) * 0.05
        d.ellipse(box(bx - 13, by - 13, bx + 13, by + 13), fill=COAL + (255,))
        d.ellipse(box(bx - 5, by - 6, bx + 1, by), fill=(255, 255, 255, 220))
    # scarf: wrap + flowing tail
    tail = [(hx - 78, hy + 96), (hx - 168, hy + 150), (hx - 196, hy + 258),
            (hx - 128, hy + 282), (hx - 92, hy + 190), (hx - 52, hy + 128)]
    d.polygon([(sc(x), sc(y)) for x, y in tail], fill=SCARF + (255,), outline=SCARF_DK + (255,))
    for i in range(4):
        fx = hx - 188 + i * 20
        thick_line(d, [(fx, hy + 262), (fx - 4, hy + 296)], SCARF_DK + (255,), 7)
    d.rounded_rectangle(box(hx - 104, hy + 66, hx + 108, hy + 138), radius=sc(34),
                        fill=SCARF + (255,), outline=SCARF_DK + (255,), width=int(sc(5)))
    for i in range(5):
        x = hx - 76 + i * 40
        d.line([(sc(x), sc(hy + 74)), (sc(x - 8), sc(hy + 130))], fill=SCARF_DK + (200,),
               width=int(sc(6)))
    # carrot nose pointing hopefully at the cup
    d.polygon([(sc(hx + 38), sc(hy - 2)), (sc(hx + 158), sc(hy + 26)), (sc(hx + 34), sc(hy + 36))],
              fill=CARROT + (255,), outline=(176, 82, 24, 255))
    for t in (0.35, 0.55, 0.75):
        x = hx + 38 + 120 * t
        y = hy + 28 * t
        d.line([(sc(x), sc(y)), (sc(x - 6), sc(y + 15 - 9 * t))], fill=(176, 82, 24, 255),
               width=int(sc(4)))
    # sparkling eyes gazing right at the cup
    for ex, ey in ((hx - 32, hy - 32), (hx + 36, hy - 36)):
        d.ellipse(box(ex - 13, ey - 16, ex + 13, ey + 16), fill=COAL + (255,))
        d.ellipse(box(ex + 1, ey - 12, ex + 10, ey - 3), fill=(255, 255, 255, 255))
        d.ellipse(box(ex - 8, ey + 4, ex - 2, ey + 10), fill=(255, 255, 255, 230))
    # raised hopeful brows
    d.arc(box(hx - 58, hy - 74, hx - 18, hy - 40), start=200, end=330, fill=OUTLINE + (255,),
          width=int(sc(6)))
    d.arc(box(hx + 12, hy - 78, hx + 52, hy - 44), start=200, end=330, fill=OUTLINE + (255,),
          width=int(sc(6)))
    # small patient smile (clear of scarf and carrot) + rosy cheeks
    d.arc(box(hx - 34, hy + 22, hx + 30, hy + 72), start=20, end=150, fill=(90, 60, 70, 255),
          width=int(sc(7)))
    d.ellipse(box(hx - 88, hy + 22, hx - 48, hy + 48), fill=(248, 158, 148, 175))
    d.ellipse(box(hx + 52, hy + 44, hx + 86, hy + 66), fill=(248, 158, 148, 150))
    # one brave melt drip sliding down the cheek
    dx, dy = hx + 88, hy + 66
    d.polygon([(sc(dx), sc(dy - 26)), (sc(dx + 13), sc(dy + 12)), (sc(dx - 13), sc(dy + 12))],
              fill=(168, 208, 242, 255), outline=(120, 168, 216, 255))
    d.ellipse(box(dx - 13, dy, dx + 13, dy + 30), fill=(168, 208, 242, 255),
               outline=(120, 168, 216, 255))
    d.ellipse(box(dx - 6, dy + 6, dx, dy + 16), fill=(255, 255, 255, 235))
    # stick arms clasped politely in front, twig fingers interlaced
    brown = (96, 64, 40, 255)
    thick_line(d, [(cx - 108, 520), (cx - 36, 612), (cx + 44, 652)], brown, 15)
    thick_line(d, [(cx + 158, 512), (cx + 128, 606), (cx + 66, 650)], brown, 15)
    for i in range(4):  # left twig fingers
        thick_line(d, [(cx + 44, 652), (cx + 78 + i * 4, 676 - i * 9)], brown, 7)
    for i in range(4):  # right twig fingers
        thick_line(d, [(cx + 66, 650), (cx + 38 + i * 5, 680 - i * 9)], brown, 7)


def main():
    img = vertical_gradient(WALL_TOP, WALL_BOT, 0, 700).convert("RGBA")
    draw_background(img)
    draw_counter(img)
    barista(img)
    # queue-mate ahead, already served, gazing up in awe
    small_customer(img, 606, 946, 196, (232, 164, 60), (196, 84, 52), (244, 196, 160), flip=True)
    snowman(img)
    # queue-mate behind, patiently waiting his turn
    small_customer(img, 104, 958, 176, (84, 130, 168), (64, 110, 104), (232, 178, 140))
    # gentle vignette to focus the centre
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -200, 1284, 1224), fill=(0, 0, 0, 0))
    vig = vig.filter(ImageFilter.GaussianBlur(sc(60)))
    dark = Image.new("RGBA", (W, H), (24, 26, 40, 70))
    img.alpha_composite(Image.composite(dark, Image.new("RGBA", (W, H), (0, 0, 0, 0)),
                                        vig.split()[3].point(lambda a: 255 - a)))
    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    out.save("artwork.png", optimize=True)
    out.resize((300, 300), Image.LANCZOS).save("preview-300.png")
    print("wrote artwork.png + preview-300.png")


if __name__ == "__main__":
    main()
