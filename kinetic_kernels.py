"""Kinetic cut video: NVIDIA AI-written CUDA kernels (passed tests, still unsafe).
Fast hard cuts, slams, stamp rhythm. Swiss Grid palette. Name small top right. No sound."""
import sys, math
sys.path.insert(0, "/home/claude/brand")
from swiss import S, page, cols, clamp, ease, ease_io, at, rise, count, build, progress_bar

W, H = 1080, 1350
M = 60

def slam(t, start, dur=0.22, frm=1.12):
    p = ease((t - start) / dur)
    return frm - (frm - 1) * p, min(1, p * 2.2)

def header(t, scene):
    return f'''
    <div style="position:absolute;left:{M}px;right:{M}px;top:44px;display:grid;grid-template-columns:repeat(6,1fr);gap:20px">
      <div style="grid-column:span 3;border-top:5px solid {S['ink']};padding-top:10px" class="lbl">AI code · Fig. {scene:02d}</div>
      <div style="grid-column:span 2;border-top:1px solid {S['ink']};padding-top:14px" class="lbl">NVIDIA research</div>
      <div style="grid-column:span 1;border-top:1px solid {S['ink']};padding-top:14px;text-align:right" class="lbl mono">00:{int(t):02d}</div>
    </div>
    <div style="position:absolute;right:{M}px;top:112px;font-size:15px;color:{S['sub']}" class="lbl">Sai Kumaresh</div>'''

def frame(t):
    body = cols(6, M, 1.0)
    # ---------- scene 1: "12 kernels." ----------
    if t < 1.7:
        s, o = slam(t, 0.05)
        s2, o2 = slam(t, 0.55, 0.2, 1.06)
        body += f'''
        <div style="position:absolute;left:{M}px;top:380px;transform:scale({s});transform-origin:left top;opacity:{o}">
          <div class="h" style="font-size:300px">12</div>
          <div class="h" style="font-size:150px;margin-top:-6px">kernels.</div>
        </div>
        <div style="position:absolute;left:{M}px;top:960px;opacity:{o2};transform:scale({s2});transform-origin:left top;font-size:40px;max-width:820px" class="v">
          An AI optimizer's best picks.<br>Shipped as production-ready.</div>'''
        scene = 1
    # ---------- scene 2: 12 tiles stamp in, all PASS ----------
    elif t < 3.6:
        tl = t - 1.7
        tiles = ""
        for i in range(12):
            r, c = divmod(i, 4)
            p = ease((tl - i * 0.09) / 0.14)
            sc = 1.25 - 0.25 * p
            tiles += f'''<div style="position:absolute;left:{M + c*245}px;top:{300 + r*245}px;width:225px;height:225px;
                border:3px solid {S['ink']};opacity:{min(1,p*2)};transform:scale({sc});display:flex;flex-direction:column;justify-content:space-between;padding:16px">
                <div class="mono" style="font-size:20px">kernel_{i+1:02d}</div>
                <div class="v" style="font-size:44px">PASS</div></div>'''
        so, oo = slam(t, 2.95, 0.2, 1.06)
        body += tiles + f'''<div style="position:absolute;left:{M}px;top:1060px;opacity:{oo};transform:scale({so});transform-origin:left top" class="h"><span style="font-size:86px">Every test: green.</span></div>'''
        scene = 2
    # ---------- scene 3: two flip to UNSAFE ----------
    elif t < 5.6:
        tl = t - 3.6
        z = 1 + 0.03 * ease_io(tl / 1.6)
        tiles = ""
        for i in range(12):
            r, c = divmod(i, 4)
            bad = i in (4, 10)
            fp = ease((tl - (0.25 if i == 4 else 0.55)) / 0.18) if bad else 0
            if bad and fp > 0:
                tiles += f'''<div style="position:absolute;left:{M + c*245}px;top:{300 + r*245}px;width:225px;height:225px;
                    background:{S['blue']};color:#fff;transform:scaleX({max(0.05, abs(math.cos(math.pi*(1-fp)/2)))});display:flex;flex-direction:column;justify-content:space-between;padding:16px">
                    <div class="mono" style="font-size:20px">kernel_{i+1:02d}</div>
                    <div class="v" style="font-size:44px">UNSAFE</div></div>'''
            else:
                col = S['grey'] if tl > 0.9 else S['ink']
                tiles += f'''<div style="position:absolute;left:{M + c*245}px;top:{300 + r*245}px;width:225px;height:225px;
                    border:3px solid {col};color:{col};display:flex;flex-direction:column;justify-content:space-between;padding:16px">
                    <div class="mono" style="font-size:20px">kernel_{i+1:02d}</div>
                    <div class="v" style="font-size:44px">PASS</div></div>'''
        so, oo = slam(t, 4.6, 0.2, 1.06)
        body += f'<div style="position:absolute;inset:0;transform:scale({z});transform-origin:50% 45%">{tiles}</div>'
        body += f'''<div style="position:absolute;left:{M}px;top:1060px;opacity:{oo};transform:scale({so});transform-origin:left top" class="h"><span style="font-size:86px">2 of 12. Unsafe.</span></div>'''
        scene = 3
    # ---------- scene 4: 5.9% ----------
    elif t < 7.6:
        tl = t - 5.6
        p = ease(tl / 0.9)
        s, o = slam(t, 5.6, 0.2, 1.1)
        so, oo = slam(t, 6.55, 0.2, 1.06)
        body += f'''
        <div style="position:absolute;left:{M}px;top:300px;font-size:30px" class="lbl">Across AI-written CUDA kernels</div>
        <div style="position:absolute;left:{M}px;top:370px;transform:scale({s});transform-origin:left top;opacity:{o}">
          <div class="h blue" style="font-size:330px;padding:10px 28px 0 20px;display:inline-block">{count(p, 5.9, 1)}%</div></div>
        <div style="position:absolute;left:{M}px;top:780px;opacity:{oo};transform:scale({so});transform-origin:left top;max-width:900px" class="h">
          <span style="font-size:96px">passed the tests and were still unsafe.</span></div>'''
        scene = 4
    # ---------- scene 5: split verdict ----------
    elif t < 9.6:
        s1, o1 = slam(t, 7.65, 0.2, 1.1)
        s2, o2 = slam(t, 8.25, 0.2, 1.1)
        wl = ease((t - 8.0) / 0.25)
        body += f'''
        <div style="position:absolute;left:{M}px;top:300px;transform:scale({s1});transform-origin:left top;opacity:{o1}">
          <div class="lbl" style="font-size:28px">The test said</div>
          <div class="h" style="font-size:190px">GREEN.</div></div>
        <div style="position:absolute;left:{M}px;right:{M}px;top:660px;height:6px;background:{S['ink']};clip-path:inset(0 {(1-wl)*100}% 0 0)"></div>
        <div style="position:absolute;left:{M}px;top:720px;transform:scale({s2});transform-origin:left top;opacity:{o2}">
          <div class="lbl" style="font-size:28px">The code was</div>
          <div class="h bt" style="font-size:190px">WRONG.</div></div>'''
        scene = 5
    # ---------- scene 6: end card ----------
    else:
        s, o = slam(t, 9.65, 0.24, 1.08)
        po = ease((t - 10.2) / 0.3)
        body += f'''
        <div style="position:absolute;left:{M}px;top:330px;transform:scale({s});transform-origin:left top;opacity:{o}" class="h">
          <div style="font-size:150px">Passing</div>
          <div style="font-size:150px">is not</div>
          <div style="font-size:150px"><span class="blue" style="padding:0 18px">correct.</span></div></div>
        <div style="position:absolute;left:{M}px;right:{M}px;bottom:70px;display:flex;justify-content:flex-end;opacity:{po}">
          <div class="v bt" style="font-size:30px">Read the full breakdown →</div></div>'''
        scene = 6
    return page(W, H, body + header(t, scene) + progress_bar(t, 11.0, W))

if __name__ == "__main__":
    print(build(frame, W, H, "kinetic-kernels-portrait", 11.0, 25, 2.0,
                "/home/claude/kinetic-kernels", preview_dir="/home/claude/kinetic-kernels/preview", reset_s=0.3))
