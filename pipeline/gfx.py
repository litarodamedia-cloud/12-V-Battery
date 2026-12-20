# Vector motion-graphics (cairo). Everything is drawn in output pixel space 1080x1920.
import cairo, math, numpy as np

W, H = 1080, 1920
RED = (0.93, 0.15, 0.15)
RED_HI = (1.0, 0.27, 0.25)
ORANGE = (1.0, 0.42, 0.18)
WHITE = (0.96, 0.96, 0.97)
GREY = (0.64, 0.66, 0.70)
DIM = (0.36, 0.37, 0.40)
GREEN = (0.35, 0.85, 0.55)


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def prog(t, t0, dur): return ease_out((t - t0) / dur) if dur > 0 else float(t >= t0)
def window(t, t0, t1, fin=.35, fout=.25):
    """0..1 visibility of an element living in [t0,t1]"""
    return min(prog(t, t0, fin), 1 - ease_io((t - (t1 - fout)) / fout))


def new_surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return s, cairo.Context(s)


def to_rgba(s):
    """cairo ARGB32 (premultiplied BGRA) -> float premult rgb, alpha"""
    a = np.ndarray((H, W, 4), np.uint8, s.get_data()).astype(np.float32) / 255
    return a[..., 2::-1].copy(), a[..., 3:4].copy()


# ---------- text ----------
def font(c, size, w="SemiBold"):
    fam = {"Regular": "Inter", "Medium": "Inter Medium", "SemiBold": "Inter SemiBold",
           "Bold": "Inter Display Bold", "Light": "Inter Light", "DSemi": "Inter Display SemiBold"}[w]
    c.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)


def text_w(c, s, track=0.0):
    if not track: return c.text_extents(s).x_advance
    return sum(c.text_extents(ch).x_advance for ch in s) + track * c.get_font_matrix().xx * (len(s) - 1)


def text(c, x, y, s, size, col, alpha=1, w="SemiBold", track=0.0, align="l"):
    font(c, size, w)
    tw = text_w(c, s, track)
    if align == "c": x -= tw / 2
    elif align == "r": x -= tw
    c.set_source_rgba(*col, alpha)
    if not track:
        c.move_to(x, y); c.show_text(s)
    else:
        for ch in s:
            c.move_to(x, y); c.show_text(ch)
            x += c.text_extents(ch).x_advance + track * size
    return tw


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def glow_circle(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


# ---------- card ----------
def card(c, x, y, w, h, a):
    c.save()
    rrect(c, x, y, w, h, 26)
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, 0.075, 0.078, 0.088, 0.80 * a)
    g.add_color_stop_rgba(1, 0.035, 0.036, 0.042, 0.84 * a)
    c.set_source(g); c.fill_preserve()
    c.set_line_width(1.5); c.set_source_rgba(1, 1, 1, 0.11 * a); c.stroke()
    # red accent tick
    c.set_source_rgba(*RED, a); rrect(c, x + 30, y - 2, 56, 4, 2); c.fill()
    c.restore()


def kicker(c, x, y, s, a, col=RED, size=21, align="l"):
    return text(c, x, y, s.upper(), size, col, a, "SemiBold", track=0.16, align=align)


# ---------- icons ----------
def battery12v(c, cx, cy, sc, a, level=None, lvl_col=WHITE, label="12V", glow=0.0):
    w, h = 170 * sc, 112 * sc
    x, y = cx - w / 2, cy - h / 2 + 8 * sc
    if glow > 0: glow_circle(c, cx, cy, 150 * sc, RED, 0.22 * glow * a)
    c.set_line_width(3.2 * sc)
    # terminals
    for tx, sign in ((x + w * 0.24, "+"), (x + w * 0.76, "−")):
        rrect(c, tx - 15 * sc, y - 14 * sc, 30 * sc, 16 * sc, 3 * sc)
        c.set_source_rgba(*(RED if sign == "+" else GREY), a); c.fill()
    rrect(c, x, y, w, h, 14 * sc)
    c.set_source_rgba(0.08, 0.085, 0.095, 0.95 * a); c.fill_preserve()
    c.set_source_rgba(*WHITE, 0.85 * a); c.stroke()
    if level is not None:
        lw, lh = w - 36 * sc, 12 * sc
        lx, ly = x + 18 * sc, y + h - 28 * sc
        rrect(c, lx, ly, lw, lh, lh / 2); c.set_source_rgba(1, 1, 1, 0.12 * a); c.fill()
        if level > 0.005:
            rrect(c, lx, ly, max(lh, lw * level), lh, lh / 2); c.set_source_rgba(*lvl_col, a); c.fill()
        ty = y + h * 0.50
    else:
        ty = y + h * 0.64
    text(c, cx, ty, label, 38 * sc, WHITE, a, "DSemi", align="c")
    text(c, x + w * 0.24, y - 22 * sc, "+", 22 * sc, RED, a, "SemiBold", align="c")
    text(c, x + w * 0.76, y - 22 * sc, "−", 22 * sc, GREY, a, "SemiBold", align="c")


def hv_pack(c, cx, cy, w, h, a, fill=1.0, cols=4, rows=7, level=None, lvl_col=WHITE, t=0.0, label=True):
    x, y = cx - w / 2, cy - h / 2
    glow_circle(c, cx, cy, max(w, h) * 0.75, ORANGE, 0.10 * a * fill)
    rrect(c, x, y, w, h, 12); c.set_source_rgba(0.07, 0.07, 0.08, 0.95 * a); c.fill_preserve()
    c.set_line_width(2.4); c.set_source_rgba(*ORANGE, 0.9 * a); c.stroke()
    pad = 10; gw = (w - 2 * pad) / cols; gh = (h - 2 * pad - (26 if level is not None else 0)) / rows
    n = cols * rows
    for i in range(n):
        r, k = divmod(i, cols)
        on = clamp(fill * n - i)
        shimmer = 0.85 + 0.15 * math.sin(t * 3 + i * 0.7)
        rrect(c, x + pad + k * gw + 3, y + pad + r * gh + 3, gw - 6, gh - 6, 4)
        c.set_source_rgba(ORANGE[0] * shimmer, ORANGE[1] * shimmer, ORANGE[2], (0.10 + 0.55 * on) * a); c.fill()
    if level is not None:
        lw, lh = w - 24, 10
        rrect(c, x + 12, y + h - 22, lw, lh, 5); c.set_source_rgba(1, 1, 1, 0.12 * a); c.fill()
        rrect(c, x + 12, y + h - 22, lw * level, lh, 5); c.set_source_rgba(*lvl_col, a); c.fill()


def icon_lock(c, x, y, s, col, a):
    c.set_line_width(4 * s); c.set_source_rgba(*col, a)
    c.arc(x, y - 6 * s, 15 * s, math.pi, 0); c.line_to(x + 15 * s, y + 2 * s); c.move_to(x - 15 * s, y + 2 * s); c.line_to(x - 15 * s, y - 6 * s); c.stroke()
    rrect(c, x - 22 * s, y, 44 * s, 32 * s, 6 * s); c.fill()
    c.set_source_rgba(0.06, 0.06, 0.07, a); c.arc(x, y + 14 * s, 4.5 * s, 0, 2 * math.pi); c.fill()


def icon_light(c, x, y, s, col, a):
    c.set_line_width(4 * s); c.set_source_rgba(*col, a)
    # headlight: D shape + beams
    c.move_to(x - 4 * s, y - 20 * s); c.curve_to(x - 34 * s, y - 20 * s, x - 34 * s, y + 20 * s, x - 4 * s, y + 20 * s); c.close_path(); c.stroke()
    for k in (-14, 0, 14):
        c.move_to(x + 6 * s, y + k * s); c.line_to(x + 28 * s, y + k * s + 3 * s); c.stroke()


def icon_chip(c, x, y, s, col, a):
    c.set_line_width(3.5 * s); c.set_source_rgba(*col, a)
    rrect(c, x - 20 * s, y - 20 * s, 40 * s, 40 * s, 5 * s); c.stroke()
    rrect(c, x - 9 * s, y - 9 * s, 18 * s, 18 * s, 2 * s); c.fill()
    for k in (-10, 0, 10):
        for (x0, y0, x1, y1) in ((x + k * s, y - 20 * s, x + k * s, y - 29 * s), (x + k * s, y + 20 * s, x + k * s, y + 29 * s),
                                 (x - 20 * s, y + k * s, x - 29 * s, y + k * s), (x + 20 * s, y + k * s, x + 29 * s, y + k * s)):
            c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()


def icon_shield(c, x, y, s, col, a):
    c.set_line_width(4 * s); c.set_source_rgba(*col, a)
    c.move_to(x, y - 26 * s); c.line_to(x + 22 * s, y - 17 * s); c.curve_to(x + 22 * s, y + 6 * s, x + 12 * s, y + 20 * s, x, y + 28 * s)
    c.curve_to(x - 12 * s, y + 20 * s, x - 22 * s, y + 6 * s, x - 22 * s, y - 17 * s); c.close_path(); c.stroke()
    c.move_to(x - 9 * s, y + 1 * s); c.line_to(x - 2 * s, y + 8 * s); c.line_to(x + 11 * s, y - 7 * s); c.stroke()


def icon_power(c, x, y, s, col, a):
    c.set_line_width(5 * s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*col, a)
    c.arc(x, y, 20 * s, -math.pi / 2 + 0.75, -math.pi / 2 - 0.75 + 2 * math.pi); c.stroke()
    c.move_to(x, y - 26 * s); c.line_to(x, y - 4 * s); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)


def icon_check(c, x, y, s, col, a):
    c.set_line_width(4 * s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*col, a)
    c.move_to(x - 9 * s, y); c.line_to(x - 2 * s, y + 7 * s); c.line_to(x + 10 * s, y - 7 * s); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)


def icon_cross(c, x, y, s, col, a):
    c.set_line_width(4 * s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*col, a)
    c.move_to(x - 8 * s, y - 8 * s); c.line_to(x + 8 * s, y + 8 * s); c.move_to(x + 8 * s, y - 8 * s); c.line_to(x - 8 * s, y + 8 * s); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)


# ---------- flows ----------
def path_len(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def path_at(pts, d):
    for i in range(len(pts) - 1):
        L = math.dist(pts[i], pts[i + 1])
        if d <= L or i == len(pts) - 2:
            f = clamp(d / L if L else 0)
            return pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f
        d -= L


def draw_path(c, pts, reveal=1.0):
    L = path_len(pts) * clamp(reveal); acc = 0
    c.move_to(*pts[0])
    for i in range(len(pts) - 1):
        seg = math.dist(pts[i], pts[i + 1])
        if acc + seg >= L:
            f = (L - acc) / seg if seg else 0
            c.line_to(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f); break
        c.line_to(*pts[i + 1]); acc += seg


def flow(c, pts, t, a, col=ORANGE, reveal=1.0, speed=260, gap=46, width=3.0):
    """a cable with travelling energy pulses"""
    c.set_line_width(width); c.set_source_rgba(*col, 0.28 * a); draw_path(c, pts, reveal); c.stroke()
    L = path_len(pts) * clamp(reveal)
    off = (t * speed) % gap
    d = off
    while d < L:
        px, py = path_at(pts, d)
        glow_circle(c, px, py, 14, col, 0.55 * a)
        c.set_source_rgba(1, 0.95, 0.9, 0.95 * a); c.arc(px, py, 3.2, 0, 2 * math.pi); c.fill()
        d += gap


# ---------- full-screen B-roll background ----------
def broll_bg(c, t, a=1.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.055, 0.058, 0.066); g.add_color_stop_rgb(1, 0.018, 0.019, 0.022)
    c.set_source(g); c.paint()
    glow_circle(c, W * 0.5, H * 0.42, 900, RED, 0.07)
    c.set_line_width(1)
    step = 60; off = (t * 8) % step
    for gx in np.arange(-step + off, W + step, step):
        c.set_source_rgba(1, 1, 1, 0.028); c.move_to(gx, 0); c.line_to(gx, H); c.stroke()
    for gy in np.arange(-step + off, H + step, step):
        c.set_source_rgba(1, 1, 1, 0.028); c.move_to(0, gy); c.line_to(W, gy); c.stroke()
    # vignette
    v = cairo.RadialGradient(W / 2, H * 0.45, 300, W / 2, H * 0.45, 1250)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.75)
    c.set_source(v); c.paint()


def header(c, t, t0, kick, title, y=250):
    p = prog(t, t0, .5)
    text(c, 90, y - 4 + 14 * (1 - p), kick.upper(), 22, RED, p, "SemiBold", track=0.18)
    text(c, 88, y + 56 + 14 * (1 - p), title, 54, WHITE, p, "DSemi")
    c.set_source_rgba(1, 1, 1, 0.15 * p); c.rectangle(90, y + 86, 900 * ease_out((t - t0 - .15) / .8), 1.2); c.fill()


def label(c, x, y, k, v, a, align="l", kc=GREY, vc=WHITE, vs=34):
    kicker(c, x, y, k, a, kc, 19, align)
    text(c, x, y + 40, v, vs, vc, a, "DSemi", align=align)


def leader(c, pts, a, col=WHITE, reveal=1.0):
    c.set_line_width(1.6); c.set_source_rgba(*col, 0.55 * a); draw_path(c, pts, reveal); c.stroke()
    if reveal >= .99:
        c.set_source_rgba(*col, a); c.arc(*pts[0], 4.5, 0, 2 * math.pi); c.fill()
