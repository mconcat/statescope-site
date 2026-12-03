"""Static hygiene, link, figure-numbering, and EN/KO metric-set linter for statescope-site.

Usage:
    python3 -B tools/lint_site.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
TOKEN_RE = re.compile(r"\{\{(m|table)\|([a-zA-Z0-9_]+)\}\}")


def check_no_machine_paths() -> list[str]:
    errs: list[str] = []
    skip_dirs = {".git", "__pycache__"}
    for p in HERE.rglob("*"):
        if any(part in skip_dirs for part in p.parts) or not p.is_file():
            continue
        if p.resolve() == Path(__file__).resolve() or p.suffix in {".woff2", ".png", ".ico"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for needle in ("/home/", "/Users/", "C:\\Users\\"):
            if needle in txt:
                errs.append(f"{p.relative_to(HERE)}: contains machine path {needle!r}")
    return errs


def check_templates(data: dict) -> list[str]:
    errs: list[str] = []
    en_tpl = (HERE / "tools" / "en.template.html").read_text(encoding="utf-8")
    ko_tpl = (HERE / "tools" / "ko.template.html").read_text(encoding="utf-8")

    en_tokens = set(TOKEN_RE.findall(en_tpl))
    ko_tokens = set(TOKEN_RE.findall(ko_tpl))
    if en_tokens != ko_tokens:
        only_en = sorted(en_tokens - ko_tokens)
        only_ko = sorted(ko_tokens - en_tokens)
        errs.append(f"Template token set mismatch: only_en={only_en}, only_ko={only_ko}")

    used_metrics = {k for kind, k in en_tokens | ko_tokens if kind == "m"}
    missing = sorted(used_metrics - set(data["metrics"].keys()))
    if missing:
        errs.append(f"Missing metrics in statescope.json: {missing}")
    return errs


def check_built_page(rel: str, prefix: str) -> list[str]:
    errs: list[str] = []
    p = HERE / rel
    txt = p.read_text(encoding="utf-8")

    for bad in ("{{", "}}", "NaN", "undefined", "[object"):
        if bad in txt:
            errs.append(f"{rel}: contains forbidden token {bad!r}")
    if "$" in txt:
        errs.append(f"{rel}: contains raw '$' character")

    ids = re.findall(r'\bid="([^"]+)"', txt)
    dups = sorted({x for x in ids if ids.count(x) > 1})
    if dups:
        errs.append(f"{rel}: duplicate id attributes {dups}")
    id_set = set(ids)

    figs = re.findall(r"<figcaption><b>([^<]+)</b>", txt)
    expected = [f"{prefix} {i}." for i in range(1, len(figs) + 1)]
    if figs != expected or len(figs) != 7:
        errs.append(f"{rel}: expected 7 sequential figures {expected}, got {figs}")

    for attr, target in re.findall(r'\b(href|src)="([^"]+)"', txt):
        if target.startswith(("https://", "http://")):
            continue
        if target.startswith("#"):
            if target[1:] not in id_set:
                errs.append(f"{rel}: broken anchor {target}")
            continue
        target_clean = target.split("?", 1)[0].split("#", 1)[0]
        resolved = (p.parent / target_clean).resolve()
        if target_clean.endswith("/"):
            resolved = resolved / "index.html"
        if not resolved.exists():
            errs.append(f"{rel}: broken relative {attr}={target!r}")
    return errs


def main() -> None:
    data = json.loads((HERE / "data" / "statescope.json").read_text(encoding="utf-8"))
    problems: list[str] = []
    problems.extend(check_no_machine_paths())
    problems.extend(check_templates(data))
    problems.extend(check_built_page("index.html", "Figure"))
    problems.extend(check_built_page("ko/index.html", "그림"))

    print(f"Checked statescope.json ({len(data['metrics'])} metrics, {len(data['sources'])} sources), index.html, and ko/index.html")
    print(f"{len(problems)} problems")
    for pr in problems:
        print("  PROBLEM:", pr)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
