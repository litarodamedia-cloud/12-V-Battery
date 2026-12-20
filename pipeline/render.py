import sys, subprocess, numpy as np, cv2, math, time
sys.path.insert(0, '.')
import timeline as T, events as E, gfx, scenes
from gfx import W, H

R = T.ROOT
cv2.setNumThreads(2)

# ---------------- background plate ----------------
ref = cv2.cvtColor(cv2.imread(R + "/src/bg_ref.png"), cv2.COLOR_BGR2RGB)
sc = H / ref.shape[0] * 1.05
big = cv2.resize(ref, (round(ref.shape[1] * sc), round(ref.shape[0] * sc)), interpolation=cv2.INTER_LANCZOS4)
x0, y0 = 512, 96
BG = big[y0:y0 + H, x0:x0 + W].astype(np.float32) / 255
BG = cv2.GaussianBlur(BG, (0, 0), 2.4)            # gentle lens depth-of-field
BG = np.clip(BG * 0.93, 0, 1)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# subject light shaping (source space): top-lit by spots, falls off toward the bottom & sides
FALL = (1 - 0.30 * np.clip((yy - 1000) / 920, 0, 1) ** 1.2) * (1 - 0.10 * ((xx - 540) / 540) ** 2)
FALL = FALL[..., None]
VIG = (1 - 0.30 * np.clip(((xx - 540) / 760) ** 2 + ((yy - 860) / 1150) ** 2, 0, 1.4) ** 1.2)[..., None]
SIDE_L = np.clip((560 - xx) / 420, 0, 1)[..., None]     # left half -> red shelf glow
SIDE_R = np.clip((xx - 520) / 420, 0, 1)[..., None]     # right half -> red/white neon
RIM_RED = np.array([1.0, 0.16, 0.12], np.float32)
ANCHOR = (540.0, 860.0)


# ---------------- camera ----------------
def zoom_at(ts):
    Z = E.ZOOM
    i = max([j for j, (t0, _, _) in enumerate(Z) if t0 <= ts] or [0])
    t0, z0, ease = Z[i]
    if ease is None:
        return z0                                   # holding after a push target
    if isinstance(ease, float):
        f = gfx.ease_io((ts - t0) / ease)
        if f < 1:
            return zoom_at(t0 - 1e-4) + (z0 - zoom_at(t0 - 1e-4)) * f
        st = t0 + ease
    else:
        st = t0
    if i + 1 < len(Z) and Z[i + 1][2] is None:
        t1, z1, _ = Z[i + 1]
        f = float(np.clip((ts - st) / max(1e-3, t1 - st), 0, 1))
        f = f * f * (3 - 2 * f) * 0.35 + f * 0.65    # mostly linear, soft ends
        return z0 + (z1 - z0) * f
    return z0


def warp(img, z, interp=cv2.INTER_CUBIC):
    if abs(z - 1) < 1e-4: return img
    ax, ay = ANCHOR
    M = np.float32([[z, 0, ax - z * ax], [0, z, ay - z * ay]])
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=cv2.BORDER_REPLICATE)


def blur(x, s, down=4):
    small = cv2.resize(x, (W // down, H // down), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), s / down)
    out = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    return out if out.ndim == x.ndim else out[..., None]


def aroll(src, pha, fgr, z):
    a = pha[..., None]
    w = np.clip((a - 0.88) / 0.1, 0, 1)
    fg = src * w + fgr * (1 - w)
    # --- relight subject to match the dark studio ---
    fg = fg * 0.83 * FALL
    lum = fg.mean(2, keepdims=True)
    fg = lum + (fg - lum) * 0.97                              # tiny desat for cohesion
    fg = fg - 0.55 * np.clip(fg - 0.70, 0, None) ** 2         # roll off the white tee highlights
    fg = np.clip(fg + np.array([0.010, 0.0, -0.004], np.float32) * (1 - lum), 0, 1)
    # rim light from the red set lighting (edge band inside the matte)
    ab = blur(pha, 26, 4)[..., None]
    band = np.clip(a - ab, 0, 1) * 2.4
    rim = band * (0.62 * SIDE_L + 0.50 * SIDE_R)
    fg = 1 - (1 - fg) * (1 - rim * RIM_RED)                   # screen
    # top spot-light kiss on head/shoulders
    top = np.clip(a - np.roll(ab, 18, axis=0), 0, 1) * 1.6 * (yy < 1400)[..., None]
    fg = fg + top * 0.10 * np.array([1.0, 0.97, 0.93], np.float32)
    # --- camera with parallax ---
    zb = 1 + (z - 1) * 0.40
    bg = warp(BG, zb)
    fgp = warp(fg * a, z)
    aw = warp(a, z)[..., None] if warp(a, z).ndim == 2 else warp(a, z)
    aw = np.clip(aw, 0, 1)
    # contact/ambient shadow cast on the wall
    sh = blur(np.roll(np.roll(aw[..., 0], 30, 0), 18, 1), 46, 8)[..., None]
    bg = bg * (1 - 0.42 * sh)
    # light wrap
    wrap = aw * (1 - blur(aw[..., 0], 9, 2)[..., None]) * 1.8
    bgb = blur(bg, 24, 4)
    out = fgp + bg * (1 - aw)
    out = out + np.clip(wrap, 0, 1) * bgb * 0.45
    return np.clip(out, 0, 1)


def grade(img, k):
    img = img * VIG
    # gentle filmic contrast
    img = np.clip(img, 0, 1)
    img = img + 0.06 * (img - 0.5) * (1 - np.abs(img - 0.5) * 2)
    img = 0.012 + img * 0.988                                  # lifted black floor
    # grain (clumpy, luma)
    rng = np.random.default_rng(k)
    g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    img = img + g * 0.011
    return np.clip(img, 0, 1)


def over(base, rgb_pm, alpha):
    return rgb_pm + base * (1 - alpha)


SCRIM = np.clip((yy - 1150) / 770, 0, 1)[..., None] ** 1.4 * 0.62


def broll_alpha(ts, t0, t1):
    fi, fo = .32, .30
    return min(gfx.ease_io((ts - t0) / fi), 1 - gfx.ease_io((ts - (t1 - fo)) / fo))


def frame(k, src, pha, fgr):
    sf = T.out_to_src_frame(k)
    ts = sf / T.FPS
    to = k / T.FPS
    z = zoom_at(ts)
    img = warp(src, z)   # original background (no replacement)
    # full-screen B-roll
    for name, t0, t1 in E.BROLL:
        if t0 <= ts <= t1:
            ba = broll_alpha(ts, t0, t1)
            s, c = gfx.new_surface()
            zz = 1.0 + 0.045 * (1 - gfx.ease_out((ts - t0) / .6)) + 0.03 * (ts - t0) / (t1 - t0)
            c.translate(W / 2, H * .46); c.scale(zz, zz); c.translate(-W / 2, -H * .46)
            (scenes.scene_ev_arch if name == "ev_arch" else scenes.scene_12v)(c, ts)
            rgb, a = gfx.to_rgba(s)
            img = img * (1 - ba) + rgb * ba
    # panels
    s, c = gfx.new_surface()
    scenes.draw_panels(c, ts, E.PANELS)
    rgb, a = gfx.to_rgba(s)
    img = over(img, rgb, a)
    img = grade(img, k)
    # scrim + captions (kept crisp, after grain)
    img = img * (1 - SCRIM)
    s, c = gfx.new_surface()
    scenes.draw_captions(c, ts, to)
    rgb, a = gfx.to_rgba(s)
    if a.max() > 0:
        shadow = np.clip(blur(np.roll(a[..., 0], 4, 0), 9, 2) * 0.75, 0, 1)[..., None]
        img = img * (1 - shadow)
    img = over(img, rgb, a)
    # head/tail fades
    if k < 5: img *= k / 5
    tail = T.OUT_FRAMES - k
    if tail < 14: img *= (tail / 14) ** 1.5
    return img


def readers():
    def p(path, fmt, ch):
        return subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", fmt, "-"],
                                stdout=subprocess.PIPE, bufsize=10 ** 8), ch
    return [p(R + "/src/input.mov", "rgb24", 3), p(R + "/work/pha.mkv", "gray", 1), p(R + "/work/fgr.mkv", "rgb24", 3)]


def run(k0, k1, out_path=None, png=None):
    rd = readers(); pos = -1; cur = [None] * 3
    enc = None
    if out_path:
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30",
                                "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p",
                                "-x264-params", "aq-mode=3", out_path], stdin=subprocess.PIPE)
    t = time.time()
    for k in range(k0, k1):
        sf = T.out_to_src_frame(k)
        while pos < sf:
            for i, (proc, ch) in enumerate(rd):
                b = proc.stdout.read(W * H * ch)
                cur[i] = np.frombuffer(b, np.uint8).reshape(H, W, ch) if ch == 3 else np.frombuffer(b, np.uint8).reshape(H, W)
            pos += 1
        img = frame(k, cur[0].astype(np.float32) / 255, cur[1].astype(np.float32) / 255, cur[2].astype(np.float32) / 255)
        o = (img * 255 + .5).astype(np.uint8)
        if enc: enc.stdin.write(o.tobytes())
        if png: cv2.imwrite(f"{png}/f{k:04d}.png", cv2.cvtColor(o, cv2.COLOR_RGB2BGR))
        if (k - k0) % 50 == 0: print(k, round(time.time() - t, 1), flush=True)
    for p, _ in rd: p.kill()
    if enc: enc.stdin.close(); enc.wait()


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "png":
        frames = [int(x) for x in sys.argv[2].split(",")]
        for f in frames: run(f, f + 1, png=sys.argv[3])
    else:
        run(int(sys.argv[2]), int(sys.argv[3]), out_path=sys.argv[4])
