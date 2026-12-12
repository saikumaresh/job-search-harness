"""Playwright renderers used by the Swiss Grid helpers (rebuilt Nov 2026)."""
from playwright.sync_api import sync_playwright

def render(items, scale=2):
    """items: [(path, html, w, h)] -> PNG stills at device scale."""
    with sync_playwright() as p:
        b = p.chromium.launch()
        for path, html, w, h in items:
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
            pg.set_content(html); pg.wait_for_timeout(150)
            pg.screenshot(path=path, clip={"x": 0, "y": 0, "width": w, "height": h}); pg.close()
        b.close()

def frames(fn, n, w, h, outdir, scale=1, offset=0):
    """fn(i) -> html for frame i, saved as outdir/f{i+offset:04d}.png"""
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
        for i in range(n):
            pg.set_content(fn(i))
            pg.screenshot(path=f"{outdir}/f{i+offset:04d}.png", clip={"x": 0, "y": 0, "width": w, "height": h})
        b.close()
