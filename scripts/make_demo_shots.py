"""Make the DEMO screenshots used until the Content Agent captures real ones (Phase 4).

The pages are invented look-alike storefronts (no real logos or photos), drawn from
scripts/demo_shots/storefront.html. For each similarity pair the script then computes, for real:
  - the 64-bit perceptual hash (pHash) of both screenshots and their Hamming distance,
  - a pixel difference heatmap,
  - a header (logo area) crop of both pages.
Output: frontend/static/img/demo/*.jpg and data/demo/shots.json.
Run (developer machine only, needs playwright, imagehash, Pillow, jinja2):
    python scripts/make_demo_shots.py
"""
import asyncio
import json
from pathlib import Path

import imagehash
from jinja2 import Environment, FileSystemLoader
from PIL import Image, ImageChops, ImageOps
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "frontend" / "static" / "img" / "demo"
DATA = ROOT / "data" / "demo"
W, H = 1280, 900
PROD = Path(__file__).resolve().parent / "demo_shots" / "products"   # 3D product renders (scripts/render_products.py)


def pimg(name):
    """file:// address of a product render."""
    return (PROD / f"{name}.jpg").as_uri()


ITEMS = {"fold_rose": "3-Piece Embroidered Lawn", "fold_mint": "Printed Lawn 2-Piece", "fold_navy": "Khaddar Suit 3-Piece",
         "fold_mustard": "Paisley Cambric 3-Piece", "fold_teal": "Jacquard Suit 2-Piece", "fold_lilac": "Chikankari Lawn 3-Piece",
         "jhumka": "Gold-plated Jhumkas", "necklace": "Pearl & Emerald Necklace", "bangles": "Bangle Set (6)", "ring": "Emerald Ring"}

BASE = dict(body_font="Inter", bg="#FFFFFF", ink="#1d1d1d", muted="#8a8a8a", head_bg="#FFFFFF", nav_color="#333",
            card_bg="#FFFFFF", photo_bg="#F3EFE9", price_color="#1d1d1d", cols=5, layout="shop", logo_sub="",
            logo_spacing=".2em", logo_weight=600, hero_weight=500, claim=None, burst=None, timer=False,
            whatsapp=False, cta="SHOP NOW", section="New Arrivals")
OFFICIAL_STRIP = "🚚 Cash on Delivery &nbsp;·&nbsp; 💳 Cards & bank transfer &nbsp;·&nbsp; ↩ Easy exchange within 14 days &nbsp;·&nbsp; 📍 Stores across Pakistan"
COPY_STRIP = "⚠ Advance payment ONLY via JazzCash / EasyPaisa &nbsp;·&nbsp; No Cash on Delivery &nbsp;·&nbsp; No return or exchange"
COPY_MARKS = {"m-promo": "Huge discount + countdown timer", "m-claim": "Claims to be the official store",
              "m-burst": "Very large discount banner", "m-pay": "Advance payment only, no COD, no returns",
              "m-wa": "Orders only on WhatsApp", "m-price": "Price far below the normal price"}


def products(names, cols, pats, official=True, imgs=None):
    """Product cards: official prices, or copy prices with a struck-out 'was' price."""
    out = []
    if imgs:
        names = [ITEMS[k] for k in imgs]
    for i, n in enumerate(names):
        c1, c2 = cols[i % len(cols)]
        full = 6490 + 1500 * (i % 5)
        if official:
            out.append(dict(name=n, c1=c1, c2=c2, pat=pats[i % len(pats)], price=f"PKR {full:,}", tag="NEW" if i < 2 else None,
                            img=pimg(imgs[i]) if imgs else None))
        else:
            out.append(dict(name=n, c1=c1, c2=c2, pat=pats[i % len(pats)], price=f"Rs {1999 + 200 * (i % 4):,}",
                            was=f"Rs {full:,}", tag="-70%", img=pimg(imgs[i]) if imgs else None))
    return out


def brand_pair(off_domain, copy_domain, logo, font, head, accent, ink_cols, hero_cols, names, nav, hero, section,
               imgs=None, hero_img="hero_flip", shade="rgba(28,24,20,.88)"):
    """An official storefront and a look-alike copy of it."""
    pats = ["floral", "paisley", "dots", "stripes", "check"]
    off = dict(BASE, logo=logo, logo_font=font, head_bg=head["bg"], nav_color=head["fg"], logo_color=head["logo"],
               promo=f"FREE DELIVERY ON ORDERS ABOVE PKR 4,999", promo_bg=accent, promo_fg="#fff",
               hero_bg=hero_cols["bg"], hero_fg=hero_cols["fg"], hero_title=hero[0], hero_text=hero[1],
               cta_bg=accent, cta_fg="#fff", strip=OFFICIAL_STRIP, strip_bg="#F6F3EE", strip_fg="#555",
               hero_garments=hero_cols["g"], products=products(names, ink_cols, pats, imgs=imgs), nav=nav, section=section,
               hero_img=pimg(hero_img), hero_shade=shade)
    cp = dict(off, risky=True, promo="MEGA SALE · UP TO 70% OFF · TODAY ONLY", promo_bg="#E11D48", timer=True, claim="OFFICIAL STORE",
              burst="70%", whatsapp=True, strip=COPY_STRIP, strip_bg="#FFF4E5", strip_fg="#9A3412",
              products=products(names, ink_cols, pats, official=False, imgs=imgs), section="Sale · Limited stock",
              price_color="#E11D48", hero_title=hero[0].replace("New", "Sale"), cta="BUY NOW")
    return {off_domain: off, copy_domain: cp}


SITES = {}
SITES.update(brand_pair("sapphireonline.pk", "pksapphire.online", "SAPPHIRE", "Cardo",
    {"bg": "#1C1C1C", "fg": "#E8DCC4", "logo": "#C9A46A"}, "#C9A46A",
    [("#E9D8C4", "#8B5E3C"), ("#C7D7E8", "#2B4C7E"), ("#F2C6C2", "#A23B4B"), ("#D8E2C8", "#4D6B33"), ("#EADFF2", "#6A4C93")],
    {"bg": "linear-gradient(100deg,#2A2420,#5A4632)", "fg": "#F5EBDD", "g": [("#E9D8C4", "#8B5E3C", "floral"), ("#C9A46A", "#3A2A18", "paisley")]},
    ["3-Piece Embroidered Lawn", "Printed Khaddar Suit", "2-Piece Cambric", "Jacquard Shirt", "Velvet Shawl"],
    ["Woman", "Man", "Unstitched", "Kids", "Home"], ("Winter Collection '26", "Unstitched 3-piece suits in khaddar and karandi."), "New Arrivals",
    imgs=["fold_rose", "jhumka", "fold_navy", "necklace", "fold_mustard"]))
SITES.update(brand_pair("khaadi.com", "khaadisales.myshopify.com", "khaadi", "Montserrat",
    {"bg": "#FFFFFF", "fg": "#2B2B2B", "logo": "#2B2B2B"}, "#E2572B",
    [("#F4C7A1", "#B5471B"), ("#BFD8D2", "#2F6E63"), ("#F7E3A3", "#9C6B00"), ("#D9C2E9", "#5B2C83"), ("#F3B6B6", "#8E2430")],
    {"bg": "linear-gradient(100deg,#F6E7DA,#EBC9AE)", "fg": "#2B2B2B", "g": [("#F4C7A1", "#B5471B", "check"), ("#BFD8D2", "#2F6E63", "stripes")]},
    ["Khaddar Kurta", "Printed Lawn 2pc", "Embroidered Kurta", "Unstitched 3pc", "Shawl"],
    ["New In", "Ready to Wear", "Unstitched", "Accessories", "Sale"], ("New Winter Edit", "Handwoven khaddar, made in Pakistan."), "New In",
    imgs=["fold_mustard", "fold_teal", "bangles", "fold_mint", "jhumka"], shade="rgba(246,231,218,.93)"))
SITES.update(brand_pair("junaidjamshed.com", "junaidjamsheddirect.shop", "J.", "Crimson Text",
    {"bg": "#111111", "fg": "#EEE", "logo": "#D4A637"}, "#B8860B",
    [("#E5E0D6", "#5C4A2E"), ("#C9C9C9", "#2E2E2E"), ("#D2E1EA", "#244A63"), ("#EADCC8", "#7A4E1D"), ("#DCE7D3", "#3F5F2B")],
    {"bg": "linear-gradient(100deg,#151515,#3A2E1C)", "fg": "#F2E6CF", "g": [("#E5E0D6", "#5C4A2E", "plain"), ("#C9C9C9", "#2E2E2E", "stripes")]},
    ["Men's Kurta", "Women's Lawn 3pc", "Waistcoat", "Embroidered Shirt", "Fragrance Gift Set"],
    ["Men", "Women", "Kids", "Fragrances", "Makeup"], ("New Festive Collection", "Classic cuts for men, women and kids."), "New Arrivals",
    imgs=["fold_navy", "ring", "fold_lilac", "necklace", "fold_rose"], shade="rgba(17,17,17,.9)"))
SITES.update(brand_pair("nishatlinen.com", "nishatclothing.shop", "NISHAT", "Gelasio",
    {"bg": "#FFFFFF", "fg": "#202020", "logo": "#8C1D40"}, "#8C1D40",
    [("#F2D4DC", "#8C1D40"), ("#D6E4F0", "#1F4E79"), ("#F3E6C7", "#8A6417"), ("#DDEBDD", "#2E6B3A"), ("#E7DDF2", "#55307A")],
    {"bg": "linear-gradient(100deg,#F7EDEF,#E8C9D1)", "fg": "#3A1020", "g": [("#F2D4DC", "#8C1D40", "floral"), ("#D6E4F0", "#1F4E79", "dots")]},
    ["Unstitched Lawn 3pc", "Printed Cambric", "Embroidered Suit", "Bed Sheet Set", "Shawl"],
    ["Women", "Men", "Unstitched", "Home", "Freedom to Buy"], ("New Unstitched Collection", "Official clothing brand online in Pakistan."), "New Arrivals",
    imgs=["fold_lilac", "fold_rose", "jhumka", "fold_mint", "bangles"], shade="rgba(247,237,239,.93)"))
SITES["glowlawn-sale.shop"] = dict(BASE, risky=True, logo="GlowLawn", logo_font="Lora", logo_color="#BE185D", head_bg="#FFF", nav_color="#444",
    promo="FLASH SALE · LAWN 3PC ONLY RS 1,499 · TODAY", promo_bg="#E11D48", promo_fg="#fff", timer=True, claim=None, burst="75%",
    whatsapp=True, hero_bg="linear-gradient(100deg,#FCE7F3,#F9A8D4)", hero_fg="#500724", hero_title="Branded Lawn at Factory Price",
    hero_text="Copy of famous designer suits. Limited stock.", cta_bg="#BE185D", cta_fg="#fff", strip=COPY_STRIP,
    strip_bg="#FFF4E5", strip_fg="#9A3412", hero_garments=[("#F9A8D4", "#9D174D", "floral"), ("#FDE68A", "#B45309", "dots")],
    products=products(["Designer Lawn 3pc", "Chiffon Dupatta Suit", "Printed Lawn", "Embroidered Lawn", "Kurti"],
                      [("#F9A8D4", "#9D174D"), ("#A7F3D0", "#065F46"), ("#FDE68A", "#B45309"), ("#C4B5FD", "#4C1D95"), ("#FCA5A5", "#991B1B")],
                      ["floral", "dots", "paisley", "stripes", "check"], official=False,
                      imgs=["fold_rose", "jhumka", "fold_mustard", "necklace", "fold_teal"]),
    hero_img=pimg("hero_flip"), hero_shade="rgba(252,231,243,.93)",
    nav=["Lawn", "Chiffon", "Kurti", "Sale"], section="Hot Deals", price_color="#E11D48")
SITES["newstylehub.pk"] = dict(BASE, logo="NewStyle Hub", logo_font="Inter", logo_color="#0F766E", logo_spacing=".02em", head_bg="#FFF",
    nav_color="#444", promo="NEW STOCK EVERY WEEK", promo_bg="#0F766E", promo_fg="#fff", hero_bg="linear-gradient(100deg,#ECFDF5,#A7F3D0)",
    hero_fg="#064E3B", hero_title="Everyday Kurtis", hero_text="Simple cotton kurtis for daily wear.", cta_bg="#0F766E", cta_fg="#fff",
    strip="Delivery 3–5 days", strip_bg="#F1F5F9", strip_fg="#475569", hero_garments=[("#A7F3D0", "#065F46", "stripes")],
    products=products(["Cotton Kurti", "Printed Kurti", "Linen Shirt", "Trouser", "Dupatta"],
                      [("#A7F3D0", "#065F46"), ("#BAE6FD", "#075985"), ("#FDE68A", "#92400E"), ("#E5E7EB", "#374151"), ("#FBCFE8", "#9D174D")],
                      ["stripes", "dots", "plain", "plain", "floral"], imgs=["fold_mint", "fold_lilac", "ring", "fold_teal", "bangles"]),
    nav=["Women", "Men", "Sale"], section="Latest")
SITES["daraz.pk"] = dict(BASE, layout="market", logo="daraz", logo_font="Montserrat", logo_color="#fff", logo_spacing="0",
    products=[dict(kind="garment", c1="#F9A8D4", c2="#BE185D", pat="floral", name="Lawn 3pc Suit", price="Rs. 2,450", img=pimg("fold_rose")),
              dict(kind="phone", c1="#111827", c2="#60A5FA", name="Smartphone 128GB", price="Rs. 32,999"),
              dict(kind="garment", c1="#BFDBFE", c2="#1E3A8A", pat="check", name="Men's Kurta", price="Rs. 1,899"),
              dict(kind="phone", c1="#E5E7EB", c2="#F59E0B", name="Power Bank", price="Rs. 2,199"),
              dict(kind="garment", c1="#FDE68A", c2="#B45309", pat="dots", name="Jhumka Earrings", price="Rs. 999", img=pimg("jhumka")),
              dict(kind="phone", c1="#374151", c2="#34D399", name="Smart Watch", price="Rs. 4,750")])

PAIRS = [("pksapphire.online", "sapphireonline.pk"), ("khaadisales.myshopify.com", "khaadi.com"),
         ("junaidjamsheddirect.shop", "junaidjamshed.com"), ("nishatclothing.shop", "nishatlinen.com"), ("daraz.pk", "khaadi.com")]


def fname(domain):
    """File name for a domain's screenshot."""
    return domain.replace(".", "_")


async def shoot():
    """Render every storefront and save a screenshot plus the boxes of risk evidence."""
    env = Environment(loader=FileSystemLoader(str(Path(__file__).parent / "demo_shots")))
    tpl = env.get_template("storefront.html")
    marks = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": W, "height": H})
        for domain, s in SITES.items():
            tmp = PROD.parent / "_page.html"
            tmp.write_text(tpl.render(s=s), encoding="utf-8")
            await pg.goto(tmp.as_uri(), wait_until="load")
            await pg.wait_for_timeout(150)
            png = OUT / f"{fname(domain)}.png"
            await pg.screenshot(path=str(png))
            boxes = []
            for el_id, label in COPY_MARKS.items():
                box = await pg.evaluate(f"(() => {{const e=document.getElementById('{el_id}'); if(!e) return null; const r=e.getBoundingClientRect(); return [r.x,r.y,r.width,r.height]}})()")
                if box and s.get("risky"):
                    boxes.append({"label": label, "x": round(100 * box[0] / W, 2), "y": round(100 * box[1] / H, 2),
                                  "w": round(100 * box[2] / W, 2), "h": round(100 * box[3] / H, 2)})
            marks[domain] = boxes
        await b.close()
    (PROD.parent / "_page.html").unlink(missing_ok=True)
    return marks


def finish(marks):
    """Convert to JPEG, compute pHash, heatmaps and logo crops; write shots.json."""
    out = {"_note": "Demo screenshots of invented look-alike storefronts (scripts/make_demo_shots.py). pHash, Hamming "
                    "distance and heatmaps are computed for real from these images.", "shots": {}, "pairs": {}}
    for domain in SITES:
        png = OUT / f"{fname(domain)}.png"
        im = Image.open(png).convert("RGB")
        im.save(OUT / f"{fname(domain)}.jpg", quality=80)
        im.resize((320, 225)).save(OUT / f"{fname(domain)}_t.jpg", quality=78)
        png.unlink()
        out["shots"][domain] = {"img": f"/static/img/demo/{fname(domain)}.jpg", "thumb": f"/static/img/demo/{fname(domain)}_t.jpg",
                                "marks": marks.get(domain, [])}
    for cand, off in PAIRS:
        a = Image.open(OUT / f"{fname(off)}.jpg").convert("RGB")
        b = Image.open(OUT / f"{fname(cand)}.jpg").convert("RGB")
        ha, hb = imagehash.phash(a), imagehash.phash(b)
        dist = int(ha - hb)
        diff = ImageOps.grayscale(ImageChops.difference(a, b)).point(lambda v: min(255, v * 3))
        base = ImageOps.grayscale(b).point(lambda v: v // 3).convert("RGB")
        red = Image.new("RGB", b.size, (255, 60, 80))
        heat = Image.composite(red, base, diff).resize((640, 450))
        key = fname(cand)
        heat.save(OUT / f"diff_{key}.jpg", quality=80)
        crop = (0, 0, 640, 112)
        a.crop(crop).save(OUT / f"logo_{fname(off)}.jpg", quality=85)
        b.crop(crop).save(OUT / f"logo_{key}.jpg", quality=85)
        changed = sum(1 for v in diff.tobytes() if v > 40) / (b.size[0] * b.size[1])
        out["pairs"][cand] = {"official": off, "hash_a": [int(x) for x in ha.hash.flatten()],
                              "hash_b": [int(x) for x in hb.hash.flatten()], "hamming": dist,
                              "visual": round(1 - dist / 64, 2), "changed_pct": round(100 * changed, 1),
                              "heatmap": f"/static/img/demo/diff_{key}.jpg",
                              "logo_a": f"/static/img/demo/logo_{fname(off)}.jpg", "logo_b": f"/static/img/demo/logo_{key}.jpg"}
    (DATA / "shots.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    res = finish(asyncio.run(shoot()))
    for c, p in res["pairs"].items():
        print(c, "hamming", p["hamming"], "visual", p["visual"], "changed", p["changed_pct"])
