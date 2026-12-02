"""THE STORE: a two-minute history of retail.

One camera over one wall: a world map (North America to the Bosphorus) in the middle. The cold open
(Memphis, 1916) hangs over the Gulf of Mexico; Rome and Istanbul hang over the Mediterranean; Paris
over the North Sea; Chicago's price list over Ontario; the modern era (1962 to today) is a strip of
cards along the bottom of the map. Times come from the voiceover: doc.L / doc.E / doc.W.
World units are 4K pixels at zoom 1.
"""
import skia

from engine import (HILITE, MUSTARD, RUST, WHITE, BigText, Card, Counter, DotField, Film, GeoMap, Item, PaperDoc,
                    PenMark, Print, RegionFill, Route, Stamp, StringLine, XMarker, draw_text, paint, ramp)

K = 20000
LBL = dict(size=2.6, label_size=150)
INK = (30, 26, 22)
RED = (176, 28, 22)
CARD = dict(title_size=320, body_size=215, accent=RED)

# cluster centres
MX, MY = -11000, 5750          # cold open, over the Gulf
RX, IX, MEDY = 14200, 19500, 3500
PX, PY = 12600, -5000          # Paris, over the North Sea
CHX, CHY = -9300, -4300        # Chicago price list, over Ontario
SY = 10900                     # the modern strip under the map


class Barcode(Item):
    """A white label with a UPC-style barcode drawn in code; a red scan line sweeps across it at t_scan."""
    z = 14

    def __init__(self, x, y, w, h, t_in, t_scan, seed=7, t_out=None):
        super().__init__(t_in, t_out)
        self.x, self.y, self.w, self.h, self.t_scan = x, y, w, h, t_scan
        import random
        rnd = random.Random(seed)
        self.bars, u = [], 0.0
        while u < 1.0:
            bw = rnd.choice((1, 1, 2, 3)) * 0.009
            self.bars.append((u, bw)); u += bw + rnd.choice((1, 1, 2)) * 0.009

    def bounds(self, res):
        return skia.Rect.MakeXYWH(self.x - self.w, self.y - self.h, self.w * 2, self.h * 2)

    def cues(self):
        return [("pop", self.t_in, 0.5, {}), ("ticks", self.t_scan, 0.7, {})]

    def draw(self, c, res, t):
        a = ramp(t, self.t_in, 0.25) * self.fade(t)
        if a <= 0:
            return
        W, H = self.w, self.h
        x0, y0 = self.x - W / 2, self.y - H / 2
        c.drawRect(skia.Rect.MakeXYWH(x0 - 18, y0 + 30, W + 36, H + 36), paint((0, 0, 0), 0.35 * a, blur=40))
        c.drawRect(skia.Rect.MakeXYWH(x0, y0, W, H), paint((250, 248, 244), a))
        bx, bw, by, bh = x0 + W * 0.1, W * 0.8, y0 + H * 0.1, H * 0.62
        for u, w in self.bars:
            if u + w > 1:
                break
            c.drawRect(skia.Rect.MakeXYWH(bx + u * bw, by, w * bw, bh), paint(INK, a))
        draw_text(c, res, "0  12345  67890  5", self.x, y0 + H * 0.9, H * 0.13, "mono", INK, a, 0.05, "center")
        s = ramp(t, self.t_scan, 0.7)
        if 0 < s < 1:
            ly = by + bh * s
            c.drawRect(skia.Rect.MakeXYWH(x0 - 120, ly - 9, W + 240, 18), paint((235, 30, 24), 0.95 * a))
            c.drawRect(skia.Rect.MakeXYWH(x0 - 120, ly - 60, W + 240, 120), paint((235, 30, 24), 0.35 * a, blur=40))


def us_points(us, n, box, seed=3):
    """Random points on US land inside box (x0, y0, x1, y1), for the catalogue's farmhouses."""
    import random
    rnd = random.Random(seed)
    path = us.region_paths.get("United States of America")
    pts = []
    while len(pts) < n:
        x, y = rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3])
        if path is None or path.contains(x, y):
            pts.append((x, y))
    return pts


def build_film(doc):
    L, E, W = doc.L, doc.E, doc.W
    film = Film(doc.duration, fps=24, look="wall")
    # cap motion-blur sub-frames at about 3 (the engine allows 8): every sub-frame redraws the world map
    _speed = film.screen_speed
    film.screen_speed = lambda t: min(_speed(t), 17.9)
    cam, foc, cue = film.cam, film.focus, film.cue

    world = film.add(GeoMap(doc.map("world"), K, look="explainer"))
    P = world.place
    memphis, rome, ist, paris, chicago = P("Memphis"), P("Rome"), P("Istanbul"), P("Paris"), P("Chicago")

    # ============================================================ COLD OPEN (1-4): Memphis, 1916
    film.add(BigText("1916", MX, MY - 2050, 620, L(1) - 0.1, t_out=E(2), type_on=0.4, bar=HILITE, bar_h=0.92, rgb=INK, shadow=False))
    film.add(RegionFill(world, ["United States of America"], RUST, W(1, "Tennessee"), to_rgb=MUSTARD, t_change=L(5)))
    film.add(XMarker(*memphis, "MEMPHIS, TENN.", t_in=W(1, "Tennessee") - 0.1, side="right", **LBL))
    store = film.add(Print("P01", MX, MY, 2700, rot=-1.2, t_in=L(2) + 0.05, label="PIGGLY WIGGLY, 1918", label_t=W(3, "aisles")))
    film.add(StringLine(memphis, (MX - 900, MY - 1060), t_in=L(2) + 0.15, dur=0.6, sag=0.03, width=16, persist=True))
    saund = film.add(Print("P02", MX - 2550, MY - 150, 1350, rot=2.0, t_in=W(2, "Clarence") - 0.15,
                           label="CLARENCE SAUNDERS", label_t=W(2, "Clarence") + 0.1))
    (sx, sy) = doc.on(store, 0.62, 0.55)
    film.add(PenMark("ellipse", sx, sy, 1500, 1050, t_in=W(3, "choose") - 0.35, dur=0.6, width=26, seed=4, rot=-4))
    title_t = E(4) + 0.4
    film.add(BigText("THE STORE", MX, MY - 1950, 900, title_t, t_out=L(5) + 0.6, rgb=(244, 240, 232), hit=None))
    film.add(BigText("A SHORT HISTORY OF HOW WE SHOP", MX, MY - 1500, 210, title_t + 0.3, t_out=L(5) + 0.6, rgb=HILITE, shadow=True))
    cue("boom", title_t, 0.55)

    cam(0.0, MX, MY - 2100, 1.0, -1.0)
    cam(W(1, "Tennessee") + 0.1, MX - 400, MY - 1500, 0.55, -0.4)
    cam(W(1, "nineteen") + 0.3, -11400, 3700, 0.36, 0.0)               # the pin and the date together
    cam(L(2) + 0.5, MX - 700, MY - 100, 0.72, -0.6)
    cam(W(2, "Clarence") + 0.3, MX - 1500, MY - 150, 0.78, -0.2)
    cam(L(3) + 0.3, MX + 200, MY, 0.85, 0.2)
    cam(W(3, "choose"), sx, sy, 1.05, 0.5)
    cam(L(4) + 0.4, MX - 300, MY - 400, 0.55, 0.0)
    cam(title_t + 0.3, MX - 300, MY - 1200, 0.5, -0.2)
    cam(title_t + 1.3, MX - 200, MY - 1150, 0.47, -0.3)
    foc(0.0, MX, MY - 2100, 1700, 0.5)
    foc(W(1, "nineteen") + 0.2, -11400, 3700, 5000, 0.3)
    foc(L(2) + 0.4, MX - 700, MY, 2600, 0.55)
    foc(L(3) + 0.3, MX, MY, 1900, 0.55)
    foc(W(3, "choose"), sx, sy, 1400, 0.6)
    foc(L(4) + 0.3, MX - 600, MY - 500, 4200, 0.45)

    # ============================================================ MARKETS (5-9): Rome, Istanbul
    cue("riser", L(5) - 1.0, 0.45, dur=1.0)
    film.add(Route(memphis, rome, t_in=L(5) + 0.1, dur=1.5, bend=-0.12, width=70))
    film.add(XMarker(*rome, "ROME", t_in=W(5, "Rome") - 0.1, side="left", **LBL))
    trajan = film.add(Print("P03", RX, MEDY, 2700, rot=-1.0, t_in=max(W(5, "Rome"), L(5) + 1.5), label="TRAJAN'S MARKET · AROUND 110 AD", label_t=W(5, "year")))
    film.add(StringLine(rome, (RX, MEDY - 950), t_in=max(W(5, "Rome"), L(5) + 1.5) + 0.1, dur=0.5, sag=0.02, width=16, persist=True))
    film.add(Counter(RX, MEDY + 2350, 700, 150, W(6, "hundred") - 0.2, dur=0.9, caption="SHOPS AND OFFICES", rgb=INK))
    (tx, ty) = doc.on(trajan, 0.45, 0.6)
    film.add(PenMark("ellipse", tx, ty, 1500, 700, t_in=W(7, "first") - 0.3, dur=0.6, width=24, seed=8, rot=2))
    film.add(XMarker(*ist, "ISTANBUL", t_in=W(8, "Istanbul") - 0.2, side="right", **LBL))
    film.add(Route(rome, ist, t_in=L(8) + 0.1, dur=0.8, bend=-0.25, width=50))
    bazaar = film.add(Print("P04", IX, MEDY, 2700, rot=1.3, t_in=W(8, "covered") - 0.1, label="THE GRAND BAZAAR · 1455", label_t=W(8, "Istanbul")))
    film.add(StringLine(ist, (IX - 300, MEDY - 950), t_in=W(8, "Istanbul"), dur=0.5, sag=0.02, width=16, persist=True))
    film.add(Counter(IX, MEDY + 2350, 700, 4000, W(9, "four") - 0.15, dur=1.0, caption="SHOPS, TODAY", rgb=INK))

    cam(L(5) + 0.8, 1500, 1500, 0.09, 0.0)                                 # wide: the route across the Atlantic
    cam(L(5) + 1.7, RX - 1000, 2000, 0.3, 0.2)
    cam(E(5) + 0.1, RX, MEDY - 100, 0.72, -0.5)
    cam(W(6, "hundred") + 0.2, RX, MEDY + 1300, 0.62, -0.2)
    cam(L(7) + 0.2, tx, ty, 0.95, 0.3)
    cam(E(7) + 0.1, tx + 100, ty + 50, 0.98, 0.5)
    cam(L(8) + 0.5, (RX + IX) / 2, 1500, 0.32, 0.0)
    cam(W(8, "covered") + 0.4, IX - 400, MEDY - 300, 0.55, 0.4)
    cam(W(8, "Istanbul") + 0.3, IX, MEDY - 200, 0.68, 0.6)
    cam(W(9, "four") + 0.3, IX, MEDY + 1300, 0.6, 0.3)
    cam(E(9) + 0.3, IX - 200, MEDY + 1100, 0.57, 0.0)
    foc(L(5) + 0.2, 0, 1500, 22000, 0.12)
    foc(W(5, "Rome"), RX - 1000, 2000, 4500, 0.35)
    foc(E(5), RX, MEDY, 2100, 0.6)
    foc(W(6, "hundred"), RX, MEDY + 1300, 2300, 0.55)
    foc(L(7) + 0.2, tx, ty, 1500, 0.6)
    foc(L(8) + 0.4, (RX + IX) / 2, 1800, 6000, 0.3)
    foc(W(8, "Istanbul") + 0.2, IX, MEDY, 2100, 0.6)
    foc(W(9, "four"), IX, MEDY + 1300, 2300, 0.55)

    # ============================================================ PARIS AND CHICAGO (10-14)
    film.add(XMarker(*paris, "PARIS", t_in=W(10, "Paris") - 0.1, side="left", **LBL))
    film.add(StringLine((IX - 300, MEDY - 950), paris, t_in=L(10) + 0.1, dur=0.9, sag=0.03, width=18))
    bouc = film.add(Print("P05", PX - 2450, PY + 100, 1250, rot=-2.0, t_in=W(10, "Aristide") - 0.15,
                          label="ARISTIDE BOUCICAUT", label_t=W(10, "Aristide") + 0.1))
    bm = film.add(Print("P06", PX + 550, PY, 2900, rot=1.0, t_in=W(11, "Marché") - 0.2, label="AU BON MARCHÉ, PARIS", label_t=W(11, "fixed")))
    film.add(StringLine(paris, (PX + 300, PY + 1050), t_in=W(11, "Marché"), dur=0.5, sag=0.02, width=16, persist=True))
    film.add(Stamp("FIXED PRICES", PX + 900, PY + 300, size=300, rot=-8, t_in=W(11, "haggling") - 0.1))
    (bx, by) = doc.on(bm, 0.5, 0.55)
    film.add(PenMark("ellipse", bx, by, 2300, 1000, t_in=W(12, "born") - 0.45, dur=0.6, width=26, seed=11, rot=-2, rgb=HILITE))

    film.add(XMarker(*chicago, "CHICAGO", t_in=W(13, "Chicago") - 0.1, side="right", **LBL))
    film.add(Route(paris, chicago, t_in=L(13) + 0.1, dur=1.3, bend=0.15, width=60))
    plist = film.add(PaperDoc(CHX, CHY, 1900, 2500, rot=-1.5, t_in=W(13, "mailed") - 0.15, rows=20, sentence_row=None,
                              header=(("MONTGOMERY WARD & CO.", 120, "serif"), ("CHICAGO  ·  1872  ·  PRICE LIST", 70, "mono"))))
    film.add(StringLine(chicago, (CHX, CHY + 1250), t_in=W(13, "mailed"), dur=0.5, sag=0.02, width=16, persist=True))
    film.add(Counter(CHX + 2500, CHY + 200, 760, 163, W(13, "sixty") - 0.3, dur=0.9, caption="ITEMS ON ONE SHEET"))
    farms = us_points(world, 140, (-18500, -1900, -7500, 3600))
    film.add(DotField(farms, W(14, "carried") - 0.1, E(14) + 0.2, rgb=RED, r=55))

    cam(L(10) + 0.3, (IX + PX) / 2, -800, 0.2, 0.0)
    cam(W(10, "Aristide") + 0.3, PX - 1800, PY + 100, 0.7, -0.4)
    cam(E(10), PX - 1400, PY + 100, 0.66, -0.2)
    cam(W(11, "Marché") + 0.3, PX + 500, PY, 0.75, 0.4)
    cam(W(11, "haggling") + 0.2, PX + 800, PY + 250, 0.88, 0.6)
    cam(L(12) + 0.4, PX + 500, PY, 0.7, 0.2)
    cam(E(12) + 0.1, PX + 300, PY + 50, 0.66, 0.0)
    cam(L(13) + 0.4, 0, -2500, 0.105, 0.0)                              # wide: back across the Atlantic
    cam(W(13, "mailed") + 0.3, CHX + 800, CHY, 0.5, -0.3)
    cam(W(13, "sixty") + 0.3, CHX + 1300, CHY + 100, 0.55, -0.1)
    cam(W(14, "carried") + 0.2, -13000, 400, 0.24, 0.0)                 # the farmhouses
    cam(E(14) + 0.2, -13200, 600, 0.22, 0.0)
    foc(L(10) + 0.2, (IX + PX) / 2, -800, 12000, 0.15)
    foc(W(10, "Aristide") + 0.2, PX - 2000, PY, 2200, 0.55)
    foc(W(11, "Marché"), PX + 500, PY, 2400, 0.55)
    foc(L(13) + 0.3, 0, -2500, 22000, 0.12)
    foc(W(13, "mailed") + 0.2, CHX + 1200, CHY, 2800, 0.5)
    foc(W(14, "carried"), -13000, 600, 9000, 0.25)

    # ============================================================ SELF-SERVICE TO 1962 (15-18)
    patent = film.add(Print("P07", MX + 2850, MY + 100, 1700, rot=1.8, t_in=W(15, "patented") - 0.6,
                            label="U.S. PATENT 1,242,872 · 1917", label_t=W(15, "patented")))
    film.add(XMarker(*P("Oklahoma City"), "OKLAHOMA CITY", t_in=W(16, "Oklahoma") - 0.1, side="left", **LBL))
    cart = film.add(Card(-16400, 5600, 3900, 1500, W(16, "baskets") - 0.2, title="THE SHOPPING CART",
                         lines=["OKLAHOMA CITY · 1937", "SYLVAN GOLDMAN"], **CARD))
    film.add(StringLine(P("Oklahoma City"), (-16400, 4850), t_in=W(16, "baskets"), dur=0.5, sag=0.02, width=14))
    film.add(XMarker(*P("Edina"), "EDINA, MINN.", t_in=W(17, "Minneapolis") - 0.1, side="left", **LBL))
    sd = film.add(Card(-15800, -4300, 3900, 1500, W(17, "Southdale") - 0.1, title="SOUTHDALE CENTER",
                       lines=["EDINA, MINN. · 1956", "ARCHITECT: VICTOR GRUEN"], **CARD))
    film.add(StringLine(P("Edina"), (-15800, -3550), t_in=W(17, "Southdale"), dur=0.5, sag=0.02, width=14))

    film.add(BigText("1962", -12000, SY - 1500, 640, W(18, "sixty") - 0.2, bar=HILITE, bar_h=0.92, rgb=INK, shadow=False, hit=0.8))
    film.add(Card(-15600, SY + 300, 2900, 1500, W(18, "Walmart") - 0.1, title="WALMART",
                  lines=["ROGERS, ARK.", "JULY 2, 1962"], **CARD))
    km = film.add(Print("P08", -12000, SY + 300, 2900, rot=-0.8, t_in=W(18, "Kmart") - 0.1, label="KMART · GARDEN CITY, MICH.", label_t=W(18, "Kmart") + 0.1))
    film.add(Card(-8400, SY + 300, 2900, 1500, W(18, "Target") - 0.1, title="TARGET",
                  lines=["ROSEVILLE, MINN.", "MAY 1, 1962"], **CARD))
    film.add(Stamp("SAME YEAR", -12000, SY + 1400, size=300, rot=-6, t_in=W(18, "Same") - 0.05))

    cam(L(15) + 0.3, MX + 600, MY - 300, 0.45, 0.0)
    cam(W(15, "patented") - 0.2, MX + 2600, MY + 100, 0.85, 0.6)
    cam(E(15) + 0.1, MX + 2800, MY + 150, 0.9, 0.8)
    cam(W(16, "Oklahoma") + 0.2, -14800, 4300, 0.42, 0.2)
    cam(W(16, "wheels") - 0.2, -16400, 5600, 0.8, -0.3)
    cam(E(16), -16300, 5500, 0.82, -0.4)
    cam(W(17, "Minneapolis") - 0.1, -14800, 700, 0.17, 0.0)              # up the map to Minnesota
    cam(W(17, "Southdale") + 0.3, -15800, -4200, 0.78, 0.4)
    cam(E(17), -15700, -4200, 0.8, 0.5)
    cam(W(18, "sixty") - 0.1, -12000, SY - 1000, 0.48, 0.0)
    cam(W(18, "Kmart") + 0.3, -12000, SY + 200, 0.33, -0.2)
    cam(W(18, "Same") + 0.1, -12000, SY + 700, 0.4, 0.2)
    cam(E(18) + 0.4, -11800, SY + 700, 0.42, 0.3)
    foc(L(15) + 0.2, MX + 600, MY, 4000, 0.4)
    foc(W(15, "patented") - 0.3, MX + 2700, MY + 100, 1700, 0.6)
    foc(W(16, "Oklahoma"), -14800, 4300, 4500, 0.35)
    foc(W(16, "wheels") - 0.3, -16400, 5600, 2000, 0.6)
    foc(W(17, "Minneapolis") - 0.2, -14800, 700, 12000, 0.15)
    foc(W(17, "Southdale") + 0.2, -15800, -4300, 2000, 0.6)
    foc(W(18, "sixty") - 0.2, -12000, SY - 1000, 3000, 0.45)
    foc(W(18, "Kmart") + 0.2, -12000, SY + 300, 6500, 0.35)

    # ============================================================ SCAN AND CLICK (19-23)
    BX, NX, AX = -3600, 1000, 5300
    film.add(XMarker(*P("Troy"), "TROY, OHIO", t_in=W(19, "Troy") - 0.1, side="right", **LBL))
    film.add(BigText("JUNE 26, 1974", BX, SY - 1500, 330, L(19), type_on=0.5, bar=HILITE, bar_h=0.92, rgb=INK, shadow=False))
    film.add(StringLine(P("Troy"), (BX, SY - 1950), t_in=W(19, "Troy"), dur=0.9, sag=0.03, width=16))
    film.add(Barcode(BX, SY + 250, 2600, 1500, W(19, "scans") - 0.2, t_scan=W(20, "barcode") - 0.3))
    film.add(BigText("10 STICKS OF JUICY FRUIT · 67¢ · 8:01 A.M.", BX, SY + 1450, 150, W(20, "checkout") - 0.2, rgb=WHITE))
    film.add(XMarker(*P("Philadelphia"), "PHILADELPHIA", t_in=W(21, "Philadelphia") - 0.1, side="right", **LBL))
    film.add(StringLine(P("Philadelphia"), (NX, SY - 800), t_in=W(21, "Philadelphia"), dur=0.8, sag=0.03, width=14))
    film.add(Card(NX, SY, 3100, 1550, W(21, "man") - 0.1, title="NETMARKET",
                  lines=["AUGUST 11, 1994", "TEN SUMMONER'S TALES"], **CARD))
    film.add(Counter(NX, SY + 2000, 640, 12, W(22, "Twelve") - 0.1, dur=0.6, prefix="$", suffix=".48", caption="PAID BY ENCRYPTED CARD"))
    film.add(Card(AX, SY, 3000, 1550, W(23, "Amazon") - 0.3, title="AMAZON.COM",
                  lines=["JULY 1995 · SEATTLE", "BOOKS ONLY, AT FIRST"], **CARD))

    cam(L(19) + 0.2, -6500, 5000, 0.2, 0.0)
    cam(W(19, "Troy") + 0.3, -7500, 4200, 0.2, 0.0)
    cam(W(19, "scans") + 0.1, BX, SY - 300, 0.66, -0.3)
    cam(W(20, "barcode"), BX, SY + 250, 0.88, 0.2)
    cam(E(20) + 0.1, BX, SY + 600, 0.72, 0.3)
    cam(W(21, "man") + 0.3, NX - 300, SY + 200, 0.62, -0.2)
    cam(W(21, "Sting") + 0.2, NX, SY + 300, 0.75, -0.3)
    cam(W(22, "Twelve") + 0.2, NX, SY + 950, 0.56, 0.0)
    cam(E(22), NX + 200, SY + 900, 0.55, 0.2)
    cam(W(23, "Amazon") + 0.1, AX, SY + 100, 0.78, 0.4)
    cam(E(23) + 0.3, AX - 100, SY + 150, 0.8, 0.5)
    foc(L(19) + 0.2, -7500, 4500, 9000, 0.25)
    foc(W(19, "scans"), BX, SY, 2300, 0.55)
    foc(W(21, "Philadelphia") + 0.1, (BX + NX) / 2, SY - 300, 5000, 0.3)
    foc(W(21, "Sting") + 0.1, NX, SY + 300, 2200, 0.55)
    foc(W(22, "Twelve") + 0.1, NX, SY + 1200, 2300, 0.55)
    foc(W(23, "Amazon"), AX, SY, 2100, 0.6)

    # ============================================================ CLOSE (24-26)
    OX = 10200
    film.add(Counter(OX, SY + 200, 1000, 1, W(24, "one") - 0.15, dur=0.4, suffix=" IN 6", caption="U.S. RETAIL DOLLARS SPENT ONLINE · 2025"))
    film.add(PenMark("ellipse", MX, MY, 3300, 2600, t_in=W(26, "Memphis") - 0.2, dur=0.6, width=30, seed=22, rot=-2, rgb=HILITE))
    film.add(BigText("THE STORE", MX, MY - 1950, 900, W(26, "customer") - 0.1, rgb=(244, 240, 232), hit=0.7))

    cam(L(24) + 0.3, OX - 600, SY, 0.6, 0.0)
    cam(W(24, "online"), OX, SY - 100, 0.72, -0.3)
    cam(E(24) + 0.2, OX, SY - 50, 0.7, -0.4)
    cam(W(25, "arcades"), RX + 1500, 3000, 0.2, 0.0)                     # back to Rome...
    cam(W(25, "pocket"), 6000, 6500, 0.13, 0.0)                          # ...across the whole wall
    cam(E(25) + 0.2, -2000, 4000, 0.1, 0.0)
    cam(W(26, "Memphis") + 0.2, MX, MY - 600, 0.4, -0.4)
    cam(W(26, "choose") + 0.2, MX - 500, MY - 700, 0.3, 0.0)
    cam(film.duration, -1000, 2500, 0.085, 0.0)                          # the whole wall
    foc(L(24) + 0.2, OX, SY, 2600, 0.55)
    foc(W(25, "arcades") - 0.1, 2000, 3000, 25000, 0.1)
    foc(W(26, "Memphis"), MX, MY - 600, 4000, 0.4)
    foc(W(26, "choose") + 0.6, -1000, 2500, 30000, 0.08)

    film.fade_in, film.fade_out = 0.8, 2.2
    return film


