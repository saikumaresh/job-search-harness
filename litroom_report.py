"""Lit Room style cover, option 2: a glowing test report. Every row PASS; two rows flagged unsafe.
Micro animations: scan line re-running the suite, coral rows pulsing, cursor blink + haze drift."""
import base64, math, os, shutil, subprocess, sys
sys.path.insert(0, "/home/claude/brand")
from bento import frames, render

FV = "/home/claude/brand/fonts/node_modules/@fontsource-variable"
FS = "/home/claude/brand/fonts/node_modules/@fontsource"
def face(fam, path, w="100 900"):
    b = base64.b64encode(open(path, "rb").read()).decode()
    return f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{b}) format('woff2');font-weight:{w}}}"
FONTS = (face("Fraunces", f"{FV}/fraunces/files/fraunces-latin-wght-normal.woff2") +
         face("Bricolage", f"{FV}/bricolage-grotesque/files/bricolage-grotesque-latin-wght-normal.woff2") +
         face("Mono", f"{FS}/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2", "400") +
         face("Mono", f"{FS}/ibm-plex-mono/files/ibm-plex-mono-latin-600-normal.woff2", "600"))

W, H, FPS, SEC = 1080, 1350, 25, 6.0
OUT = "/home/claude/litroom-report"
WHITE, BG, CORAL, DIM, AMBER = "#fff4e0", "#050506", "#ff2d6b", "#8b8a93", "#ffae42"
BAD = {5, 10}
PX, PY, PW = 70, 610, 940          # panel
ROW0, RH = 92, 38                  # first row offset inside panel, row height

def frame(t):
    ph = 2 * math.pi * t / SEC
    pulse = .5 + .5 * math.sin(ph * 2)
    scan_y = ROW0 + ((t % 3.0) / 3.0) * (12 * RH)          # 1: scan line re-runs the suite every 3 s
    rows = ""
    for i in range(1, 13):
        y = ROW0 + (i - 1) * RH
        bad = i in BAD
        near = max(0.0, 1 - abs((y + RH / 2) - scan_y) / 40)
        name = f"kernel_{i:02d}.cu"
        dots = "." * 22
        pass_glow = f"text-shadow:0 0 {10+14*near}px rgba(255,174,66,{.55+.4*near})"
        if bad:
            g = .45 + .55 * pulse                            # 2: coral rows pulse
            bgc = f"rgba(255,45,107,{.07+.07*g})"
            tag = (f'<span style="color:{CORAL};font-weight:600;margin-left:22px;'
                   f'text-shadow:0 0 {12+22*g}px rgba(255,45,107,{.5+.4*g})">⚠ UNSAFE</span>')
            left = f'<span style="color:{WHITE}">{name}</span>'
        else:
            bgc = f"rgba(255,244,224,{.035*near})"
            tag = ""
            left = f'<span style="color:rgba(255,244,224,.78)">{name}</span>'
        rows += f'''<div style="position:absolute;left:0;right:0;top:{y}px;height:{RH}px;background:{bgc};
            display:flex;align-items:center;padding:0 34px;font-size:25px">
            {left}<span style="color:rgba(255,244,224,.18);margin:0 14px">{dots}</span>
            <span style="color:{AMBER};font-weight:600;{pass_glow}">PASS ✓</span>{tag}</div>'''
    cursor = "█" if (t * 2) % 1 < .5 else "&nbsp;"
    hx, hy = 110 * math.sin(ph), 50 * math.cos(ph)          # 3: haze drift
    panel_h = ROW0 + 12 * RH + 92
    css = f"""{FONTS}*{{margin:0;padding:0;box-sizing:border-box}}
      body{{background:{BG};color:{WHITE};overflow:hidden;position:relative;-webkit-font-smoothing:antialiased}}
      .serif{{font-family:'Fraunces';font-weight:620;letter-spacing:-.03em;line-height:.98}}
      .sans{{font-family:'Bricolage';font-weight:600}} .mono{{font-family:'Mono'}}"""
    g = .55 + .45 * pulse
    body = f'''
    <div style="position:absolute;left:{-240+hx}px;top:{520+hy}px;width:900px;height:760px;border-radius:50%;opacity:.20;background:radial-gradient(closest-side,#6a4dff 0,transparent 100%)"></div>
    <div style="position:absolute;left:{520-hx}px;top:{760-hy}px;width:820px;height:700px;border-radius:50%;opacity:.14;background:radial-gradient(closest-side,#1ec8ff 0,transparent 100%)"></div>
    <div style="position:absolute;left:{PX-80}px;top:{PY-60}px;width:{PW+160}px;height:{panel_h+120}px;border-radius:50%;opacity:.16;background:radial-gradient(closest-side,{AMBER} 0,transparent 100%)"></div>

    <div class="sans" style="position:absolute;left:64px;top:62px;font-size:24px;color:{DIM};letter-spacing:.02em">NVIDIA&nbsp;&nbsp;·&nbsp;&nbsp;AI-written GPU code</div>
    <div class="sans" style="position:absolute;right:64px;top:64px;font-size:20px;color:rgba(255,244,224,.42)">Sai Kumaresh</div>
    <div class="serif" style="position:absolute;left:60px;top:132px;font-size:138px">All tests<br>passed.</div>
    <div class="serif" style="position:absolute;left:60px;top:410px;font-size:138px;color:{CORAL};text-shadow:0 0 {30+40*g}px rgba(255,45,107,{.3+.35*g})">Still unsafe.</div>

    <div class="mono" style="position:absolute;left:{PX}px;top:{PY}px;width:{PW}px;height:{panel_h}px;border-radius:18px;background:#0e0e11;
        box-shadow:inset 0 0 0 1px rgba(255,244,224,.12),0 30px 80px rgba(0,0,0,.6);overflow:hidden">
      <div style="position:absolute;left:0;right:0;top:0;height:62px;border-bottom:1px solid rgba(255,244,224,.10);display:flex;align-items:center;padding:0 28px;gap:10px">
        <i style="width:13px;height:13px;border-radius:50%;background:#ff5f57"></i><i style="width:13px;height:13px;border-radius:50%;background:#febc2e"></i><i style="width:13px;height:13px;border-radius:50%;background:#28c840"></i>
        <span style="margin-left:18px;font-size:21px;color:{DIM}">$ run_tests --suite best_kernels</span></div>
      <div style="position:absolute;left:0;right:0;top:{scan_y-1}px;height:2px;background:rgba(255,174,66,.55);box-shadow:0 0 18px rgba(255,174,66,.8)"></div>
      {rows}
      <div style="position:absolute;left:34px;right:34px;top:{ROW0+12*RH+24}px;font-size:25px;display:flex;align-items:center">
        <span style="color:{AMBER};font-weight:600">12 passed</span><span style="color:{DIM};margin:0 14px">·</span>
        <span style="color:{DIM}">0 failed</span><span style="color:{DIM};margin:0 14px">·</span>
        <span style="color:{CORAL};font-weight:600">2 unsafe</span>
        <span style="color:{WHITE};margin-left:14px">{cursor}</span></div>
    </div>'''
    return f"<html><head><meta charset='utf-8'><style>{css}</style></head><body style='width:{W}px;height:{H}px'>{body}</body></html>"

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "still":
        render([(f"{OUT}/still.png", frame(1.3), W, H)], scale=1); sys.exit()
    d = f"{OUT}/frames"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    frames(lambda i: frame(i / FPS), int(FPS * SEC), W, H, d, scale=1)
    render([(f"{OUT}/cover-portrait.png", frame(1.3), W, H)], scale=2)
    subprocess.run(f"ffmpeg -y -loglevel error -framerate {FPS} -i {d}/f%04d.png -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -movflags +faststart {OUT}/test-report-cover.mp4", shell=True, check=True)
    print("done")
