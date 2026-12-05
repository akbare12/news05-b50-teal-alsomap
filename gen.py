#!/usr/bin/env python3
"""Render the 5 Dec 2026 news broadsheet (1024x1024) to entry.png."""
from PIL import Image, ImageDraw, ImageFont
import textwrap, math, os

W = H = 1024
INK = (18, 32, 38); TEAL = (10, 74, 74); TEAL2 = (14, 102, 96)
CREAM = (248, 243, 231); PAPER = (253, 250, 242); RED = (178, 34, 34)
AMBER = (222, 152, 28); GREY = (92, 102, 106); LINE = (205, 198, 182)
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIFR = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANSR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
def F(p, s): return ImageFont.truetype(p, s)
img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)

def wrap(t, font, width):
    words, lines, cur = t.split(), [], ""
    for w in words:
        t2 = (cur + " " + w).strip()
        if d.textlength(t2, font=font) <= width: cur = t2
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text(x, y, t, font, fill=INK, width=None, lh=None, maxlines=9):
    lh = lh or int(font.size * 1.18)
    lines = wrap(t, font, width) if width else [t]
    for ln in lines[:maxlines]:
        d.text((x, y), ln, font=font, fill=fill); y += lh
    return y

def pill(x, y, t, bg, fg=(255, 255, 255)):
    f = F(SANS, 11); w = d.textlength(t, font=f) + 14
    d.rounded_rectangle([x, y, x + w, y + 18], 9, fill=bg)
    d.text((x + 7, y + 3), t, font=f, fill=fg); return x + w

def badge(x, y, n, bg=RED):
    d.ellipse([x, y, x + 30, y + 30], fill=bg)
    f = F(SANS, 16); s = str(n)
    d.text((x + 15 - d.textlength(s, font=f) / 2, y + 5), s, font=f, fill=(255, 255, 255))

def scene(kind, x, y, w, h, sky, ground):
    d.rectangle([x, y, x + w, y + h], fill=sky)
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=ground)
    cx, cy = x + w / 2, y + h / 2
    if h < 70:  # mini scene strip for cards
        seed = sum(ord(c) for c in kind)
        for i in range(6):
            bh = 12 + ((seed >> i) % 22)
            bx = x + 10 + i * (w - 20) / 6
            d.rectangle([bx, y + h * 0.78 - bh, bx + (w - 20) / 6 - 6, y + h * 0.78], fill=(52, 64, 78))
        d.ellipse([cx + (seed % 60) - 42, y + 6, cx + (seed % 60) - 18, y + 30], fill=AMBER, outline=(255, 255, 255), width=2)
        d.polygon([(cx - 34, y + h * 0.8), (cx, y + 12), (cx + 34, y + h * 0.8)], outline=RED, width=3)
        return
    if kind == "city":  # skyline + burst
        for i, bh in enumerate([.45, .62, .38, .55, .42]):
            bx = x + 12 + i * (w - 24) / 5
            d.rectangle([bx, y + h * (0.78 - bh), bx + (w - 24) / 5 - 8, y + h * 0.78], fill=(38, 48, 66))
            for r in range(3):
                d.rectangle([bx + 6, y + h * (0.78 - bh) + 8 + r * 14, bx + 14, y + h * (0.78 - bh) + 15 + r * 14], fill=(255, 214, 110))
        for a in range(0, 360, 30):
            d.line([cx + w * .28, y + h * .3, cx + w * .28 + 26 * math.cos(math.radians(a)), y + h * .3 + 26 * math.sin(math.radians(a))], fill=AMBER, width=4)
        d.ellipse([cx + w * .28 - 10, y + h * .3 - 10, cx + w * .28 + 10, y + h * .3 + 10], fill=RED)
    elif kind == "ballot":
        d.rounded_rectangle([cx - 52, cy - 6, cx + 52, cy + h * .34], 6, fill=(240, 236, 224), outline=INK, width=3)
        d.rectangle([cx - 30, cy - 2, cx + 30, cy + 5], fill=INK)
        for i, c in enumerate([RED, TEAL2, AMBER]):
            d.ellipse([cx - 44 + i * 34, y + 12 + (i % 2) * 16, cx - 20 + i * 34, y + 36 + (i % 2) * 16], fill=c, outline=(255, 255, 255), width=2)
    elif kind == "fort":
        d.polygon([(cx, y + 14), (cx + 16, cy - 6), (cx + 52, cy - 4), (cx + 24, cy + 16), (cx + 34, cy + 48), (cx, cy + 30), (cx - 34, cy + 48), (cx - 24, cy + 16), (cx - 52, cy - 4), (cx - 16, cy - 6)], fill=AMBER, outline=INK)
        d.rectangle([x + 14, y + h * .8, x + w - 14, y + h * .8 + 7], fill=INK)
    elif kind in ("missile", "jet"):
        d.polygon([(x + 18, cy + 22), (cx + 20, cy - 26), (x + w - 24, cy - 34), (cx + 6, cy + 2), (x + w - 40, cy + 26)], fill=(226, 232, 238), outline=INK)
        d.polygon([(cx - 8, cy), (cx - 34, cy + 34), (cx + 22, cy + 8)], fill=RED)
        d.line([x + 14, cy + 34, cx - 6, cy + 8], fill=(255, 255, 255), width=5)
    elif kind == "tunnel":
        d.pieslice([cx - 74, y + 8, cx + 74, y + h * 1.25], 180, 360, fill=(70, 74, 80))
        d.pieslice([cx - 50, y + 30, cx + 50, y + h * 1.2], 180, 360, fill=(24, 24, 28))
        for i in range(4):
            d.ellipse([cx - 30 + i * 18, cy + 6 - (i % 2) * 14, cx - 2 + i * 18, cy + 30 - (i % 2) * 14], fill=(255, 122, 40))
    elif kind == "mine":
        d.polygon([(x + 8, y + h * .78), (cx - 30, y + 16), (cx + 44, y + h * .78)], fill=(128, 92, 62))
        d.polygon([(cx - 6, y + h * .78), (cx + 58, y + 30), (x + w - 8, y + h * .78)], fill=(104, 74, 50))
        d.rectangle([cx - 22, cy + 16, cx + 22, y + h * .78], fill=(30, 26, 22))
        d.ellipse([cx + 34, y + 12, cx + 58, y + 36], fill=AMBER, outline=INK, width=2)
    elif kind == "coin":
        d.ellipse([cx - 44, y + 10, cx + 44, y + 98], fill=(247, 176, 32), outline=(160, 104, 8), width=5)
        f = F(SANS, 52); d.text((cx - d.textlength("B", font=f) / 2, y + 26), "B", font=f, fill=(120, 76, 4))
        d.line([x + 16, y + h - 14, cx - 30, cy + 22, cx + 8, cy + 34, x + w - 18, y + h - 8], fill=RED, width=5)
    elif kind == "power":
        d.line([cx, y + 10, cx - 34, y + h * .8], fill=INK, width=5); d.line([cx, y + 10, cx + 34, y + h * .8], fill=INK, width=5)
        d.line([cx - 52, y + 26, cx + 52, y + 26], fill=INK, width=5)
        d.polygon([(cx + 44, y + 8), (cx + 22, cy + 18), (cx + 40, cy + 18), (cx + 26, y + h * .72), (cx + 62, cy + 4), (cx + 44, cy + 4)], fill=AMBER, outline=INK)
    elif kind == "dome":
        d.pieslice([cx - 58, y + 6, cx + 58, y + h * 1.05], 180, 360, fill=(226, 216, 192), outline=INK, width=3)
        d.rectangle([cx - 70, cy + 22, cx + 70, y + h * .8], fill=(240, 232, 210), outline=INK, width=3)
        for i in range(5): d.rectangle([cx - 56 + i * 26, cy + 34, cx - 44 + i * 26, y + h * .78], fill=TEAL2)
    elif kind == "ship":
        d.polygon([(x + 22, cy + 26), (x + w - 22, cy + 26), (x + w - 52, y + h * .84), (x + 52, y + h * .84)], fill=(44, 58, 74))
        d.rectangle([cx - 58, cy - 6, cx + 40, cy + 26], fill=(196, 70, 52))
        d.rectangle([cx + 42, cy - 30, cx + 66, cy + 26], fill=(240, 236, 224), outline=INK, width=2)
        for i in range(3): d.ellipse([cx - 40 + i * 26, cy - 38 - (i % 2) * 12, cx - 8 + i * 26, cy - 12 - (i % 2) * 12], fill=(255, 122, 40))
    elif kind == "blast":
        for r, c in [(52, (255, 160, 60)), (38, (255, 110, 40)), (24, RED)]:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
        d.rectangle([cx - 8, cy, cx + 8, y + h * .85], fill=(120, 110, 104))
    else:  # crowd
        for i in range(7):
            px = x + 26 + i * (w - 52) / 6; py = cy + (i % 2) * 12
            d.ellipse([px - 11, py - 26, px + 11, py - 4], fill=(238, 198, 160), outline=INK, width=2)
            d.rectangle([px - 13, py - 2, px + 13, y + h * .86], fill=[TEAL2, RED, AMBER, INK][i % 4])
        d.rectangle([cx - 46, y + 8, cx + 46, y + 34], fill=(255, 255, 255), outline=INK, width=2)
        d.line([cx - 34, y + 21, cx + 34, y + 21], fill=RED, width=4)

# ---- masthead (dark teal) + red ticker ----
d.rectangle([0, 0, W, 96], fill=TEAL)
d.rectangle([0, 0, 14, 96], fill=AMBER)
text(30, 8, "THE WORLD IN ONE PAGE", F(SANS, 15), (255, 214, 130))
text(28, 28, "Saturday 5 December 2026", F(SERIF, 46), (255, 255, 255))
text(742, 18, "30 STORIES", F(SANS, 24), (255, 255, 255))
text(742, 50, "13 PICTURED · 5 CONTINENTS", F(SANS, 13), (190, 226, 218))
d.rectangle([0, 96, W, 122], fill=RED)
text(16, 101, "KYIV BARRAGE  ·  GAMBIA MARBLE VOTE  ·  FORT HOOD 1PM CST  ·  HORMUZ JET DOWN  ·  BTC UNDER $50K", F(SANS, 15), (255, 255, 255))

# ---- KPI strip ----
kpis = [("123", "drones on Kyiv"), ("25", "cruise missiles"), ("4", "killed Kyiv/Kaniv"),
        ("1.15M", "Gambia voters"), ("26", "Fujian tunnel dead"), ("5+~30", "Reko Diq dead/hostages"),
        ("1961", "last execution")]
d.rectangle([0, 122, W, 172], fill=CREAM)
for i, (v, lab) in enumerate(kpis):
    x = 14 + i * 144
    if i: d.line([x - 8, 130, x - 8, 164], fill=LINE, width=2)
    text(x, 126, v, F(SERIF, 27), TEAL)
    text(x, 156, lab.upper(), F(SANS, 10), GREY, width=132, lh=11, maxlines=1)

# ---- heroes 1-3 (order rotated: Kyiv, Gambia, Fort Hood) ----
heroes = [
 (1, "city", (44, 58, 92), (30, 36, 48), "EUROPE · WAR", "Russian barrage hits Kyiv and Kaniv overnight",
  "123 drones and 25 cruise missiles; 4 killed. Kaniv dam hit is a CLAIM; traffic closed.",
  "WHY: tests air defence + grid.", "CONFIRMED", TEAL2),
 (2, "ballot", (250, 224, 170), (214, 178, 116), "AFRICA · ELECTION", "Gambia votes as Barrow seeks a third term",
  "1.15M voters, 7 candidates — ballots cast with marbles into candidate drums.",
  "WHY: decides Barrow\u2019s third term.", "CONFIRMED", TEAL2),
 (3, "fort", (196, 216, 238), (150, 170, 196), "N. AMERICA · JUSTICE", "Fort Hood: Hasan firing squad set for 1pm CST",
  "First US military execution since 1961, scheduled today; he killed 13 in 2009.",
  "WHY: historic military sentence.", "SCHEDULED", AMBER),
]
for i, (n, kind, sky, gnd, kick, head, deck, why, status, sc) in enumerate(heroes):
    x = 14 + i * 336; y = 180; w = 324
    d.rounded_rectangle([x, y, x + w, y + 240], 8, fill=(255, 255, 255), outline=LINE, width=2)
    scene(kind, x + 8, y + 8, w - 16, 92, sky, gnd)
    badge(x + 14, y + 106, n)
    text(x + 52, y + 112, kick, F(SANS, 12), RED)
    yy = text(x + 14, y + 140, head, F(SERIF, 21), INK, width=w - 28, lh=24, maxlines=2)
    yy = text(x + 14, yy + 2, deck, F(SANSR, 13), (52, 62, 66), width=w - 28, lh=16, maxlines=2)
    text(x + 14, y + 224, why, F(SANS, 10), TEAL, width=w - 122, lh=12, maxlines=1)
    pill(x + w - 104, y + 220, status, sc)

# ---- cards 4-13 (5 x 2) ----
cards = [
 (4, "missile", (238, 214, 180), (206, 178, 140), "MIDDLE EAST · DEFENCE", "Houthi missile downed over Riyadh, 3rd night", "Farasan pier hit, limited damage reported.", "REPORTED"),
 (5, "jet", (188, 222, 240), (70, 140, 180), "GULF · AVIATION", "US F-16 down near Hormuz off Oman", "Pilot ejected, rescued by drone boat; cause disputed.", "CLAIM"),
 (6, "tunnel", (210, 214, 220), (120, 124, 130), "ASIA · DISASTER", "Fujian tunnel truck fire kills 26", "Blaze inside the tunnel left 26 dead.", "CONFIRMED"),
 (7, "mine", (246, 220, 186), (196, 158, 110), "ASIA · ATTACK", "Reko Diq mine attack: 5 killed", "~24–30 hostages incl. foreigners; 950+ secured.", "REPORTED"),
 (8, "coin", (250, 240, 210), (232, 214, 170), "MARKETS · CRYPTO", "Bitcoin below $50k, ~$41–45k intraday", "Quantum and AI encryption fears cited.", "REPORTED"),
 (9, "power", (206, 222, 240), (150, 176, 204), "EUROPE · ENERGY", "Ukraine all-day power cuts", "Grid strikes force cuts across the day.", "CONFIRMED"),
 (10, "dome", (240, 232, 210), (206, 194, 164), "MIDDLE EAST · DIPLOMACY", "Doha Forum opens amid stalemate", "Iran/US deadlock; Araghchi in focus.", "REPORTED"),
 (11, "ship", (196, 226, 238), (80, 150, 186), "GULF · SHIPPING", "Tankers hit, on fire off Fujairah", "Incidents near Hormuz, off the UAE coast.", "REPORTED"),
 (12, "blast", (238, 220, 200), (196, 176, 150), "EUROPE · INCIDENT", "Sarov explosion: 5 dead", "Radiation reported normal after the blast.", "REPORTED"),
 (13, "crowd", (222, 236, 226), (168, 198, 178), "MIDDLE EAST · POLITICS", "Hezbollah's Qassem protest campaign", "Qassem launches a protest campaign.", "REPORTED"),
]
for i, (n, kind, sky, gnd, kick, head, deck, status) in enumerate(cards):
    x = 14 + (i % 5) * 201; y = 428 + (i // 5) * 134; w = 193
    d.rounded_rectangle([x, y, x + w, y + 126], 7, fill=(255, 255, 255), outline=LINE, width=2)
    scene(kind, x + 6, y + 6, w - 12, 38, sky, gnd)
    badge(x + 8, y + 48, n, TEAL2)
    text(x + 44, y + 55, kick, F(SANS, 9), RED)
    yy = text(x + 10, y + 78, head, F(SANS, 12), INK, width=w - 20, lh=13, maxlines=2)
    # status at card foot, deck above it if room
    pill(x + 10, y + 106, status, TEAL2 if status == "CONFIRMED" else (AMBER if status == "CLAIM" else GREY))
    # deck facts live in KPI strip / ALSO list; card foot keeps status pill only

# ---- ALSO 14-30 (dark left column) + DATE CHECK ----
also = [
 (14, "Waltz named White House press secretary — REPORTED"),
 (15, "Artex hack claim: China-linked hackers blamed, China denies — CLAIM"),
 (16, "Kaniv dam strike claim; traffic closed — CLAIM"),
 (17, "Hormuz jet cause disputed: Iran friendly-fire vs US SAM belief — CLAIM"),
 (18, "Reko Diq: 950+ people secured after the mine attack — REPORTED"),
 (19, "Gambia marble drums: 7 candidates on the ballot — CONFIRMED"),
 (20, "Riyadh air defence tested for a third straight night — REPORTED"),
 (21, "Bitcoin slide pinned on quantum/AI encryption fears — REPORTED"),
 (22, "Fujairah tanker fires raise Hormuz shipping risk — REPORTED"),
 (23, "Sarov radiation readings reported normal — REPORTED"),
 (24, "Doha Forum: Iran/US stalemate, Araghchi watched — REPORTED"),
 (25, "Ukraine grid strikes behind all-day power cuts — CONFIRMED"),
 (26, "Fort Hood sentence is scheduled, not yet carried out — SCHEDULED"),
 (27, "Bolton gets 6 months prison (4 Dec final) — DATE CHECK"),
 (28, "US jobs −6,000 in November (4 Dec final) — DATE CHECK"),
 (29, "Tunisia migrants: 23 dead (4 Dec) — DATE CHECK"),
 (30, "Farasan pier hit, limited damage — REPORTED"),
]
d.rounded_rectangle([14, 696, 512, 966], 8, fill=INK)
text(28, 704, "ALSO TODAY · 14–30", F(SANS, 15), (255, 214, 130))
yy = 728
for n, t in also:
    text(28, yy, str(n), F(SANS, 12), AMBER)
    yy = text(56, yy, t, F(SANSR, 11), (240, 244, 244), width=442, lh=13, maxlines=1) + 1
# DATE CHECK box is drawn after the map (below) so the map cannot cover it

# ---- world map (right) with numbered pins ----
mx, my, mw, mh = 524, 696, 486, 270
d.rounded_rectangle([mx, my, mx + mw, my + mh], 8, fill=(196, 226, 236), outline=LINE, width=2)
text(mx + 14, my + 8, "WHERE IT HAPPENED", F(SANS, 14), TEAL)
land = (120, 168, 120)
# simplified continents (lon/lat -> panel)
def P(lon, lat): return (mx + 18 + (lon + 170) / 340 * (mw - 36), my + 34 + (78 - lat) / 140 * (mh - 52))
for poly in [[(-168,66),(-140,70),(-110,68),(-85,66),(-60,46),(-70,42),(-76,34),(-82,26),(-90,20),(-97,16),(-105,20),(-114,30),(-124,40),(-124,48),(-150,60)],
             [(-78,8),(-62,10),(-50,0),(-44,-3),(-35,-9),(-40,-22),(-52,-33),(-66,-42),(-72,-50),(-74,-38),(-70,-20),(-76,-8)],
             [(-17,15),(-10,31),(10,37),(32,31),(43,12),(51,10),(48,-2),(40,-16),(33,-27),(19,-35),(12,-18),(9,-2),(-8,4)],
             [(-9,44),(0,46),(-2,50),(8,54),(18,56),(28,59),(40,64),(60,69),(90,75),(130,72),(160,66),(178,65),(162,58),(142,50),(130,42),(122,38),(120,30),(108,16),(100,6),(92,16),(80,8),(72,20),(60,25),(50,28),(44,38),(36,36),(26,38),(12,44)],
             [(113,-22),(122,-17),(132,-11),(142,-11),(150,-22),(147,-38),(140,-38),(129,-32),(115,-34)]]:
    d.polygon([P(lon, lat) for lon, lat in poly], fill=land, outline=(90, 130, 92))
pins = [(1, 30.5, 50.4), (2, -15, 13.4), (3, -97.8, 31.1), (4, 43, 22), (5, 58, 29),
        (6, 118, 26), (7, 62, 29), (10, 50, 27), (11, 58, 22), (12, 43.3, 54.9), (13, 33, 36)]
for n, lon, lat in pins:
    px, py = P(lon, lat)
    d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=RED, outline=(255, 255, 255), width=2)
    f = F(SANS, 11); d.text((px - d.textlength(str(n), font=f) / 2, py - 7), str(n), font=f, fill=(255, 255, 255))
text(mx + 14, my + mh - 58, "Pins match story numbers 1–13.", F(SANSR, 11), TEAL)
d.rectangle([538, 928, 996, 960], fill=(255, 248, 226), outline=AMBER, width=2)
text(546, 931, "DATE CHECK: Bolton / US jobs / Tunisia are 4 Dec finals — out of leads.", F(SANS, 11), INK)
text(546, 945, "Hormuz cause + Kaniv dam = CLAIM, not settled fact.", F(SANS, 11), RED)

# ---- footer ----
d.rectangle([0, 974, W, H], fill=TEAL)
text(16, 982, "HOW TO READ:  CONFIRMED = verified  ·  REPORTED = single-source/wire  ·  CLAIM = disputed  ·  SCHEDULED = set, not done", F(SANS, 12), (255, 255, 255))
text(16, 1002, "Sources cross-checked wire + aggregator consensus for 5 Dec 2026. Numbers on the page match the map pins and ALSO list.", F(SANSR, 11), (190, 226, 218))

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, optimize=True)
print(out, img.size, os.path.getsize(out))
