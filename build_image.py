#!/usr/bin/env python3
"""Build-time renderer for news-image-20261127 (NOT called by main.py).

Renders one 1024x1024 newspaper page: masthead, headline strip, region
chips, fields bar, big-stat bar, 3 photorealistic leads, 10 illustrated
stories, a Natural Earth map with numbered pins, the numbered story list,
a date-check bar, sources and a UTC timeline. Writes entry.png.
"""
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stories as S

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

NAVY = (15, 42, 77)
RED = (178, 34, 34)
DARK = (20, 20, 20)
GREY = (90, 90, 90)
LIGHT_GREY = (220, 220, 220)
PAPER = (255, 253, 247)
OCEAN = (207, 227, 242)
LAND = (232, 220, 192)
LAND_EDGE = (180, 168, 140)

REGION_COLORS = {
    "N. AMERICA": (192, 57, 43),
    "LATIN AMERICA": (125, 60, 152),
    "EUROPE": (36, 113, 163),
    "MIDDLE EAST": (146, 43, 33),
    "N. AFRICA": (20, 143, 119),
    "SUB-SAHARAN AFRICA": (34, 153, 84),
    "SOUTH ASIA": (211, 84, 0),
    "EAST & SE ASIA": (17, 122, 101),
    "OCEANIA": (46, 134, 193),
    "GLOBAL": (93, 109, 126),
}


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, fnt, width, max_lines=3, min_size=8):
    """Wrap text; if too many lines, shrink font until it fits."""
    size = fnt.size
    while size > min_size:
        lines = wrap(draw, text, fnt, width)
        if len(lines) <= max_lines:
            return lines, fnt
        size -= 1
        fnt = ImageFont.truetype(fnt.path, size)
    return wrap(draw, text, fnt, width), fnt


def trunc(draw, text, fnt, width):
    """Truncate text with an ellipsis to fit a pixel width."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + "\u2026", font=fnt) > width:
        text = text[:-1]
    return text + "\u2026"


def load_cover(path, tw, th):
    """Load an image and centre-crop it to the target aspect."""
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    scale = max(tw / sw, th / sh)
    im = im.resize((int(sw * scale + 0.5), int(sh * scale + 0.5)), Image.LANCZOS)
    x = (im.width - tw) // 2
    y = (im.height - th) // 2
    return im.crop((x, y, x + tw, y + th))


def draw_map(draw, box):
    """Draw Natural Earth land on an equirectangular map with pins."""
    x0, y0, x1, y1 = box
    with open(os.path.join(HERE, "map_data", "ne_110m_land.geojson")) as fh:
        geo = json.load(fh)
    lon0, lon1, lat0, lat1 = -180.0, 180.0, -58.0, 84.0

    def proj(lon, lat):
        x = x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0)
        y = y0 + (lat1 - lat) / (lat1 - lat0) * (y1 - y0)
        return (x, y)

    draw.rectangle(box, fill=OCEAN)
    for feat in geo["features"]:
        geom = feat["geometry"]
        polys = []
        if geom["type"] == "Polygon":
            polys = [geom["coordinates"]]
        elif geom["type"] == "MultiPolygon":
            polys = geom["coordinates"]
        for poly in polys:
            for ring in poly:
                pts = [proj(lon, lat) for lon, lat in ring]
                if len(pts) >= 3:
                    draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # graticule
    for lon in range(-150, 181, 30):
        x = x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0)
        draw.line([(x, y0), (x, y1)], fill=(190, 210, 225), width=1)
    for lat in range(-30, 85, 30):
        y = y0 + (lat1 - lat) / (lat1 - lat0) * (y1 - y0)
        draw.line([(x0, y), (x1, y)], fill=(190, 210, 225), width=1)
    draw.rectangle(box, outline=(120, 120, 120), width=1)
    # pins
    f_pin = font(SANS_B, 8)
    for n, label, lon, lat in S.PINS:
        px, py = proj(lon, lat)
        r = 7
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                     outline=(255, 255, 255), width=1)
        tw = draw.textlength(str(n), font=f_pin)
        draw.text((px - tw / 2, py - 6), str(n), font=f_pin,
                  fill=(255, 255, 255))
    return proj


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- top bar ----
    d.rectangle([0, 0, W, 22], fill=NAVY)
    f_top = font(SANS_B, 12)
    d.text((8, 4), "THE WORLD IN ONE DAY", font=f_top, fill=(255, 215, 0))
    right = ("50 STORIES \u2022 10 REGIONS \u2022 17 FIELDS \u2022 ALL FIRST "
             "REPORTED ON FRIDAY 27 NOVEMBER 2026")
    f_top_r = font(SANS_B, 11)
    while d.textlength(right, font=f_top_r) > W - 200:
        f_top_r = font(SANS_B, f_top_r.size - 1)
    d.text((W - 8 - d.textlength(right, font=f_top_r), 5), right,
           font=f_top_r, fill=(255, 255, 255))

    # ---- masthead ----
    f_mast = font(SERIF_B, 54)
    mast = "Friday 27 November 2026"
    while d.textlength(mast, font=f_mast) > W - 16:
        f_mast = font(SERIF_B, f_mast.size - 1)
    d.text(((W - d.textlength(mast, font=f_mast)) / 2, 24), mast,
           font=f_mast, fill=DARK)

    # ---- red headline strip ----
    d.rectangle([0, 88, W, 110], fill=RED)
    strip = ("Hormuz tanker blast  \u00b7  NZ coalition one seat short  "
             "\u00b7  EU summit fails on budget and Ukraine loan")
    f_strip = font(SANS_B, 16)
    while d.textlength(strip, font=f_strip) > W - 16:
        f_strip = font(SANS_B, f_strip.size - 1)
    d.text(((W - d.textlength(strip, font=f_strip)) / 2, 91), strip,
           font=f_strip, fill=(255, 255, 255))

    # ---- region chips ----
    y = 116
    chips = []
    f_chip = font(SANS_B, 11)
    total = 0
    for name, count in S.REGION_COUNTS:
        label = f"{name} {count}"
        wch = d.textlength(label, font=f_chip) + 14
        chips.append((label, wch, REGION_COLORS[name]))
        total += wch
    gap = (W - 16 - total) / (len(chips) - 1)
    x = 8
    for label, wch, color in chips:
        d.rounded_rectangle([x, y, x + wch, y + 18], radius=4, fill=color)
        d.text((x + 7, y + 3), label, font=f_chip, fill=(255, 255, 255))
        x += wch + gap

    # ---- fields bar ----
    y = 140
    fields = "  \u00b7  ".join(f"{n} {c}" for n, c in S.FIELD_COUNTS)
    f_fields = font(SANS, 11)
    f_fields_b = font(SANS_B, 11)
    prefix = "17 FIELDS  "
    while (d.textlength(prefix, font=f_fields_b)
           + d.textlength(fields, font=f_fields)) > W - 16:
        f_fields = font(SANS, f_fields.size - 1)
        f_fields_b = font(SANS_B, f_fields_b.size - 1)
    d.text((8, y), prefix, font=f_fields_b, fill=DARK)
    d.text((8 + d.textlength(prefix, font=f_fields_b), y), fields,
           font=f_fields, fill=DARK)
    d.line([(8, y + 19), (W - 8, y + 19)], fill=LIGHT_GREY, width=1)

    # ---- big-stat bar ----
    y = 164
    cell_w = (W - 16) / 5
    stat_colors = [(178, 34, 34), (36, 113, 163), (17, 122, 101),
                   (34, 153, 84), (125, 60, 152)]
    f_stat = font(SANS_B, 30)
    f_stat_c = font(SANS, 10)
    for i, (num, cap) in enumerate(S.BIG_STATS):
        cx = 8 + i * cell_w
        d.text((cx + (cell_w - d.textlength(num, font=f_stat)) / 2, y),
               num, font=f_stat, fill=stat_colors[i])
        lines = wrap(d, cap, f_stat_c, cell_w - 12)
        ly = y + 34
        for line in lines[:2]:
            d.text((cx + (cell_w - d.textlength(line, font=f_stat_c)) / 2, ly),
                   line, font=f_stat_c, fill=GREY)
            ly += 11
        if i < 4:
            d.line([(cx + cell_w, y + 2), (cx + cell_w, y + 52)],
                   fill=LIGHT_GREY, width=1)

    # ---- leads ----
    y0 = 214
    col_w, gap = 326, 8
    f_kick = font(SANS_B, 11)
    f_head = font(SANS_B, 17)
    f_sum = font(SANS, 11)
    f_why = font(SANS, 10)
    for i, lead in enumerate(S.LEADS):
        n, region, field, place, headline, summary, badge, why = lead
        x = 8 + i * (col_w + gap)
        photo = load_cover(os.path.join(HERE, S.LEAD_IMAGES[n]), col_w, 148)
        img.paste(photo, (int(x), y0))
        # number badge
        r = 12
        d.ellipse([x + 4, y0 + 4, x + 4 + 2 * r, y0 + 4 + 2 * r], fill=RED,
                  outline=(255, 255, 255), width=2)
        f_num = font(SANS_B, 14)
        tw = d.textlength(str(n), font=f_num)
        d.text((x + 4 + r - tw / 2, y0 + 4 + 5), str(n), font=f_num,
               fill=(255, 255, 255))
        # photo credit strip
        f_cap = font(SANS_B, 8)
        cap = "PHOTO: AI ILLUSTRATION"
        cw = d.textlength(cap, font=f_cap) + 8
        d.rectangle([x + col_w - cw, y0 + 148 - 14, x + col_w, y0 + 148],
                    fill=(0, 0, 0))
        d.text((x + col_w - cw + 4, y0 + 148 - 12), cap, font=f_cap,
               fill=(255, 255, 255))
        ly = y0 + 154
        kicker = f"{place} \u00b7 {field.upper()}"
        d.text((x, ly), kicker, font=f_kick, fill=RED)
        bw = d.textlength(badge, font=f_cap) + 8
        d.rectangle([x + col_w - bw, ly, x + col_w, ly + 13],
                    outline=(120, 120, 120), width=1)
        d.text((x + col_w - bw + 4, ly + 2), badge, font=f_cap, fill=DARK)
        ly += 16
        hlines, _ = fit_text(d, headline, f_head, col_w, max_lines=2)
        for line in hlines:
            d.text((x, ly), line, font=f_head, fill=DARK)
            ly += 19
        slines = wrap(d, summary, f_sum, col_w)
        for line in slines[:3]:
            d.text((x, ly), line, font=f_sum, fill=(40, 40, 40))
            ly += 13
        wlines = wrap(d, why, f_why, col_w)
        for line in wlines[:1]:
            d.text((x, ly + 2), line, font=f_why, fill=GREY)
            ly += 12

    # ---- small illustrated stories, 2 rows x 5 ----
    f_kick_s = font(SANS_B, 10)
    f_head_s = font(SANS_B, 13)
    f_sum_s = font(SANS, 10)
    small_w = 198
    small_gap = (W - 16 - 5 * small_w) / 4
    for row in range(2):
        y0 = 455 + row * 130
        for col in range(5):
            s = S.SMALL[row * 5 + col]
            n, region, field, place, headline, summary = s
            x = 8 + col * (small_w + small_gap)
            photo = load_cover(os.path.join(HERE, S.LEAD_IMAGES[n]),
                               small_w, 60)
            img.paste(photo, (int(x), y0))
            r = 10
            d.ellipse([x + 3, y0 + 3, x + 3 + 2 * r, y0 + 3 + 2 * r],
                      fill=RED, outline=(255, 255, 255), width=1)
            f_num = font(SANS_B, 11)
            tw = d.textlength(str(n), font=f_num)
            d.text((x + 3 + r - tw / 2, y0 + 3 + 4), str(n), font=f_num,
                   fill=(255, 255, 255))
            ly = y0 + 64
            d.text((x, ly), f"{place} \u00b7 {field.upper()}",
                   font=f_kick_s, fill=RED)
            ly += 13
            hlines, _ = fit_text(d, headline, f_head_s, small_w, max_lines=2)
            for line in hlines:
                d.text((x, ly), line, font=f_head_s, fill=DARK)
                ly += 14
            slines = wrap(d, summary, f_sum_s, small_w)
            for line in slines[:2]:
                d.text((x, ly), line, font=f_sum_s, fill=(40, 40, 40))
                ly += 11

    # ---- where it happened: map + numbered list ----
    y0 = 719
    f_sec = font(SANS_B, 13)
    d.text((8, y0), "WHERE IT HAPPENED", font=f_sec, fill=DARK)
    d.text((W - 8 - d.textlength("dots = story numbers", font=font(SANS, 10)),
            y0 + 2), "dots = story numbers", font=font(SANS, 10), fill=GREY)
    map_box = (8, y0 + 18, 330, 962)
    draw_map(d, map_box)
    f_leg = font(SANS, 8)
    legend = "N. America \u00b7 Latin Am. \u00b7 Europe \u00b7 Middle East \u00b7 N. Africa"
    d.text((14, 948), legend, font=f_leg, fill=(60, 60, 60))

    # numbered list, 3 columns
    f_list_h = font(SANS_B, 10)
    f_list_s = font(SANS, 8.5)
    list_x0 = 344
    list_w = (W - 8 - list_x0)
    col_w = (list_w - 2 * 10) / 3
    items = S.LISTED
    per_col = [13, 12, 12]
    idx = 0
    ly0 = y0 + 18
    row_h = 17
    for c in range(3):
        lx = list_x0 + c * (col_w + 10)
        for r in range(per_col[c]):
            n, region, field, headline, summary = items[idx]
            idx += 1
            ly = ly0 + r * row_h
            head = trunc(d, f"{n}. {headline}", f_list_h, col_w)
            d.text((lx, ly), head, font=f_list_h, fill=DARK)
            summ = trunc(d, summary, f_list_s, col_w)
            d.text((lx, ly + 9), summ, font=f_list_s, fill=(60, 60, 60))

    # ---- date-check bar ----
    y = 966
    d.rectangle([0, y, W, y + 20], fill=RED)
    f_dc = font(SANS_B, 12)
    dc = ("DATE CHECK   Every story above happened or was first reported "
          "on Friday 27 November 2026.")
    while d.textlength(dc, font=f_dc) > W - 16:
        f_dc = font(SANS_B, f_dc.size - 1)
    d.text(((W - d.textlength(dc, font=f_dc)) / 2, y + 4), dc,
           font=f_dc, fill=(255, 255, 255))

    # ---- sources + legend + timeline ----
    y = 990
    f_foot = font(SANS, 9)
    src = f"Sources: {S.SOURCES}"
    d.text((8, y), src, font=f_foot, fill=GREY)
    leg = "OFFICIAL = confirmed by officials   REPORTED = reported by news agencies   CLAIM = unverified claim"
    d.text((8, y + 10), leg, font=f_foot, fill=GREY)
    tl = "UTC timeline:  " + "  \u00b7  ".join(f"{t} {e}" for t, e in S.TIMELINE)
    f_tl = font(SANS, 8)
    while d.textlength(tl, font=f_tl) > W - 16:
        f_tl = font(SANS, f_tl.size - 1)
    d.text((8, y + 20), tl, font=f_tl, fill=(60, 60, 60))

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out} {size} bytes ({size/1024:.0f} KiB)")
    assert img.size == (1024, 1024)
    assert size <= 1048576, "entry.png exceeds 1 MiB"


if __name__ == "__main__":
    main()
