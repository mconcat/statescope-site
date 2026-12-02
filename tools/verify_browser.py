"""Load the site in a headless browser and exercise it.

    python -B tools/verify_browser.py --repo <statescope checkout> [--shots <folder for screenshots>] [--port 8765]

Needs playwright with Chromium. Serves the site folder itself with python's http.server on 127.0.0.1.
Checks: no console error, no failed request, no request to another host, no horizontal page scroll at desktop, tablet and phone
width, light and dark; the first figure (built without a browser) holds the tokens, gates and character counts of the item file and
its text sits on the scale of one character; every cell x swap x set of items shows the share of data/demo.json; the chain, the
items, the pair viewer, the link comparison, the tables, the layer panels (by keyboard and by pointer) and the 4B panels show the
values of the data files; the animated path shows at every stage the site, the group, the two spreads and the cuts of
data/trace.json, stands half way at half of the write, steps, plays and pauses and follows a selected paragraph, and the trace table
and the causal figure hold its values; the three planes of the 4B examples hold
the marks of data/geom-4b.json; the dose figure shows the share, interval, mean margin and item margins of data/steer.json at every unit,
cell and dose; the two count figures show the values of data/count-curve.json and data/count-readout.json; no "NaN" or "undefined"
anywhere; every number that the page shows after these interactions is traceable
(the rule of tools/lint_page.py, with the data files added); without JavaScript the text, the first figure and the tables are there.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import subprocess
import sys
import time
from urllib.parse import urlsplit
from contextvars import ContextVar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lint_page  # noqa: E402
from page_strings_ko import display_value  # noqa: E402

from playwright.async_api import async_playwright  # noqa: E402

HERE = lint_page.HERE
problems: list[str] = []
current_view = ContextVar("current_view", default="")
counts = {"shares": 0, "chain rows": 0, "items": 0, "layers": 0, "link": 0, "tables": 0, "lead tokens": 0, "doses": 0, "count readouts": 0, "bars": 0,
          "stops": 0, "trace cells": 0, "plane marks": 0}
VIEWS = (("desktop-light", 1280, 900, "light"), ("desktop-dark", 1280, 900, "dark"), ("tablet-light", 820, 1100, "light"),
         ("tablet-dark", 820, 1100, "dark"), ("phone-light", 375, 800, "light"), ("phone-dark", 375, 800, "dark"))
TAIL_LINES = 6          # lines of a text that the pair viewer shows before "whole text" is chosen (assets/js/demo.js)


def data(name: str) -> dict:
    with open(os.path.join(HERE, "data", name)) as f:
        return json.load(f)


def expect(ok: bool, message: str) -> None:
    if not ok:
        problems.append(f"{current_view.get()}: {message}" if current_view.get() else message)


def lines_of(pieces: list[str]) -> list[list[int]]:
    out: list[list[int]] = [[]]
    for i, piece in enumerate(pieces):
        out[-1].append(i)
        if piece == "\n":
            out.append([])
    return [line for line in out if line]


# the text a reader sees, without the item texts, the axis ticks and the code blocks (those are data or code, not claims)
VISIBLE_TEXT = """() => {
  const skip = (n) => n.closest('[data-axis], [data-items], .ttext, .tip .t, .path-strip, script, style, noscript');
  const out = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) if (!skip(n.parentElement)) out.push(n.textContent);
  for (const e of document.querySelectorAll('[aria-label]')) out.push(e.getAttribute('aria-label'));
  return out.join('\\n');
}"""

TOKENS = """(sel) => [...document.querySelectorAll(sel + ' .tline')].map(line => ({
  count: line.querySelector('.count')?.textContent ?? null,
  toks: [...line.querySelectorAll('.tok')].map(t => ({ text: t.textContent, cls: t.className, i: +t.dataset.i, c: +t.dataset.c,
                                                       left: t.offsetLeft, width: t.getBoundingClientRect().width })) }))"""


# Capture text produced during interactions, including transient tooltips and option
# labels that can disappear before a full-page snapshot. Numerical ticks alone do not
# need a language check. The static version is audited independently by lint_page.py.
OBSERVE_FIGURE_TEXT = """() => {
  const seen = new Map();
  const quoted = 'code, pre, .citation, [data-items], .ttext, .tip .t, #tip .t, script, style, noscript';
  function record(e, value) {
    if (value && /[A-Za-z]/.test(value) && !e.closest(quoted))
      seen.set(value.trim(), e.closest('[id]')?.id || e.localName);
  }
  function read(node) {
    if (!node.isConnected) return;
    if (node.nodeType === Node.TEXT_NODE) return record(node.parentElement, node.data);
    if (node.nodeType !== Node.ELEMENT_NODE || node.closest(quoted)) return;
    const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) record(n.parentElement, n.data);
    for (const e of [node, ...node.querySelectorAll('[aria-label],[title],[alt],optgroup[label]')])
      for (const attr of ['aria-label', 'title', 'alt', 'label']) record(e, e.getAttribute(attr));
  }
  const observer = new MutationObserver(mutations => {
    for (const m of mutations) {
      if (m.type === 'childList') m.addedNodes.forEach(read);
      else if (m.type === 'attributes') record(m.target, m.target.getAttribute(m.attributeName));
      else read(m.target);
    }
  });
  read(document.body);
  observer.observe(document.body, {subtree:true, childList:true, characterData:true,
                                  attributes:true, attributeFilter:['aria-label','title','alt','label']});
  window.collectedFigureText = () => [...seen].map(([value, where]) => [where, value]);
}"""


async def open_page(browser, url: str, width: int, height: int, scheme: str, log: list):
    ctx = await browser.new_context(viewport={"width": width, "height": height}, color_scheme=scheme)
    page = await ctx.new_page()
    page.on("console", lambda m: log.append(f"console {m.type}: {m.text}") if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: log.append(f"page error: {e}"))
    page.on("requestfailed", lambda r: log.append(f"request failed: {r.url}"))
    page.on("request", lambda r: log.append(f"request to another host: {r.url}") if urlsplit(r.url).netloc != urlsplit(url).netloc else None)
    page.on("response", lambda r: log.append(f"status {r.status}: {r.url}") if r.status >= 400 else None)
    await page.goto(url, wait_until="networkidle")
    if url.endswith("/ko/"):
        await page.evaluate(OBSERVE_FIGURE_TEXT)
    for sel, name in (("#causal-plot svg", "trace.json"), ("#cmp-plot svg", "geom-4b.json"),
                      ("#s5lc-gates-plot svg", "s5-circuits.json"), ("#poly-circle-plot svg", "s5-circuits.json")):
        if os.path.exists(os.path.join(HERE, "data", name)):
            await page.wait_for_selector(sel)
    return ctx, page


async def open_folds(page) -> None:
    """the blocks that stay closed until asked for (evidence and numbers of the worked example, training details, numbers per layer,
    what was checked) are opened by their summaries; the figures inside them are drawn once they are visible"""
    for i in range(await page.locator("details.fold, #sampled-pair").count()):
        d = page.locator("details.fold, #sampled-pair").nth(i)
        if await d.get_attribute("open") is None:
            await d.locator("> summary").click()
    await page.wait_for_selector("#layer-panels svg")
    await page.wait_for_selector("#clean-box .tok")
    await page.wait_for_selector("#items-plot svg")
    await page.wait_for_selector("#chain .chain-row .value")
    for sel, name in (("#read-lines svg", "count-readout.json"), ("#path-plot svg", "trace.json"),
                      ("#steer-items-plot svg", "steer.json"), ("#curve-plot svg", "count-curve.json")):
        if os.path.exists(os.path.join(HERE, "data", name)):
            await page.wait_for_selector(sel)


async def basic(page, name: str, width: int) -> None:
    scroll = await page.evaluate("document.documentElement.scrollWidth")
    expect(scroll <= width, f"{name}: the page scrolls sideways ({scroll} > {width})")
    html_text = await page.content()
    for needle in ("NaN", "undefined", "[object"):
        expect(needle not in html_text, f"{name}: {needle!r} in the page")
    fonts = await page.evaluate("Promise.all([document.fonts.load('15px \"Site Sans\"'), document.fonts.load('12px \"Geist Mono\"')]).then(r => r.map(x => x.length))")
    expect(all(n > 0 for n in fonts), f"{name}: a typeface did not load {fonts}")
    ids = await page.evaluate("[...document.querySelectorAll('[id]')].map(e => e.id)")
    expect(len(ids) == len(set(ids)), f"{name}: an id is used twice: {sorted(i for i in set(ids) if ids.count(i) > 1)}")
    numbers = await page.eval_on_selector_all("figure[id] > figcaption > b:first-child", "n => n.map(x => x.textContent)")
    prefix = "그림" if await page.locator("html").get_attribute("lang") == "ko" else "Figure"
    expect(numbers == [f"{prefix} {i}." for i in range(1, len(numbers) + 1)] and len(numbers) >= 8, f"{name}: figure numbers {numbers}")


async def line_document(page, example, number, comparison, name, expanded=()):
    blocks = await page.locator("#fig-lengths .line-example:visible").evaluate_all(r"""blocks => blocks.map(b => {
      const prompt = b.querySelector('.prompt-end');
      const range = document.createRange();
      const n = prompt.textContent.indexOf('\n');
      range.setStart(prompt.firstChild, 0);
      range.setEnd(prompt.firstChild, n);
      const box = range.getBoundingClientRect();
      const guides = [...b.querySelectorAll('.character-ruler i')].map(i => {
        const tick = i.getBoundingClientRect();
        return (tick.x + tick.width / 2 - box.x) / (box.width / n);
      });
      const lines = [...b.querySelector('.sample-text').children].filter(line => line.getClientRects().length);
      const last = lines.at(-1);
      const circle = last.matches('.unfinished') && getComputedStyle(last, '::after').borderTopStyle === 'solid';
      return [b.dataset.arm, prompt.textContent, lines.map(line => line.textContent).join(''), lines.length,
              circle, !!b.querySelector('.line-toggle').getClientRects().length, guides];
    })""")
    expect(await page.locator("#line-document").text_content() == str(number) and
           await page.locator("#line-corpus").text_content() == str(example["corpus_line"]), f"{name}: document identity")
    expect([b[0] for b in blocks] == ["none", comparison], f"{name}: baseline and selected comparison")
    for arm, prompt, text, shown, circle, toggle, guides in blocks:
        lines = example["text"][arm].split("\n")
        expected = lines if arm in expanded else lines[:12]
        expect(prompt == example["prompt_ends"]["40" if arm == "ref:40" else "100"] and text == "\n".join(expected) and
               shown == len(expected), f"{name}: stored prompt and visible lines for {arm}")
        expect(circle == (shown == len(lines)) and toggle == (len(lines) > 12), f"{name}: unfinished line and disclosure for {arm}")
        expect(all(abs(x-y) < .3 for x, y in zip(guides, (40, 100), strict=True)), f"{name}: character ruler for {arm}: {guides}")


async def line_figure(page, generation, name, interactive=True):
    examples = generation["examples"]
    lang = await page.locator("html").get_attribute("lang")
    labels = {arm: text for arm, text in await page.locator(".silhouette").evaluate_all(
        "nodes => nodes.map(n => [n.dataset.arm, n.querySelector('h5').textContent])")}
    fig = page.locator("#fig-lengths")
    height = (await fig.bounding_box())["height"]
    print(f"{name}: Figure 5 is {height:.0f} px tall")
    if name.startswith("desktop"):
        expect(height <= 1400, f"{name}: default figure height {height:.0f}px")
    default = "head:40"
    await line_document(page, examples[0], 1, default, name)
    if name.startswith("phone"):
        scroller = page.locator(".text-scroll").first
        offset = await scroller.evaluate("e => (e.scrollLeft = 100, e.scrollLeft)")
        expect(offset == 100 and await page.evaluate("window.scrollX") == 0, f"{name}: text scrolls inside its own panel")
        await line_document(page, examples[0], 1, default, name)
        await scroller.evaluate("e => e.scrollLeft = 0")
    stepper = page.locator("#line-stepper")
    tabs = fig.get_by_role("tab")
    more_baseline = fig.locator("#line-baseline .line-toggle input")
    more_comparison = fig.locator("#line-comparison .line-toggle input")
    if interactive:
        await stepper.wait_for()
        prev, next_doc = page.locator("#line-prev"), page.locator("#line-next")
        expect(await prev.is_disabled(), f"{name}: document picker starts at the first record")
        arms = [key for key in examples[0]["text"] if key != "none"]
        expect(await tabs.all_text_contents() == [labels[arm] for arm in arms] and
               await tabs.evaluate_all("nodes => nodes.map(n => n.dataset.arm)") == arms, f"{name}: comparison tabs")
        await tabs.first.press("End")
        await line_document(page, examples[0], 1, arms[-1], name)
        await tabs.last.press("ArrowRight")
        await line_document(page, examples[0], 1, default, name)
        for i, example in enumerate(examples):
            context = f"{name} document {i+1}"
            if i:
                await next_doc.click()
                await line_document(page, example, i+1, arms[-1], context)
            expanded = set()
            for j, arm in enumerate(arms):
                tab = tabs.nth(j)
                await tab.click()
                expect(await tab.get_attribute("aria-selected") == "true" and
                       await fig.get_by_role("tabpanel").get_attribute("aria-labelledby") == await tab.get_attribute("id"),
                       f"{context}: selected tab for {arm}")
                await line_document(page, example, i+1, arm, context, expanded)
                if j == 0 and await more_baseline.is_visible():
                    await more_baseline.check()
                    expanded.add("none")
                    await line_document(page, example, i+1, arm, context, expanded)
                if await more_comparison.is_visible():
                    await more_comparison.check()
                    await line_document(page, example, i+1, arm, context, expanded | {arm})
        expect(await next_doc.is_disabled(), f"{name}: end of the recorded examples")
        for _ in examples[1:]:
            await prev.click()
        await tabs.first.click()
        await line_document(page, examples[0], 1, default, name)
    else:
        expect(await stepper.is_hidden() and await tabs.count() == 0, f"{name}: static document and comparison")
        await more_comparison.check()
        await line_document(page, examples[0], 1, default, name, {default})
        await more_comparison.uncheck()
        await line_document(page, examples[0], 1, default, name)

    panels = await page.locator(".silhouette:visible").evaluate_all("""panels => panels.map(p => {
      const svg = p.querySelector('svg');
      const plot = p.querySelector('.edge-plot').getBoundingClientRect();
      const tick = p.querySelector('.median-tick').getBoundingClientRect();
      return [p.dataset.arm, !!p.closest('.edge-controls'), p.innerText, svg.viewBox.baseVal.height,
              [...svg.querySelectorAll('path')].map(path => path.getAttribute('d')).join(''),
              [...svg.querySelectorAll('line')].map(l => [+l.getAttribute('x1'), +l.getAttribute('x2')]),
              (tick.x + tick.width / 2 - plot.x) / svg.getScreenCTM().a];
    })""")
    expect([p[0] for p in panels] == list(generation["rows"]), f"{name}: visible silhouette order")
    if name.startswith(("desktop", "phone")):
        rows = await fig.locator(".edge-grid").evaluate_all("""grids => grids.map(grid => {
          const top = [...grid.children].map(panel => panel.offsetTop);
          return [...new Set(top)].map(y => top.filter(t => t === y).length);
        })""")
        expect(rows == ([[2, 2, 1], [2, 1]] if name.startswith("phone") else [[5], [3]]), f"{name}: panels per row {rows}")
    for arm, control, label, height, path, guides, tick in panels:
        row = generation["rows"][arm]
        expect(control == (arm not in examples[0]["text"]) and (lang == "ko" or row["label"] in label) and display_value(row["median"], lang) in label and
               row["mean"] in label, f"{name}: group and summary for {arm}")
        expect(guides == [[40, 40], [100, 100]] and abs(tick - row["median_tick"]) < .1, f"{name}: guides and median tick for {arm}")
        # Read the actual drawn horizontal segments, including their vertical
        # positions, independently of the labels, summaries and source texts.
        lengths = sorted((n for doc in row["line_lengths_by_document"] for n in doc), reverse=True)
        expect(height == len(lengths) and path == "".join(f"M0 {i}.5h{n}" for i, n in enumerate(lengths)),
               f"{name}: lengths and descending order of every bar for {arm}")
    full_range = page.locator("#line-full-range")
    await full_range.check()
    expanded = await page.locator(".edge-plot svg").evaluate_all(
        "plots => plots.every(s => Math.abs(s.getBoundingClientRect().width - s.parentElement.clientWidth) < 1)")
    expect(expanded, f"{name}: full range fits each panel")
    await full_range.uncheck()


async def rotate_path(page, trace: dict, name: str) -> None:
    plot = page.locator("#path-plot")
    reset = page.locator("#path-reset")
    end = plot.locator(".mesh-end").first
    front = await end.get_attribute("d")
    await plot.scroll_into_view_if_needed()
    box = await plot.bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    await page.mouse.move(x, y)
    await page.mouse.down()
    await page.mouse.move(x + 52, y + 20, steps=3)
    await page.mouse.up()
    expect(await end.get_attribute("d") != front and await reset.is_enabled(), f"{name}: dragging must rotate the mesh")
    await reset.click()
    expect(await end.get_attribute("d") == front and await reset.is_disabled(), f"{name}: reset must restore the front view")
    # A quarter turn puts the measured third coordinate on the screen's horizontal axis.
    for _ in range(9):
        await plot.press("ArrowRight")
    a, b = trace["widths"][0], trace["widths"][-1]
    curves = trace["path"]["stops"][0]["curves"]
    scale = float(await page.get_attribute("#fig-path", "data-scale"))
    async def end_x(w):
        path = await plot.locator(f'.mesh-end[data-width="{w}"]').get_attribute("d")
        return float(path.split("L")[-1].split()[0])
    difference = await end_x(b) - await end_x(a)
    delta_z = float(curves[b]["z"][-1]) - float(curves[a]["z"][-1])
    expect(abs(difference - delta_z * scale) < 0.5, f"{name}: the side view must show the recorded depth")
    if any(c.get("plane3d") for c in trace["path"]["stops"][0]["cuts"]):
        expect(await plot.locator(".threshold-plane").count() > 0, f"{name}: the rotated threshold plane is missing")
    await plot.press("Home")
    expect(await end.get_attribute("d") == front, f"{name}: keyboard reset must restore the mesh")


async def lead_figure(page, demo: dict, name: str, width: int) -> None:
    """the first figure against the item file: tokens, gates, character counts, and the scale of one character"""
    lead, c = demo["lead"], demo["constants"]
    info = next(x for x in demo["cells"] if x["key"] == lead["cell"])
    item = data(info["file"])["items"][lead["item"]]
    units = [str(c["l8_transform"])] + [str(t) for t in c["l9_transforms"]]
    want = lines_of(item["clean"])[-lead["lines"]:]
    got = await page.evaluate(TOKENS, "#fig-lead")
    expect(len(got) == len(want), f"{name}: first figure has {len(got)} lines")
    cw = await page.evaluate("parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--cw'))")
    for line, idx in zip(got, want):
        expect([t["i"] for t in line["toks"]] == idx, f"{name}: first figure, token indices of a line")
        end = idx[-2] if item["clean"][idx[-1]] == "\n" else idx[-1]
        expect(line["count"] == str(item["chars"][end]), f"{name}: first figure, count at the end of a line {line['count']!r}")
        for t in line["toks"]:
            i = t["i"]
            piece = item["clean"][i]
            expect(t["text"] == ("⏎" if piece == "\n" else piece), f"{name}: first figure, token {i} text {t['text']!r}")
            cls = set(t["cls"].split())
            for letter, unit in zip("abc", units):
                expect((letter in cls) == (item["gate"][unit][i] == "1"), f"{name}: first figure, token {i} gate of {unit}")
            expect(t["c"] == item["chars"][i], f"{name}: first figure, token {i} characters {t['c']}")
            expect(("last" in cls) == (i == len(item["clean"]) - 1), f"{name}: first figure, last-token mark at {i}")
            if piece != "\n":                                                 # one character is one unit of the horizontal axis
                expect(abs(t["left"] - (item["chars"][i] - len(piece)) * cw) < 1.0 and abs(t["width"] - len(piece) * cw) < 1.0,
                       f"{name}: first figure, token {i} is not on the character scale (left {t['left']}, width {t['width']}, character {cw})")
            counts["lead tokens"] += 1
    strips = await page.eval_on_selector_all("#fig-lead .tmap-line", "n => n.map(l => l.children.length)")
    expect(strips == [len(idx) for idx in want], f"{name}: strips of the first figure {strips}")
    bars = await page.eval_on_selector_all("#fig-lead .rates .bin", """n => n.map(b => ({ bin: b.dataset.bin, r: [...b.querySelectorAll('.bar')].map(x =>
        [x.style.getPropertyValue('--r'), x.getBoundingClientRect().height, x.textContent]), h: b.getBoundingClientRect().height, w: b.getBoundingClientRect().width }))""")
    names = [f"L9 transform {t}" for t in c["l9_transforms"]]
    for j, b in enumerate(bars):
        for k, n_ in enumerate(names):
            rate = demo["firing_rate"][n_]["by_chars_in_line"][j]
            expect(b["bin"] == rate["bin"] and b["r"][k][0] == rate["rate"], f"{name}: rate bar {b['bin']} of {n_}: {b['r'][k]}")
            expect(abs(b["r"][k][1] - max(1.0, float(rate["rate"]) * b["h"])) < 1.2, f"{name}: height of rate bar {b['bin']} of {n_}")
            expect(b["r"][k][2] in ("", rate["rate"]), f"{name}: label of rate bar {b['bin']} of {n_}: {b['r'][k][2]!r}")
        if width >= 1000:
            expect(abs(b["w"] - c["char_bin"] * cw) < 1.0, f"{name}: rate bin {b['bin']} is not {c['char_bin']} characters wide")
    visible = await page.evaluate("getComputedStyle(document.querySelector('#fig-lead .tmap')).display !== 'none'")
    fits = await page.evaluate("(() => { const b = document.querySelector('#fig-lead .tscroll'); return b.scrollWidth <= b.clientWidth + 1; })()")
    expect(fits or visible, f"{name}: the first figure's text does not fit and the strips are hidden")


def matches_readout(text: str, english: str, lang: str, reordered: bool = False) -> bool:
    if lang == "en":
        return text == english
    actual, expected = lint_page.number_literals(text), lint_page.number_literals(english)
    if reordered:
        return sorted(actual) == sorted(expected)
    return actual == expected


async def full_pass(page, demo: dict, layers: dict, splice: dict, corpus: str, name: str, lang: str) -> None:
    cells = [c["key"] for c in demo["cells"]]
    arms = demo["arms"]
    c = demo["constants"]
    units = [str(c["l8_transform"])] + [str(t) for t in c["l9_transforms"]]
    seen_text = [await page.evaluate(VISIBLE_TEXT)]
    chain_arms = await page.eval_on_selector_all("#chain .chain-row", "n => n.map(x => x.dataset.arm)")
    expect(len(chain_arms) == 14 and set(chain_arms) <= {a["key"] for a in arms}, f"chain rows {chain_arms}")

    # every cell x swap x set of items: the share, its interval, the means behind it, the chain, the items
    await page.evaluate("document.getElementById('items-details').open = true")
    for cell in cells:
        await page.click(f'#fig-items [data-scope="cell"] button[data-value="{cell}"]')
        for half in ("even", "odd", "all"):
            await page.click(f'#fig-items [data-scope="half"] button[data-value="{half}"]')
            pressed = await page.eval_on_selector_all('[data-scope] button[aria-pressed="true"]', "n => n.map(x => x.dataset.value)")
            expect(set(pressed) == {cell, half}, f"the controls of the figures disagree: {pressed}")
            mean = demo["means"][cell][half]
            for arm in arms:
                await page.select_option("#arm-select", arm["key"])
                e = demo["shares"][cell][arm["key"]][half]
                big = await page.inner_text("#share-big")
                interval = await page.inner_text("#share-interval")
                means = await page.inner_text("#share-means")
                expect(big == e["s"], f"share {cell} {arm['key']} {half}: page {big!r}, data {e['s']!r}")
                expect(matches_readout(interval, f"bootstrap interval {e['slo']} to {e['shi']}", lang), f"interval {cell} {arm['key']} {half}: {interval!r}")
                expect(matches_readout(means, f"mean(m_clean - m_patched) {mean['num'][arm['key']]} / mean(m_clean - m_corrupt) {mean['den']}, {mean['n']} items", lang),
                       f"means {cell} {arm['key']} {half}: {means!r}")
                counts["shares"] += 1
                if half == "even":
                    rows = await page.eval_on_selector_all("#items-table tbody tr", "rows => rows.map(r => [...r.cells].map(c => c.textContent))")
                    m = demo["margins"][cell]
                    expect(len(rows) == demo["items"], f"items table {cell} {arm['key']}: {len(rows)} rows")
                    for i in (0, 17, 63):
                        expect(rows[i][2:] == [m["clean"][i], m["corrupt"][i], m["arms"][arm["key"]][i]], f"items table {cell} {arm['key']} item {i}: {rows[i]}")
                    marks = await page.eval_on_selector_all("#items-plot .pt-patched", "n => n.length")
                    expect(marks == demo["items"], f"items plot {cell} {arm['key']}: {marks} marks")
            dim = await page.eval_on_selector_all("#items-plot .item-col.dim", "n => n.length")
            expect(dim == (0 if half == "all" else demo["items"] // 2), f"items plot {cell} {half}: {dim} faded items")
            shown = await page.eval_on_selector_all("#chain .chain-row", """n => n.map(x => [x.dataset.arm, x.querySelector('.value').textContent,
                x.querySelector('.track').style.getPropertyValue('--v'), x.querySelector('.pt').getBoundingClientRect().left + 5.5 - x.querySelector('.track').getBoundingClientRect().left,
                x.querySelector('.track').getBoundingClientRect().width])""")
            for arm_key, text, v, dot, track in shown:
                e = demo["shares"][cell][arm_key][half]
                expect(matches_readout(text, f"{e['s']} ({e['slo']} to {e['shi']})", lang), f"chain {cell} {half} {arm_key}: {text!r}")
                x = (e["v"] + 0.06) / 1.06                                   # the share axis of assets/js/demo.js
                expect(abs(float(v) - x) < 1e-6 and abs(dot - x * track) < 1.5, f"chain {cell} {half} {arm_key}: the dot is not at its share")
                counts["chain rows"] += 1
        seen_text.append(await page.evaluate(VISIBLE_TEXT))

    # the link comparison, both changes, every cell and set of items
    for cell in cells:
        await page.click(f'#fig-link [data-scope="cell"] button[data-value="{cell}"]')
        for half in ("even", "odd", "all"):
            await page.click(f'#fig-link [data-scope="half"] button[data-value="{half}"]')
            for base in demo["link_labels"]["bases"]:
                await page.click(f'#base-seg button[data-value="{base}"]')
                shown = await page.eval_on_selector_all("#link-panels .hbar", "n => n.map(x => [x.querySelector('b').textContent, x.querySelector('i').style.getPropertyValue('--v')])")
                want = []
                for route in demo["link_labels"]["routes"]:
                    for row in demo["link_table"][half]:
                        if (row["part"] != "random" and row["base"] != base) or route not in row["cells"][cell]:
                            continue
                        want.append(row["cells"][cell][route])
                expect([s[0] for s in shown] == want, f"link {cell} {half} {base}: {shown} != {want}")
                expect(all(abs(float(v) - max(0.0, min(1.0, float(t)))) < 1e-9 for t, v in shown), f"link {cell} {half} {base}: a bar is not as long as its value")
                expect(len(want) == 11, f"link {cell} {half} {base}: {len(want)} bars")
                counts["link"] += 1
    seen_text.append(await page.evaluate(VISIBLE_TEXT))

    # the pair viewer: by the number field, by the buttons, by a click in the plot; texts, gates and counts against the item files
    await page.click('#fig-items [data-scope="half"] button[data-value="even"]')
    for cell_info in demo["cells"]:
        cell = cell_info["key"]
        items = data(cell_info["file"])["items"]
        await page.click(f'#fig-pair [data-scope="cell"] button[data-value="{cell}"]')
        await page.select_option("#arm-select", "head_o")
        for i in (0, 5, 31, 63):
            await page.fill("#item-number", str(i))
            await page.press("#item-number", "Enter")
            await page.wait_for_function(f"document.getElementById('clean-box').dataset.shown === '{cell}/{i}'")
            title = await page.inner_text("#viewer-title")
            expect(matches_readout(title, f"Item {i} of {cell}, {'odd' if i % 2 else 'even'}-numbered", lang, reordered=True), f"viewer title {title!r}")
            m = demo["margins"][cell]
            cm, xm = await page.inner_text("#clean-margins"), await page.inner_text("#corrupt-margins")
            expect(matches_readout(cm, f"margin {m['clean'][i]}; with the selected swap {m['arms']['head_o'][i]}", lang), f"clean margins {cell} {i}: {cm!r}")
            expect(matches_readout(xm, f"margin {m['corrupt'][i]}", lang), f"corrupt margins {cell} {i}: {xm!r}")
            for mode in ("tail", "all"):
                await page.click(f'#lines-seg button[data-value="{mode}"]')
                for kind, box in (("clean", "#clean-box"), ("corrupt", "#corrupt-box")):
                    pieces = items[i][kind]
                    want = lines_of(pieces)
                    want = want[-TAIL_LINES:] if mode == "tail" else want
                    got = await page.evaluate(TOKENS, box)
                    expect([[t["i"] for t in line["toks"]] for line in got] == want, f"{kind} text {cell} {i} {mode}: token indices")
                    expect("".join(t["text"] for line in got for t in line["toks"]).replace("⏎", "\n") == "".join(pieces[j] for line in want for j in line),
                           f"{kind} text {cell} {i} {mode}: text")
                    last = [t for line in got for t in line["toks"] if "last" in t["cls"].split()]
                    expect(len(last) == 1 and last[0]["i"] == len(pieces) - 1 and last[0]["text"] == pieces[-1], f"{kind} text {cell} {i} {mode}: last token")
                    if kind == "clean":
                        for letter, unit in zip("abc", units):
                            marked = [t["i"] for line in got for t in line["toks"] if letter in t["cls"].split()]
                            expect(marked == [j for line in want for j in line if items[i]["gate"][unit][j] == "1"], f"gate marks of {unit}, {cell} {i} {mode}")
                        expect(all(t["c"] == items[i]["chars"][t["i"]] for line in got for t in line["toks"]), f"character counts {cell} {i} {mode}")
                        unknown = [t["i"] for line in got for t in line["toks"] if "u" in t["cls"].split()]
                        expect(unknown == [j for line in want for j in line if items[i]["known"][j] == "0"], f"tokens without a known count {cell} {i} {mode}")
                    for line, idx in zip(got, want):                          # the count after a line is the number of its characters
                        text = "".join(pieces[j] for j in idx).rstrip("\n")
                        expect(line["count"] in (None, str(len(text))), f"{kind} text {cell} {i} {mode}: count {line['count']!r} for a line of {len(text)}")
                    inside = await page.evaluate("""(sel) => { const box = document.querySelector(sel).getBoundingClientRect();
                      const tok = document.querySelector(sel + ' .tok.last').getBoundingClientRect();
                      return tok.left >= box.left - 1 && tok.right <= box.right + 1; }""", box)
                    expect(inside, f"the last token of the {kind} text of {cell} item {i} ({mode}) is outside the visible part of its box")
            await page.click('#lines-seg button[data-value="tail"]')
            pre = await page.evaluate("[...document.querySelectorAll('#viewer .tline')].every(p => getComputedStyle(p).whiteSpace === 'pre')")
            expect(pre, "a text box wraps its text")
            counts["items"] += 1
        await page.click("#item-prev")
        expect(await page.input_value("#item-number") == "62", "previous-item button")
        await page.click("#item-next")
        await page.click("#item-next")
        expect(await page.input_value("#item-number") == "0", "next-item button wraps around")
        cols = page.locator("#items-plot .item-col")
        tenth = await cols.nth(10).get_attribute("data-item")                  # the items stand in the order of their clean margin
        await cols.nth(10).click()
        expect(await page.input_value("#item-number") == tenth, "click on an item in the plot")
        await page.click('#sort-seg button[data-value="clean"]')
        order = await page.eval_on_selector_all("#items-plot .item-col", "n => n.map(x => +x.dataset.item)")
        clean = [float(v) for v in demo["margins"][cell]["clean"]]
        expect(sorted(order) == list(range(demo["items"])) and all(clean[a] >= clean[b] for a, b in zip(order, order[1:])), f"order by clean margin, {cell}")
        await page.click('#sort-seg button[data-value="index"]')
    await page.locator("#items-plot .item-col").nth(20).hover()
    tip = await page.inner_text("#tip")
    expect(("Item 20" in tip if lang == "en" else "20" in lint_page.number_literals(tip)) and demo["margins"][cells[-1]]["clean"][20] in tip, f"tooltip {tip!r}")
    await page.locator("#items-plot .item-col").nth(33).focus()
    await page.keyboard.press("Enter")
    expect(await page.input_value("#item-number") == "33", "an item of the plot by keyboard")
    seen_text.append(await page.evaluate(VISIBLE_TEXT))

    # the chain: every row by pointer, one by keyboard
    for arm_key in chain_arms:
        await page.click(f'#chain .chain-row[data-arm="{arm_key}"]')
        expect(await page.input_value("#arm-select") == arm_key, f"chain row {arm_key} did not load its swap")
        pressed = await page.eval_on_selector_all('#chain .chain-row[aria-pressed="true"]', "n => n.map(x => x.dataset.arm)")
        expect(pressed == [arm_key], f"chain row {arm_key}: pressed {pressed}")
        what = await page.inner_text("#share-what")
        arm = next(a for a in arms if a["key"] == arm_key)
        expect(matches_readout(what, f"{arm['label']}. {arm['what']}", lang, reordered=True), f"chain row {arm_key}: description {what!r}")
    await page.focus(f'#chain .chain-row[data-arm="{chain_arms[3]}"]')
    await page.keyboard.press("Enter")
    expect(await page.input_value("#arm-select") == chain_arms[3], "chain row by keyboard")
    seen_text.append(await page.evaluate(VISIBLE_TEXT))

    # layers: the slider by keyboard, the position-0 switch, the pointer; spliced-in loss by pointer
    async def hover_layer(selector: str, layer: int, n: int) -> None:
        box = await page.locator(selector).first.bounding_box()
        await page.locator(selector).first.hover(position={"x": 40 + layer / (n - 1) * (box["width"] - 50), "y": box["height"] * 0.5})

    await page.locator("#layer-range").scroll_into_view_if_needed()
    await page.focus("#layer-range")
    await page.keyboard.press("Home")
    n = len(layers["rows"])
    for layer in range(n):
        if layer:
            await page.keyboard.press("ArrowRight")
        r = layers["rows"][layer]
        got = await page.eval_on_selector_all("#layer-readout b", "n => n.map(x => x.textContent)")
        want = [str(layer), r["dropped"]["state_mid"], r["dropped"]["state_post"], r["dropped"]["mlp"], r["mlp_train"], r["on_per_token"], r["alive_text"], r["penalty"]]
        expect(len(got) == len(want) and all(matches_readout(g, w, lang, reordered=True) for g, w in zip(got, want)), f"layer readout {layer}: {got}")
        await hover_layer("#splice-panels .plot svg", layer, n)
        s = splice["rows"][layer]
        got = await page.eval_on_selector_all("#splice-readout b", "n => n.map(x => x.textContent)")
        expect(got == [str(layer), s["state"], s["mlp"]], f"splice readout {layer}: {got}")
        counts["layers"] += 1
    await page.click('#p0-seg button[data-value="with_p0"]')
    got = await page.eval_on_selector_all("#layer-readout b", "n => n.map(x => x.textContent)")
    r = layers["rows"][-1]
    expect(got[1:4] == [r["with_p0"]["state_mid"], r["with_p0"]["state_post"], r["with_p0"]["mlp"]], f"position 0 included: {got}")
    await hover_layer("#layer-panels .plot svg", 6, n)
    expect(await page.input_value("#layer-range") == "6", "pointer on a layer panel")
    marks = await page.eval_on_selector_all("#layer-panels .panel", "n => n.map(p => [p.querySelectorAll('.plot .mark').length, p.querySelectorAll('.bar-rect').length])")
    expect(marks == [[2 * n, 0], [2 * n, 0], [n, 0], [0, n]], f"marks of the layer panels {marks}")
    marks = await page.eval_on_selector_all("#splice-panels .panel", "n => n.map(p => p.querySelectorAll('.mark.recorded').length)")
    expect(marks == [n, n], f"marks of the spliced-in loss panels {marks}")
    await page.click('#p0-seg button[data-value="dropped"]')
    if os.path.exists(os.path.join(HERE, "data", "layers-4b.json")):
        four = data("layers-4b.json")["rows"]
        await page.focus("#b4-range")
        await page.keyboard.press("Home")
        for layer, r in enumerate(four):
            if layer:
                await page.keyboard.press("ArrowRight")
            got = await page.eval_on_selector_all("#b4-readout b", "n => n.map(x => x.textContent)")
            want = [str(layer), r["dropped"]["state_mid"], r["dropped"]["state_post"], r["dropped"]["mlp"], r["mlp_train"], r["alive_text"], r["always_text"], r["always_energy"]]
            expect(len(got) == len(want) and all(matches_readout(g, w, lang, reordered=True) for g, w in zip(got, want)), f"4B readout {layer}: {got}")
            counts["layers"] += 1
        marks = await page.eval_on_selector_all("#b4-panels .panel", "n => n.map(p => [p.querySelectorAll('.plot .mark').length, p.querySelectorAll('.bar-rect').length])")
        expect(marks == [[2 * len(four), 0], [2 * len(four), 0], [0, len(four)], [len(four), 0]], f"marks of the 4B panels {marks}")
    seen_text.append(await page.evaluate(VISIBLE_TEXT))

    seen_text += await new_figures(page, demo, lang)

    # every table behind a "Table" line opens
    for i in range(await page.locator("details.more").count()):
        d = page.locator("details.more").nth(i)
        if await d.get_attribute("open") is None:
            await d.locator("summary").click()
        expect(await d.locator("table").count() == 1 and await d.locator("table").is_visible(), f"table {i} does not open")
        counts["tables"] += 1
    seen_text.append(await page.evaluate(VISIBLE_TEXT))

    # a hint on a token of the first figure
    tok = page.locator("#fig-lead .ttext .tok.last")
    await tok.scroll_into_view_if_needed()
    await tok.hover()
    tip = await page.inner_text("#tip")
    labels = ("마지막 토큰", "글자") if lang == "ko" else ("Last token", "characters")
    expect(all(word in tip for word in labels), f"token hint {tip!r}")

    bad = lint_page.untraceable("\n".join(seen_text), corpus, lang)
    expect(not bad, f"{name}: numbers shown that are not traceable: {bad}")
    html_text = await page.content()
    for needle in ("NaN", "undefined", "[object"):
        expect(needle not in html_text, f"after the interactions: {needle!r} in the page")


async def new_figures(page, demo: dict, lang: str) -> list[str]:
    """the dose figure, the two count figures and the bars of the 4B examples against their data files; returns the text seen"""
    seen = []
    if os.path.exists(os.path.join(HERE, "data", "steer.json")):
        steer = data("steer.json")
        expect(await page.locator("#steer-unit option").count() == len(steer["units"]), "dose figure: units offered")
        for unit in steer["units"]:
            await page.select_option("#steer-unit", unit["key"])
            for cell, c in steer["cells"].items():
                await page.click(f'#steer-cell button[data-value="{cell}"]')
                a = c["arms"][unit["key"]]
                for i, alpha in enumerate(steer["alphas"]):
                    await page.fill("#steer-dose", str(i))
                    got = [await page.inner_text(sel) for sel in ("#steer-dose-value", "#steer-share", "#steer-interval", "#steer-mean", "#steer-items-title")]
                    expect(got[:2] == [alpha, a["share"][i]] and lint_page.number_literals(got[2]) == [a["lo"][i], a["hi"][i]] and got[3] == a["mean"][i] and lint_page.number_literals(got[4]) == [alpha],
                           f"dose figure {unit['key']} {cell} {alpha}: {got}")
                    marks = await page.eval_on_selector_all("#steer-items-plot .item-col", "n => n.map(x => [+x.dataset.item, x.querySelector('.pt-patched').dataset.margin])")
                    expect(len(marks) == len(c["clean"]) and all(m == a["items"][i][j] for j, m in marks), f"dose figure {unit['key']} {cell} {alpha}: item margins")
                    chosen = await page.eval_on_selector_all("#steer-share-plot .mark.chosen, #steer-mean-plot .mark.chosen", "n => n.map(x => x.dataset.dose)")
                    expect(chosen == [alpha, alpha], f"dose figure {unit['key']} {cell} {alpha}: chosen marks {chosen}")
                    counts["doses"] += 1
                expect(await page.locator("#steer-key-ref-item").is_visible() == bool(unit["reference"]), f"dose figure {unit['key']}: reference line key")
            seen.append(await page.evaluate(VISIBLE_TEXT))
        i1 = steer["alphas"].index(steer["swap_dose"])                        # dose 1 is the demonstration's swap, on all items
        for cell in steer["cells"]:
            for unit in steer["units"]:
                expect(steer["cells"][cell]["arms"][unit["key"]]["share"][i1] == demo["shares"][cell][unit["key"]]["all"]["s"], f"dose 1 of {unit['key']} in {cell}")
    if os.path.exists(os.path.join(HERE, "data", "count-curve.json")):
        curve, read = data("count-curve.json"), data("count-readout.json")
        total = sum(len(w["counts"]) for w in curve["widths"].values())
        expect(await page.locator("#curve-plot .curve-pt").count() == total, "count curve: number of points")
        for count in (0, 7, 30, 60, 61, 100):
            await page.fill("#curve-count", str(count))
            got = await page.eval_on_selector_all("#curve-readout b", "n => n.map(x => x.textContent)")
            want = [str(count)] + [w["tokens"][count] for w in curve["widths"].values() if count < len(w["counts"])]
            expect(got == want, f"count curve readout at {count}: {got} != {want}")
            hot = await page.eval_on_selector_all("#curve-plot .curve-pt.hot", "n => n.map(x => x.dataset.count)")
            expect(hot == [str(count)] * (len(want) - 1), f"count curve: marked points at {count}: {hot}")
            counts["count readouts"] += 1
        for t in read["transforms"]:
            await page.click(f'#read-transform button[data-value="{t}"]')
            for w, d in read["widths"].items():
                await page.click(f'#read-width button[data-value="{w}"]')
                for count in (0, 25, len(d["counts"]) - 1):
                    await page.fill("#read-count", str(count))
                    got = await page.eval_on_selector_all("#read-readout b", "n => n.map(x => x.textContent)")
                    want = [str(count), d[t]["gate"][count], d[t]["frame"][count], read["threshold"][t], d[t]["rate"][count]]
                    expect(got == want, f"count readout {t} width {w} at {count}: {got} != {want}")
                    shade = await page.eval_on_selector_all(f'#read-plane .curve-pt[data-width="{w}"][data-count="{count}"]', "n => n.map(x => x.style.getPropertyValue('--t'))")
                    expect(len(shade) == 1 and abs(float(shade[0]) - float(d[t]["rate"][count])) < 1e-6, f"count readout {t} width {w} at {count}: shade {shade}")
                    counts["count readouts"] += 1
            seen.append(await page.evaluate(VISIBLE_TEXT))
        expect(await page.locator("#read-plane .read-arrow").count() == 2, "count readout: the read direction is not drawn")
    if os.path.exists(os.path.join(HERE, "data", "trace.json")):
        trace = data("trace.json")
        path = trace["path"]
        stops = path["stops"]
        before = next(i for i, x in enumerate(stops) if x["kind"] == "before")
        late = next(i for i, x in enumerate(stops) if i > before + 1 and x["cuts"])
        stages = [("a", 0, True), ("b", before - 1, False), ("c", before + 1, False), ("d", late, True), ("e", len(stops) - 1, False)]
        names = {k: await page.get_attribute("#fig-path", f"data-stage-{k}") for k, _, _ in stages}
        tops = []
        for i, (key, at, cuts) in enumerate(stages):
            await page.evaluate(f"document.getElementById('fig-path').jump({i})")
            st = stops[at]
            got = await page.eval_on_selector_all("#path-readout b", "n => n.map(x => x.textContent)")
            fr = st.get("frame", {})
            want = ([f"{i + 1} / {len(stages)}", st["id"]] + ([str(st["group"])] if st["group"] else []) + ([", ".join(fr["shared"]["cosines"])] if "shared" in fr else []) +
                    ([fr["holds"]] if fr else []) + ([fr["write_inside"]] if key == "c" and "write_inside" in fr else []) + [st["spread"]["count"], st["spread"]["remaining"]])
            expect(got == want, f"path figure, stage {key}: {got} != {want}")
            expect(names[key] in await page.inner_text("#path-readout"), f"path figure, stage {key}: its name is not shown")
            levels = await page.eval_on_selector_all("#path-plot .level", "n => n.map(x => [x.dataset.transform, x.dataset.shape, x.querySelectorAll('.level-pt').length, x.querySelectorAll('.level-side').length])")
            want_levels = [[str(c["transform"]), c["shape"], len(c.get("points", {})), int(c["shape"] == "line")] for c in st["cuts"]] if cuts else []
            expect(levels == want_levels, f"path figure, stage {key}: cuts {levels} != {want_levels}")
            active = await page.eval_on_selector_all("#story .story-step.active", "n => n.map(x => x.dataset.stage)")
            expect(set(active) <= {key} and (bool(active) or key == "e"), f"path figure, stage {key}: paragraphs marked {active}")
            tops.append(await page.evaluate("document.getElementById('path-plot').getBoundingClientRect().top - document.querySelector('#fig-path > .needs-js').getBoundingClientRect().top"))
            counts["stops"] += 1
        expect(max(tops) - min(tops) <= 1.5, f"path figure: the plot moves between the stages ({tops})")
        expect(await page.locator("#path-plot .mesh-end").count() == len(trace["widths"]), "path figure: one highlighted line end per width")
        expect(await page.locator("#path-plot .mesh-connector").count() >= 5, "path figure: connectors across the widths")
        # the write: between the state before it and the state after it every cell stands at before + t x write
        cells = await page.evaluate("""() => { const f = document.getElementById('fig-path'); const at = (p) => { f.jump(2); f.at(p);
            return [...document.querySelectorAll('#path-plot .mesh-end')].map(e => e.getAttribute('d').split('L').pop().split(' ').map(Number)); };
            return [at(%d), at(%d + 0.5), at(%d)]; }""" % (before, before, before + 1))
        expect(all(abs(m[k] - (a[k] + b[k]) / 2) < 0.6 for a, m, b in zip(*cells) for k in (0, 1)), "path figure: half of the write is not half way between the states before and after it")
        expect(await page.locator("#path-plot .trail").count() == len(trace["widths"]), "path figure: the displacement of the line ends is not drawn during the write")
        # on a wide screen a paragraph that scrolls to the middle of the window sets the stage: bring the figure into view first,
        # let that settle, and start from the first stage
        await page.locator("#path-play").scroll_into_view_if_needed()
        await page.wait_for_timeout(4200)
        await page.evaluate("document.getElementById('fig-path').jump(0)")
        await page.click('#path-colour button[data-value="remaining"]')
        expect(await page.get_attribute("#fig-path", "data-colour") == "remaining", "path figure: the colour choice")
        await page.click('#path-colour button[data-value="count"]')
        await page.click("#path-next")
        await page.wait_for_function("document.getElementById('fig-path').dataset.stage === 'b' && document.getElementById('fig-path').dataset.at === '%d'" % (before - 1), timeout=9000)
        await page.click("#path-prev")
        await page.wait_for_function("document.getElementById('fig-path').dataset.at === '0'", timeout=9000)
        await page.click("#path-play")
        expect(await page.get_attribute("#path-play", "aria-pressed") == "true", "path figure: the play button does not start")
        await page.wait_for_function("document.getElementById('fig-path').dataset.stage === 'b'", timeout=9000)
        await page.click("#path-play")
        expect(await page.get_attribute("#path-play", "aria-pressed") == "false", "path figure: the play button does not pause")
        await page.wait_for_timeout(1800)
        step = page.locator('#story .story-step[data-stage="c"]')
        await step.evaluate("e => e.scrollIntoView({ block: 'center' })")
        await page.wait_for_timeout(4200)
        if await page.evaluate("innerWidth") > 1000:                         # scrolled to the middle of the window, the paragraph has set its stage
            expect(await page.get_attribute("#fig-path", "data-stage") == "c", "path figure: the paragraph scrolled to the middle does not set the stage")
        await page.evaluate("document.getElementById('fig-path').jump(0)")
        await step.click()
        await page.wait_for_function("document.getElementById('fig-path').dataset.stage === 'c' && document.getElementById('fig-path').dataset.at === '%d'" % (before + 1), timeout=9000)
        shown = await page.eval_on_selector_all(".trace-table tbody tr", "rows => rows.map(r => [...r.querySelectorAll('td')].map(c => c.textContent))")
        want = [e["shares"] for row in trace["table"] for e in row["entries"]]
        expect(shown == want, f"trace table: {shown[:3]} ...")
        counts["trace cells"] += sum(len(r) for r in shown)
        box = await page.locator("#causal-plot svg").bounding_box()
        c = trace["causal"]
        for i in (0, len(c["counts"]) // 2, len(c["counts"]) - 1):
            await page.locator("#causal-plot svg").hover(position={"x": 44 + i / (len(c["counts"]) - 1) * (box["width"] - 56), "y": box["height"] / 2})
            got = await page.eval_on_selector_all("#causal-readout b", "n => n.map(x => x.textContent)")
            expect(got == [c["counts"][i]] + [c["arms"][k][i] for k in ("clean", "shift40", "shift60", "perm40", "inside", "rest", "state")], f"causal figure at {c['counts'][i]}: {got}")
        expect(await page.locator("#causal-plot path[data-arm]").count() == len(c["arms"]), "causal figure: all measured lines")
        seen.append(await page.evaluate(VISIBLE_TEXT))
    if os.path.exists(os.path.join(HERE, "data", "geom-4b.json")):
        geom = data("geom-4b.json")
        marks = await page.eval_on_selector_all("#aba-plot .cond", "n => n.map(x => x.dataset.condition)")
        expect(marks == [c["name"] for c in geom["aba"]["conditions"]], f"plane of the repetition rule: {len(marks)} condition marks")
        expect(await page.locator("#aba-plot .read-arrow").count() == 2 * len(geom["aba"]["reads"]), "plane of the repetition rule: read directions")
        words = await page.eval_on_selector_all("#leth-plot .word-pt", "n => n.map(x => x.dataset.word)")
        expect(sorted(words) == sorted(w["word"] for w in geom["lethality"]["words"]), f"word plane: {len(words)} words")
        cells = await page.eval_on_selector_all("#cmp-plot .cell", "n => n.map(x => [x.dataset.cell, x.getAttribute('class')])")
        kinds = {-1: "cell less", 0: "cell equal", 1: "cell greater"}
        expect(cells == [[f"{c['cur']}/{c['prev']}", kinds[c["outcome"]]] for c in geom["compare"]["cells"]], f"comparison plane: {len(cells)} cells")
        expect(await page.locator("#cmp-plot .read-arrow").count() == 4, "comparison plane: read directions")
        await page.locator("#leth-plot .word-pt").first.hover()
        tip = await page.inner_text("#tip")
        expect(any(w["word"] in tip and w["c4"] in tip for w in geom["lethality"]["words"]), f"word plane: hint {tip!r}")
        st = geom["state"]
        drawn = await page.eval_on_selector_all("#su-plot path[data-series]", "n => n.map(x => x.dataset.series)")
        expect(drawn == [x["key"] for x in st["series"]], f"dose figure of the last 4B part: lines {drawn}")
        marks = await page.eval_on_selector_all("#su-plot circle.mark", "n => n.map(x => [x.dataset.series, x.dataset.dose])")
        expect(marks == [[x["key"], p["dose"]] for x in st["series"] for p in x["points"]], "dose figure of the last 4B part: marks")
        expect(await page.locator("#su-plot .control-mark").count() == len(st["controls"]), "dose figure of the last 4B part: control marks")
        dose = await page.get_attribute("#fig-su", "data-at")
        shown = await page.eval_on_selector_all("#su-readout b", "n => n.map(x => x.textContent)")
        want = [dose] + [p["rate"] for x in st["series"] for p in x["points"] if p["dose"] == dose]
        expect(shown == want, f"dose figure of the last 4B part: read-out {shown} != {want}")
        counts["bars"] += len(marks)
        if "average" in geom:
            av = geom["average"]
            dots = await page.eval_on_selector_all("#avg-plot .hist", "n => n.map(x => x.dataset.types)")
            expect(dots == [x["types"] for x in av["histories"]], f"plane of the histories: {len(dots)} points")
            shown = await page.eval_on_selector_all("#fig-avg .hbar", """n => n.map(x => [x.querySelector('b').textContent, x.querySelector('i').style.getPropertyValue('--v'),
                x.querySelector('.hbar-track').getBoundingClientRect().width, x.querySelector('i').getBoundingClientRect().width])""")
            expect([b[0] for b in shown] == av["attention"] and [b[1] for b in shown] == av["attention"], f"attention by line: {shown}")
            expect(all(abs(b[3] - 4 * float(b[1]) * b[2]) < 1.5 for b in shown), "attention by line: a bar is not as long as its value on the axis from 0 to 0.25")
            counts["bars"] += len(shown)
            counts["plane marks"] += len(dots)
        counts["plane marks"] += len(marks) + len(words) + len(cells)
        seen.append(await page.evaluate(VISIBLE_TEXT))
    if os.path.exists(os.path.join(HERE, "data", "s5-circuits.json")):
        s5 = data("s5-circuits.json")
        for w in s5["linecount"]["widths"]:
            await page.click(f'#s5lc-width button[data-value="{w}"]')
            for stg in ("l21", "l12"):
                await page.click(f'#s5lc-stage button[data-value="{stg}"]')
                got = await page.eval_on_selector_all("#s5lc-readout b", "n => n.map(x => x.textContent)")
                bw = s5["linecount"]["by_width"][w]
                trig = bw["l21_trig"] if stg == "l21" else bw["l12_trig"]
                supp = bw["l21_supp"] if stg == "l21" else bw["l12_supp"]
                expect(got == [w, bw["crossing"], trig[-2], supp[-2], s5["linecount"]["c44_delta_2x"]], f"s5 linecount {w} {stg}: {got}")
                counts["count readouts"] += 1
        await page.click('#s5lc-width button[data-value="80"]')
        await page.click('#s5lc-stage button[data-value="l21"]')
        for dom_key in ("months", "weekdays"):
            await page.click(f'#poly-domain button[data-value="{dom_key}"]')
            dom = s5["polymorphic"]["domains"][dom_key]
            for op_key in ("both", "414", "1368"):
                await page.click(f'#poly-op button[data-value="{op_key}"]')
                got = await page.eval_on_selector_all("#poly-readout b", "n => n.map(x => x.textContent)")
                expect(got == [dom["g0"], dom["plane_share"], dom["cos_414_m0"], f"{dom['swap_deg']}°", dom["swap_acc"]], f"polymorphic {dom_key} {op_key}: {got}")
                n_arrows = await page.locator("#poly-circle-plot .s5-tan-arrow").count()
                want_arrows = len(dom["points"]) * (2 if op_key == "both" else 1)
                expect(n_arrows == want_arrows, f"polymorphic {dom_key} {op_key}: {n_arrows} arrows != {want_arrows}")
                counts["plane marks"] += len(dom["points"])
        await page.click('#poly-domain button[data-value="months"]')
        await page.click('#poly-op button[data-value="both"]')
        seen.append(await page.evaluate(VISIBLE_TEXT))
    return seen


async def check_language_links(page, url, lang):
    other = "ko" if lang == "en" else "en"
    links = await page.evaluate("""() => ({
      lang: document.documentElement.lang,
      alternates: Object.fromEntries([...document.querySelectorAll('link[rel=alternate][hreflang]')]
        .map(e => [e.hreflang, new URL(e.href).pathname])),
      navigable: [...document.querySelectorAll('header a')].filter(e => e.getClientRects().length)
        .map(e => new URL(e.href).pathname),
      title: document.title,
      preview: document.querySelector('meta[property="og:image"]')?.content,
      description: document.querySelector('meta[name=description]')?.content
    })""")
    dest = {"en": "/", "ko": "/ko/"}
    expect(links["lang"] == lang and all(links["alternates"].get(k) == path for k, path in dest.items()),
           f"{url}: language and alternate URLs {links['alternates']}")
    expect(links["preview"] == "https://statescope.ai/assets/og-card.png", f"{url}: social preview {links['preview']}")
    expect(dest[other] in links["navigable"], f"{url}: missing visible language link in header")
    if lang == "ko":
        expect(all(re.search("[가-힣]", links[k]) for k in ("title", "description")), f"{url}: title/description")


async def figure_values(page):
    """Record the values at each tick, readout field, legend entry and mark.
    Compare plot coordinates at a shared desktop width and pin the animated stage.
    Text positions and graphic elements in legends are typesetting, not data.
    """
    if await page.locator("#fig-path").count():
        await page.evaluate("document.getElementById('fig-path').jump(0)")
    return await page.evaluate(r"""numberPattern => {
      const result = {};
      const number = new RegExp(numberPattern, "g");
      const fields = [
        'svg text', '.overview-pair b', '.layer-readout b', '.readout > span', '.keys li',
        '.ruler span', '.rates-x span', '.rates-y span', '.rate-label', '.rates .bin',
        '.hbar-axis span', '.hbar b', '.chain-row .value', '.edge-stats span', '.edge-axis span',
        '.character-ruler i', '.panel h4', 'output', '#share-means', '#share-interval', '#share-big',
        '#clean-margins', '#corrupt-margins', '#viewer-title'
      ];
      const geometry = 'path,circle,rect,line,polyline,polygon,ellipse';
      const attributes = ['d','points','cx','cy','r','rx','ry','x','y','x1','y1','x2','y2','width','height','transform'];
      for (const fig of document.querySelectorAll('figure[id]')) {
        const contents = {};
        for (const field of fields) {
          const values = [];
          for (const e of fig.querySelectorAll(field)) {
            if (e.closest('pre, .keys svg')) continue;
            let text = e.textContent;
            // Normalize the order of the cell and item, and of the source and destination
            // of this steering route, without losing the association of numbers to each.
            if (field === '#viewer-title') {
              const cell = text.match(/(?:width|count):\d+/)?.[0];
              if (cell) text = text.replace(cell, '') + ' ' + cell;
            } else if (fig.id === 'fig-steer' && e.matches('.keys li') && text.includes('층 mixer를 거치는')) {
              text = text.replace(/(\d+)층 mixer를 거치는 (.*)/, '$2 mixer $1');
            }
            const nums = text.match(number);
            if (!nums) continue;
            // "a of b" and "b개 중 a개" are the same count. All other fields retain order.
            if (/\d[\d,]* of [\d,]+|[\d,]+개 중/.test(e.textContent)) nums.sort();
            values.push(nums);
          }
          if (values.length) contents[field] = values;
        }
        // Include series IDs and the recorded sample associated with each mark, even
        // when a separate chart uses the same coordinates. CSS encodes HTML bar sizes.
        contents.marks = [...fig.querySelectorAll('.plot svg, .overview-pair svg, .edge-plot svg, #fig-layer svg, .path-strip svg')].map((svg, i) => {
          const marks = [...svg.querySelectorAll(geometry)].map(e => [
            e.localName, e.getAttribute('class'), ...attributes.map(k => e.getAttribute(k)),
            Object.entries(e.dataset), e.getAttribute('style')
          ]);
          return [svg.closest('[id]')?.id, marks];
        });
        contents.bars = [...fig.querySelectorAll('.hbar i,.chain-row .track,.rates .bar')].map(e => [
          e.style.getPropertyValue('--v'), e.style.getPropertyValue('--r')
        ]);
        result[fig.id] = contents;
      }
      return result;
    }""", lint_page.NUMBER.pattern)


async def run_locale(browser, args, lang, root, corpus, demo, layers, splice):
    url = root if lang == "en" else root + "ko/"
    snapshots = {}
    for view, width, height, scheme in VIEWS:
        name = f"{view}-{lang}"
        current_view.set(name)
        log: list[str] = []
        ctx, page = await open_page(browser, url, width, height, scheme, log)
        await check_language_links(page, url, lang)
        await basic(page, name, width)
        expect(await page.locator("#fig-lead .tok").first.is_visible(), f"{name}: wrapped text starts hidden")
        if os.path.exists(os.path.join(HERE, "data", "trace.json")):
            await page.wait_for_selector("#path-plot svg")
            expect(await page.locator("#path-play").is_visible(), f"{name}: geometry controls start hidden")
            await rotate_path(page, data("trace.json"), name)
        expect(await page.locator("#evidence-block").get_attribute("open") is None,
               f"{name}: detailed counting evidence starts expanded")
        if args.shots:                                                    # before the interactions: the page as a reader first sees it
            os.makedirs(args.shots, exist_ok=True)
            await page.screenshot(path=os.path.join(args.shots, f"{name}.png"), full_page=True)
            later = []                                                    # figures inside a closed block are taken once it is open
            for fig in await page.eval_on_selector_all("figure[id]", "n => n.map(f => f.id)"):
                box = "#fig-path > .needs-js" if fig == "fig-path" else f"#{fig}"   # on a wide screen that figure has no box of its own
                if await page.locator(box).is_visible():
                    await page.locator(box).screenshot(path=os.path.join(args.shots, f"{name}-{fig}.png"))
                else:
                    later.append(box)
        if lint_page.has("generated-lines.json"):
            expect(await page.locator("#sampled-pair").get_attribute("open") is None, f"{name}: line measurements start closed")
            await line_figure(page, data("generated-lines.json"), name)
        await open_folds(page)
        if view == "desktop-light":
            snapshots = await figure_values(page)
        if lint_page.has("generated-lines.json"):
            generation = data("generated-lines.json")
            histograms = await page.locator("#sampled-pair .length-row:visible").evaluate_all(
                "rows => rows.map(r => [r.dataset.arm, [...r.querySelectorAll('rect')].map(b => +b.dataset.lines), r.innerText])")
            expect([r[0] for r in histograms] == list(generation["rows"]), f"{name}: order of generated conditions")
            for key, bars, label in histograms:
                result = generation["rows"][key]
                expect(bars == result["bins"] and display_value(result["median"], lang) in label and result["mean"] in label, f"{name}: distribution for {key}")
        await lead_figure(page, demo, name, width)
        if args.shots:
            for box in later:
                fig = box.split()[0][1:]
                await page.locator(box).screenshot(path=os.path.join(args.shots, f"{name}-{fig}.png"))
        await basic(page, name + " with the closed blocks opened", width)
        if view in ("desktop-light", "phone-light"):
            await full_pass(page, demo, layers, splice, corpus, name, lang)
            await basic(page, name + " after the interactions", width)
        if lang == "ko":
            found, _ = lint_page.english_findings(await page.evaluate("collectedFigureText()"))
            print(f"{name}: {len(found)} unexpected English fragments in figure states")
            for fragment in found:
                problems.append(f"{name}: unexpected English: {fragment}")
        for line in log:
            problems.append(f"{name}: {line}")
        print(f"{name}: loaded, {len(log)} console or network problems")
        await ctx.close()
    current_view.set(f"{lang} no JavaScript")
    # without JavaScript: the text, the first figure and the tables are there, and no empty interactive block shows
    ctx = await browser.new_context(java_script_enabled=False, viewport={"width": 1280, "height": 900})
    page = await ctx.new_page()
    await page.goto(url)
    if lint_page.has("generated-lines.json"):
        await page.evaluate("document.fonts.ready")
        await line_figure(page, data("generated-lines.json"), f"without JavaScript-{lang}", interactive=False)
    for i in range(await page.locator("details.fold, #sampled-pair").count()):
        await page.locator("details.fold, #sampled-pair").nth(i).locator("> summary").click()
    for i in range(await page.locator("details.more:visible").count()):
        await page.locator("details.more:visible").nth(i).locator("summary").click()
    tables = await page.locator("table:visible").count()
    # shares, rates, link, layers, spliced-in loss, details; 4B: layers, details; the trace table
    want = 6 + 2 * os.path.exists(os.path.join(HERE, "data", "layers-4b.json")) + os.path.exists(os.path.join(HERE, "data", "trace.json"))
    want += sum(n for file, n in (("state-subspaces.json", 1), ("width-edit.json", 1), ("generated-lines.json", 1), ("code-behaviour.json", 2), ("s5-circuits.json", 2)) if lint_page.has(file))
    if os.path.exists(os.path.join(HERE, "data", "trace.json")):
        expect(await page.locator(".path-strip svg:visible").count() == 5, "without JavaScript: the strip of stops is not there")
        expect(await page.locator("#story .story-step:visible").count() == 5, "without JavaScript: the paragraphs of the story are not there")
    expect(tables == want, f"without JavaScript: {tables} tables visible, {want} expected")
    expect(await page.locator(".needs-js:visible").count() == 0, "without JavaScript: an empty interactive block is visible")
    expect(await page.locator("#fig-lead .tok:visible").count() > 100, "without JavaScript: the first figure is not there")
    expect(await page.locator("#fig-layer svg:visible").count() == 1, "without JavaScript: the schematic is not there")
    if args.shots:
        await page.screenshot(path=os.path.join(args.shots, f"no-javascript-{lang}.png"), full_page=True)
    print(f"{lang} no JavaScript: {tables} tables visible")
    await page.set_viewport_size({"width": 375, "height": 800})
    for scheme in ("light", "dark"):
        await page.emulate_media(color_scheme=scheme)
        expect(await page.evaluate("document.documentElement.scrollWidth") <= 375,
               f"phone page scrolls sideways without JavaScript in {scheme}")
    await ctx.close()
    current_view.set(f"{lang} print")
    # print: the page lays out without its controls
    ctx = await browser.new_context(viewport={"width": 794, "height": 1123})
    page = await ctx.new_page()
    await page.goto(url, wait_until="networkidle")
    await page.emulate_media(media="print")
    expect(await page.locator(".controls:visible").count() == 0, "print: controls are visible")
    expect(await page.evaluate("document.documentElement.scrollWidth") <= 794, "print: the page is wider than the sheet")
    if args.shots:
        await page.pdf(path=os.path.join(args.shots, f"print-{lang}.pdf"), format="A4", print_background=False)
    await ctx.close()
    return snapshots


async def run(args) -> None:
    url = f"http://127.0.0.1:{args.port}/"
    demo, layers, splice = data("demo.json"), data("layers.json"), data("splice.json")
    corpus = lint_page.source_text(args.repo) + "\n" + lint_page.data_values(lint_page.page_data())
    corpus += "\n" + " ".join(str(i) for i in range(demo["items"]))          # item numbers are positions in the item file, not measurements
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        langs = list(lint_page.PAGES)
        runs = await asyncio.gather(*(run_locale(browser, args, lang, url, corpus, demo, layers, splice) for lang in langs))
        snapshots = dict(zip(langs, runs, strict=True))
        total_marks = total_fields = total_bars = 0
        for fig in sorted(snapshots["en"].keys() | snapshots["ko"].keys()):
            en, ko = (snapshots[k].get(fig, {}) for k in ("en", "ko"))
            for selector in sorted(en.keys() | ko.keys()):
                left, right = en.get(selector), ko.get(selector)
                if left != right:
                    problems.append(f"{fig} {selector}: English and Korean plotted geometry or numeric labels differ")
            total_marks += sum(len(marks) for _, marks in en.get("marks", []))
            total_bars += len(en.get("bars", []))
            total_fields += sum(len(v) for k, v in en.items() if k not in ("marks", "bars"))
        print(f"Direct comparison at desktop width: {len(snapshots['en'])} figures; {total_fields} numeric labels/fields, "
              f"{total_marks} SVG drawing elements and {total_bars} HTML bar/track values.")
        await browser.close()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--shots", default=None)
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    server = subprocess.Popen([sys.executable, "-m", "http.server", str(args.port), "--bind", "127.0.0.1", "--directory", HERE],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1.0)
        asyncio.run(run(args))
    finally:
        server.terminate()
    print("interactions checked:", ", ".join(f"{v} {k}" for k, v in counts.items()))
    print(f"{len(problems)} problems")
    for line in problems:
        print("  PROBLEM:", line)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
