"""Animate a still background in code: red alarm pulse + bloom, drifting haze, glints on glass.
Loops cleanly on PERIOD-second cycles."""
import numpy as np, os, sys, math
from PIL import Image, ImageFilter

SRC = "/home/claude/palantir-article/bg/bg0.png"
OUTD = "/home/claude/palantir-article/bg/frames0"


def prepare(width=1600, height=900):
    im = Image.open(SRC).convert("RGB")
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    top = (im.height - height) // 2
    im = im.crop((0, top, width, top + height))
    a = np.asarray(im).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = np.clip((r - np.maximum(g, b)) * 2.2, 0, 1)                       # where the red light lives
    red_img = Image.fromarray((red * 255).astype(np.uint8))
    bloom = np.asarray(red_img.filter(ImageFilter.GaussianBlur(width / 40))).astype(np.float32) / 255
    rng = np.random.default_rng(7)
    # haze: two layers of soft noise, tiled 2x wide so it can scroll and wrap
    def noise(scale):
        n = rng.random((height // scale + 2, (2 * width) // scale + 2)).astype(np.float32)
        n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((2 * width, height), Image.BICUBIC)
                       .filter(ImageFilter.GaussianBlur(width / 60))).astype(np.float32) / 255
        return (n - n.mean()) / (n.std() + 1e-6)
    haze1, haze2 = noise(60), noise(25)
    # glints: bright small specks in the right half (the flying glass)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    ys, xs = np.where((lum > .72) & (np.arange(width)[None, :] > width * .5))
    pick = rng.choice(len(xs), size=min(70, len(xs)), replace=False) if len(xs) else []
    glints = [(xs[i], ys[i], rng.random() * 2 * math.pi, 2 + rng.random() * 4) for i in pick]
    # vertical falloff so haze sits low in the aisle
    yy = np.linspace(0, 1, height)[:, None]
    haze_mask = np.clip((yy - .25) * 1.4, 0, 1) * np.clip(1 - np.abs(np.linspace(-1, 1, width)[None, :] + .2), 0, 1)
    return dict(a=a, red=red, bloom=bloom, haze1=haze1, haze2=haze2, glints=glints, haze_mask=haze_mask, w=width, h=height)


def frame(P, t, period=1.6):
    a = P["a"].copy(); w, h = P["w"], P["h"]
    ph = 2 * math.pi * t / period
    pulse = .5 + .5 * math.sin(ph)                    # 0..1 alarm pulse
    pulse = pulse ** 1.6
    flick = 1 - .25 * (1 if int(t * 25) % 47 in (0, 1) else 0)   # rare quick flicker
    k = (.75 + .7 * pulse) * flick
    # red light breathes: scale the red-lit pixels and add bloom in red
    a = a * (1 - P["red"][..., None] * (1 - k) * .9)
    a[..., 0] += P["bloom"] * .55 * pulse * flick
    a[..., 1] += P["bloom"] * .05 * pulse
    # haze drift (wraps every 2 periods across the width)
    sx = int((t / (period * 4)) * w) % w
    hz = .55 * np.roll(P["haze1"], -sx, axis=1)[:, :w] + .45 * np.roll(P["haze2"], -int(sx * 1.7) % w, axis=1)[:, :w]
    hz = np.clip(hz * .5 + .5, 0, 1) * P["haze_mask"] * .10
    a += hz[..., None] * np.array([.75, .78, .85], np.float32)
    a[..., 0] += hz * .25 * pulse                     # haze catches the red light
    a = np.clip(a, 0, 1)
    img = Image.fromarray((a * 255).astype(np.uint8))
    # glints
    if P["glints"]:
        g = np.zeros((h, w), np.float32)
        for x, y, p0, rad in P["glints"]:
            s = max(0, math.sin(ph * 1.5 + p0)) ** 8
            if s < .05: continue
            x0, x1, y0, y1 = max(0, x - 8), min(w, x + 9), max(0, y - 8), min(h, y + 9)
            yy, xx = np.mgrid[y0:y1, x0:x1]
            g[y0:y1, x0:x1] += s * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * (rad / 2) ** 2))
        b = np.asarray(img).astype(np.float32) / 255 + np.clip(g, 0, 1)[..., None]
        img = Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8))
    return img


if __name__ == "__main__":
    total = float(sys.argv[1]); fps = int(sys.argv[2])
    os.makedirs(OUTD, exist_ok=True)
    P = prepare()
    n = int(round(total * fps))
    for i in range(n):
        frame(P, i / fps).save(f"{OUTD}/b{i:04d}.jpg", quality=88)
    Ph = prepare(3200, 1800)
    frame(Ph, 3.1).save(f"{OUTD}/poster_hi.jpg", quality=90)
    print(n, "frames")
