"""Headless Chromium browser verification suite for statescope-site (EN + KO).

Checks:
- Desktop (1280x900), Tablet (820x1100), and Mobile (375x800) in Light and Dark schemes
- Zero console errors/warnings, zero page errors, zero failed requests, zero external host requests
- Zero horizontal scroll before and after opening all expandable data tables
- Full interactive state transitions across all 7 SVG figures and theme toggle
- Graceful No-JavaScript degradation (all 7 tables visible, zero .js-only shells visible)
- Print layout check + optional OG social card regeneration (--update-card)

Usage:
    python3 -B tools/verify_site.py [--shots <dir>] [--update-card] [--port 8775]
"""
from __future__ import annotations

import argparse
import asyncio
import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parents[1]
VIEWS = [
    ("desktop-light", 1280, 900, "light"),
    ("desktop-dark", 1280, 900, "dark"),
    ("tablet-light", 820, 1100, "light"),
    ("tablet-dark", 820, 1100, "dark"),
    ("phone-light", 375, 800, "light"),
    ("phone-dark", 375, 800, "dark"),
]


async def exercise_interactions(page, label: str, problems: list[str]) -> None:
    # Wait for all 7 SVG figures to mount
    for sel in (
        "#arch-diagram-plot svg",
        "#arch-metrics-plot svg",
        "#lc-gates-plot svg",
        "#lc-right-plot svg",
        "#poly-circle-plot svg",
        "#poly-dose-plot svg",
        "#ctx-left-plot svg",
        "#ctx-right-plot svg",
        "#rvf-left-plot svg",
        "#rvf-right-plot svg",
        "#b4-atlas-plot svg",
        "#bm-bars-plot svg",
    ):
        await page.wait_for_selector(sel, timeout=8000)

    # 1. Architecture switcher
    for val in ("attn", "mlp", "gdn"):
        await page.locator(f'#arch-mode-seg button[data-value="{val}"]').click()

    # 2. Line-counting controls
    for w in ("40", "60", "100", "80"):
        await page.locator(f'#lc-width-seg button[data-value="{w}"]').click()
    await page.locator('#lc-stage-seg button[data-value="l12"]').click()
    await page.locator('#lc-right-seg button[data-value="margins"]').click()
    await page.locator('#lc-stage-seg button[data-value="l21"]').click()
    await page.locator('#lc-right-seg button[data-value="steer"]').click()

    # 3. Polymorphic cyclic operator controls, projections & 3-stage morph
    await page.locator('#poly-domain-seg button[data-value="weekdays"]').click()
    await page.locator('#poly-proj-seg button[data-value="decomp"]').click()
    await page.locator('#poly-proj-seg button[data-value="pca"]').click()
    await page.locator('#poly-proj-seg button[data-value="harmonic"]').click()
    await page.locator('#poly-proj-seg button[data-value="quotient"]').click()
    await page.locator('#poly-stage-seg button[data-value="0"]').click()
    await page.locator('#poly-stage-seg button[data-value="100"]').click()
    await page.locator("#poly-stage-slider").fill("75")
    await page.locator("#poly-stage-slider").dispatch_event("input")
    await page.locator("#poly-play-btn").click()
    await page.wait_for_timeout(120)
    await page.locator("#poly-play-btn").click()
    await page.locator('#poly-stage-seg button[data-value="50"]').click()
    await page.locator('#poly-op-seg button[data-value="414"]').click()
    await page.locator('#poly-op-seg button[data-value="1368"]').click()
    await page.locator('#poly-op-seg button[data-value="both"]').click()
    await page.locator('#poly-domain-seg button[data-value="months"]').click()

    # 4. Contextual & stack tabs + Wave 1 / Wave 2 random-unit chips
    await page.locator('#ctx-wave-seg button[data-value="w2"]').click()
    await page.locator('#ctx-slot-strip button.slot-chip').nth(3).click()
    await page.locator('#ctx-wave-seg button[data-value="w1"]').click()
    await page.locator('#ctx-slot-strip button.slot-chip').nth(5).click()
    await page.locator('#ctx-tab-seg button[data-value="recoil"]').click()
    await page.locator('#ctx-tab-seg button[data-value="stack"]').click()
    await page.locator("#ctx-stack-slider").fill("20")
    await page.locator("#ctx-stack-slider").dispatch_event("input")
    await page.locator('#ctx-tab-seg button[data-value="audit"]').click()

    # 5. RowScope-VF Random-12 explorer, slot chips & 3D/fiber views
    await page.locator('#rvf-slot-strip button.slot-chip').nth(11).click()
    await page.locator('#rvf-right-seg button[data-value="dim3d"]').click()
    await page.locator('#rvf-right-seg button[data-value="fibers"]').click()
    await page.locator('#rvf-right-seg button[data-value="channels"]').click()
    await page.locator("#rvf-left-plot svg circle.pt-hit").nth(4).click()

    # 6. 4B 32-layer atlas modes & slider
    for m in ("replay", "cyclic", "iso", "rw"):
        await page.locator(f'#b4-metric-seg button[data-value="{m}"]').click()
    await page.locator("#b4-layer-slider").fill("9")
    await page.locator("#b4-layer-slider").dispatch_event("input")
    await page.locator("#b4-layer-slider").fill("23")
    await page.locator("#b4-layer-slider").dispatch_event("input")

    # 6. Benchmark row click & theme toggle
    await page.locator("#bm-bars-plot svg g.pt-hit").nth(2).click()
    await page.locator("#theme-toggle").click()
    await page.locator("#theme-toggle").click()

    html_now = await page.content()
    for bad in ("NaN", "undefined", "[object"):
        if bad in html_now:
            problems.append(f"{label}: found {bad!r} after interactions")


async def run_locale(browser, base_url: str, lang: str, shots_dir: Path | None, update_card: bool, problems: list[str]) -> None:
    url = base_url if lang == "en" else f"{base_url}ko/"
    for view_name, vw, vh, scheme in VIEWS:
        label = f"{view_name}-{lang}"
        logs: list[str] = []
        ctx = await browser.new_context(viewport={"width": vw, "height": vh}, color_scheme=scheme)
        page = await ctx.new_page()
        page.on("console", lambda m, lg=logs: lg.append(f"console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e, lg=logs: lg.append(f"pageerror: {e}"))
        page.on("requestfailed", lambda r, lg=logs: lg.append(f"requestfailed: {r.url}"))
        page.on(
            "request",
            lambda r, lg=logs: lg.append(f"external request: {r.url}") if urlsplit(r.url).netloc != urlsplit(url).netloc else None,
        )

        await page.goto(url, wait_until="networkidle")
        await page.evaluate("document.fonts.ready")

        sw = await page.evaluate("document.documentElement.scrollWidth")
        if sw > vw:
            problems.append(f"{label}: horizontal scroll {sw} > {vw}")

        if shots_dir and view_name in ("desktop-light", "desktop-dark", "phone-light"):
            shots_dir.mkdir(parents=True, exist_ok=True)
            await page.screenshot(path=str(shots_dir / f"{label}-full.png"), full_page=True)
            if view_name == "desktop-light":
                for fig_id in ("fig-arch", "fig-linecount", "fig-polymorphic", "fig-contextual", "fig-rvf", "fig-atlas4b", "fig-benchmark"):
                    await page.locator(f"#{fig_id}").screenshot(path=str(shots_dir / f"{label}-{fig_id}.png"))
                # Capture RowScope-VF 3D and fiber sub-views
                await page.locator('#rvf-right-seg button[data-value="dim3d"]').click()
                await page.locator("#fig-rvf").screenshot(path=str(shots_dir / f"{label}-fig-rvf-dim3d.png"))
                await page.locator('#rvf-right-seg button[data-value="fibers"]').click()
                await page.locator("#fig-rvf").screenshot(path=str(shots_dir / f"{label}-fig-rvf-fibers.png"))
                await page.locator('#rvf-right-seg button[data-value="channels"]').click()
                # Capture all 5 polymorphic states on weekdays & months decomp for visual inspection
                await page.locator('#poly-proj-seg button[data-value="decomp"]').click()
                await page.locator("#fig-polymorphic").screenshot(path=str(shots_dir / f"{label}-poly-months-decomp.png"))
                await page.locator('#poly-domain-seg button[data-value="weekdays"]').click()
                await page.locator('#poly-proj-seg button[data-value="decomp"]').click()
                await page.locator("#fig-polymorphic").screenshot(path=str(shots_dir / f"{label}-poly-weekdays-decomp.png"))
                await page.locator('#poly-stage-seg button[data-value="0"]').click()
                await page.locator("#fig-polymorphic").screenshot(path=str(shots_dir / f"{label}-poly-weekdays-stage1-pca.png"))
                await page.locator('#poly-stage-seg button[data-value="50"]').click()
                await page.locator("#fig-polymorphic").screenshot(path=str(shots_dir / f"{label}-poly-weekdays-stage2-quotient.png"))
                await page.locator('#poly-stage-seg button[data-value="100"]').click()
                await page.locator("#fig-polymorphic").screenshot(path=str(shots_dir / f"{label}-poly-weekdays-stage3-rotated.png"))
                await page.locator('#poly-proj-seg button[data-value="harmonic"]').click()
                await page.locator("#fig-polymorphic").screenshot(path=str(shots_dir / f"{label}-poly-weekdays-harmonic.png"))
                await page.locator('#poly-domain-seg button[data-value="months"]').click()
                await page.locator('#poly-proj-seg button[data-value="quotient"]').click()

        if update_card and lang == "en" and view_name == "desktop-light":
            card_ctx = await browser.new_context(viewport={"width": 1200, "height": 630}, color_scheme="light")
            card_page = await card_ctx.new_page()
            await card_page.goto(url, wait_until="networkidle")
            await card_page.evaluate("document.fonts.ready")
            await card_page.screenshot(path=str(HERE / "assets" / "og-card.png"), clip={"x": 0, "y": 0, "width": 1200, "height": 630})
            await card_ctx.close()

        if view_name in ("desktop-light", "phone-light"):
            await exercise_interactions(page, label, problems)

        # Open all data folds and verify zero overflow
        folds = page.locator("details.data-fold > summary")
        for i in range(await folds.count()):
            await folds.nth(i).click()
        sw_open = await page.evaluate("document.documentElement.scrollWidth")
        if sw_open > vw:
            problems.append(f"{label}: horizontal scroll with tables open {sw_open} > {vw}")

        for ln in logs:
            problems.append(f"{label}: {ln}")
        print(f"{label}: {len(logs)} console/network issues, scrollWidth={sw_open}/{vw}")
        await ctx.close()

    # No-JavaScript verification
    ctx_nojs = await browser.new_context(java_script_enabled=False, viewport={"width": 1280, "height": 900})
    page_nojs = await ctx_nojs.new_page()
    await page_nojs.goto(url)
    vis_js = await page_nojs.locator(".js-only:visible").count()
    if vis_js != 0:
        problems.append(f"no-js-{lang}: {vis_js} .js-only blocks visible")
    folds = page_nojs.locator("details.data-fold > summary")
    for i in range(await folds.count()):
        await folds.nth(i).click()
    vis_tables = await page_nojs.locator("table.data-table:visible").count()
    if vis_tables != 7:
        problems.append(f"no-js-{lang}: expected 7 visible tables, got {vis_tables}")
    print(f"no-js-{lang}: {vis_tables} tables visible, {vis_js} js-only visible")
    await ctx_nojs.close()

    # Print media verification
    ctx_pr = await browser.new_context(viewport={"width": 794, "height": 1123})
    page_pr = await ctx_pr.new_page()
    await page_pr.goto(url, wait_until="networkidle")
    await page_pr.emulate_media(media="print")
    sw_pr = await page_pr.evaluate("document.documentElement.scrollWidth")
    if sw_pr > 794:
        problems.append(f"print-{lang}: wider than A4 sheet ({sw_pr} > 794)")
    await ctx_pr.close()


async def main_async(args) -> int:
    problems: list[str] = []
    base_url = f"http://127.0.0.1:{args.port}/"
    shots_dir = Path(args.shots) if args.shots else None
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        await run_locale(browser, base_url, "en", shots_dir, args.update_card, problems)
        await run_locale(browser, base_url, "ko", shots_dir, False, problems)
        await browser.close()

    print(f"{len(problems)} problems")
    for pr in problems:
        print("  PROBLEM:", pr)
    return 1 if problems else 0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--shots", default=None)
    ap.add_argument("--update-card", action="store_true")
    ap.add_argument("--port", type=int, default=8775)
    args = ap.parse_args()

    srv = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(args.port), "--bind", "127.0.0.1", "--directory", str(HERE)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        time.sleep(0.8)
        rc = asyncio.run(main_async(args))
    finally:
        srv.terminate()
    sys.exit(rc)


if __name__ == "__main__":
    main()
