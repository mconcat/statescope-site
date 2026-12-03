"""Build index.html and ko/index.html from tools/en.template.html, tools/ko.template.html,
and data/statescope.json using only the Python standard library.

Usage:
    python3 -B tools/build_page.py
"""
from __future__ import annotations

import hashlib
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def esc(val: object) -> str:
    return html.escape(str(val), quote=True)


def render_table(headers: list[tuple[str, bool]], rows: list[list[tuple[str, bool]]]) -> str:
    ths = "".join(f'<th{" class=\"num\"" if is_num else ""}>{esc(lbl)}</th>' for lbl, is_num in headers)
    trs = []
    for row in rows:
        tds = "".join(
            f'<td{" class=\"num\"" if is_num else ""}>{cell}</td>'
            for cell, is_num in row
        )
        trs.append(f"<tr>{tds}</tr>")
    return f'<div class="table-wrap"><table class="data-table"><thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def build_tables(data: dict, lang: str) -> dict[str, str]:
    ko = lang == "ko"
    tables: dict[str, str] = {}

    # 1. Line-counting disentanglement table
    lc_headers = (
        [("표현 부분공간", False), ("글자 수 c R²", True), ("줄 폭 W R²", True), ("남은 거리 c − W R²", True), ("cos(∇c, ∇W)", True)]
        if ko
        else [("Subspace", False), ("OOF R² (c)", True), ("OOF R² (W)", True), ("OOF R² (c − W)", True), ("cos(∇c, ∇W)", True)]
    )
    lc_rows = [
        [
            (esc(r["unit_ko" if ko else "unit_en"]), False),
            (esc(r["r2_c"]), True),
            (esc(r["r2_w"]), True),
            (esc(r["r2_cmw"]), True),
            (esc(r["cos_cw"]), True),
        ]
        for r in data["linecount"]["disentangle_rows"]
    ]
    tables["linecount"] = render_table(lc_headers, lc_rows)

    # 2. Polymorphic transfer table
    poly_headers = (
        [("순서 다양체", False), ("개입 조건", False), ("개입 전 +1 정확도", True), ("개입 후 +1 정확도", True), ("위상·마진 이동", True)]
        if ko
        else [("Ordered manifold", False), ("Intervention", False), ("Base +1 acc.", True), ("Steered +1 acc.", True), ("Phase / logit shift", True)]
    )
    poly_rows = [
        [
            (esc(r["domain_ko" if ko else "domain_en"]), False),
            (esc(r["intervention_ko" if ko else "intervention_en"]), False),
            (esc(r["base_acc"]), True),
            (esc(r["steered_acc"]), True),
            (esc(r["effect"]), True),
        ]
        for r in data["polymorphic"]["transfer_rows"]
    ]
    tables["polymorphic"] = render_table(poly_headers, poly_rows)

    # 3. Contextual & Preregistered 16 Blind Units table
    verdict_ko = {"strong": "강한 인과", "selective": "국면 선택", "null": "귀무·약효과"}
    verdict_en = {"strong": "Strong causal", "selective": "Regime-selective", "null": "Null / weak"}
    ctx_headers = (
        [("슬롯 · 유닛", False), ("유효 차원", True), ("연속 활성(토큰)", True), ("무작위 대비 KL", True), ("기능 및 서킷 경로", False), ("판정", False)]
        if ko
        else [("Slot · Unit", False), ("Eff. rank", True), ("Mean run (tok)", True), ("KL vs. rand", True), ("Function & circuit path", False), ("Verdict", False)]
    )
    def render_ctx_unit_rows(unit_list: list[dict]) -> list[list[tuple[str, bool]]]:
        rows_out = []
        for u in unit_list:
            v_lbl = verdict_ko[u["verdict"]] if ko else verdict_en[u["verdict"]]
            badge = f'<span class="badge {esc(u["verdict"])}">{esc(v_lbl)}</span>'
            story = esc(u["story_ko" if ko else "story_en"])
            desc = (
                f'<strong>{esc(u["title_ko" if ko else "title_en"])}</strong>'
                f'<span class="table-story">{story}</span>'
                f'<span class="mono">{esc(u["path_ko" if ko else "path_en"])}</span>'
            )
            rows_out.append([
                (f'<code>{esc(u["slot"])}</code> {esc(u["node"])} #{u["unit_id"]}', False),
                (f'{u["eff_rank"]:.2f}D / {u["dim"]}D', True),
                (f'{u["run_len"]:.2f}', True),
                (f'{u["kl_ratio"]:.2f}×', True),
                (desc, False),
                (badge, False),
            ])
        return rows_out

    tables["contextual"] = render_table(ctx_headers, render_ctx_unit_rows(data["contextual"]["units"]))
    tables["contextual_w2"] = render_table(ctx_headers, render_ctx_unit_rows(data["contextual"]["units_wave2"]))

    # 3b. Preregistered Random-12 RowScope-VF Circuit Audit table (Qwen3.5-2B)
    rvf_verdict_ko = {"strong": "강한 종단 인과", "selective": "선택적 인과", "buffered": "하위층 강 · L23 완충"}
    rvf_verdict_en = {"strong": "Strong E2E", "selective": "Selective", "buffered": "Sublayer-strong"}
    rvf_headers = (
        [("슬롯 · UID", False), ("차원 / 샤드 / 연산자", True), ("L+1 게이트", True), ("홀드아웃 (전체/읽기)", True), ("최우수 최소쌍 (부호)", True), ("추적된 메커니즘 불변량 및 회로 경로", False), ("판정", False)]
        if ko
        else [("Slot · UID", False), ("Dim / Shards / Ops", True), ("L+1 Gate", True), ("Holdout (Full/Read)", True), ("Best Pair (Sign)", True), ("Mechanistic invariant & circuit path", False), ("Verdict", False)]
    )
    rvf_rows = []
    for u in data["rvf"]["units"]:
        v_lbl = rvf_verdict_ko[u["verdict"]] if ko else rvf_verdict_en[u["verdict"]]
        badge = f'<span class="badge {esc(u["verdict"])}">{esc(v_lbl)}</span>'
        star = "*" if u["supp_star"] else ""
        story = esc(u["story_ko" if ko else "story_en"])
        desc = (
            f'<strong>{esc(u["title_ko" if ko else "title_en"])}</strong>'
            f'<span class="table-story">{story}</span>'
            f'<span class="mono">{esc(u["path_ko" if ko else "path_en"])}</span>'
        )
        tp_s = ("전체 어텐션" if u["type"] == "attn" else "GDN") if ko else ("Full-Attn" if u["type"] == "attn" else "GDN")
        rvf_rows.append([
            (f'<code>{esc(u["slot"])}</code> {esc(u["uid"])}<br><span class="mono">L{u["layer"]:02d} {esc(tp_s)}</span>', False),
            (f'{u["dim"]}D / {u["n_shards"]} / {u["n_ops"]}', True),
            (f'{u["gate_x"]:.2f}×{star}', True),
            (f'{u["hold_full_x"]:.2f}× / {u["hold_read_x"]:.2f}×{star}', True),
            (f'{u["best_patch_x"]:.2f}× ({esc(u["best_sign"])})', True),
            (desc, False),
            (badge, False),
        ])
    tables["rvf"] = render_table(rvf_headers, rvf_rows)

    # 4. Qwen3.5-4B All 32 Layers table
    b4_headers = (
        [("층", False), ("유형", False), ("리플레이 R²", True), ("회로 KL", True), ("단일 읽기", True), ("단일 쓰기", True), ("달력 입력 R²", True), ("달력 변화량 R²", True), ("(g→h) 비율", True), ("등거리 (실제/셔플)", True)]
        if ko
        else [("Layer", False), ("Type", False), ("Replay R²", True), ("Circuit KL", True), ("1-Chart Read", True), ("1-Chart Write", True), ("Months in R²", True), ("Months Δ R²", True), ("(g→h) share", True), ("Partial isos", True)]
    )
    b4_rows = []
    for r in data["atlas4b"]["layers"]:
        tp = ("전체 어텐션" if r["type"] == "attn" else "GatedDeltaNet") if ko else ("Full-Attn" if r["type"] == "attn" else "GDN")
        b4_rows.append([
            (f'<code>L{r["layer"]:02d}</code>', False),
            (esc(tp), False),
            (f'{r["write_r2"]:.3f}', True),
            (f'{r["kl_circuit"]:.4f}', True),
            (f'{r["read_conc"]:.1f}%', True),
            (f'{r["write_conc"]:.1f}%', True),
            (f'{r["months_in_r2"]:+.3f}', True),
            (f'{r["months_delta_r2"]:+.3f}', True),
            (f'{r["months_gh"]:.1f}%', True),
            (f'{r["iso_real"]} / {r["iso_shuf"]}', True),
        ])
    tables["atlas4b"] = render_table(b4_headers, b4_rows)

    # 5. Benchmark: StateScope S5 vs Native 6-Neuron Basis
    bm_headers = (
        [("비교 항목", False), ("StateScope S5 (6차원 차트 + 랭크-6 연산자)", False), ("오라클 매칭 상위 6개 네이티브 뉴런 묶음", False)]
        if ko
        else [("Evaluation axis", False), ("StateScope S5 (6-D SASA + rank-6 MOLT)", False), ("Oracle-matched top-6 native neuron bundles", False)]
    )
    bm_rows = [
        [
            (f'<strong>{esc(r["dim_ko" if ko else "dim_en"])}</strong>', False),
            (esc(r["s5_ko" if ko else "s5_en"]), False),
            (esc(r["nr_ko" if ko else "nr_en"]), False),
        ]
        for r in data["benchmark"]["rows"]
    ]
    tables["benchmark"] = render_table(bm_headers, bm_rows)

    return tables


TOKEN_RE = re.compile(r"\{\{(m|table)\|([a-zA-Z0-9_]+)\}\}")


def render_template(tpl_path: Path, data: dict, lang: str) -> tuple[str, int]:
    text = tpl_path.read_text(encoding="utf-8")
    metrics = data["metrics"]
    tables = build_tables(data, lang)
    count = 0

    def repl(match: re.Match) -> str:
        nonlocal count
        kind, key = match.group(1), match.group(2)
        count += 1
        if kind == "m":
            if key not in metrics:
                raise KeyError(f"Missing metric {{m|{key}}} in {tpl_path.name}")
            return esc(metrics[key])
        if kind == "table":
            if key not in tables:
                raise KeyError(f"Missing table {{table|{key}}} in {tpl_path.name}")
            return tables[key]
        raise ValueError(f"Unknown token {match.group(0)}")

    rendered = TOKEN_RE.sub(repl, text)
    leftover = re.findall(r"\{\{[^}]+\}\}", rendered)
    if leftover:
        raise ValueError(f"Unresolved placeholders in {tpl_path.name}: {leftover}")
    return rendered, count


def short_sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:8]


def apply_cache_bust(html_str: str, css_ver: str, js_ver: str, json_ver: str) -> str:
    html_str = html_str.replace('<html lang="en" class="no-js">', f'<html lang="en" class="no-js" data-json-ver="{json_ver}">', 1)
    html_str = html_str.replace('<html lang="ko" class="no-js">', f'<html lang="ko" class="no-js" data-json-ver="{json_ver}">', 1)
    html_str = html_str.replace('assets/css/site.css"', f'assets/css/site.css?v={css_ver}"')
    html_str = html_str.replace('assets/js/app.js"', f'assets/js/app.js?v={js_ver}"')
    return html_str


def main() -> None:
    json_path = HERE / "data" / "statescope.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))
    css_ver = short_sha(HERE / "assets" / "css" / "site.css")
    js_ver = short_sha(HERE / "assets" / "js" / "app.js")
    json_ver = short_sha(json_path)

    en_html, en_cnt = render_template(HERE / "tools" / "en.template.html", data, "en")
    ko_html, ko_cnt = render_template(HERE / "tools" / "ko.template.html", data, "ko")
    en_html = apply_cache_bust(en_html, css_ver, js_ver, json_ver)
    ko_html = apply_cache_bust(ko_html, css_ver, js_ver, json_ver)

    (HERE / "index.html").write_text(en_html, encoding="utf-8")
    ko_dir = HERE / "ko"
    ko_dir.mkdir(exist_ok=True)
    (ko_dir / "index.html").write_text(ko_html, encoding="utf-8")

    print(
        f"Built index.html ({len(en_html):,} bytes, {en_cnt} tokens) and ko/index.html ({len(ko_html):,} bytes, {ko_cnt} tokens) "
        f"[v: css={css_ver}, js={js_ver}, json={json_ver}]"
    )


if __name__ == "__main__":
    main()
