"""Build index.html and ko/index.html from their templates and shared data files.

    python -B tools/build_page.py

Placeholders of the template (an unknown one stops the build):
  {{key}}                      display string of that key in data/facts.json
  {{share|<cell>|<swap>}}      share on even-numbered items from data/demo.json, for example {{share|count:60|l8/t189}}
  {{ci|<cell>|<swap>}}         the same share with its bootstrap interval, "0.328 (0.261 to 0.385)"
  {{rate|<unit>|<bin>}}        firing rate of data/demo.json, for example {{rate|L9 transform 410|30-39}}
  {{table|<name>}}             a table built from the data files
  {{lead}}                     the token-level text of the first figure, built from data/items-<cell>.json (item of demo.json "lead")
  {{strips}}                   the same lines as strips scaled to the figure's width, shown on narrow screens
  {{rates}}                    the firing-rate chart of the first figure, built from data/demo.json
  {{toc}}                      the list of sections (every <h2 id=...> of the page)
  {{fig|<name>}}               the number of <figure id="fig-<name>">, counted in page order
  {{python_tasks}}             evaluation function names and specifications, when provided by the prompt-state analysis
  {{python_answer|<condition>}}   the saved greedy acronym answer in the baseline or edited run
  {{steer|<cell>|<swap>|<dose>}}   share on all items of a cell at one dose, from data/steer.json
Blocks:
  <!--if 4b--> ... <!--endif 4b-->        kept only when data/layers-4b.json exists
  <!--if steer--> ... <!--endif steer-->  kept only when data/steer.json exists
  <!--if curve--> ... <!--endif curve-->  kept only when data/count-curve.json exists
  <!--if trace--> ... <!--endif trace-->  kept only when data/trace.json exists
  <!--if geom--> ... <!--endif geom-->    kept only when data/geom-4b.json exists
  <!--if frames--> ... <!--endif frames-->  kept only when the stops of data/trace.json carry the groups' frames
  {{trace|<step>|<entry>|<cell>}}  a share of the trace table of data/trace.json
  {{pathstrip|<stop>}}         one stop of the animated figure as a small static drawing
  {{layer_schematic}}           the shared layer diagram with localized labels
  {{references}}               the list of tools/references.json
Every <h2 id> and <h3 id> becomes its own link. Standard library only.
"""
from __future__ import annotations

import html
import json
import os
import re
from pathlib import Path
from functools import partial

from page_strings_ko import display_value, label

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
esc = html.escape


def exists(name: str) -> bool:
    return os.path.exists(os.path.join(HERE, "data", name))


def data(name: str) -> dict:
    with open(os.path.join(HERE, "data", name)) as f:
        return json.load(f)


def interval(estimate: dict, lang: str = "en") -> str:
    bounds = display_value(f"{estimate['slo']} to {estimate['shi']}", lang)
    return f"{estimate['s']} ({bounds})"


def table(caption: str, head: list[str], rows: list[list[str]], row_header: bool = False, *, lang: str = "en") -> str:
    caption = label(caption, lang)
    head = [label(c, lang) for c in head]
    out = ['<div class="table-wrap"><table>', f"<caption>{esc(caption)}</caption>", "<thead><tr>"]
    out += [f'<th scope="col">{esc(c)}</th>' for c in head]
    out.append("</tr></thead><tbody>")
    for row in rows:
        first = esc(label(row[0], lang)) if row_header else esc(row[0])
        cells = [f'<th scope="row">{first}</th>' if row_header else f"<td>{first}</td>"]
        cells += [f"<td>{esc(display_value(c, lang))}</td>" for c in row[1:]]
        out.append("<tr>" + "".join(cells) + "</tr>")
    out.append("</tbody></table></div>")
    return "\n".join(out)


def details_table(f: dict, four: bool, lang: str) -> str:
    """Sizes and training settings; both languages format the same fact values."""
    def v(small, large):
        return f[large if four else small]["display"]

    def tr(message, **fields):
        return label(message, lang, **fields)

    p = "b4" if four else "mlp"
    model = v("set.model", "b4.model")
    layers = v("model.layers", "b4.layers")
    tiers = ", ".join(tr("{n} of rank {rank}", n=f[f"{p}.tier{i}_n"]["display"],
                         rank=f[f"{p}.tier{i}_rank"]["display"]) for i in range(1, 6))
    if four:
        penalty = tr("tanh, coefficient {coef} at all {layers} layers", coef=f["b4.penalty"]["display"], layers=layers)
    else:
        penalty = tr("tanh, coefficient {coef} at layers {first} to {last}, {final_coef} at layer {final}",
                     coef=f["mlp.penalty_main"]["display"], first=f["model.first_layer"]["display"],
                     last=f["mlp.penalty_main_last_layer"]["display"], final_coef=f["mlp.penalty_last"]["display"],
                     final=f["model.last_layer"]["display"])

    caption = tr("This table lists the dictionary sizes, training settings, file counts, and file sizes for our {model} set, "
                 "using values from the README, model card, and manifest.", model=model.rsplit("/", 1)[-1])
    rows = [
        ["Base model", model],
        ["Layers, width", f"{layers}, {v('model.width', 'b4.width')}"],
        ["State dictionary: groups", tr("{n} groups of {size} directions",
                                        n=v("state.groups", "b4.groups"), size=v("state.group_size", "b4.group_size"))],
        ["State dictionary: active groups per token", v("state.active", "b4.active")],
        ["State dictionary: training", tr("{tokens} tokens over {steps} steps",
                                          tokens=v("state.train_tokens", "b4.state_train_tokens"),
                                          steps=v("state.train_steps", "b4.state_train_steps"))],
        ["MLP dictionary: transforms", v("mlp.transforms", "b4.transforms")],
        ["MLP dictionary: rank tiers", tiers],
        ["MLP dictionary: gate", "JumpReLU"],
        ["MLP dictionary: read and write matrices", tr("free, no skip connection")],
        ["MLP dictionary: sparsity penalty", penalty],
        ["MLP dictionary: training", tr("{steps} steps of {tokens} tokens, or {millions} million tokens, per layer",
                                        steps=v("mlp.train_steps", "b4.mlp_train_steps"),
                                        tokens=v("mlp.step_tokens", "b4.mlp_step_tokens"),
                                        millions=v("mlp.train_million_tokens", "b4.mlp_train_million_tokens"))],
        ["MLP dictionary: learning rate", v("mlp.learning_rate", "b4.learning_rate")],
        ["Files", tr("{n} weight and config files", n=v("set.files", "b4.files"))],
        ["Size", tr("about {total} GiB: state about {state} GiB, MLP about {mlp} GiB",
                    total=v("set.total_gib", "b4.total_gib"), state=v("set.state_gib", "b4.state_gib"),
                    mlp=v("set.mlp_gib", "b4.mlp_gib"))],
    ]
    return table(caption, ["Setting", model], rows, row_header=True, lang=lang)


def tables(facts: dict, lang: str = "en") -> dict[str, str]:
    layers, splice, demo = data("layers.json"), data("splice.json"), data("demo.json")
    render = partial(table, lang=lang)
    tr = partial(label, lang=lang)

    def alive_text(row):
        return row["alive_text"] if lang == "en" else f"{row['transforms']}개 중 {row['alive']}개"

    col = layers["columns"]
    cells = [c["key"] for c in demo["cells"]]
    labels = demo["link_labels"]
    out = {}
    out["layers"] = render(
        "Numbers per layer. The first three value columns were re-measured with the published reader with position 0 dropped. "
        "The next three were recorded at training by us.",
        ["Layer", col["state_mid"], col["state_post"], col["mlp"], col["mlp_train"], col["on_per_token"], col["alive"], col["penalty"]],
        [[str(r["layer"]), r["dropped"]["state_mid"], r["dropped"]["state_post"], r["dropped"]["mlp"], r["mlp_train"], r["on_per_token"],
          alive_text(r), r["penalty"]] for r in layers["rows"]])
    out["splice"] = render(
        "Spliced-in loss: increase in cross-entropy in nats, from the training evaluation. The final-layer MLP value comes from a separate measurement on the same kind of text.",
        ["Layer", splice["columns"]["state"], splice["columns"]["mlp"]],
        [[str(r["layer"]), r["state"], r["mlp"]] for r in splice["rows"]])
    main = [a for a in demo["arms"] if a["group"] == "main"]
    out["shares"] = render(
        "Shares on even-numbered items, with the bootstrap interval in parentheses.",
        ["Swap"] + cells,
        [[a["label"]] + [interval(e, lang) for e in (demo["shares"][c][a["key"]]["even"] for c in cells)] for a in main],
        row_header=True)
    link_rows = []
    for row in demo["link_table"]["even"]:
        row_label = f"{tr(labels['bases'][row['base']])}, {tr(labels['parts'][row['part']])}"
        values = []
        for c in cells:
            v = row["cells"][c]
            values.append(f"{v['F2']} / {v['T2']} ({v['down']})" if "down" in v else f"{v['F2']} / {v['T2']}")
        link_rows.append([row_label] + values)
    routes = {key: tr(value) for key, value in labels["routes"].items()}
    out["link"] = render(
        tr("Shares on even-numbered items, written A / B (C). A: {F2}. B: {T2}. C: {down}. The last row has no C.", **routes),
        ["Change at the L9 mixer output"] + cells, link_rows, row_header=True)
    units = list(demo["firing_rate"])
    bins = [b["bin"] for b in demo["firing_rate"][units[0]]["by_chars_in_line"]]
    rate_rows = [["first token of a line"] + [demo["firing_rate"][u]["line_first"] for u in units],
                 ["line-break token"] + [demo["firing_rate"][u]["newline"] for u in units],
                 ["any other token"] + [demo["firing_rate"][u]["other"] for u in units]]
    for i, b in enumerate(bins):
        rate_rows.append([tr("other token, {bin} characters in the line", bin=display_value(b, lang))] + [demo["firing_rate"][u]["by_chars_in_line"][i]["rate"] for u in units])
    out["rates"] = render(
        "Fraction of tokens at which each transform's gate is open, on the clean texts of the two count conditions.", ["Tokens"] + units, rate_rows,
        row_header=True)
    out["details08b"] = details_table(facts, False, lang)
    if exists("layers-4b.json"):
        out["details4b"] = details_table(facts, True, lang)
        four = data("layers-4b.json")
        col = four["columns"]
        out["layers4b"] = render(
            "Qwen3.5-4B set, numbers per layer. The first three value columns were re-measured with the published reader with position 0 dropped. "
            "Training records supply MLP FVU, transforms on per token and transforms alive. The last two columns were measured after training. The counts use FineWeb-Edu and held-out training-mix tokens respectively. The write energy uses FineWeb-Edu.",
            ["Layer", col["state_mid"], col["state_post"], col["mlp"], col["mlp_train"], col["on_per_token"], col["alive"], col["always"], "Fraction of summed write energy carried by those transforms on web text"],
            [[str(r["layer"]), r["dropped"]["state_mid"], r["dropped"]["state_post"], r["dropped"]["mlp"], r["mlp_train"], r["on_per_token"],
              alive_text(r), r["always_text"], r["always_energy"]] for r in four["rows"]])
    comparison = data("state-subspaces.json")
    conditions = comparison["conditions"]
    subspace_labels = {"One learned BSF group": "One learned group of the state dictionary"}
    out["subspaces"] = render("Percentage of the full mixer effect retained through the six transforms, with paired 95% bootstrap intervals over new document pairs.",
                            ["Subspace", *conditions], [[subspace_labels.get(label, label), *(values[c] for c in conditions)] for label, values in comparison["rows"].items()], True)
    if exists("width-edit.json"):
        widths = data("width-edit.json")
        group = facts["lc.g12"]["display"]
        labels = {
            "clean": "No edit",
            "shift:40": "Head edit (head 13, toward width 40)",
            "perm:40": "Permuted control",
            "in_frame:40": tr("In-frame part (group {group})", group=group),
            "rest:40": "The rest",
            "state_gated:40": tr("State edit (group {group}, toward width 40)", group=group),
            "state_randdir0:40": "Random direction in the frame",
        }
        out["width"] = render("Fixed-text edits. Size is the root mean square (RMS) of the edit divided by the RMS of the mixer output. Brackets give 95% bootstrap intervals over documents where measured.",
                             ["Edit", "Relative size", "First crossing (characters)", "Mean margin at counts 48–50", "Margin before a line break"],
                             [[labels[row["arm"]], row["size"], row["crossing"], row["margin"], row["end"]] for row in widths["rows"]], True)
    if exists("generated-lines.json"):
        gen = data("generated-lines.json")
        out["lengths"] = render("Completed non-empty lines in the sampled continuations. The interval on the median resamples documents.",
                               ["Condition", "Lines", "Median [95% interval]", "Mean", "At most 60 characters", "At least 80 characters"],
                               [[r["label"], r["lines"], r["median"], r["mean"], r["short"], r["long"]]
                                for r in gen["rows"].values()], True)
    if exists("code-behaviour.json"):
        scores = data("code-behaviour.json")
        out["behaviour"] = render("Generated Python on the main wording. Percentages with 95% bootstrap intervals over tasks. Rejection means a raise statement in the generated code fired.",
                                 ["Condition", "Contains raise or isinstance", "Wrong types rejected", "Wrong values rejected", "Passes every valid case"],
                                 [[r[k] for k in ("label", "guard", "type_rej", "value_rej", "valid_all")] for r in scores["rows"].values()], True)
        out["behaviour-changes"] = render("Change in percentage points with 95% paired bootstrap intervals over tasks. Each prompt is compared with its own unedited run. The last two rows compare the main edit with pooled control directions at its dose.",
                                         ["Condition", "Wrong types rejected", "Wrong values rejected", "Passes every valid case"],
                                         [[r[k] for k in ("label", "type_rej", "value_rej", "valid_all")] for r in scores["changes"].values()], True)
    if exists("s5-circuits.json"):
        s5 = data("s5-circuits.json")
        out["s5_linecount"] = render(
            "Out-of-fold R² for character count c, wrapping width W and signed remaining distance c − W on 32 held-out documents across four wrapping widths, with gradient cosine inside each six-direction frame.",
            ["Stage and subspace", "R²(c)", "R²(W)", "R²(c − W)", "Gradient cosine"],
            s5["linecount"]["rows"],
            True,
        )
        out["polymorphic"] = render(
            "Transitions driven by the shared layer-19 attention operators 414 (+1) and 1368 (-1) across calendar cycles, unseen ordered sets and synthetic circular frames in Qwen3.5-0.8B.",
            ["Domain and intervention", "Elements", "Step (°)", "Baseline +1", "Steered +1", "Phase shift (°)", "Logit shift"],
            s5["polymorphic"]["rows"],
            True,
        )
    return out


# ------------------------------------------------------------------------------------------------ the first figure, built without a browser
def token_lines(item: dict, key: str = "clean") -> list[list[int]]:
    """token indices of each line of a text; a line-break token closes its line"""
    lines: list[list[int]] = [[]]
    for i, piece in enumerate(item[key]):
        lines[-1].append(i)
        if piece == "\n":
            lines.append([])
    return [line for line in lines if line]


def token_class(item: dict, i: int, units: list[str], last: int) -> str:
    cls = ["tok"]
    for letter, unit in zip("abc", units):
        if item["gate"][unit][i] == "1":
            cls.append(letter)
    if item["clean"][i] == "\n":
        cls.append("nl")
    if item["known"][i] == "0":
        cls.append("u")
    if i == last:
        cls.append("last")
    return " ".join(cls)


def lead_figure(demo: dict) -> str:
    """the last lines of one clean text: one span per token, with the gate of each of the three transforms as a class.
    assets/js/tokens.js writes the same markup for the item viewer."""
    lead, c = demo["lead"], demo["constants"]
    info = next(x for x in demo["cells"] if x["key"] == lead["cell"])
    item = data(info["file"])["items"][lead["item"]]
    units = [str(c["l8_transform"])] + [str(t) for t in c["l9_transforms"]]
    lines = token_lines(item)[-lead["lines"]:]
    last = len(item["clean"]) - 1
    assert all(item["known"][i] == "1" for line in lines for i in line)
    width = info["width"]
    out = [f'<div class="ttext" data-items data-cell="{esc(lead["cell"])}" data-item="{lead["item"]}" data-first="{lines[0][0]}" style="--w:{width}">']
    out.append('<div class="ruler" aria-hidden="true">' + "".join(f'<span style="--at:{x}">{x}</span>' for x in range(0, width + 1, 20)) + "</div>")
    for line in lines:
        spans = []
        for i in line:
            piece = item["clean"][i]
            spans.append(f'<span class="{token_class(item, i, units, last)}" data-i="{i}" data-c="{item["chars"][i]}">{"⏎" if piece == chr(10) else esc(piece)}</span>')
        end = item["chars"][line[-1]] if item["clean"][line[-1]] != "\n" else item["chars"][line[-2]]
        out.append(f'<div class="tline">{"".join(spans)}<span class="count" aria-hidden="true">{end}</span></div>')
    out.append("</div>")
    return "\n".join(out)


def lead_strips(demo: dict) -> str:
    """the same lines, one strip per line scaled to the figure's width, for screens too narrow for the text"""
    lead, c = demo["lead"], demo["constants"]
    info = next(x for x in demo["cells"] if x["key"] == lead["cell"])
    item = data(info["file"])["items"][lead["item"]]
    units = [str(c["l8_transform"])] + [str(t) for t in c["l9_transforms"]]
    lines = token_lines(item)[-lead["lines"]:]
    last, width = len(item["clean"]) - 1, info["width"]
    out = [f'<div class="tmap" data-items aria-hidden="true" style="--w:{width}">']
    for line in lines:
        strip = []
        for i in line:
            n = 1 if item["clean"][i] == "\n" else len(item["clean"][i])
            strip.append(f'<i class="{token_class(item, i, units, last)}" style="--n:{n}"></i>')
        out.append(f'<div class="tmap-line">{"".join(strip)}</div>')
    out.append("</div>")
    return "\n".join(out)


def rates_chart(demo: dict, lang: str = "en") -> str:
    """firing rate of the two L9 transforms by characters in the line: one column per bin, as wide as the bin is in the text above"""
    c = demo["constants"]
    names = [f"L9 transform {t}" for t in c["l9_transforms"]]
    series = [demo["firing_rate"][n]["by_chars_in_line"] for n in names]
    bins = [b["bin"] for b in series[0]]
    step = c["char_bin"]
    assert bins == [f"{i * step}-{i * step + step - 1}" for i in range(len(bins))]
    out = [f'<div class="rates" style="--w:{len(bins) * step};--step:{step}">',
           '<div class="rates-y" aria-hidden="true"><span style="--v:1">1.0</span><span style="--v:0.5">0.5</span><span style="--v:0">0</span></div>',
           '<div class="rates-plot">']
    for i, b in enumerate(bins):
        bars = []
        for cls, s in zip(("b", "c"), series):
            rate = s[i]["rate"]
            label = f"<b>{rate}</b>" if float(rate) >= 0.1 else ""
            bars.append(f'<i class="bar {cls}" style="--r:{rate}">{label}</i>')
        out.append(f'<div class="bin" data-bin="{b}">{"".join(bars)}</div>')
    out.append("</div>")
    out.append('<div class="rates-x" aria-hidden="true">' + "".join(f"<span>{display_value(b, lang)}</span>" for b in bins) + "</div>")
    out.append("</div>")
    return "\n".join(out)


def path_strip(trace: dict, index: int) -> str:
    """one stop of the animated figure as a small static drawing (the mesh in the figure's fixed view), shown where scripts are off"""
    path, widths = trace["path"], trace["widths"]
    stops = path["stops"]
    pts = [(float(x), -float(y)) for s in stops for w in widths for x, y in zip(s["curves"][w]["x"], s["curves"][w]["y"])]
    x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    W, H, M = 190, 120, 6
    k = min((W - 2 * M) / (x1 - x0), (H - 2 * M) / (y1 - y0))
    place = lambda x, y: f"{M + (float(x) - x0) * k:.1f} {M + (-float(y) - y0) * k:.1f}"
    out = []
    curves = stops[index]["curves"]
    first = {w: int(trace["counts"][w][0]) for w in widths}
    for c in range(path["connect"], max(int(trace["counts"][w][1]) for w in widths) + 1, path["connect"]):
        has = [w for w in widths if 0 <= c - first[w] < len(curves[w]["x"])]
        if len(has) > 1:
            out.append('<path d="M' + "L".join(place(curves[w]["x"][c - first[w]], curves[w]["y"][c - first[w]]) for w in has) + '" class="mesh-connector"/>')
    for w in widths:
        xy = list(zip(curves[w]["x"], curves[w]["y"]))
        out.append('<path d="M' + "L".join(place(x, y) for x, y in xy[::2]) + '" class="path-line"/>')
        tail = xy[max(0, int(w) - path["highlight"] - first[w]):]
        out.append('<path d="M' + "L".join(place(x, y) for x, y in tail) + '" class="mesh-end"/>')
    return f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">{"".join(out)}</svg>'


def ruled_text(text: str) -> str:
    """Keep runs drawn by fallback fonts on the same one-character grid as the Latin text."""
    def run(match):
        value = match.group()
        return (f'<svg class="text-run" width="{len(value)}ch" height="1.4em">'
                f'<text y="1em" textLength="100%" lengthAdjust="spacingAndGlyphs">{esc(value)}</text></svg>')

    return re.sub(r"[^\x00-\x7f]+", run, esc(text)).replace(" \n", "&#32;\n")


def continuation_blocks(generated: dict, lang: str = "en") -> str:
    example = generated["examples"][0]
    tr = partial(label, lang=lang)
    labels = {arm: esc(tr(generated["rows"][arm]["label"])) for arm in example["text"]}

    def block(arm, block_id):
        width = "40" if arm == "ref:40" else "100"
        prompt = example["prompt_ends"][width]
        lines = example["text"][arm].split("\n")
        sample = []
        for i, line in enumerate(lines):
            mark = ' class="unfinished"' if i == len(lines) - 1 else ""
            prefix = "\n" if i else ""
            sample.append(f'<span{mark}>{prefix}{ruled_text(line)}</span>')
        return (
            f'<div class="line-example" id="{block_id}" data-arm="{arm}">'
            f'<h5>{labels[arm]}</h5><div class="text-scroll" role="region" aria-label="{tr("{label} continuation", label=labels[arm])}" tabindex="0">'
            '<div class="ruled-text"><div class="character-ruler" aria-hidden="true">'
            f'<span>{tr("Characters")}</span><i class="guide-40">40</i><i class="guide-100">100</i></div>'
            f'<pre><span class="prompt-end">{esc(prompt)}</span>\n<span class="sample-text" id="{block_id}-text">'
            f'{"".join(sample)}</span></pre></div></div>'
            f'<label class="line-toggle"><input type="checkbox" aria-controls="{block_id}-text"> {tr("Show remaining lines")}</label></div>'
        )

    default = "head:40"
    tabs = []
    for arm, arm_label in labels.items():
        if arm == "none":
            continue
        selected = arm == default
        tabs.append(
            f'<button type="button" role="tab" id="line-tab-{arm.split(":")[0]}" data-arm="{arm}" '
            f'aria-selected="{str(selected).lower()}" aria-controls="line-comparison" tabindex="{0 if selected else -1}">{arm_label}</button>'
        )
    return (block("none", "line-baseline") +
            f'<div id="line-tabs" role="tablist" aria-label="{tr("Comparison")}" hidden>' + "".join(tabs) + '</div>' +
            block(default, "line-comparison"))


def silhouettes(generated: dict, lang: str = "en") -> str:
    tr = partial(label, lang=lang)
    rows = generated["rows"]
    main_arms = generated["examples"][0]["text"]
    extent = max(n for row in rows.values() for doc in row["line_lengths_by_document"] for n in doc)

    def panel(arm, row):
        lengths = sorted((n for doc in row["line_lengths_by_document"] for n in doc), reverse=True)
        y = len(lengths)
        strokes = "".join(f"M0 {i}.5h{length}" for i, length in enumerate(lengths))
        guides = "".join(f'<line x1="{x}" x2="{x}" y1="0" y2="{y}"/>' for x in (40, 100))
        return (
            f'<div class="silhouette" data-arm="{arm}" style="--median:{row["median_tick"]:g}">'
            f'<h5>{esc(tr(row["label"]))}</h5><div class="edge-stats"><span>{tr("Median")} {esc(display_value(row["median"], lang))}</span> '
            f'<span>{tr("Mean")} {esc(row["mean"])}</span></div><div class="edge-plot" aria-hidden="true">'
            '<div class="edge-axis"><span class="guide-40">40</span><span class="guide-100">100</span>'
            f'<span class="axis-end">{extent}</span></div>'
            f'<svg viewBox="0 0 {extent} {y}" preserveAspectRatio="none"><path d="{strokes}"/>{guides}</svg>'
            '<i class="median-tick"></i></div></div>'
        )

    panels = {arm: panel(arm, row) for arm, row in rows.items()}
    return (
        f'<div class="edge-panels" style="--full-range:{extent}">'
        '<div class="edge-grid">' + "".join(panels[k] for k in main_arms) + '</div>'
        f'<h5 class="controls-heading">{tr("Controls")}</h5><div class="edge-grid edge-controls">'
        + "".join(panels[k] for k in rows if k not in main_arms) + '</div></div>'
    )


def length_histograms(generated: dict, lang: str = "en") -> str:
    """Small multiples with common bin edges and a common frequency scale."""
    tr = partial(label, lang=lang)
    rows = generated["rows"]
    peak = max(max(r["bins"]) / sum(r["bins"]) for r in rows.values())
    overflow = generated["overflow_bin"]
    overflow_start = int(overflow.removesuffix("+"))
    extent = overflow_start + 10
    guides = "".join(f'<line x1="{x}" x2="{x}" y1="0" y2="35"/>' for x in (40, 100))
    ticks = []
    for x in (0, 40, 60, 100, overflow_start):
        tick = overflow if x == overflow_start else str(x)
        ticks.append(f'<span style="left:{x / extent:.4%}">{esc(tick)}</span>')
    out = []
    for arm, row in rows.items():
        n = sum(row["bins"])
        bars = []
        for i, count in enumerate(row["bins"]):
            height = 34 * count / n / peak
            bars.append(f'<rect x="{i * 10 + 0.5}" y="{35-height:.2f}" width="9" height="{height:.2f}" data-lines="{count}"/>')
        out.append(
            f'<div class="length-row" data-arm="{esc(arm)}"><div class="length-summary"><b>{esc(tr(row["label"]))}</b>'
            f'<span>{tr("Median")} {esc(display_value(row["median"], lang))} · {tr("mean")} {esc(row["mean"])}</span></div>'
            f'<div class="length-chart" aria-hidden="true"><svg viewBox="0 0 {extent} 35" preserveAspectRatio="none">'
            f'{"".join(bars)}{guides}</svg><div class="length-scale">{"".join(ticks)}</div></div></div>'
        )
    return "\n".join(out)


def references() -> str:
    """the list of works the page refers to, from tools/references.json; an entry with "needs" is listed only when that data file exists"""
    with open(os.path.join(HERE, "tools", "references.json")) as f:
        entries = json.load(f)["references"]
    out = []
    for e in entries:
        if "needs" in e and not exists(e["needs"]):
            continue
        title = e["title"] if e["title"].endswith("?") else e["title"] + "."
        out.append(f'    <p class="citation">{esc(e["authors"])}. {esc(title)} {esc(e["id"])}, {esc(e["date"])}. <a href="{esc(e["url"])}">{esc(e["url"])}</a></p>')
    return "\n".join(out)


# ------------------------------------------------------------------------------------------------ the page
def conditional(page: str, name: str, keep: bool, inside: str | None = None) -> str:
    """keep or drop the blocks of one name; a name whose blocks all stand inside another block may be gone with it"""
    pattern = re.compile(rf"<!--if {name}-->(.*?)<!--endif {name}-->", flags=re.S)
    assert pattern.search(page) or (inside and not exists(inside)), f"no block for {name!r} in the template"
    return pattern.sub((lambda m: m.group(1)) if keep else (lambda m: ""), page)


def render_page(lang: str, template: str) -> str:
    facts = data("facts.json")["facts"]
    demo = data("demo.json")
    with open(os.path.join(HERE, "tools", template), encoding="utf-8") as f:
        page = f.read()
    page = page[:page.index("<!--")] + page[page.index("-->") + 4:]          # the template's own header comment
    page = conditional(page, "4b", exists("layers-4b.json"))
    page = conditional(page, "steer", exists("steer.json"))
    page = conditional(page, "curve", exists("count-curve.json"))
    page = conditional(page, "trace", exists("trace.json"))
    page = conditional(page, "geom", exists("geom-4b.json"))
    page = conditional(page, "s5", exists("s5-circuits.json"))
    prompt_study = data("geom-4b.json")["state"] if exists("geom-4b.json") else {}
    page = conditional(page, "python-tasks", bool(prompt_study.get("tasks")), inside="geom-4b.json")
    page = conditional(page, "python-answers", bool(prompt_study.get("acronym_answers")), inside="geom-4b.json")
    trace = data("trace.json") if exists("trace.json") else None
    page = conditional(page, "frames", bool(trace) and "frame" in trace["path"]["stops"][0], inside="trace.json")
    steer = data("steer.json") if exists("steer.json") else None
    page = re.sub(r"<!--.*?-->", "", page, flags=re.S)                        # the template's remaining notes are not part of the page

    figures = {name: n for n, name in enumerate(re.findall(r'<figure[^>]*\bid="fig-([a-z0-9-]+)"', page), start=1)}          # figures with an id are numbered
    sections = re.findall(r'<h2 id="([a-z0-9-]+)">(.*?)</h2>', page, flags=re.S)
    built, used = tables(facts, lang), set()

    records = {key: data(file) for key, file in (("width", "width-edit.json"), ("gen", "generated-lines.json"),
               ("comparison", "state-subspaces.json"), ("code", "code-behaviour.json"), ("s5", "s5-circuits.json")) if exists(file)}

    def fill(match: re.Match) -> str:
        key = match.group(1)
        parts = key.split("|")
        if parts[0] == "m":
            value = records[parts[1]]
            for field in parts[2:]:
                value = value[int(field)] if isinstance(value, list) else value[field]
            return esc(display_value(str(value), lang))
        if key == "continuations":
            return continuation_blocks(records["gen"], lang)
        if key == "silhouettes":
            return silhouettes(records["gen"], lang)
        if key == "histograms":
            return length_histograms(records["gen"], lang)
        if parts[0] == "table":
            return built[parts[1]]
        if parts[0] == "fig":
            return str(figures[parts[1]])
        if parts[0] in ("share", "ci"):
            e = demo["shares"][parts[1]][parts[2]]["even"]
            return e["s"] if parts[0] == "share" else interval(e, lang)
        if parts[0] == "steer":                                               # share on all items of a cell at one dose
            return steer["cells"][parts[1]]["arms"][parts[2]]["share"][steer["alphas"].index(parts[3])]
        if parts[0] == "trace":                                               # a share of the trace table: step, entry, cell
            return trace["table"][int(parts[1])]["entries"][int(parts[2])]["shares"][int(parts[3])]
        if parts[0] == "link_random":
            row = next(r for r in demo["link_table"]["even"] if r["base"] == "mix" and r["part"] == "random")
            return row["cells"][parts[1]]["F2"]
        if parts[0] == "causal":
            c = trace["causal"]
            return c["arms"][parts[1]][c["counts"].index(parts[2])]
        if parts[0] == "pathstrip":
            return path_strip(trace, int(parts[1]))
        if key == "last_state_loss":
            return data("splice.json")["rows"][-1]["state"]
        if key == "layer_schematic":
            svg = (Path(HERE) / "tools" / "layer.svg").read_text(encoding="utf-8").rstrip()
            return re.sub(r"(?<=>)([^<>]+)(?=<)", lambda m: label(m[1], lang) if m[1].strip() else m[1], svg)
        if key == "references":
            return references()
        if key == "python_tasks":
            return "\n".join(f"<div><dt><code>{esc(name)}</code></dt><dd>{esc(spec)}.</dd></div>" for name, spec in prompt_study["tasks"].items())
        if parts[0] == "python_answer":
            # Preserve whitespace inside the original docstrings without trailing spaces in the HTML source.
            return esc(prompt_study["acronym_answers"][parts[1]]).replace(" \n", "&#32;\n")
        if parts[0] == "rate":
            return next(b["rate"] for b in demo["firing_rate"][parts[1]]["by_chars_in_line"] if b["bin"] == parts[2])
        if key == "lead":
            return lead_figure(demo)
        if key == "strips":
            return lead_strips(demo)
        if key == "rates":
            return rates_chart(demo, lang)
        if key == "toc":
            return "\n".join(f'<li><a href="#{i}">{re.sub("<[^>]+>", "", t)}</a></li>' for i, t in sections)
        used.add(key)
        return esc(display_value(facts[key]["display"], lang))

    page = re.sub(r"\{\{([A-Za-z0-9_.:/|, -]+)\}\}", fill, page)
    assert "{{" not in page and "}}" not in page
    page = re.sub(r'<(h[23]) id="([a-z0-9-]+)">(.*?)</\1>', r'<\1 id="\2"><a href="#\2">\3</a></\1>', page, flags=re.S)
    marker = f'<html lang="{lang}">'
    page = page.replace(marker, f"<!-- Generated by tools/build_page.py from tools/{template} and data/. Do not edit by hand. -->\n{marker}", 1)
    print(f"{lang}: {len(figures)} figures; {len(sections)} sections; facts used: {len(used)} of {len(facts)}")
    unused = sorted(set(facts) - used)
    if unused:
        print("facts not used on the page:", ", ".join(unused))

    return page


def main() -> None:
    # Resolve both templates before replacing either page. A missing label or
    # measurement should leave the previous pair available for readers.
    pages = {
        "index.html": render_page("en", "page.template.html"),
        "ko/index.html": render_page("ko", "page.ko.template.html"),
    }
    for destination, page in pages.items():
        output = Path(HERE, destination)
        output.parent.mkdir(exist_ok=True)
        output.write_text(page, encoding="utf-8")
        print(f"wrote {destination}  {len(page):,} characters")


if __name__ == "__main__":
    main()
