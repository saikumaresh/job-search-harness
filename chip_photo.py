"""Code-generated cinematic macro of a GPU chip: green LEDs, one red LED with a crack.
Single hero image + 3 micro animations (red LED pulse, dust drift, light sweep). No AI image model."""
import cv2, numpy as np, math, os, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
T = 2000                     # top-down texture size
rng = np.random.default_rng(11)
OUT = "/home/claude/kernels-photo"

# ---------------- 1. top-down texture ----------------
tex = np.zeros((T, T, 3), np.uint8)
noise = rng.normal(0, 6, (T, T)).astype(np.float32)
noise = cv2.GaussianBlur(noise, (0, 0), 1.2)
base = np.dstack([18 + noise, 22 + noise, 16 + noise])          # BGR near-black green board
tex[:] = np.clip(base, 0, 255).astype(np.uint8)

# copper traces (Manhattan)
for _ in range(260):
    x, y = int(rng.integers(0, T)), int(rng.integers(0, T))
    col = tuple(int(v) for v in (52 + rng.integers(0, 20), 58 + rng.integers(0, 20), 46 + rng.integers(0, 14)))
    w = int(rng.choice([2, 3, 4, 6]))
    for _ in range(int(rng.integers(2, 6))):
        L = int(rng.integers(60, 420))
        if rng.random() < .5: nx, ny = x + int(rng.choice([-1, 1])) * L, y
        else: nx, ny = x, y + int(rng.choice([-1, 1])) * L
        cv2.line(tex, (x, y), (nx, ny), col, w, cv2.LINE_AA)
        if rng.random() < .4: cv2.circle(tex, (nx, ny), w + 3, (70, 78, 64), -1, cv2.LINE_AA)
        x, y = nx, ny

# small SMD parts around
for _ in range(140):
    x, y = int(rng.integers(80, T - 80)), int(rng.integers(80, T - 80))
    if 380 < x < 1620 and 380 < y < 1620: continue
    ww, hh = (int(rng.integers(18, 40)), int(rng.integers(10, 20)))
    if rng.random() < .5: ww, hh = hh, ww
    cv2.rectangle(tex, (x, y), (x + ww, y + hh), (24, 26, 28), -1)
    cv2.rectangle(tex, (x, y), (x + max(4, ww // 5), y + hh), (150, 150, 140), -1)
    cv2.rectangle(tex, (x + ww - max(4, ww // 5), y), (x + ww, y + hh), (150, 150, 140), -1)

# package and die
P0, P1 = 450, 1550
D0, D1 = 680, 1320
pkg = tex[P0:P1, P0:P1]
pkg[:] = (30, 30, 28)
pkg[:] = np.clip(pkg.astype(np.int16) + (rng.normal(0, 4, pkg.shape[:2])[..., None]).astype(np.int16), 0, 255).astype(np.uint8)
die = tex[D0:D1, D0:D1]
g = np.linspace(0, 1, D1 - D0)
sheen = (np.outer(g, 1 - g) * 70).astype(np.float32)
die[:] = np.clip(np.dstack([34 + sheen, 32 + sheen, 30 + sheen]), 0, 255).astype(np.uint8)
for k in range(0, D1 - D0, 14):                                   # micro grid
    die[k:k + 1, :] = (die[k:k + 1, :] * .78).astype(np.uint8)
    die[:, k:k + 1] = (die[:, k:k + 1] * .78).astype(np.uint8)
for k in range(0, D1 - D0, 112):
    die[k:k + 2, :] = (die[k:k + 2, :] * .55).astype(np.uint8)
    die[:, k:k + 2] = (die[:, k:k + 2] * .55).astype(np.uint8)

rim = np.zeros((T, T), np.uint8)                                  # edges that catch the cyan light
cv2.rectangle(rim, (P0, P0), (P1, P1), 255, 7)
cv2.rectangle(rim, (D0, D0), (D1, D1), 200, 4)

emis_g = np.zeros((T, T), np.uint8)
emis_r = np.zeros((T, T), np.uint8)
leds = []
step = 46
for side in range(4):
    for i in range(D0 + 20, D1 - 20, step):
        if side == 0: c = (i, D0 - 70)
        elif side == 1: c = (i, D1 + 70)
        elif side == 2: c = (D0 - 70, i)
        else: c = (D1 + 70, i)
        leds.append(c)
RED = leds[len(leds) // 4 + 6]                                    # one on the near (bottom) row
for c in leds:
    x, y = c
    cv2.rectangle(tex, (x - 9, y - 6), (x + 9, y + 6), (20, 24, 20), -1)
    tgt = emis_r if c == RED else emis_g
    cv2.rectangle(tgt, (x - 7, y - 4), (x + 7, y + 4), 255, -1) if c != RED else cv2.rectangle(tgt, (x - 10, y - 6), (x + 10, y + 6), 255, -1)

# crack from the red LED into the die
crack = np.zeros((T, T), np.uint8)
def walk(x, y, ang, n, width):
    for _ in range(n):
        ang += rng.normal(0, .35)
        nx, ny = x + 14 * math.cos(ang), y + 14 * math.sin(ang)
        cv2.line(crack, (int(x), int(y)), (int(nx), int(ny)), 255, width, cv2.LINE_AA)
        if rng.random() < .07 and width > 1: walk(nx, ny, ang + rng.choice([-.9, .9]), n // 2, width - 1)
        x, y = nx, ny
walk(RED[0], RED[1] - 8, -math.pi / 2 - .3, 38, 2)
walk(RED[0], RED[1] - 8, -math.pi / 2 + .5, 22, 2)
tex[crack > 0] = (tex[crack > 0] * .25).astype(np.uint8)

# ---------------- 2. perspective (low camera angle) ----------------
src = np.float32([[0, 0], [T, 0], [T, T], [0, T]])
dst = np.float32([[250, 610], [W - 150, 630], [W + 980, H + 560], [-980, H + 480]])
M = cv2.getPerspectiveTransform(src, dst)
warp = lambda a, interp=cv2.INTER_AREA: cv2.warpPerspective(a, M, (W, H), flags=interp, borderValue=0)
LIFT = 46
Ml = np.array([[1,0,0],[0,1,-LIFT],[0,0,1]], np.float64) @ M
board = cv2.warpPerspective(tex, M, (W, H), flags=cv2.INTER_AREA)
pk = np.zeros_like(tex); pk[P0:P1, P0:P1] = tex[P0:P1, P0:P1]
pmask_top = np.zeros((T, T), np.uint8); pmask_top[P0:P1, P0:P1] = 255
pk_w = cv2.warpPerspective(pk, Ml, (W, H), flags=cv2.INTER_AREA)
pm_w = cv2.warpPerspective(pmask_top, Ml, (W, H), flags=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
def tp(Mx, x, y):
    v = Mx @ np.array([x, y, 1.0]); return v[:2] / v[2]
# front face quad (between lifted and board front edges) + right face
fl, fr = tp(Ml, P0, P1), tp(Ml, P1, P1); bl, br = tp(M, P0, P1), tp(M, P1, P1)
side = np.zeros((H, W, 3), np.uint8)
cv2.fillPoly(side, [np.int32([fl, fr, br, bl])], (40, 38, 34), cv2.LINE_AA)
rtop, rbot = tp(Ml, P1, P0), tp(M, P1, P0)
cv2.fillPoly(side, [np.int32([tp(Ml,P1,P0), fr, br, rbot])], (26, 25, 23), cv2.LINE_AA)
sm = (side.sum(2) > 0).astype(np.float32)[..., None]
img = board.astype(np.float32) * (1 - sm) + side.astype(np.float32) * sm
img = img * (1 - pm_w) + pk_w.astype(np.float32) * pm_w
front_edge = np.zeros((H, W), np.uint8); cv2.line(front_edge, tuple(np.int32(fl)), tuple(np.int32(fr)), 255, 3, cv2.LINE_AA)
cv2.line(front_edge, tuple(np.int32(fr)), tuple(np.int32(rtop)), 255, 3, cv2.LINE_AA)
warpL = lambda a: cv2.warpPerspective(a, Ml, (W, H), flags=cv2.INTER_AREA)
rimw = np.maximum(warpL(rim).astype(np.float32) / 255, front_edge.astype(np.float32) / 255)
eg = warpL(emis_g).astype(np.float32) / 255
er = warpL(emis_r).astype(np.float32) / 255
cw = warpL(crack).astype(np.float32) / 255
diemask = warpL(cv2.rectangle(np.zeros((T, T), np.uint8), (D0, D0), (D1, D1), 255, -1)).astype(np.float32) / 255
pkgmask = warpL(cv2.rectangle(np.zeros((T, T), np.uint8), (P0, P0), (P1, P1), 255, -1)).astype(np.float32) / 255
rx, ry = tp(Ml, RED[0], RED[1])
rx, ry = int(rx), int(ry)

# lighting: falloff with distance from the red LED + overall front-to-back
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt((xx - rx) ** 2 + ((yy - ry) * 1.3) ** 2)
light = .55 + .9 * np.exp(-d / 520)
light *= np.clip((yy - 480) / 500, 0, 1) ** .8
img *= light[..., None]

# depth of field around the LED row
blur = cv2.GaussianBlur(img, (0, 0), 7)
focus = np.exp(-((yy - ry) / 170) ** 2)
img = img * focus[..., None] + blur * (1 - focus[..., None])

# cyan rim highlights
rim_glow = cv2.GaussianBlur(rimw, (0, 0), 2.5) * (.6 + .6 * np.clip((xx - 200) / 900, 0, 1))
CYAN = np.array([255, 225, 70], np.float32)          # BGR
img += rim_glow[..., None] * CYAN * 1.1

base_img = np.clip(img, 0, 255)

# emissive layers (bloom computed at quarter size)
def bloom(m, sigma):
    s = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), sigma / 4)
    return cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR)
GREEN = np.array([90, 255, 70], np.float32)
REDC = np.array([60, 70, 255], np.float32)
green_layer = (eg[..., None] * np.array([170, 255, 160], np.float32) +
               bloom(eg, 10)[..., None] * GREEN * 2.2 + bloom(eg, 40)[..., None] * GREEN * 1.4)
red_core = er[..., None] * np.array([210, 220, 255], np.float32)
red_bloom = bloom(er, 12)[..., None] * REDC * 3.5 + bloom(er, 60)[..., None] * REDC * 2.2
spill = np.exp(-(((xx - rx) / 330) ** 2 + ((yy - ry) / 170) ** 2))[..., None] * REDC * .55
crack_glow = (cw * 1.6 * np.exp(-d / 300) + bloom(cw, 2) * .6 * np.exp(-d / 200))[..., None] * np.array([90, 110, 255], np.float32)

# light sweep band, masked to package top
def sweep(phase):
    cx = -300 + phase * (W + 600)
    band = np.exp(-(((xx - cx) + (yy - 900) * .45) / 70) ** 2)
    return (band * pkgmask * .22)[..., None] * np.array([255, 240, 200], np.float32)

# dust
NP = 140
dust = [(rng.uniform(0, W), rng.uniform(80, H), rng.uniform(.6, 3.2), rng.uniform(0, 2 * math.pi), rng.uniform(10, 34)) for _ in range(NP)]
bokeh = [(rng.uniform(0, W), rng.uniform(300, H), rng.uniform(10, 26), rng.uniform(0, 2 * math.pi)) for _ in range(9)]

vign = (1 - .75 * np.clip((np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * .55) / H) ** 2) - .25) / .5, 0, 1)).astype(np.float32)

# ---------------- 3. type overlay (static) ----------------
FB = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
mono_c = [p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",) if os.path.exists(p)]
fh = ImageFont.truetype(FB, 132); fs = ImageFont.truetype(mono_c[0] if mono_c else FB, 26); fn = ImageFont.truetype(FB, 22)
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
dr.text((64, 92), "AI-WRITTEN GPU CODE  /  NVIDIA STUDY", font=fs, fill=(200, 210, 215, 230))
dr.text((W - 64, 92), "Sai Kumaresh", font=fn, fill=(230, 230, 230, 150), anchor="ra")
dr.text((60, 150), "ALL TESTS", font=fh, fill=(245, 245, 242, 255))
dr.text((60, 285), "PASSED.", font=fh, fill=(245, 245, 242, 255))
red_txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(red_txt).text((60, 420), "STILL UNSAFE.", font=ImageFont.truetype(FB, 104), fill=(255, 62, 52, 255))
ov_np = np.asarray(ov).astype(np.float32); rt_np = np.asarray(red_txt).astype(np.float32)
rt_glow = cv2.GaussianBlur(rt_np[..., 3], (0, 0), 14) / 255

# ---------------- 4. frames ----------------
FPS, SEC = 25, 6
def frame(i):
    t = i / FPS; ph = 2 * math.pi * t / SEC
    pulse = .72 + .28 * (.5 + .5 * math.sin(ph * 3)) + (.25 if (i % 50) in (17, 18) else 0)   # breathing + a flicker
    f = base_img + green_layer * (.95 + .05 * math.sin(ph * 2)) + (red_core + red_bloom + spill) * pulse + crack_glow * pulse
    f = f + sweep((t % SEC) / SEC)
    f *= vign[..., None]
    f = np.clip(f, 0, 255)
    # dust
    layer = np.zeros((H, W), np.float32)
    for (x, y, r, a, amp) in dust:
        px = int(x + amp * math.cos(ph + a)); py = int(y + amp * .6 * math.sin(ph + a))
        cv2.circle(layer, (px % W, py % H), max(1, int(r)), .5 + .5 * math.sin(ph * 2 + a), -1, cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer, (0, 0), 1.1)
    bk = np.zeros((H, W), np.float32)
    for (x, y, r, a) in bokeh:
        cv2.circle(bk, (int(x + 18 * math.cos(ph + a)), int(y + 12 * math.sin(ph + a))), int(r), .22, -1, cv2.LINE_AA)
    bk = cv2.GaussianBlur(bk, (0, 0), 6)
    f += (layer * 70 + bk * 90)[..., None] * np.array([.9, .95, 1.0], np.float32)
    # text: white + red with pulsing glow
    a = ov_np[..., 3:4] / 255
    f = f * (1 - a) + ov_np[..., :3][..., ::-1] * a
    f += (rt_glow * 120 * pulse)[..., None] * np.array([40, 50, 255], np.float32) / 255
    ar = rt_np[..., 3:4] / 255
    f = f * (1 - ar) + rt_np[..., :3][..., ::-1] * ar
    # grain
    f += rng.normal(0, 5, (H, W, 1)).astype(np.float32)
    return np.clip(f, 0, 255).astype(np.uint8)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "still":
        cv2.imwrite(f"{OUT}/still.png", frame(17)); sys.exit()
    d = f"{OUT}/frames"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i in range(FPS * SEC):
        cv2.imwrite(f"{d}/f{i:04d}.jpg", frame(i), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(f"{OUT}/cover-portrait.png", frame(17))
    subprocess.run(f"ffmpeg -y -loglevel error -framerate {FPS} -i {d}/f%04d.jpg -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -movflags +faststart {OUT}/cover-portrait-animated.mp4", shell=True, check=True)
    subprocess.run(f"ffmpeg -y -loglevel error -i {OUT}/cover-portrait-animated.mp4 -vf 'fps=15,scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse=dither=bayer:bayer_scale=4' -loop 0 {OUT}/cover-portrait-animated.gif", shell=True, check=True)
    print("done")
