"""Fabric print textures for the 3D product renders."""
import math, random
from PIL import Image, ImageDraw, ImageFilter

S = 2048
def save(im, name):
    im.resize((1024, 1024), Image.LANCZOS).save(f"/home/claude/render/tex/{name}.png")

def floral(name, bg, c1, c2, c3, step=170, seed=1):
    rnd = random.Random(seed)
    im = Image.new("RGB", (S, S), bg); d = ImageDraw.Draw(im)
    for gy in range(-1, S // step + 2):
        for gx in range(-1, S // step + 2):
            cx = gx * step + (step // 2 if gy % 2 else 0); cy = gy * step
            r = step * 0.28
            for k in range(6):
                a = k * math.pi / 3 + rnd.random() * 0.2
                px, py = cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75
                d.ellipse([px - r * .45, py - r * .45, px + r * .45, py + r * .45], fill=c1)
            d.ellipse([cx - r * .35, cy - r * .35, cx + r * .35, cy + r * .35], fill=c2)
            d.ellipse([cx - r * .12, cy - r * .12, cx + r * .12, cy + r * .12], fill=c3)
            # leaves
            for k in range(2):
                a = rnd.random() * math.tau
                lx, ly = cx + math.cos(a) * step * .5, cy + math.sin(a) * step * .5
                d.ellipse([lx - 26, ly - 10, lx + 26, ly + 10], fill=c3)
    save(im, name)

def paisley(name, bg, c1, c2, step=220):
    im = Image.new("RGB", (S, S), bg); d = ImageDraw.Draw(im)
    for gy in range(-1, S // step + 2):
        for gx in range(-1, S // step + 2):
            cx = gx * step + (step // 2 if gy % 2 else 0); cy = gy * step
            pts = []
            for i in range(60):
                t = i / 59 * math.tau
                r = 60 * (1 + 0.6 * math.cos(t))
                pts.append((cx + r * math.cos(t) * 0.8, cy + r * math.sin(t) * 0.55 - 20 * math.sin(2 * t)))
            d.polygon(pts, fill=c1)
            d.line(pts + [pts[0]], fill=c2, width=8)
            for k in range(5):
                d.ellipse([cx + 10 + k * 12 - 6, cy - 6, cx + 10 + k * 12 + 6, cy + 6], fill=c2)
    save(im, name)

def stripes_emb(name, bg, c1, c2):
    im = Image.new("RGB", (S, S), bg); d = ImageDraw.Draw(im)
    for x in range(0, S, 128):
        d.rectangle([x, 0, x + 40, S], fill=c1)
        for y in range(0, S, 48):
            d.ellipse([x + 70, y, x + 98, y + 28], outline=c2, width=5)
    save(im, name)

def chikan(name, bg, c1, step=150):
    im = Image.new("RGB", (S, S), bg); d = ImageDraw.Draw(im)
    for gy in range(-1, S // step + 2):
        for gx in range(-1, S // step + 2):
            cx = gx * step + (step // 2 if gy % 2 else 0); cy = gy * step
            for k in range(8):
                a = k * math.pi / 4
                d.line([cx, cy, cx + math.cos(a) * 40, cy + math.sin(a) * 40], fill=c1, width=6)
                d.ellipse([cx + math.cos(a) * 48 - 8, cy + math.sin(a) * 48 - 8, cx + math.cos(a) * 48 + 8, cy + math.sin(a) * 48 + 8], outline=c1, width=4)
    save(im, name)

def plain_weave(name, bg):
    im = Image.new("RGB", (S, S), bg)
    noise = Image.effect_noise((S, S), 18).convert("L")
    im = Image.blend(im, Image.merge("RGB", [noise] * 3), 0.06)
    save(im, name)

floral("floral_rose", "#F3D9DC", "#C2185B", "#F48FB1", "#2E7D32", seed=1)
floral("floral_mint", "#DCEFE7", "#00897B", "#FFE082", "#5D4037", step=150, seed=2)
floral("floral_navy", "#1B2A4A", "#E8C07A", "#F5F0E6", "#8C2F39", step=190, seed=3)
paisley("paisley_mustard", "#F2C14E", "#8C2F39", "#3B1F1F")
paisley("paisley_teal", "#0F5257", "#E7C873", "#F4EDE1")
stripes_emb("stripe_lilac", "#E4D7F2", "#7E57C2", "#FFFFFF")
chikan("chikan_white", "#F7F3EA", "#D9CBB0")
chikan("chikan_peach", "#F8D7C4", "#FFFFFF")
plain_weave("plain_maroon", "#7A1F2B")
plain_weave("plain_sage", "#9CAF88")
plain_weave("plain_cream", "#EFE6D6")
plain_weave("plain_black", "#1E1E1E")
print("ok")
