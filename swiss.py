"""Swiss Grid: Sai's content theme from Nov 2026 (replaces Bento Console).

Paper, ink and one Klein blue. Archivo for type, IBM Plex Mono for code.
Visible column grid, hard edges, no gradients, no shadows, no rounded corners.
Includes the Swiss Motion helpers used for animated covers (GIF + MP4).
"""
import base64, os, shutil, subprocess, sys
sys.path.insert(0, "/home/claude/brand")
from bento import render, frames  # Playwright renderers (theme-agnostic)

FD = "/home/claude/brand/fonts/node_modules/@fontsource"
S = dict(paper="#F7F6F2", ink="#0B0B0B", blue="#1235F2", grey="#B9B7B0", hair="#E4E2DC", sub="#4A4A4A")

def _face(family, pkg, file, weight):
    b = base64.b64encode(open(f"{FD}/{pkg}/files/{file}", "rb").read()).decode()
    return f"@font-face{{font-family:'{family}';src:url(data:font/woff2;base64,{b}) format('woff2');font-weight:{weight}}}"

FONTS = "".join([_face("Archivo", "archivo", f"archivo-latin-{w}-normal.woff2", w) for w in (500, 800, 900)] +
                [_face("Plex Mono", "ibm-plex-mono", f"ibm-plex-mono-latin-{w}-normal.woff2", w) for w in (400, 600)])

CSS = f"""*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:{S['paper']};color:{S['ink']};font-family:'Archivo';overflow:hidden;position:relative;font-variant-numeric:tabular-nums}}
.lbl{{font-weight:500;font-size:20px;letter-spacing:.01em}}
.h{{font-weight:900;letter-spacing:-.045em;line-height:.9}}
.v{{font-weight:800;letter-spacing:-.02em}}
.mono{{font-family:'Plex Mono';font-variant-ligatures:none}}
.blue{{background:{S['blue']};color:#fff}} .bt{{color:{S['blue']}}} .grey{{color:{S['grey']}}}
.mask{{overflow:hidden;display:block}}
"""

def page(w, h, body, css=""):
    return f"<html><head><meta charset='utf-8'><style>{FONTS}{CSS}{css}</style></head><body style='width:{w}px;height:{h}px'>{body}</body></html>"

def mix(c1, c2, p):
    p = clamp(p); a = [int(c1[i:i+2], 16) for i in (1, 3, 5)]; b = [int(c2[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * p):02x}" for x, y in zip(a, b))

def bump(t, start, dur):
    """0 -> 1 -> 0 pulse used for idle micro-animations."""
    x = (t - start) / dur
    return 0.0 if x <= 0 or x >= 1 else __import__("math").sin(__import__("math").pi * x)

def cols(n, inset, draw=1.0, t=None, color=None):
    """Visible column hairlines. draw: 0..1 grows each line from the top (staggered when t is given)."""
    out = []
    for i in range(n):
        d = draw if t is None else ease((t - i * 0.04) / 0.5)
        out.append(f'<div style="position:relative"><div style="position:absolute;left:0;top:0;width:1px;height:{d*100}%;background:{color or S["hair"]}"></div></div>')
    return f'<div style="position:absolute;inset:0 {inset}px;display:grid;grid-template-columns:repeat({n},1fr);gap:20px">{"".join(out)}</div>'

# ---------- Swiss Motion helpers ----------
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): return 1 - (1 - clamp(x)) ** 3              # cubic out: every entry
def ease_io(x):                                          # cubic in-out: wipes and moves
    x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def at(t, start, dur): return ease((t - start) / dur)    # progress of a beat that starts at `start` seconds

def rise(html, p, dist=40):
    """Masked line reveal: text slides up from behind its own line box."""
    return f'<span class="mask"><span style="display:block;transform:translateY({(1-p)*dist}px);opacity:{min(1, p*1.6)}">{html}</span></span>'

def wipe(p, direction="right"):
    """clip-path for a block or rule wiping in."""
    r = (1 - p) * 100
    return {"right": f"inset(0 {r}% 0 0)", "up": f"inset({r}% 0 0 0)", "down": f"inset(0 0 {r}% 0)"}[direction]

def count(p, target, decimals=0):
    v = target * p
    return f"{v:.{decimals}f}" if decimals else str(int(round(v)))

def typed(text, p):
    n = int(round(len(text) * clamp(p)))
    return text[:n]

def progress_bar(t, total, w):
    """Thin video-style progress line at the very bottom of the frame."""
    return f'<div style="position:absolute;left:0;bottom:0;height:6px;width:{clamp(t/total)*w}px;background:{S["blue"]}"></div>'

def timecode(t):
    return f"00:{int(t):02d}"

def build(fn, w, h, name, seconds, fps, hold_s, outdir, preview_dir=None, reset_s=0.5):
    """Swiss Motion: render fn(t) over build + live hold + reset, then rotate so the file starts on the
    finished frame (poster first). GIF capped at 20 fps, MP4 at full fps."""
    total = seconds + hold_s + reset_s
    n = int(round(total * fps))
    d = f"/home/claude/brand/frames_{name}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    poster = int(round((seconds + 0.3) * fps))
    order = list(range(poster, n)) + list(range(0, poster))
    frames(lambda i: fn(order[i] / fps), n, w, h, d, scale=1)
    os.makedirs(outdir, exist_ok=True)
    g, m = f"{outdir}/{name}.gif", f"{outdir}/{name}.mp4"
    gfps = min(fps, 20)
    subprocess.run(f"ffmpeg -y -loglevel error -framerate {fps} -i {d}/f%04d.png -vf 'fps={gfps},split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle' -loop 0 {g}", shell=True, check=True)
    subprocess.run(f"ffmpeg -y -loglevel error -framerate {fps} -i {d}/f%04d.png -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -movflags +faststart {m}", shell=True, check=True)
    if preview_dir:
        os.makedirs(preview_dir, exist_ok=True)
        for tag, t in (("a", 1.2), ("b", 3.0), ("c", seconds + 0.5)):
            fr = order.index(int(round(t * fps)))
            shutil.copy(f"{d}/f{fr:04d}.png", f"{preview_dir}/{name}-{tag}.png")
    return os.path.getsize(g) // 1024, os.path.getsize(m) // 1024
