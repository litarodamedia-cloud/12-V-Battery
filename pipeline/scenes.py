import math, cairo
from gfx import *
import timeline as T

# ======================= B-ROLL 1 : EV architecture =======================
DY = -150   # vertical placement of the car


def car_side(c, a, reveal, t):
    dy = DY
    c.set_line_width(3); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.save()
    # reveal by clipping a growing rect left->right
    c.rectangle(0, 0, 70 + 960 * ease_io(reveal), H); c.clip()
    c.set_source_rgba(*WHITE, 0.82 * a)
    c.move_to(95, 1035 + dy); c.line_to(95, 965 + dy)
    c.curve_to(100, 915 + dy, 130, 885 + dy, 190, 878 + dy)
    c.line_to(255, 870 + dy)
    c.curve_to(330, 805 + dy, 430, 772 + dy, 560, 770 + dy)
    c.curve_to(680, 768 + dy, 745, 820 + dy, 830, 878 + dy)
    c.line_to(950, 900 + dy)
    c.curve_to(995, 910 + dy, 1005, 950 + dy, 1002, 995 + dy)
    c.line_to(1002, 1035 + dy); c.close_path(); c.stroke()
    # glasshouse + belt line
    c.set_line_width(2); c.set_source_rgba(*WHITE, 0.32 * a)
    c.move_to(300, 872 + dy); c.curve_to(360, 818 + dy, 450, 796 + dy, 560, 795 + dy)
    c.curve_to(660, 795 + dy, 720, 835 + dy, 775, 872 + dy); c.close_path(); c.stroke()
    c.move_to(560, 795 + dy); c.line_to(560, 872 + dy); c.stroke()
    c.move_to(255, 905 + dy); c.line_to(940, 925 + dy); c.stroke()
    # ground
    g = cairo.LinearGradient(40, 0, 1040, 0)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(.5, 1, 1, 1, .25 * a); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g); c.rectangle(40, 1140 + dy, 1000, 1.5); c.fill()
    # wheels (painted over the sill line = arches)
    for wx in (265, 830):
        c.set_source_rgba(.03, .032, .036, a); c.arc(wx, 1060 + dy, 92, 0, 2 * math.pi); c.fill()
        c.set_line_width(3); c.set_source_rgba(*WHITE, .8 * a); c.arc(wx, 1060 + dy, 78, 0, 2 * math.pi); c.stroke()
        c.set_line_width(1.5); c.set_source_rgba(*WHITE, .35 * a); c.arc(wx, 1060 + dy, 50, 0, 2 * math.pi); c.stroke()
        for k in range(5):
            ang = k * 2 * math.pi / 5 + t * .6
            c.move_to(wx + 12 * math.cos(ang), 1060 + dy + 12 * math.sin(ang)); c.line_to(wx + 48 * math.cos(ang), 1060 + dy + 48 * math.sin(ang))
        c.stroke()
    c.restore()


def scene_ev_arch(c, t):
    broll_bg(c, t)
    header(c, t, 8.55, "Seni bina kenderaan elektrik", "Bateri utama (HV)")
    dy = DY
    car_side(c, 1, (t - 8.5) / 1.0, t)
    # HV pack in the floor (skateboard)
    pf = prog(t, 9.05, .25)
    if pf > 0:
        fill = clamp((t - 9.05) / .9)
        hv_pack(c, 552, 1000 + dy, 380, 66, pf, fill=fill, cols=12, rows=2, t=t)
        r = prog(t, 9.55, .5)
        leader(c, [(552, 1036 + dy), (552, 1185 + dy)], 1, reveal=r)
        if r > .6:
            a = prog(t, 9.8, .35)
            kicker(c, 540, 1225 + dy, "Bateri voltan tinggi", a, GREY, 20, align="c")
            text(c, 540, 1282 + dy, "400–800V", 48, ORANGE, a, "DSemi", align="c")
    # motor at the rear axle
    rx, ry = 265, 1060 + dy
    if t > 10.9:
        flow(c, [(362, 1010 + dy), (330, 1010 + dy), (300, 1040 + dy)], t, prog(t, 10.9, .3), reveal=prog(t, 10.9, .7), gap=30, speed=160)
    ma = prog(t, 12.45, .35)
    if ma > 0:
        glow_circle(c, rx, ry, 120, ORANGE, .30 * ma)
        c.set_line_width(3); c.set_source_rgba(*ORANGE, ma); c.arc(rx, ry, 34, 0, 2 * math.pi); c.stroke()
        for k in range(8):
            ang = k * math.pi / 4 + t * 5
            c.move_to(rx + 12 * math.cos(ang), ry + 12 * math.sin(ang)); c.line_to(rx + 28 * math.cos(ang), ry + 28 * math.sin(ang))
        c.set_line_width(2.5); c.stroke()
        r = prog(t, 12.6, .5)
        leader(c, [(rx, ry - 36), (rx, 700 + dy), (rx - 120, 700 + dy)], ma, reveal=r)
        if r > .6:
            a2 = prog(t, 12.85, .35)
            kicker(c, 92, 620 + dy, "Penggerak", a2, GREY, 19)
            text(c, 90, 668 + dy, "Motor elektrik", 34, WHITE, a2, "DSemi")
    # front power electronics / HV system
    ha = prog(t, 13.68, .35)
    if ha > 0:
        fx, fy = 880, 965 + dy
        flow(c, [(742, 1000 + dy), (800, 1000 + dy), (830, 975 + dy)], t, ha, reveal=prog(t, 13.68, .6), gap=30, speed=160)
        rrect(c, fx - 52, fy - 26, 104, 52, 8); c.set_source_rgba(.08, .08, .09, .95 * ha); c.fill_preserve()
        c.set_line_width(2.4); c.set_source_rgba(*ORANGE, ha); c.stroke()
        text(c, fx, fy + 8, "HV", 22, ORANGE, ha, "DSemi", align="c")
        r = prog(t, 13.8, .5)
        leader(c, [(fx, fy - 28), (fx, 700 + dy), (fx + 110, 700 + dy)], ha, reveal=r)
        if r > .6:
            a3 = prog(t, 14.0, .35)
            kicker(c, 990, 620 + dy, "Inverter · aircond · pengecas", a3, GREY, 19, align="r")
            text(c, 990, 668 + dy, "Sistem voltan tinggi", 34, WHITE, a3, "DSemi", align="r")


# ======================= B-ROLL 2 : what the 12V battery powers =======================
NODES = [("Central locking", icon_lock, (265, 640), 21.45),
         ("Lampu", icon_light, (815, 640), 22.55),
         ("Komputer kereta", icon_chip, (265, 1160), 23.42),
         ("Sistem keselamatan", icon_shield, (815, 1160), 25.25)]


def scene_12v(c, t):
    broll_bg(c, t)
    header(c, t, 20.05, "Sistem elektrik 12V", "Bateri 12V")
    bc = (540, 900)
    ba = prog(t, 20.1, .45)
    for name, ic, (nx, ny), t0 in NODES:
        na = prog(t, t0, .35)
        if na <= 0: continue
        dx = 0 if True else 0
        pts = [(bc[0] + (-95 if nx < 540 else 95), bc[1] + (-40 if ny < bc[1] else 40)), (nx, bc[1] + (-40 if ny < bc[1] else 40)), (nx, ny + (75 if ny < bc[1] else -75))]
        flow(c, pts, t, na, col=RED_HI, reveal=prog(t, t0 - .05, .5), speed=300, gap=52, width=2.5)
        glow_circle(c, nx, ny, 130, RED, .14 * na)
        c.set_source_rgba(.07, .075, .085, .96 * na); c.arc(nx, ny, 70, 0, 2 * math.pi); c.fill_preserve()
        c.set_line_width(2.2); c.set_source_rgba(*WHITE, .35 * na); c.stroke()
        c.set_line_width(2.6); c.set_source_rgba(*RED, na); c.arc(nx, ny, 70, -math.pi / 2, -math.pi / 2 + 2 * math.pi * prog(t, t0, .6)); c.stroke()
        ic(c, nx, ny, 1.25, WHITE, na)
        ly = ny + 125 if ny > bc[1] else ny - 105
        text(c, nx, ly + 10 * (1 - na), name, 30, WHITE, na, "DSemi", align="c")
    if ba > 0:
        battery12v(c, bc[0], bc[1] + 20 * (1 - ba), 1.55, ba, glow=1.0 + .25 * math.sin(t * 3))
        text(c, bc[0], bc[1] + 150, "AUXILIARY · 12 VOLT", 19, GREY, ba, "SemiBold", track=.16, align="c")


# ======================= PANELS over the speaker =======================
def panel_p12v(c, t, a, y):
    x, w, h = 140, 800, 250
    card(c, x, y, w, h, a)
    battery12v(c, x + 150, y + h / 2 + 4, 1.0, a, glow=.6)
    kicker(c, x + 285, y + 88, "Bateri kecil", a)
    text(c, x + 283, y + 145, "Bateri 12V", 50, WHITE, a, "DSemi")
    text(c, x + 285, y + 190, "Auxiliary battery", 26, GREY, a, "Medium")


def panel_phv(c, t, a, y):
    x, w, h = 140, 800, 250
    card(c, x, y, w, h, a)
    hv_pack(c, x + 150, y + h / 2, 170, 150, a, fill=clamp((t - 5.25) / .6), cols=5, rows=3, t=t)
    kicker(c, x + 285, y + 88, "Bateri besar", a, ORANGE)
    text(c, x + 283, y + 145, "Bateri HV", 50, WHITE, a, "DSemi")
    text(c, x + 285, y + 190, "Voltan tinggi · 400–800V", 26, GREY, a, "Medium")


def panel_compare(c, t, a, y):
    x, w, h = 50, 980, 318
    card(c, x, y, w, h, a)
    cl, cr = x + w * .25, x + w * .75
    hv_pack(c, cl, y + 92, 140, 104, a, fill=clamp((t - 27.7) / .6), cols=5, rows=3, t=t)
    kicker(c, cl, y + 190, "Bateri besar", a, ORANGE, align="c")
    text(c, cl, y + 240, "400–800V", 44, WHITE, a, "DSemi", align="c")
    text(c, cl, y + 282, "Tenaga untuk kereta bergerak", 23, GREY, a, "Medium", align="c")
    c.set_source_rgba(1, 1, 1, .12 * a); c.rectangle(x + w / 2, y + 50, 1.2, h - 100); c.fill()
    ra = a * prog(t, 31.46, .4)
    if ra > 0:
        oy = 14 * (1 - prog(t, 31.46, .4))
        battery12v(c, cr, y + 92 + oy, .70, ra, glow=.5)
        kicker(c, cr, y + 190 + oy, "Bateri 12V", ra, RED_HI, align="c")
        text(c, cr, y + 240 + oy, "12V", 44, WHITE, ra, "DSemi", align="c")
        text(c, cr, y + 282 + oy, "Hidupkan & kendalikan elektronik", 23, GREY, ra, "Medium", align="c")
    else:
        text(c, cr, y + 175, "vs", 34, DIM, a, "Light", align="c")


def panel_fail(c, t, a, y):
    x, w, h = 50, 980, 340
    card(c, x, y, w, h, a)
    cl, cr = x + w * .25, x + w * .75
    lvl = 0.72 * (1 - ease_io((t - 39.6) / 1.6))
    col = WHITE if lvl > .3 else RED_HI
    battery12v(c, cl, y + 98, .82, a, level=lvl, lvl_col=col)
    bad = prog(t, 40.3, .3)
    kicker(c, cl, y + 196, "Bateri 12V", a, GREY, align="c")
    st = "Rosak / habis" if bad > 0 else f"{int(round(lvl * 100))}%"
    text(c, cl, y + 244, st, 36, RED_HI if bad > 0 else WHITE, a, "DSemi", align="c")
    if bad > 0:
        c.set_source_rgba(*RED, .18 * bad * a); c.arc(cl + 88, y + 50, 20, 0, 2 * math.pi); c.fill()
        icon_cross(c, cl + 88, y + 50, .9, RED_HI, bad * a)
    c.set_source_rgba(1, 1, 1, .12 * a); c.rectangle(x + w / 2, y + 40, 1.2, 220); c.fill()
    ra = a * prog(t, 41.84, .4)
    if ra > 0:
        hv_pack(c, cr, y + 96, 160, 118, ra, fill=1, cols=5, rows=3, t=t, level=clamp((t - 41.9) / .6), lvl_col=GREEN)
        kicker(c, cr, y + 196, "Bateri utama EV", ra, GREY, align="c")
        text(c, cr, y + 244, "Penuh · 100%", 36, WHITE, ra, "DSemi", align="c")
        c.set_source_rgba(*GREEN, .16 * ra); c.arc(cr + 104, y + 44, 20, 0, 2 * math.pi); c.fill()
        icon_check(c, cr + 104, y + 44, .9, GREEN, ra)
    fa = a * prog(t, 45.02, .25)
    if fa > 0:
        c.set_source_rgba(*RED, .16 * fa); rrect(c, x + 24, y + h - 66, w - 48, 48, 14); c.fill()
        c.set_line_width(1.5); c.set_source_rgba(*RED, .6 * fa); rrect(c, x + 24, y + h - 66, w - 48, 48, 14); c.stroke()
        icon_power(c, x + 72, y + h - 42, .58, RED_HI, fa)
        kicker(c, x + 104, y + h - 34, "Kereta tak boleh dihidupkan", fa, RED_HI, 21)


PANEL_FN = {"p12v": (panel_p12v, 120), "phv": (panel_phv, 120), "compare": (panel_compare, 62), "fail": (panel_fail, 52)}


def draw_panels(c, t, panels):
    for name, t0, t1 in panels:
        if t0 - .05 <= t <= t1 + .05:
            a = window(t, t0, t1, .4, .28)
            if a <= 0: continue
            fn, y = PANEL_FN[name]
            c.save(); c.push_group()
            fn(c, t, 1.0, y + 22 * (1 - prog(t, t0, .45)))
            c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()


# ======================= CAPTIONS =======================
HILITE = {5, 10, 11, 20, 21, 29, 30, 33, 34, 37, 59, 60, 68, 86, 87, 89, 99, 100, 101, 102, 120, 124}


def build_chunks(words):
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        txt = " ".join(words[j]["w"] for j in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        brk = w["w"][-1] in ".,?!" or len(txt) > 22 or len(cur) >= 5
        if nxt and len(txt) + 1 + len(nxt["w"]) > 27: brk = True
        if brk or nxt is None:
            chunks.append(cur); cur = []
    out = []
    for k, ch in enumerate(chunks):
        s = words[ch[0]]["s"] - .06
        e = (words[chunks[k + 1][0]]["s"] - .06) if k + 1 < len(chunks) else words[ch[-1]]["e"] + .5
        e = min(e, words[ch[-1]]["e"] + .9)
        out.append((s, e, ch))
    return out


CH = build_chunks(T.WORDS)


def draw_captions(c, t_src, t_out):
    """t_src used for word matching; returns nothing"""
    for s, e, ch in CH:
        if not (s <= t_src < e): continue
        a = window(t_src, s, e, .14, .08)
        # premium: plain, centered, keywords in red
        size = 50
        y = 1445 + 9 * (1 - prog(t_src, s, .2))
        parts = []
        for j in ch:
            w = T.WORDS[j]["w"].rstrip(".,")
            hl = j in HILITE
            font(c, size, "SemiBold" if hl else "Medium")
            parts.append((w, hl, c.text_extents(w + " ").x_advance))
        font(c, size, "Medium"); sp = c.text_extents(" ").x_advance
        tw = sum(p[2] for p in parts) - sp
        x = 540 - tw / 2
        for w, hl, adv in parts:
            text(c, x, y, w, size, RED_HI if hl else WHITE, a, "SemiBold" if hl else "Medium")
            x += adv
