#!/usr/bin/env python3
"""
Stay (aaronaevum fork) — app icon generator.

Design: "staying in place"
  - Full-bleed deep-indigo/navy gradient background (iOS applies its own
    rounded-corner mask, so the artwork itself is a full square, no alpha).
  - A bold white location pin (the universal "you are here / stay here"
    mark) centred in the frame.
  - Inside the pin's head, a deep-indigo disc carrying a bold white "S" —
    the only letterform in the icon.
  - A soft elliptical "ground shadow" under the pin tip reinforces the
    idea of something set down and staying put.

Original artwork for this fork; not derived from upstream's Material/icon.png.
Reproduce:  python3 IconSource/make_icon.py
Outputs:    IconSource/icon-1024.png  (master, RGB, no alpha)
            every PNG in Stay/Assets.xcassets/AppIcon.appiconset/
            listed in that folder's Contents.json
"""
import json
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 4                      # supersample factor for smooth edges
SIZE = 1024                 # master size
W = SIZE * SS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONSET = os.path.join(ROOT, "Stay", "Assets.xcassets", "AppIcon.appiconset")
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# Palette
TOP = (38, 42, 110)         # indigo
BOTTOM = (9, 11, 43)        # near-black navy
PIN = (255, 255, 255)       # white pin
DISC = (24, 27, 82)         # indigo disc inside the pin head
ACCENT = (94, 199, 255)     # small sky accent dot under the tip


def gradient(size, top, bottom):
    base = Image.new("RGB", (1, size))
    for y in range(size):
        t = y / (size - 1)
        base.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t)
                                    for i in range(3)))
    return base.resize((size, size))


def draw_master():
    img = gradient(W, TOP, BOTTOM).convert("RGBA")
    d = ImageDraw.Draw(img)

    cx = W // 2
    head_cy = int(W * 0.44)          # centre of the pin head
    head_r = int(W * 0.295)          # pin head radius
    tip_y = int(W * 0.845)           # pin tip

    # Ground shadow (drawn first, blurred, under the tip)
    shadow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse([cx - int(W * 0.21), tip_y - int(W * 0.015),
                cx + int(W * 0.21), tip_y + int(W * 0.055)],
               fill=(0, 0, 0, 110))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(W * 0.012)))
    d = ImageDraw.Draw(img)

    # Pin body: circle head + tapering point. The point is a polygon whose
    # sides are tangent-ish to the head circle, giving the classic pin shape.
    d.polygon([(cx - int(head_r * 0.72), head_cy + int(head_r * 0.62)),
               (cx + int(head_r * 0.72), head_cy + int(head_r * 0.62)),
               (cx, tip_y)], fill=PIN + (255,))
    d.ellipse([cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r],
              fill=PIN + (255,))

    # Indigo disc inside the head
    disc_r = int(head_r * 0.66)
    d.ellipse([cx - disc_r, head_cy - disc_r, cx + disc_r, head_cy + disc_r],
              fill=DISC + (255,))

    # Bold white "S" centred in the disc
    font = ImageFont.truetype(FONT_PATH, int(disc_r * 1.28))
    bbox = d.textbbox((0, 0), "S", font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text((cx - tw / 2 - bbox[0], head_cy - th / 2 - bbox[1]),
           "S", font=font, fill=(255, 255, 255, 255))

    # Small accent dot on the ground line, below the tip: the "stayed" mark
    ar = int(W * 0.020)
    ay = tip_y + int(W * 0.038)
    d.ellipse([cx - ar, ay - ar, cx + ar, ay + ar], fill=ACCENT + (255,))

    return img.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)


def main():
    master = draw_master()
    master_path = os.path.join(ROOT, "IconSource", "icon-1024.png")
    master.save(master_path)
    print("master:", master_path, master.size, master.mode)

    with open(os.path.join(ICONSET, "Contents.json")) as f:
        contents = json.load(f)
    sizes = sorted({int(img["expected-size"]) for img in contents["images"]})
    for s in sizes:
        out = master.resize((s, s), Image.LANCZOS) if s != SIZE else master
        path = os.path.join(ICONSET, f"{s}.png")
        out.save(path)
        print("iconset:", path, out.size, out.mode)


if __name__ == "__main__":
    main()
