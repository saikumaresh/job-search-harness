"""Lit Room style cover: black room, glowing lamps, big Fraunces headline.
NVIDIA AI-written kernels: 12 lamps, 2 burn coral. 3 micro animations, 6 s loop."""
import base64, math, os, shutil, subprocess, sys
sys.path.insert(0, "/home/claude/brand")
from bento import frames, render

FD = "/home/claude/brand/fonts/node_modules/@fontsource-variable"
def face(fam, path):
    b = base64.b64encode(open(path, "rb").read()).decode()
    return f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{b}) format('woff2');font-weight:100 900}}"
FONTS = face("Fraunces", f"{FD}/fraunces/files/fraunces-latin-wght-normal.woff2") + \
        face("Bricolage", f"{FD}/bricolage-grotesque/files/bricolage-grotesque-latin-wght-normal.woff2")

W, H, FPS, SEC = 1080, 1350, 25, 6.0
OUT = "/home/claude/litroom-kernels"
WHITE, BG, CORAL, DIM = "#fff4e0", "#050506", "#ff2d6b", "#8b8a93"
WARM = ("#ffe7bd", "#ffae42", "rgba(255,140,40,.45)")
COR = ("#ff7aa0", "#ff2d6b", "rgba(255,30,100,.5)")

# 12 lamps in 3 receding rows (x, y, diameter, depth 0 near .. 1 far)
LAMPS = []
rows = [(1165, 150, 0.0, 228), (1005, 108, .5, 196), (900, 78, 1.0, 170)]
for r, (y, d, depth, gap) in enumerate(rows):
    x0 = W / 2 - 1.5 * gap
    for c in range(4):
        LAMPS.append(dict(x=x0 + c * gap, y=y, d=d, depth=depth, i=r * 4 + c))
BAD = {5, 9}   # second row #2, far row #2

def lamp(L, t):
    ph = 2 * math.pi * t / SEC
    bad = L["i"] in BAD
    k = 1 + .035 * math.sin(ph + L["i"] * .9)                        # 1: warm breathing
    if bad:
        k = 1 + .09 * (.5 + .5 * math.sin(ph * 2 + L["i"]))          # 2: coral pulse
        if L["i"] == 5 and (int(t * FPS) % 75) in (31, 32, 34):
            k *= .55                                                  # flicker
    core, mid, fade = COR if bad else WARM
    d = L["d"] * k
    a = 1 - .35 * L["depth"]
    x, y = L["x"], L["y"]
    orb = f'''<div style="position:absolute;left:{x-d/2}px;top:{y-d/2}px;width:{d}px;height:{d}px;border-radius:50%;opacity:{a};
      background:radial-gradient(closest-side,{core} 0,{core} 30%,{mid} 58%,{fade} 80%,transparent 100%)"></div>'''
    # halo + floor reflection + light pool
    halo = f'''<div style="position:absolute;left:{x-d*1.6}px;top:{y-d*1.6}px;width:{d*3.2}px;height:{d*3.2}px;border-radius:50%;opacity:{a*.35*k};
      background:radial-gradient(closest-side,{mid} 0,transparent 100%)"></div>'''
    ry = y + d * .62
    refl = f'''<div style="position:absolute;left:{x-d*.42}px;top:{ry}px;width:{d*.84}px;height:{d*.32}px;border-radius:50%;opacity:{a*.55};filter:blur(6px);
      background:radial-gradient(closest-side,{mid} 0,transparent 100%)"></div>'''
    pool = f'''<div style="position:absolute;left:{x-d*1.3}px;top:{ry-d*.15}px;width:{d*2.6}px;height:{d*.7}px;border-radius:50%;opacity:{a*(.5 if bad else .28)*k};
      background:radial-gradient(closest-side,{mid} 0,transparent 100%)"></div>'''
    return pool + halo + refl + orb

def frame(t):
    ph = 2 * math.pi * t / SEC
    # 3: slow ambient haze drift
    hx, hy = 120 * math.sin(ph), 60 * math.cos(ph)
    haze = f'''
    <div style="position:absolute;left:{-260+hx}px;top:{520+hy}px;width:900px;height:700px;border-radius:50%;opacity:.22;
      background:radial-gradient(closest-side,#6a4dff 0,transparent 100%)"></div>
    <div style="position:absolute;left:{560-hx}px;top:{640-hy}px;width:800px;height:640px;border-radius:50%;opacity:.16;
      background:radial-gradient(closest-side,#1ec8ff 0,transparent 100%)"></div>'''
    floor = f'''<div style="position:absolute;left:0;right:0;top:860px;bottom:0;
      background:linear-gradient(rgba(255,244,224,.035),rgba(255,244,224,0) 60%)"></div>
      <div style="position:absolute;left:60px;right:60px;top:860px;height:1px;background:rgba(255,244,224,.06)"></div>'''
    lamps = "".join(lamp(L, t) for L in sorted(LAMPS, key=lambda L: -L["depth"]))
    glow = .55 + .45 * (.5 + .5 * math.sin(ph * 2 + 5))
    css = f"""{FONTS}
      *{{margin:0;padding:0;box-sizing:border-box}}
      body{{background:{BG};color:{WHITE};overflow:hidden;position:relative;-webkit-font-smoothing:antialiased}}
      .serif{{font-family:'Fraunces';font-weight:620;letter-spacing:-.03em;line-height:.98}}
      .sans{{font-family:'Bricolage';font-weight:600}}"""
    body = f'''{haze}{floor}{lamps}
      <div class="sans" style="position:absolute;left:64px;top:62px;font-size:24px;color:{DIM};letter-spacing:.02em">NVIDIA&nbsp;&nbsp;·&nbsp;&nbsp;AI-written GPU code</div>
      <div class="sans" style="position:absolute;right:64px;top:64px;font-size:20px;color:rgba(255,244,224,.42)">Sai Kumaresh</div>
      <div class="serif" style="position:absolute;left:60px;top:140px;font-size:154px">All tests<br>passed.</div>
      <div class="serif" style="position:absolute;left:60px;top:448px;font-size:154px;color:{CORAL};
        text-shadow:0 0 {30+40*glow}px rgba(255,45,107,{.35+.35*glow})">Still unsafe.</div>
      <div class="sans" style="position:absolute;left:64px;top:660px;font-size:30px;color:{DIM};font-weight:500">2 of 12 kernels shipped as “best” were not.</div>'''
    return f"<html><head><meta charset='utf-8'><style>{css}</style></head><body style='width:{W}px;height:{H}px'>{body}</body></html>"

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "still":
        render([(f"{OUT}/still.png", frame(1.3), W, H)], scale=1); sys.exit()
    d = f"{OUT}/frames"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    n = int(FPS * SEC)
    frames(lambda i: frame(i / FPS), n, W, H, d, scale=1)
    render([(f"{OUT}/cover-portrait.png", frame(1.3), W, H)], scale=2)
    subprocess.run(f"ffmpeg -y -loglevel error -framerate {FPS} -i {d}/f%04d.png -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -movflags +faststart {OUT}/litroom-kernels.mp4", shell=True, check=True)
    print("done")
