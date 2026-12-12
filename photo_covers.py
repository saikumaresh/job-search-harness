"""Photo-led thumbnail covers: generated cinematic scene + <=5 huge words + one slam at 0.8s."""
import sys, os, base64, io, math
sys.path.insert(0, "/home/claude/brand")
from swiss import S, page, at, rise, wipe, typed, build, render, bump, clamp, progress_bar
from PIL import Image

OUT = "/home/claude/palantir-article/img"; PREV = "/home/claude/palantir-article/preview"; BG = "/home/claude/palantir-article/bg"
PAPER, INK, BLUE = S["paper"], S["ink"], S["blue"]
FPS, HOLD, RESET, TOTAL = 25, 3.2, 0.4, 2.8
W, H, M = 1600, 900, 60
_cache = {}


def bg_uri(n, width):
    key = (n, width)
    if key not in _cache:
        im = Image.open(f"{BG}/bg{n}.png").convert("RGB")
        im = im.resize((width, round(im.height * width / im.width)))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=86)
        _cache[key] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    return _cache[key]


FR = "/home/claude/palantir-article/bg/frames0"
_fcache = {}


def frame_uri(t0, hi=False):
    if hi:
        path = f"{FR}/poster_hi.jpg"
    else:
        n = len([f for f in os.listdir(FR) if f.startswith("b")])
        path = f"{FR}/b{min(int(round(t0 * FPS)), n - 1):04d}.jpg"
    if path not in _fcache:
        _fcache.clear() if len(_fcache) > 4 else None
        _fcache[path] = "data:image/jpeg;base64," + base64.b64encode(open(path, "rb").read()).decode()
    return _fcache[path]


def cover(t0, n, hi=False):
    t = min(t0, TOTAL); ti = min(t0, TOTAL + HOLD)
    push = 1 + .06 * clamp(t0 / (TOTAL + HOLD))          # slow push-in, never stops during the hold
    p_fixed, p_strike, p_slam = at(t, .05, .35), at(t, .72, .2), at(t, .8, .2)
    scale = 1.14 - .14 * p_slam
    shake = 6 * math.sin(t * 90) * (1 - p_slam) if .8 < t < 1.0 else 0
    p_dates, p_lab, p_cta = at(t, 1.2, .6), at(t, 1.0, .4), at(t, 1.6, .4)
    nudge = 8 * sum(bump(ti, TOTAL + .6 + k * 1.2, .4) for k in range(3)) if t >= TOTAL else 0
    blink = 1 if (ti * 2) % 1 < .5 else 0
    dates = typed("2026-07-05 → 2026-07-11", p_dates)
    body = f'''<div style="position:absolute;inset:0;overflow:hidden;background:{INK}">
<img src="{frame_uri(t0, hi) if n == "a0" else bg_uri(n, 3200 if hi else 1600)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale({push});transform-origin:72% 45%"></div>
<div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(11,11,11,.92) 0%,rgba(11,11,11,.7) 38%,rgba(11,11,11,0) 66%)"></div>
<div style="position:absolute;inset:{M}px;display:flex;flex-direction:column;transform:translateX({shake}px)">
<div style="display:flex;justify-content:space-between;align-items:baseline"><div class="v" style="font-size:42px;color:{PAPER};opacity:{p_lab}">OpenAI &#183; Hugging Face</div>
<span class="lbl" style="font-size:20px;color:{PAPER};opacity:{.72 * p_lab};letter-spacing:.02em">Sai Kumaresh</span></div>
<div style="margin-top:auto;position:relative;align-self:flex-start">
<div class="h" style="font-size:236px;color:{PAPER};line-height:.86">{rise("FIXED.", p_fixed, 120)}</div>
<div style="position:absolute;left:-10px;top:50%;height:22px;width:calc({p_strike * 100}% + 20px);background:{BLUE}"></div></div>
<div style="margin-top:26px;align-self:flex-start;background:{BLUE};padding:16px 30px 24px;transform:scale({scale});transform-origin:left center;opacity:{min(1, p_slam * 4)}">
<div class="h" style="font-size:156px;color:{PAPER};line-height:.86">BREACHED.</div></div>
<div style="margin-top:44px;display:flex;justify-content:space-between;align-items:baseline">
<span class="mono" style="font-size:28px;color:{PAPER}">{dates}<span style="opacity:{blink if p_dates > 0 else 0}">&#9613;</span></span>
<span class="v" style="font-size:30px;color:{PAPER};opacity:{p_cta}">Read the story <span style="display:inline-block;transform:translateX({nudge}px)">→</span></span></div></div>
{progress_bar(t, TOTAL, W)}'''
    if t0 > TOTAL + HOLD:
        p = clamp((t0 - TOTAL - HOLD) / RESET)
        body += f'<div style="position:absolute;inset:0;background:{INK};clip-path:{wipe(p)}"></div>'
    return page(W, H, body)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "static" in args:
        render([(f"{OUT}/photo-cover-{n}.png", cover(TOTAL + .3, n, hi=True), W, H) for n in range(3)]); print("static ok")
    if "livebg" in args:
        render([(f"{OUT}/photo-cover-live.png", cover(TOTAL + .3, "a0", hi=True), W, H)])
        print("live", build(lambda t: cover(t, "a0"), W, H, "photo-cover-live-animated", TOTAL, FPS, HOLD, OUT, PREV, RESET))
    for n in range(3):
        if f"anim{n}" in args:
            print(n, build(lambda t, n=n: cover(t, n), W, H, f"photo-cover-{n}-animated", TOTAL, FPS, HOLD, OUT, PREV, RESET))


# ---------------- portrait 1080x1350 ----------------
FRP = "/home/claude/palantir-article/bg/frames0p"


def frame_uri_p(t0, hi=False):
    path = f"{FRP}/poster_hi.jpg" if hi else f"{FRP}/b{min(int(round(t0 * FPS)), 159):04d}.jpg"
    if path not in _fcache:
        _fcache.clear() if len(_fcache) > 4 else None
        _fcache[path] = "data:image/jpeg;base64," + base64.b64encode(open(path, "rb").read()).decode()
    return _fcache[path]


def cover_p(t0, hi=False):
    PW, PH, PM = 1080, 1350, 56
    t = min(t0, TOTAL); ti = min(t0, TOTAL + HOLD)
    push = 1 + .06 * clamp(t0 / (TOTAL + HOLD))
    p_fixed, p_strike, p_slam = at(t, .05, .35), at(t, .72, .2), at(t, .8, .2)
    scale = 1.14 - .14 * p_slam
    shake = 6 * math.sin(t * 90) * (1 - p_slam) if .8 < t < 1.0 else 0
    p_dates, p_lab, p_cta = at(t, 1.2, .6), at(t, 1.0, .4), at(t, 1.6, .4)
    nudge = 8 * sum(bump(ti, TOTAL + .6 + k * 1.2, .4) for k in range(3)) if t >= TOTAL else 0
    blink = 1 if (ti * 2) % 1 < .5 else 0
    dates = typed("2026-07-05 → 2026-07-11", p_dates)
    body = f'''<div style="position:absolute;inset:0;overflow:hidden;background:{INK}">
<img src="{frame_uri_p(t0, hi)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale({push});transform-origin:60% 40%"></div>
<div style="position:absolute;inset:0;background:linear-gradient(0deg,rgba(11,11,11,.95) 0%,rgba(11,11,11,.8) 38%,rgba(11,11,11,0) 62%),linear-gradient(180deg,rgba(11,11,11,.7) 0%,rgba(11,11,11,0) 18%)"></div>
<div style="position:absolute;inset:{PM}px;display:flex;flex-direction:column;transform:translateX({shake}px)">
<div style="display:flex;justify-content:space-between;align-items:baseline"><div class="v" style="font-size:40px;color:{PAPER};opacity:{p_lab}">OpenAI &#183; Hugging Face</div>
<span class="lbl" style="font-size:19px;color:{PAPER};opacity:{.72 * p_lab}">Sai Kumaresh</span></div>
<div style="margin-top:auto;position:relative;align-self:flex-start">
<div class="h" style="font-size:228px;color:{PAPER};line-height:.86">{rise("FIXED.", p_fixed, 120)}</div>
<div style="position:absolute;left:-10px;top:50%;height:22px;width:calc({p_strike * 100}% + 20px);background:{BLUE}"></div></div>
<div style="margin-top:24px;align-self:flex-start;background:{BLUE};padding:14px 24px 22px;transform:scale({scale});transform-origin:left center;opacity:{min(1, p_slam * 4)}">
<div class="h" style="font-size:146px;color:{PAPER};line-height:.86">BREACHED.</div></div>
<div style="margin-top:40px;display:flex;justify-content:space-between;align-items:baseline">
<span class="mono" style="font-size:26px;color:{PAPER}">{dates}<span style="opacity:{blink if p_dates > 0 else 0}">&#9613;</span></span>
<span class="v" style="font-size:28px;color:{PAPER};opacity:{p_cta}">Read the story <span style="display:inline-block;transform:translateX({nudge}px)">→</span></span></div></div>
{progress_bar(t, TOTAL, PW)}'''
    if t0 > TOTAL + HOLD:
        p = clamp((t0 - TOTAL - HOLD) / RESET)
        body += f'<div style="position:absolute;inset:0;background:{INK};clip-path:{wipe(p)}"></div>'
    return page(PW, PH, body)


if __name__ == "__main__" and "portrait" in sys.argv[1:]:
    render([(f"{OUT}/photo-cover-live-portrait.png", cover_p(TOTAL + .3, hi=True), 1080, 1350)])
    print("portrait", build(lambda t: cover_p(t), 1080, 1350, "photo-cover-live-portrait-animated", TOTAL, FPS, HOLD, OUT, PREV, RESET))
