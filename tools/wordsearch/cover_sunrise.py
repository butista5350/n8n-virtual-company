"""'sunrise' cover layout: bright sunrise sky, illustrated birds perched on the puzzle card.
Original artwork only (drawn shapes). T0 tool: no network, no LLM.
Text comes from cfg["cover"]; colours from cfg["cover_palette"] (see data/book.birds.json)."""
import math
import random

from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth

from fonts import REG, BOLD, OBL

IN = 72.0

SUNRISE_PALETTE = {
    "sky_top": "#8ECAE6", "sky_mid": "#BDE0FE", "sky_glow": "#FFC8A2", "sky_low": "#FFE8A3",
    "sun": "#FFD166", "ray": "#FFB703", "ink": "#1D3557", "coral": "#E63946", "teal": "#2A9D8F",
    "orange": "#F4A261", "leaf": "#57CC99", "leaf_dark": "#2D936C", "bark": "#7A4E2D", "card": "#FFFAF0",
}
HIGHLIGHTS = ["#FF8FAB", "#FFD166", "#A0E7E5", "#CDB4DB", "#F4A261", "#BDE0FE"]
BIRDS = {
    "cardinal": dict(body="#D62828", belly="#E85D5D", wing="#A4161A", beak="#FF9F1C", tail="#9D0208"),
    "goldfinch": dict(body="#FFD60A", belly="#FFE566", wing="#1B1B1B", beak="#F4A261", tail="#1B1B1B"),
    "bluebird": dict(body="#3A86FF", belly="#F28C28", wing="#1D4ED8", beak="#2B2D42", tail="#1D4ED8"),
}


def _lerp(a, b, t):
    return Color(a.red + (b.red - a.red) * t, a.green + (b.green - a.green) * t, a.blue + (b.blue - a.blue) * t)


def _path(c, pts_or_fn, fill, stroke=None):
    p = c.beginPath()
    pts_or_fn(p)
    c.setFillColor(fill)
    c.drawPath(p, stroke=0, fill=1)


def sky(c, W, H, pal):
    stops = [(0, pal["sky_low"]), (0.35, pal["sky_glow"]), (0.62, pal["sky_mid"]), (1, pal["sky_top"])]
    stops = [(t, HexColor(v)) for t, v in stops]
    n = 160
    for i in range(n):
        t = i / (n - 1)
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                col = _lerp(c0, c1, (t - t0) / (t1 - t0))
                break
        c.setFillColor(col)
        c.rect(0, H * i / n, W, H / n + 1, stroke=0, fill=1)


def cloud(c, x, y, s, a=0.9):
    c.saveState()
    c.setFillColor(white)
    c.setFillAlpha(a)
    for dx, dy, r in ((0, 0, 22), (24, 8, 28), (52, 0, 22), (26, -8, 20)):
        c.circle(x + dx * s, y + dy * s, r * s, stroke=0, fill=1)
    c.restoreState()


def sun(c, cx, cy, r, pal):
    c.saveState()
    for k, a in ((2.3, 0.10), (1.8, 0.16), (1.4, 0.25)):
        c.setFillColor(HexColor("#FFF3B0"))
        c.setFillAlpha(a)
        c.circle(cx, cy, r * k, stroke=0, fill=1)
    c.setFillAlpha(1)
    c.setStrokeColor(HexColor(pal["ray"]))
    c.setLineWidth(6)
    c.setLineCap(1)
    for i in range(16):
        a = 2 * math.pi * i / 16
        c.line(cx + math.cos(a) * r * 1.15, cy + math.sin(a) * r * 1.15,
               cx + math.cos(a) * r * 1.38, cy + math.sin(a) * r * 1.38)
    c.setFillColor(HexColor(pal["sun"]))
    c.circle(cx, cy, r, stroke=0, fill=1)
    c.restoreState()


def flyer(c, x, y, s, col):
    c.saveState()
    c.setStrokeColor(col)
    c.setLineWidth(2.4 * s)
    c.setLineCap(1)
    p = c.beginPath()
    p.moveTo(x - 14 * s, y + 5 * s)
    p.curveTo(x - 9 * s, y + 9 * s, x - 3 * s, y + 6 * s, x, y)
    p.curveTo(x + 3 * s, y + 6 * s, x + 9 * s, y + 9 * s, x + 14 * s, y + 5 * s)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def flower(c, x, y, r, petal, center):
    c.saveState()
    c.setFillColor(petal)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        c.circle(x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9, r * 0.72, stroke=0, fill=1)
    c.setFillColor(center)
    c.circle(x, y, r * 0.55, stroke=0, fill=1)
    c.restoreState()


def leaf(c, x, y, ang, s, pal):
    c.saveState()
    c.translate(x, y)
    c.rotate(ang)
    p = c.beginPath()
    p.moveTo(0, 0)
    p.curveTo(8 * s, 10 * s, 22 * s, 10 * s, 30 * s, 0)
    p.curveTo(22 * s, -10 * s, 8 * s, -10 * s, 0, 0)
    c.setFillColor(HexColor(pal["leaf"]))
    c.drawPath(p, stroke=0, fill=1)
    c.setStrokeColor(HexColor(pal["leaf_dark"]))
    c.setLineWidth(1)
    c.line(2 * s, 0, 26 * s, 0)
    c.restoreState()


def bird(c, x, y, s, kind, flip=False):
    """Perched songbird; (x, y) = feet on the perch."""
    b = {k: HexColor(v) for k, v in BIRDS[kind].items()}
    c.saveState()
    c.translate(x, y)
    c.scale(-s if flip else s, s)
    c.setStrokeColor(HexColor("#6B4226"))
    c.setLineWidth(2.2)
    c.setLineCap(1)
    c.line(-6, 0, -4, 14)
    c.line(6, 0, 4, 14)

    def tail(p):
        p.moveTo(-22, 22); p.lineTo(-58, 2); p.lineTo(-52, -6); p.lineTo(-18, 14); p.close()
    _path(c, tail, b["tail"])

    def body(p):
        p.moveTo(-30, 26)
        p.curveTo(-28, 52, 8, 62, 22, 50)
        p.curveTo(34, 38, 30, 12, 12, 8)
        p.curveTo(-6, 4, -30, 10, -30, 26)
    _path(c, body, b["body"])

    def belly(p):
        p.moveTo(-4, 10); p.curveTo(14, 8, 30, 18, 26, 40); p.curveTo(18, 30, 6, 22, -4, 10)
    _path(c, belly, b["belly"])
    if kind == "bluebird":
        c.setFillColor(white)
        c.ellipse(-2, 8, 18, 20, stroke=0, fill=1)
    c.setFillColor(b["body"])
    c.circle(20, 58, 17, stroke=0, fill=1)
    if kind == "cardinal":
        _path(c, lambda p: (p.moveTo(8, 66), p.lineTo(4, 92), p.lineTo(24, 70), p.close()), b["body"])
        _path(c, lambda p: (p.moveTo(26, 64), p.curveTo(36, 66, 40, 56, 38, 48),
                            p.curveTo(30, 46, 24, 52, 26, 64)), HexColor("#1B1B1B"))
    if kind == "goldfinch":
        _path(c, lambda p: (p.moveTo(10, 70), p.curveTo(18, 78, 32, 76, 36, 64),
                            p.curveTo(28, 66, 18, 66, 10, 70)), HexColor("#1B1B1B"))
    _path(c, lambda p: (p.moveTo(-26, 30), p.curveTo(-20, 50, 6, 52, 12, 38),
                        p.curveTo(4, 26, -14, 22, -26, 30)), b["wing"])
    if kind == "goldfinch":
        c.setStrokeColor(white)
        c.setLineWidth(2.6)
        c.line(-16, 36, 4, 42)
        c.line(-18, 30, 2, 34)
    c.setFillColor(HexColor("#1B1B1B"))
    c.circle(25, 61, 4.2, stroke=0, fill=1)
    c.setFillColor(white)
    c.circle(26.4, 62.6, 1.5, stroke=0, fill=1)
    c.saveState()
    c.setFillColor(HexColor("#FF8FAB"))
    c.setFillAlpha(0.55)
    c.circle(23, 50, 4, stroke=0, fill=1)
    c.restoreState()
    _path(c, lambda p: (p.moveTo(34, 62), p.lineTo(50, 56), p.lineTo(34, 51), p.close()), b["beak"])
    c.restoreState()


# ---------- bakery scene pieces (original drawn shapes) ----------
def heart(c, x, y, s, col):
    c.setFillColor(col)
    p = c.beginPath()
    p.moveTo(x, y)
    p.curveTo(x - 12 * s, y + 8 * s, x - 10 * s, y + 20 * s, x, y + 14 * s)
    p.curveTo(x + 10 * s, y + 20 * s, x + 12 * s, y + 8 * s, x, y)
    c.drawPath(p, stroke=0, fill=1)


def steam(c, x, y, s, col=white):
    c.saveState()
    c.setStrokeColor(col)
    c.setStrokeAlpha(0.85)
    c.setLineWidth(4 * s)
    c.setLineCap(1)
    for dx in (-14, 0, 14):
        p = c.beginPath()
        p.moveTo(x + dx * s, y)
        p.curveTo(x + (dx - 8) * s, y + 12 * s, x + (dx + 8) * s, y + 22 * s, x + dx * s, y + 34 * s)
        c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def cupcake(c, x, y, s, frost="#FF8FAB", wrap="#3A86FF"):
    c.saveState()
    c.translate(x, y)
    c.scale(s, s)
    _path(c, lambda p: (p.moveTo(-26, 0), p.lineTo(26, 0), p.lineTo(34, 40), p.lineTo(-34, 40), p.close()), HexColor(wrap))
    c.setStrokeColor(white)
    c.setStrokeAlpha(0.6)
    c.setLineWidth(3)
    for k in range(-3, 4):
        c.line(k * 8, 2, k * 10, 38)
    c.setStrokeAlpha(1)
    c.setFillColor(HexColor(frost))
    c.roundRect(-40, 36, 80, 20, 10, stroke=0, fill=1)
    c.roundRect(-32, 52, 64, 18, 9, stroke=0, fill=1)
    c.roundRect(-22, 66, 44, 16, 8, stroke=0, fill=1)
    for (dx, dy, col) in ((-24, 46, "#FFD166"), (12, 44, "#2A9D8F"), (-6, 60, "#FFFFFF"), (18, 58, "#FFD166"), (-14, 74, "#2A9D8F")):
        c.setFillColor(HexColor(col))
        c.roundRect(dx, dy, 8, 3, 1.5, stroke=0, fill=1)
    c.setFillColor(HexColor("#D62828"))
    c.circle(0, 90, 9, stroke=0, fill=1)
    c.setStrokeColor(HexColor("#6B4226"))
    c.setLineWidth(2)
    c.line(2, 98, 8, 108)
    c.restoreState()


def pie(c, x, y, s):
    c.saveState()
    c.translate(x, y)
    c.scale(s, s)
    c.setFillColor(HexColor("#BDE0FE"))
    c.ellipse(-56, -6, 56, 10, stroke=0, fill=1)
    _path(c, lambda p: (p.moveTo(-50, 4), p.curveTo(-50, 66, 50, 66, 50, 4), p.close()), HexColor("#E9A55B"))
    c.saveState()
    p = c.beginPath()
    p.moveTo(-50, 4)
    p.curveTo(-50, 66, 50, 66, 50, 4)
    p.close()
    c.clipPath(p, stroke=0, fill=0)
    c.setStrokeColor(HexColor("#F6C88A"))
    c.setLineWidth(6)
    for k in range(-5, 6):
        c.line(k * 14 - 30, 0, k * 14 + 30, 60)
        c.line(k * 14 + 30, 0, k * 14 - 30, 60)
    c.restoreState()
    c.setFillColor(HexColor("#C97B35"))
    for k in range(-5, 6):
        c.circle(k * 9.5, 5, 5.5, stroke=0, fill=1)
    c.restoreState()
    steam(c, x, y + 56 * s, 0.9 * s)


def loaf(c, x, y, s):
    c.saveState()
    c.translate(x, y)
    c.scale(s, s)
    _path(c, lambda p: (p.moveTo(-50, 0), p.lineTo(50, 0), p.curveTo(62, 0, 60, 52, 34, 58),
                        p.curveTo(10, 66, -10, 66, -34, 58), p.curveTo(-60, 52, -62, 0, -50, 0), p.close()),
          HexColor("#D9893D"))
    _path(c, lambda p: (p.moveTo(-46, 4), p.lineTo(46, 4), p.curveTo(54, 6, 52, 40, 32, 48),
                        p.curveTo(10, 54, -10, 54, -32, 48), p.curveTo(-52, 40, -54, 6, -46, 4), p.close()),
          HexColor("#E9A55B"))
    c.setStrokeColor(HexColor("#FBE3B5"))
    c.setLineWidth(5)
    c.setLineCap(1)
    for k in (-24, 0, 24):
        c.line(k - 8, 34, k + 8, 50)
    c.restoreState()


def cookie(c, x, y, r):
    c.setFillColor(HexColor("#E3A857"))
    c.circle(x, y, r, stroke=0, fill=1)
    c.setFillColor(HexColor("#5C3D2E"))
    for dx, dy in ((-0.4, 0.3), (0.35, 0.35), (0.1, -0.4), (-0.3, -0.25), (0.45, -0.1)):
        c.circle(x + dx * r, y + dy * r, r * 0.13, stroke=0, fill=1)


def cake_stand(c, x, y, s, pal):
    c.saveState()
    c.translate(x, y)
    c.scale(s, s)
    c.setFillColor(HexColor("#FFFFFF"))
    c.ellipse(-30, 0, 30, 10, stroke=0, fill=1)
    c.rect(-6, 5, 12, 40, stroke=0, fill=1)
    c.ellipse(-70, 40, 70, 54, stroke=0, fill=1)
    c.setFillColor(HexColor("#FFC8DD"))
    c.rect(-54, 48, 108, 40, stroke=0, fill=1)
    c.setFillColor(HexColor("#FFF6E5"))
    c.rect(-54, 64, 108, 6, stroke=0, fill=1)
    c.setFillColor(HexColor("#7A4E2D"))
    c.roundRect(-56, 82, 112, 14, 5, stroke=0, fill=1)
    for k, ln in ((-44, 14), (-24, 22), (-4, 10), (16, 18), (38, 12)):
        c.roundRect(k - 4, 84 - ln, 8, ln + 4, 4, stroke=0, fill=1)
    c.setFillColor(HexColor(pal["coral"]))
    for k in (-30, 0, 30):
        c.circle(k, 102, 7, stroke=0, fill=1)
    c.restoreState()


def gingham(c, x0, x1, top_pts, ybot=0, col="#E63946"):
    """Checked tablecloth under a wavy top edge. top_pts = (y_left, c1, c2, y_right)."""
    yl, (c1x, c1y), (c2x, c2y), yr = top_pts
    p = c.beginPath()
    p.moveTo(x0, ybot)
    p.lineTo(x0, yl)
    p.curveTo(c1x, c1y, c2x, c2y, x1, yr)
    p.lineTo(x1, ybot)
    p.close()
    c.saveState()
    c.setFillColor(white)
    c.drawPath(p, stroke=0, fill=1)
    c.clipPath(p, stroke=0, fill=0)
    sq = 18
    c.setFillColor(HexColor(col))
    c.setFillAlpha(0.45)
    top = max(yl, yr, c1y, c2y) + sq
    xx = x0
    while xx < x1:
        c.rect(xx, ybot, sq / 2 * 1.0, top - ybot, stroke=0, fill=1)
        xx += sq
    yy = ybot
    while yy < top:
        c.rect(x0, yy, x1 - x0, sq / 2, stroke=0, fill=1)
        yy += sq
    c.restoreState()


# ---------- dogs scene pieces (original drawn shapes) ----------
DOGS = {
    "golden": dict(fur="#E9A23B", shade="#C9822A", ear="#B8691F", chest="#F6C877", collar="#E63946"),
    "beagle": dict(fur="#B86B2E", shade="#3B2A20", ear="#8A4B1E", chest="#FFFFFF", collar="#3A86FF"),
    "spotty": dict(fur="#FFFFFF", shade="#E6E6E6", ear="#2B2B2B", chest="#FFFFFF", collar="#2A9D8F"),
}


def pawprint(c, x, y, s, col):
    c.setFillColor(col)
    c.ellipse(x - 7 * s, y - 6 * s, x + 7 * s, y + 5 * s, stroke=0, fill=1)
    for dx, dy in ((-8, 8), (-3, 12), (3, 12), (8, 8)):
        c.circle(x + dx * s, y + dy * s, 2.8 * s, stroke=0, fill=1)


def bone(c, x, y, s, col=white, ang=0):
    c.saveState()
    c.translate(x, y)
    c.rotate(ang)
    c.setFillColor(col)
    c.roundRect(-16 * s, -4 * s, 32 * s, 8 * s, 3 * s, stroke=0, fill=1)
    for dx in (-16, 16):
        for dy in (-4, 4):
            c.circle(dx * s, dy * s, 5 * s, stroke=0, fill=1)
    c.restoreState()


def dog(c, x, y, s, kind="golden", flip=False):
    """Sitting cartoon dog facing right; (x, y) = paws on the ground."""
    d = {k: HexColor(v) for k, v in DOGS[kind].items()}
    c.saveState()
    c.translate(x, y)
    c.scale(-s if flip else s, s)
    # tail
    c.setStrokeColor(d["fur"])
    c.setLineWidth(9)
    c.setLineCap(1)
    p = c.beginPath()
    p.moveTo(-30, 14)
    p.curveTo(-52, 18, -58, 40, -50, 56)
    c.drawPath(p, stroke=1, fill=0)
    # body
    _path(c, lambda p: (p.moveTo(-38, 0), p.lineTo(26, 0), p.curveTo(32, 22, 28, 50, 16, 64),
                        p.curveTo(2, 72, -30, 56, -40, 32), p.curveTo(-44, 16, -42, 4, -38, 0), p.close()), d["fur"])
    c.setFillColor(d["shade"])
    c.circle(-22, 20, 19, stroke=0, fill=1)
    c.setFillColor(d["fur"])
    c.circle(-20, 22, 16, stroke=0, fill=1)
    # chest
    _path(c, lambda p: (p.moveTo(6, 4), p.curveTo(26, 6, 30, 40, 20, 58), p.curveTo(12, 44, 6, 24, 6, 4), p.close()), d["chest"])
    # front legs + paws
    c.setFillColor(d["fur"])
    c.roundRect(4, 0, 12, 40, 6, stroke=0, fill=1)
    c.roundRect(17, 0, 12, 40, 6, stroke=0, fill=1)
    c.setFillColor(HexColor("#FFFFFF") if kind != "spotty" else HexColor("#F2F2F2"))
    c.ellipse(2, -2, 18, 7, stroke=0, fill=1)
    c.ellipse(15, -2, 31, 7, stroke=0, fill=1)
    # head
    c.setFillColor(d["fur"])
    c.circle(22, 84, 22, stroke=0, fill=1)
    if kind == "beagle":  # dark saddle + white blaze
        c.setFillColor(d["shade"])
        c.ellipse(-30, 30, 4, 58, stroke=0, fill=1)
        c.setFillColor(white)
        _path(c, lambda p: (p.moveTo(30, 104), p.curveTo(26, 92, 30, 80, 40, 74), p.lineTo(44, 86), p.close()), white)
    if kind == "spotty":
        c.setFillColor(HexColor("#2B2B2B"))
        for sx, sy, r in ((-24, 30, 5), (-8, 46, 4), (-30, 12, 4), (12, 92, 3.5), (-14, 22, 3), (4, 26, 3)):
            c.circle(sx, sy, r, stroke=0, fill=1)
    # snout, nose, tongue
    c.setFillColor(d["chest"] if kind != "golden" else HexColor("#F3C26B"))
    c.ellipse(32, 68, 60, 88, stroke=0, fill=1)
    c.setFillColor(HexColor("#FF8FAB"))
    c.ellipse(40, 62, 50, 74, stroke=0, fill=1)
    c.setFillColor(HexColor("#1B1B1B"))
    c.circle(58, 82, 5.5, stroke=0, fill=1)
    c.setStrokeColor(HexColor("#1B1B1B"))
    c.setLineWidth(2)
    p = c.beginPath()
    p.moveTo(36, 74)
    p.curveTo(42, 70, 50, 70, 56, 75)
    c.drawPath(p, stroke=1, fill=0)
    # eye
    c.setFillColor(HexColor("#1B1B1B"))
    c.circle(30, 90, 4.2, stroke=0, fill=1)
    c.setFillColor(white)
    c.circle(31.4, 91.6, 1.5, stroke=0, fill=1)
    # floppy ear
    _path(c, lambda p: (p.moveTo(6, 100), p.curveTo(-6, 92, -4, 70, 6, 64), p.curveTo(16, 62, 20, 80, 18, 98), p.close()), d["ear"])
    # collar + tag
    c.setFillColor(d["collar"])
    c.roundRect(4, 58, 32, 8, 4, stroke=0, fill=1)
    c.setFillColor(HexColor("#FFD166"))
    c.circle(24, 54, 4.5, stroke=0, fill=1)
    c.restoreState()


def doghouse(c, x, y, s, pal):
    c.saveState()
    c.translate(x, y)
    c.scale(s, s)
    c.setFillColor(HexColor("#FFB4A2"))
    c.rect(-50, 0, 100, 70, stroke=0, fill=1)
    _path(c, lambda p: (p.moveTo(-62, 66), p.lineTo(0, 116), p.lineTo(62, 66), p.close()), HexColor(pal["coral"]))
    c.setFillColor(HexColor("#5C3D2E"))
    p = c.beginPath()
    p.moveTo(-22, 0)
    p.lineTo(-22, 30)
    p.curveTo(-22, 56, 22, 56, 22, 30)
    p.lineTo(22, 0)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(white)
    c.roundRect(-26, 78, 52, 16, 5, stroke=0, fill=1)
    pawprint(c, 0, 84, 0.45, HexColor(pal["ink"]))
    c.restoreState()


def pill(c, x, y, w, h, col):
    c.setFillColor(col)
    c.roundRect(x, y, w, h, h / 2, stroke=0, fill=1)


def spaced(c, text, cx, y, font, size, spacing, col):
    c.setFillColor(col)
    c.setFont(font, size)
    total = sum(stringWidth(ch, font, size) for ch in text) + spacing * (len(text) - 1)
    x = cx - total / 2
    for ch in text:
        c.drawString(x, y, ch)
        x += stringWidth(ch, font, size) + spacing


def outlined(c, text, cx, y, font, size, fill, stroke, sw, max_w=None):
    while max_w and size > 20 and stringWidth(text, font, size) > max_w:
        size -= 1
    w = stringWidth(text, font, size)
    t = c.beginText()
    t.setFont(font, size)
    t.setTextOrigin(cx - w / 2, y)
    t.setTextRenderMode(2)
    t.textOut(text)
    c.saveState()
    c.setLineJoin(1)
    c.setStrokeColor(stroke)
    c.setFillColor(stroke)
    c.setLineWidth(sw)
    c.drawText(t)
    c.restoreState()
    c.setFillColor(fill)
    c.setFont(font, size)
    c.drawCentredString(cx, y, text)


def teaser_grid(seed, words, n=9):
    g = [[None] * n for _ in range(n)]
    for w, r, col, (dr, dc) in words:
        for k, ch in enumerate(w):
            g[r + dr * k][col + dc * k] = ch
    rng = random.Random(seed)
    for r in range(n):
        for col in range(n):
            if g[r][col] is None:
                g[r][col] = rng.choice("ABCDEFGHKLMNOPRSTUVWY")
    return g


def draw_front(c, fx0, oy, trim_w, pal, cfg):
    """fx0 = left edge of the front trim; oy = bottom of trim (bleed)."""
    cv = cfg.get("cover", {})
    ink, coral, teal = HexColor(pal["ink"]), HexColor(pal["coral"]), HexColor(pal["teal"])
    fcx = fx0 + trim_w / 2
    Y = lambda v: oy + v - 9        # design coordinates were laid out on a 0.125 in bleed
    sun(c, fx0 + trim_w - 62, Y(445), 54, pal)
    cloud(c, fx0 + 22, Y(470), 0.9)
    bakery = cv.get("scene") == "bakery"
    dogs = cv.get("scene") == "dogs"
    for dx, dy, s in ((70, 515, 0.8), (104, 530, 0.6), (40, 735, 0.7)):
        if dogs:
            pawprint(c, fx0 + dx, Y(dy), s * 1.1, ink)
        elif bakery:
            heart(c, fx0 + dx, Y(dy), s * 0.9, coral)
        else:
            flyer(c, fx0 + dx, Y(dy), s, ink)

    tag = cv.get("tag", "")
    if tag:
        rw = stringWidth(tag, BOLD, 13) + 2.8 * len(tag) + 40
        pill(c, fcx - rw / 2, Y(752), rw, 28, coral)
        spaced(c, tag, fcx, Y(761), BOLD, 13, 2.8, white)
    outlined(c, cv.get("headline", "LARGE PRINT"), fcx, Y(680), BOLD, 68, ink, white, 10, trim_w - 60)
    outlined(c, cv.get("main", cfg["title"].upper()), fcx, Y(612), BOLD, 58, coral, white, 10, trim_w - 60)
    spaced(c, cv.get("sub", "WORD SEARCH"), fcx, Y(568), BOLD, 32, 9, ink)
    spaced(c, cv.get("audience", ""), fcx, Y(540), BOLD, 13, 1.6, ink)

    # puzzle card with highlighted teaser words
    n, cell = 9, 32
    card_w = card_h = n * cell + 36
    card_x, card_y = fcx - card_w / 2 - 30, Y(92)
    words = [tuple(w[:3]) + (tuple(w[3]),) for w in cv.get("teaser", [])]
    g = teaser_grid(cfg["seed"], words, n)
    c.saveState()
    c.setFillColor(HexColor("#000000"))
    c.setFillAlpha(0.12)
    c.roundRect(card_x + 6, card_y - 8, card_w, card_h, 22, stroke=0, fill=1)
    c.restoreState()
    c.setFillColor(HexColor(pal["card"]))
    c.setStrokeColor(teal)
    c.setLineWidth(5)
    c.roundRect(card_x, card_y, card_w, card_h, 22, stroke=1, fill=1)
    gx0, gy0 = card_x + 18, card_y + card_h - 18
    cc = lambda r, col: (gx0 + col * cell + cell / 2, gy0 - r * cell - cell / 2)
    for i, (w, r, col, (dr, dc)) in enumerate(words):
        x0, y0 = cc(r, col)
        x1, y1 = cc(r + dr * (len(w) - 1), col + dc * (len(w) - 1))
        c.saveState()
        c.setStrokeColor(HexColor(HIGHLIGHTS[i % len(HIGHLIGHTS)]))
        c.setLineCap(1)
        c.setLineWidth(cell * 0.84)
        c.line(x0, y0, x1, y1)
        c.restoreState()
    c.setFillColor(ink)
    c.setFont(BOLD, 21)
    for r in range(n):
        for col in range(n):
            x, y = cc(r, col)
            c.drawCentredString(x, y - 7.5, g[r][col])

    by = card_y + card_h + 6
    if bakery:
        # wooden shelf across the top of the card, with bakes on it
        c.setFillColor(HexColor(pal["bark"]))
        c.roundRect(card_x - 26, by - 14, card_w + 52, 16, 6, stroke=0, fill=1)
        c.setFillColor(HexColor("#9C6B43"))
        c.roundRect(card_x - 26, by - 4, card_w + 52, 6, 3, stroke=0, fill=1)
        cupcake(c, card_x + 62, by + 2, 0.95)
        pie(c, card_x + 182, by + 4, 1.15)
        loaf(c, card_x + 298, by + 2, 0.95)
    elif dogs:
        kinds = cv.get("dogs", ["golden", "beagle", "spotty"])[:3]
        spots = ((70, 0.95, False), (190, 0.85, False), (304, 0.9, True))
        for kind, (dx, s, flip) in zip(kinds, spots):
            dog(c, card_x + dx, by - 4, s, kind, flip)
        c.setFillColor(HexColor("#FFD60A"))
        c.circle(card_x + 248, by + 7, 10, stroke=0, fill=1)
        c.setStrokeColor(white)
        c.setLineWidth(2)
        c.arc(card_x + 240, by - 1, card_x + 256, by + 15, 200, 140)
    else:
        c.saveState()
        c.setStrokeColor(HexColor(pal["bark"]))
        c.setLineCap(1)
        c.setLineWidth(11)
        p = c.beginPath()
        p.moveTo(fx0 - 4, by - 18)
        p.curveTo(card_x + 60, by + 8, card_x + card_w - 40, by - 4, card_x + card_w + 70, by + 18)
        c.drawPath(p, stroke=1, fill=0)
        c.setLineWidth(5)
        c.line(card_x + card_w - 10, by + 6, card_x + card_w + 30, by + 46)
        c.restoreState()
        for lx, ly, a in ((fx0 + 30, by - 12, 150), (card_x + 30, by + 4, 120), (card_x + card_w + 20, by + 40, 40),
                          (card_x + card_w + 36, by + 44, 100), (card_x + card_w - 30, by + 6, 70), (card_x + 150, by + 4, 60)):
            leaf(c, lx, ly, a, 1.05, pal)
        kinds = cv.get("birds", ["cardinal", "goldfinch", "bluebird"])[:3]
        spots = ((70, 4, 0.95, False), (185, 4, 0.9, False), (300, 2, 0.92, True))
        for kind, (dx, dy, s, flip) in zip(kinds, spots):
            bird(c, card_x + dx, by + dy, s, kind, flip)


    # starburst badge beside the card (never over letters)
    bx, byy = card_x + card_w + 66, card_y + 150
    c.saveState()
    c.translate(bx, byy)
    c.rotate(12)
    pts = [(math.cos(math.pi * i / 16) * (64 if i % 2 == 0 else 54),
            math.sin(math.pi * i / 16) * (64 if i % 2 == 0 else 54)) for i in range(32)]
    p = c.beginPath()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    p.close()
    c.setFillColor(coral)
    c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont(BOLD, 40)
    c.drawCentredString(0, -2, str(cfg["puzzle_count"]))
    c.setFont(BOLD, 11)
    c.drawCentredString(0, -20, "PUZZLES")
    c.restoreState()
    c.setFillColor(ink)
    c.setFont(BOLD, 14)
    c.drawCentredString(bx, card_y + 60, cfg.get("volume", "").upper())
    c.setFont(REG, 13)
    c.drawCentredString(bx, card_y + 38, cfg["author"])

    if bakery:
        gingham(c, fx0 - 2, fx0 + trim_w + 20, (Y(70), (fx0 + 200, Y(100)), (fx0 + 420, Y(60)), Y(90)), 0, pal["coral"])
        for dx, dy, r in ((34, 66, 16), (card_w + 130, 92, 15), (card_w + 175, 74, 13), (card_w + 220, 96, 14)):
            cookie(c, fx0 + dx, Y(dy), r)
    else:
        c.setFillColor(HexColor(pal["leaf"]))
        p = c.beginPath()
        p.moveTo(fx0, 0)
        p.lineTo(fx0, Y(70))
        p.curveTo(fx0 + 200, Y(100), fx0 + 420, Y(60), fx0 + trim_w + 20, Y(90))
        p.lineTo(fx0 + trim_w + 20, 0)
        p.close()
        c.drawPath(p, stroke=0, fill=1)
        sunc, orange = HexColor(pal["sun"]), HexColor(pal["orange"])
        for dx, dy, r, colr in ((30, 70, 13, "#FF8FAB"), (card_w + 120, 95, 14, "#CDB4DB"), (card_w + 160, 78, 11, pal["sun"]),
                                (card_w + 200, 100, 12, "#FF8FAB"), (card_w + 240, 80, 10, "#FFFFFF")):
            flower(c, fx0 + dx, Y(dy), r, HexColor(colr), orange if colr == pal["sun"] else sunc)


    strip = cv.get("ribbon", "")
    if strip:
        size = 11.5
        while stringWidth(strip, BOLD, size) > trim_w - 100 and size > 8:
            size -= 0.5
        sw = stringWidth(strip, BOLD, size) + 40
        pill(c, fcx - sw / 2, Y(30), sw, 28, ink)
        c.setFillColor(white)
        c.setFont(BOLD, size)
        c.drawCentredString(fcx, Y(39.5), strip)


def check(c, x, y, colr):
    c.setFillColor(colr)
    c.circle(x, y + 5, 10, stroke=0, fill=1)
    c.saveState()
    c.setStrokeColor(white)
    c.setLineWidth(2.4)
    c.setLineCap(1)
    c.setLineJoin(1)
    p = c.beginPath()
    p.moveTo(x - 5, y + 5)
    p.lineTo(x - 1, y + 1)
    p.lineTo(x + 5, y + 10)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def draw_back(c, bx_trim0, oy, trim_w, pal, cfg):
    """bx_trim0 = left edge of the back trim."""
    cv = cfg.get("cover", {})
    ink, coral = HexColor(pal["ink"]), HexColor(pal["coral"])
    Y = lambda v: oy + v - 9
    left = bx_trim0 + 36
    bakery = cv.get("scene") == "bakery"
    dogs = cv.get("scene") == "dogs"
    cloud(c, bx_trim0 + 380, Y(700), 0.8)
    if dogs:
        pawprint(c, bx_trim0 + 470, Y(735), 1.0, ink)
        pawprint(c, bx_trim0 + 505, Y(718), 0.8, ink)
    elif bakery:
        heart(c, bx_trim0 + 470, Y(735), 0.9, coral)
        heart(c, bx_trim0 + 505, Y(718), 0.7, coral)
    else:
        flyer(c, bx_trim0 + 470, Y(740), 0.9, ink)
        flyer(c, bx_trim0 + 510, Y(725), 0.7, ink)
    bt = cv.get("back_title", ["Big print.", "Big fun!"])
    for i, (line, col) in enumerate(zip(bt, (ink, coral))):
        w = stringWidth(line, BOLD, 44)
        outlined(c, line, left + w / 2, Y(700 - 50 * i), BOLD, 44, col, white, 8)
    c.setFillColor(ink)
    c.setFont(REG, 15)
    y = Y(600)
    for line in simpleSplit(cfg["back_cover_text"], REG, 15, 470):
        c.drawString(left, y, line)
        y -= 23
    feats = cv.get("features", [])
    fh = 29 * len(feats) + 25
    fy = y - 22 - fh
    c.saveState()
    c.setFillColor(white)
    c.setFillAlpha(0.82)
    c.roundRect(left, fy, 470, fh, 20, stroke=0, fill=1)
    c.restoreState()
    cols = [pal["coral"], pal["teal"], pal["orange"], "#3A86FF", "#9D4EDD"]
    for i, f in enumerate(feats):
        yy = fy + fh - 34 - i * 29
        check(c, left + 26, yy, HexColor(cols[i % len(cols)]))
        c.setFillColor(ink)
        c.setFont(BOLD, 15)
        c.drawString(left + 46, yy, f)
    c.setFillColor(ink)
    c.setFont(OBL, 13)
    c.drawString(left, fy - 32, cv.get("gift_line", ""))

    if bakery:
        gingham(c, -2, bx_trim0 + trim_w, (Y(95), (bx_trim0 + 191, Y(70)), (bx_trim0 + 411, Y(115)), Y(80)), 0, pal["coral"])
        cake_stand(c, left + 80, Y(78), 1.0, pal)
        cupcake(c, left + 200, Y(70), 0.75, frost="#CDB4DB", wrap=pal["teal"])
        for x, yv, r in ((left + 262, 60, 13), (left + 290, 82, 11), (left + 10, 50, 11)):
            cookie(c, x, Y(yv), r)
    else:
        c.setFillColor(HexColor(pal["leaf"]))
        p = c.beginPath()
        p.moveTo(0, 0)
        p.lineTo(0, Y(95))
        p.curveTo(bx_trim0 + 191, Y(70), bx_trim0 + 411, Y(115), bx_trim0 + trim_w, Y(80))
        p.lineTo(bx_trim0 + trim_w, 0)
        p.close()
        c.drawPath(p, stroke=0, fill=1)
        if dogs:
            doghouse(c, left + 75, Y(70), 1.0, pal)
            kinds = cv.get("dogs", ["golden", "beagle", "spotty"])
            dog(c, left + 320, Y(70), 0.8, kinds[0], flip=True)
            bone(c, left + 150, Y(50), 0.9, white, 15)
        else:
            hx = left + 70
            c.setFillColor(HexColor(pal["bark"]))
            c.rect(hx - 4, Y(40), 8, 110, stroke=0, fill=1)
            c.setFillColor(HexColor("#FFB4A2"))
            c.rect(hx - 34, Y(140), 68, 60, stroke=0, fill=1)
            _path(c, lambda p: (p.moveTo(hx - 44, Y(198)), p.lineTo(hx, Y(236)), p.lineTo(hx + 44, Y(198)), p.close()), coral)
            c.setFillColor(HexColor("#5C3D2E"))
            c.circle(hx, Y(174), 12, stroke=0, fill=1)
            c.setStrokeColor(HexColor("#5C3D2E"))
            c.setLineWidth(3)
            c.line(hx, Y(152), hx + 20, Y(152))
            kinds = cv.get("birds", ["cardinal", "goldfinch", "bluebird"])
            bird(c, hx + 110, Y(92), 0.8, kinds[-1], flip=True)
        sunc, orange = HexColor(pal["sun"]), HexColor(pal["orange"])
        for x, yv, r, colr in ((left + 200, 88, 11, pal["sun"]), (left + 240, 70, 12, "#FF8FAB"), (left + 15, 60, 10, "#CDB4DB")):
            flower(c, x, Y(yv), r, HexColor(colr), orange if colr == pal["sun"] else sunc)
    # barcode keep-out (white 2.0 x 1.2 in box; KDP overlays its own barcode)
    c.setFillColor(white)
    c.rect(bx_trim0 + trim_w - 0.25 * IN - 2 * IN, oy + 0.25 * IN, 2 * IN, 1.2 * IN, stroke=0, fill=1)


def draw_spine(c, sx0, spine, H, pal, cfg, with_text=True):
    c.setFillColor(HexColor(pal["ink"]))
    c.rect(sx0, 0, spine, H, stroke=0, fill=1)
    if not with_text:
        return
    text = f"{cfg['title'].upper()}  •  {cfg['author'].upper()}"
    size = min(10, spine * 0.4)
    while stringWidth(text, BOLD, size) > H - 2.5 * IN and size > 6:
        size -= 0.5
    c.saveState()
    # rotated -90: glyphs grow toward +x, so shift the baseline left by half the cap height
    # to centre the text across the spine (KDP wants >= 0.0625 in from each spine edge)
    c.translate(sx0 + spine / 2 - size * 0.36, H / 2)
    c.rotate(-90)
    c.setFillColor(white)
    c.setFont(BOLD, size)
    c.drawCentredString(0, 0, text)
    c.restoreState()


def build(c, W, H, spine, bleed, trim_w, cfg, spine_text):
    pal = dict(SUNRISE_PALETTE)
    pal.update(cfg.get("cover_palette", {}))
    sky(c, W, H, pal)
    draw_back(c, bleed, bleed, trim_w, pal, cfg)
    draw_front(c, bleed + trim_w + spine, bleed, trim_w, pal, cfg)
    draw_spine(c, bleed + trim_w, spine, H, pal, cfg, with_text=spine_text)
