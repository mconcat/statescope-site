"""Spot-check: re-derive numbers from the source files without the code of tools/build_data.py, and compare them with what the
page's data files and the built page hold.

    python -B tools/check_numbers.py --repo <statescope checkout> --result <folder with result.json and result.safetensors>
                                     --hf-home <Hugging Face cache with the Qwen3.5-0.8B tokenizer>
                                     [--weights-4b <folder of the Qwen3.5-4B weights with ALWAYS_ON.json>]

Shares are recomputed from the per-item margins with the formula and the bootstrap of demo/line_count.py's docstring and share().
Exit status 1 if any check fails.
"""
from __future__ import annotations

import argparse
import csv
import statistics
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import json
import os
import re
import sys

import lint_page
from page_strings_ko import display_value
import torch
from safetensors.torch import load_file

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REL = "release/qwen35-08b-v2"
results: list[bool] = []


def check(name: str, derived, held) -> None:
    ok = derived == held
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}: from the sources {derived!r}; in the site's files {held!r}")


def site(name: str) -> dict:
    with open(os.path.join(HERE, "data", name)) as f:
        return json.load(f)


def f3(x: float) -> str:
    s = f"{x:.3f}"
    return s[1:] if s.startswith("-") and float(s) == 0 else s


def f2(x: float) -> str:
    s = f"{x:.2f}"
    return s[1:] if s.startswith("-") and float(s) == 0 else s


def share(m_clean, m_patched, m_corrupt, n_boot=1000):
    num, den = m_clean - m_patched, m_clean - m_corrupt
    draw = torch.randint(0, len(num), (n_boot, len(num)), generator=torch.Generator().manual_seed(0))
    ratio = num[draw].mean(1) / den[draw].mean(1)
    return [float(num.mean() / den.mean()), float(ratio.quantile(0.025)), float(ratio.quantile(0.975))]


def check_study(args, page, facts, lang):
    """Read the source tables independently and check the formatted values and plotted samples."""
    checkout = Path(args.repo)
    with (checkout / "docs/l9-state-subspaces.csv").open() as f:
        csv_rows = list(csv.DictReader(f))
    baseline = site("state-subspaces.json")
    bad = []
    for row in csv_rows:
        point, low, high = [100 * float(row[key]) for key in ("fraction_retained", "paired_bootstrap_95_low", "paired_bootstrap_95_high")]
        expected = f"{point:.1f} [{low:.1f}, {high:.1f}]"
        if baseline["rows"][row["subspace"]][row["condition"]] != expected or display_value(expected, lang) not in page:
            bad.append((row["subspace"], row["condition"]))
    check("38. all CSV comparison estimates and paired intervals in the published table", [], bad)
    for name, rel in (("small", REL), ("large", "release/qwen35-4b")):
        if name == "large" and not (Path(HERE) / "data/layers-4b.json").exists():
            continue
        fvu = json.loads((checkout / rel / "reader_fvu.json").read_text())["layers"]
        post = [r[f"resid_post.{k}"]["position_0_dropped"] for k, r in fvu.items()]
        both = post + [r[f"resid_mid.{k}"]["position_0_dropped"] for k, r in fvu.items()]
        n_tokens = sum(v["position_0_dropped"] for v in fvu["0"]["tokens_per_split"].values())
        check(f"39. {name} held-out state reconstruction and position-0-dropped token count",
              [f"{statistics.median(post):.2f}", f"{statistics.median(both):.4f}", f"{max(both):.2f}", f"{n_tokens:,}"],
              [facts[f"fvu.{name}_{key}"]["display"] for key in ("median", "pooled", "max", "tokens")])
    if not (Path(HERE) / "data/width-edit.json").exists():
        return
    root = Path(args.geom)
    def source(rel):
        return json.loads((root / rel).read_text())
    width = site("width-edit.json")
    research = source("line_count/m6_frame_edit.json")
    bounds = source("line_count/m7_extra.json")["arms"]
    script = source("line_count/public_demo/run_output/result.json")["arms"]
    bad = []
    for row, arm in zip(width["rows"], ("none", "head", "head_permuted", "head_in_frame", "head_rest", "state", "state_random"), strict=True):
        output = script[arm]
        def measured(field, ci, digits):
            result = f"{output[field]:.{digits}f}"
            if row["arm"] in bounds:
                quantum = Decimal(1).scaleb(-digits)
                lo, hi = [Decimal(str(v)).quantize(quantum, rounding=ROUND_HALF_UP) for v in bounds[row["arm"]][ci]]
                result += f" [{lo}, {hi}]"
            return result
        expected = [f"{output['size']:.3f}" if output["size"] else "0",
                    measured("crossing", "c_star_ci95_over_resamples_with_a_crossing", 1),
                    measured("mean_margin_counts_48_50", "mean_margin_48_50_ci95", 2),
                    f"{output['mean_margin_before_line_break']:.2f}"]
        if expected != [row[k] for k in ("size", "crossing", "margin", "end")] or any(f"<td>{display_value(v, lang)}</td>" not in page for v in expected):
            bad.append(arm)
    check("40. seven public width-demo rows with available M7 document intervals", [], bad)
    chart = site("trace.json")["causal"]
    for arm, key in (("clean", "clean"), ("shift:40", "shift40"), ("shift:60", "shift60"), ("perm:40", "perm40"),
                     ("in_frame:40", "inside"), ("rest:40", "rest"), ("state_gated:40", "state")):
        raw = research["arms"][arm]["curve"]
        expected = [f2(v) for v in raw["mean_margin_smoothed"]]
        check(f"41. M6 mean margin at every drawn count for {arm}", True,
              chart["counts"] == list(map(str, raw["count"])) and chart["arms"][key] == expected)
    gen = site("generated-lines.json")
    raw = source("line_count/m7_results.json")
    texts = source("line_count/m7_texts.json")
    main_arms = ["none", "head:40", "frame:40", "state:40", "ref:40"]
    check("42. plotted arms and controls in comparison order",
          main_arms + ["perm:40", "state_rand:40", "state_other:40"], list(gen["rows"]))
    bad = []
    for key, row in gen["rows"].items():
        sample = raw["arms"][key]["sampled"]
        # Count the original characters, including any leading/trailing spaces.
        docs = [[len(s) for s in text.split("\n")[:-1] if s.strip()] for text in texts["arms"][key]["sampled"]["text"]]
        values = [x for doc in docs for x in doc]
        bins = [sum(lo <= v < lo+10 for v in values) for lo in range(0, 120, 10)] + [sum(v >= 120 for v in values)]
        lo, hi = sample["median_ci95"]
        median = f"{statistics.median(values):g} [{round(lo, 1):g}, {round(hi, 1):g}]"
        expected = [bins, f"{len(values):,}", median, f"{statistics.mean(values):.1f}",
                    f"{sum(v <= 60 for v in values)/len(values):.1%}", f"{sum(v >= 80 for v in values)/len(values):.1%}"]
        if (docs != sample["line_lengths_by_document"] or docs != row["line_lengths_by_document"]
                or len(docs) != gen["documents"] or row["median_tick"] != statistics.median(values)
                or expected != [row[k] for k in ("bins", "lines", "median", "mean", "short", "long")] or display_value(median, lang) not in page):
            bad.append(key)
    check("42. eight sampled length distributions, summaries and intervals from individual documents", [], bad)
    examples = []
    for i in range(12):
        examples.append({
            "corpus_line": raw["corpus_lines"][i],
            "prompt_ends": {w: "\n".join(texts["prompts"][w][i].removesuffix("\n").split("\n")[-2:]) for w in ("100", "40")},
            "text": {key: texts["arms"][key]["sampled"]["text"][i] for key in main_arms},
        })
    check("43. five cut continuations and both prompt endings for the first twelve recorded documents", True,
          raw["corpus_lines"] == texts["corpus_lines"] and gen["examples"] == examples)
    if not (Path(HERE) / "data/code-behaviour.json").exists():
        return
    scores = site("code-behaviour.json")
    executed = source("steer_state/x1_out/tables.json")
    execution = executed["cells"]
    comparison_controls = executed["unit_minus_controls"]
    bad = []
    for name, measures, prefix in (("rows", ("guard", "type_rej", "value_rej", "valid_all"), ""), ("changes", ("type_rej", "value_rej", "valid_all"), "d_")):
        for key, row in scores[name].items():
            for metric in measures:
                if key.endswith("_controls"):
                    raw_triplet = comparison_controls[key.removesuffix("_controls")][metric]
                else:
                    raw_triplet = execution[key][prefix+metric]
                point, lo, hi = [format(v*100, "+.1f" if prefix else ".1f") for v in raw_triplet]
                expected = f"{point} [{lo}, {hi}]"
                if row[metric] != expected or display_value(expected, lang) not in page:
                    bad.append((key, metric))
    check("44. syntax, executed functions and paired changes with every task-bootstrap interval", [], bad)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--result", required=True)
    ap.add_argument("--hf-home", required=True)
    ap.add_argument("--weights-4b", help="needed when the site has data/layers-4b.json")
    ap.add_argument("--steer", help="folder with steer.json, steer_margins.safetensors, count_curve.json and count_readout.json; needed when the site has those figures")
    ap.add_argument("--geom", help="folder with the analyses (line_count, aba_abb, compare_357, random_units, steer_9167); needed when the site has data/trace.json")
    args = ap.parse_args()
    torch.set_num_threads(4)
    repo = lambda rel: os.path.join(args.repo, rel)
    with open(repo(f"{REL}/reader_fvu.json")) as f:
        fvu = json.load(f)["layers"]
    with open(repo(f"{REL}/MANIFEST.json")) as f:
        manifest = json.load(f)["layers"]
    with open(repo(f"{REL}/MODEL_CARD.md")) as f:
        card = f.read()
    with open(repo("README.md")) as f:
        readme = f.read()
    with open(os.path.join(args.result, "result.json")) as f:
        result = json.load(f)
    T = load_file(os.path.join(args.result, "result.safetensors"))
    layers, splice, demo, facts = site("layers.json"), site("splice.json"), site("demo.json"), site("facts.json")["facts"]
    pages = {lang: Path(HERE, rel).read_text() for lang, rel in lint_page.PAGES.items()}
    sets, cells = {}, {}
    for lang, page in pages.items():
        parsed_page = lint_page.Text()
        parsed_page.feed(page)
        cells[lang] = parsed_page.table_cells
        sets[lang] = set(lint_page.number_literals("\n".join(parsed_page.all_parts)))
    check("Both pages have exactly the same displayed numbers", True, lint_page.report_number_sets(sets))

    # Identify omissions and swaps even when both values occur elsewhere on the page.
    # Compare each table cell separately. Counts such as "a of b" put b first in Korean.
    differences = []
    for key in sorted(cells["en"].keys() | cells["ko"].keys()):
        en, ko = (cells[lang].get(key) for lang in ("en", "ko"))
        if en is None or ko is None:
            differences.append((key, en, ko))
            continue
        left, right = lint_page.number_literals(en), lint_page.number_literals(ko)
        # Keep point estimates and confidence bounds in order. Only labels and
        # descriptions (e.g. counts in training specifications) can reorder values.
        description = lint_page.NUMBER.sub("", en).replace(" to ", "")
        if re.search("[A-Za-z]", description):
            left.sort()
            right.sort()
        if left != right:
            differences.append((key, en, ko))
    check(f"Numeric values of every corresponding table cell ({len(cells['en'])} cells)", [], differences)

    # 1-5: numbers per layer
    check("1. state FVU, resid_mid, layer 9, position 0 dropped", f"{fvu['9']['resid_mid.9']['position_0_dropped']:.4f}", layers["rows"][9]["dropped"]["state_mid"])
    check("2. state FVU, resid_post, layer 17, position 0 included", f"{fvu['17']['resid_post.17']['with_position_0']:.4f}", layers["rows"][17]["with_p0"]["state_post"])
    check("3. MLP FVU, layer 23, position 0 dropped", f"{fvu['23']['mlp']['position_0_dropped']:.4f}", layers["rows"][23]["dropped"]["mlp"])
    check("4. MLP transforms alive, layer 14", f"{manifest['14']['mlp']['alive']} of {manifest['14']['mlp']['transforms']}", layers["rows"][14]["alive_text"])
    check("5. MLP transforms on per token, layer 23, and MLP FVU recorded at training, layer 2",
          (f"{manifest['23']['mlp']['heldout_l0']:.1f}", f"{manifest['2']['mlp']['heldout_fvu']:.4f}"),
          (layers["rows"][23]["on_per_token"], layers["rows"][2]["mlp_train"]))
    row = re.search(r"^\| 9 \| (\S+) \| (\S+) \| (\S+) \|", card, flags=re.M).groups()
    for lang, page in pages.items():
        check(f"6. {lang}: the card's layer 9 table row (three FVU columns) in the built page",
              True, "<tr><td>9</td>" + "".join(f"<td>{v}</td>" for v in row) in page)

    # 7: spliced-in loss, the card's strings
    row21 = re.search(r"^\| 21 \| (\+[\d.]+) \| (\+[\d.]+) \|$", card, flags=re.M).groups()
    check("7. spliced-in loss, layer 21, both columns", row21, (splice["rows"][21]["state"], splice["rows"][21]["mlp"]))

    # 8-10: shares recomputed from the per-item margins
    def recomputed(cell: str, arm: str, half: str):
        m_c, m_x, m = T[f"margin/{cell}/m_c"], T[f"margin/{cell}/m_x"], T[f"margin/{cell}/{arm}"]
        index = torch.arange(len(m_c))
        sel = {"all": index >= 0, "even": index % 2 == 0, "odd": index % 2 == 1}[half]
        return [f3(v) for v in share(m_c[sel], m[sel], m_x[sel])]

    for n, (cell, arm, half) in enumerate((("count:100", "l9/t1749", "even"), ("width:100", "head_o", "odd"), ("count:60", "link/mix/g4885/F2", "all")), start=8):
        e = demo["shares"][cell][arm][half]
        check(f"{n}. share and interval recomputed from margins: {cell}, {arm}, {half}", recomputed(cell, arm, half), [e["s"], e["slo"], e["shi"]])
    wrong = 0
    count = 0
    for cell in demo["shares"]:
        for arm in demo["shares"][cell]:
            for half in ("all", "even", "odd"):
                e = demo["shares"][cell][arm][half]
                count += 1
                wrong += recomputed(cell, arm, half) != [e["s"], e["slo"], e["shi"]]
    check(f"11. all {count} shares with intervals recomputed from margins; number that differ", 0, wrong)

    # 12-13: per-item margins and the means behind one share
    check("12. margins of single items (count:60 item 17 with the L8 transform 189 swap; width:100 item 40 clean; count:100 item 3 corrupt)",
          (f2(float(T["margin/count:60/l8/t189"][17])), f2(float(T["margin/width:100/m_c"][40])), f2(float(T["margin/count:100/m_x"][3]))),
          (demo["margins"]["count:60"]["arms"]["l8/t189"][17], demo["margins"]["width:100"]["clean"][40], demo["margins"]["count:100"]["corrupt"][3]))
    even = torch.arange(64) % 2 == 0
    m_c, m_x, m = (T[f"margin/count:60/{k}"].double()[even] for k in ("m_c", "m_x", "l8/t189"))
    check("13. mean(m_clean - m_patched) and mean(m_clean - m_corrupt): count:60, L8 transform 189, even",
          (f3(float((m_c - m).mean())), f3(float((m_c - m_x).mean()))),
          (demo["means"]["count:60"]["even"]["num"]["l8/t189"], demo["means"]["count:60"]["even"]["den"]))

    # 14: firing rates recomputed from the gates and the token labels (count cells = the first 128 texts)
    n = 128
    usable = T["label/known"][:n].bool().clone()
    usable[:, 0] = False
    other = usable & ~T["label/line_first"][:n].bool() & ~T["label/newline"][:n].bool()
    chars = T["label/chars"][:n]
    on410 = T["gate/l9"][:n, :, 0] > 0
    on189 = T["gate/l8"][:n, :, 0] > 0
    rate = float(on410[other & (chars >= 30) & (chars < 40)].float().mean())
    first = float(on189[usable & T["label/line_first"][:n].bool()].float().mean())
    held410 = {b["bin"]: b["rate"] for b in demo["firing_rate"]["L9 transform 410"]["by_chars_in_line"]}["30-39"]
    check("14. firing rates from gates and labels: L9 transform 410 at 30-39 characters; L8 transform 189 on line-first tokens",
          (f2(rate), f3(first)), (held410, demo["firing_rate"]["L8 transform 189"]["line_first"]))

    # 15: energy fraction and the random-frame row of the link table
    largest = max(abs(result["shares"]["count:100"][f"link/mix/rand{j}/T2"]["even"][0]) for j in range(5))
    held = [r for r in demo["link_table"]["even"] if r["part"] == "random"][0]["cells"]["count:100"]["T2"]
    check("15. energy of transform 189's swapped write inside group 11586's frame; largest random-frame share, count:100, two transforms",
          (f3(result["energy_fraction_t189_swap"]["group"]), f3(largest)), (facts["demo.energy_group"]["display"], held))

    # 16: one item text and its gates
    os.environ["HF_HOME"], os.environ["HF_HUB_OFFLINE"] = args.hf_home, "1"
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-0.8B")
    items = load_file(repo("demo/line_count_items.safetensors"))
    shown = site("items-count100.json")["items"][5]
    check("16. text of count:100 item 5, clean and corrupt, decoded from the token ids",
          (tok.decode(items["count:100/ids"][5].tolist()), tok.decode(items["count:100/cor"][5].tolist())),
          ("".join(shown["clean"]), "".join(shown["corrupt"])))
    shown = site("items-width100.json")["items"][9]
    check("17. tokens of width:100 item 9 at which L9 transform 410's gate is open (count), and whether it is open at the last token",
          (int((T["gate/l9"][128 + 9, :, 0] > 0).sum()), bool(T["gate/l9"][128 + 9, -1, 0] > 0)),
          (shown["gate"]["410"].count("1"), shown["gate"]["410"][-1] == "1"))

    # 18-19: facts stated in prose, read again with plain string search
    check("18. groups, directions per group and active groups from the manifest",
          (f"{manifest['3']['state']['groups']:,}", str(manifest["3"]["state"]["group_size"]), str(manifest["3"]["state"]["k"])),
          (facts["state.groups"]["display"], facts["state.group_size"]["display"], facts["state.active"]["display"]))
    for n, (key, sentence, text, name) in enumerate((("fvu.tokens", "The splits for the 0.8B set contain {} tokens per layer", readme, "README"),
                                                     ("splice.clean_ce", "Clean cross-entropy was {}.", card, "model card"),
                                                     ("rule.inside_min", "The rule requires at least {} of the whole share inside the frame", readme, "README")), start=19):
        check(f"{n}. the {name} holds the sentence with the page's value of {key}", True, sentence.format(facts[key]["display"]) in text)

    # 22-24: how the paired texts are made, and the text of the first figure, from the token ids
    def lines_of(ids) -> list[str]:
        return tok.decode(ids.tolist()).split("\n")

    fills, widest, short = [], [], []
    for cell, width in (("count:60", 60), ("count:100", 100), ("width:100", 100)):
        for i in range(items[f"{cell}/ids"].shape[0]):
            clean, corrupt = lines_of(items[f"{cell}/ids"][i]), lines_of(items[f"{cell}/cor"][i])
            short.append(width - len(clean[-1]))
            if cell.startswith("count"):
                fills.append(len(corrupt[-1]) / width)
            else:
                widest.append(max(len(line) for line in corrupt[1:]) / width)
    check("22. corrupt texts: smallest and largest fill of the last line in the count cells (per cent), widest line in the width cell (times the width), "
          "and how short the clean last line is at most",
          (f"{min(fills) * 100:.0f}", f"{max(fills) * 100:.0f}", f"{max(widest):.2f}", str(max(short))),
          tuple(facts[k]["display"] for k in ("demo.corrupt_fill_low", "demo.corrupt_fill_high", "demo.width_factor", "demo.clean_short_max")))
    lead = demo["lead"]
    cell_index = [c["key"] for c in demo["cells"]].index(lead["cell"])
    row = cell_index * demo["items"] + lead["item"]
    shown = site(demo["cells"][cell_index]["file"])["items"][lead["item"]]
    check("23. characters in the line at every token of the first figure's text, from the script's labels",
          [int(v) for v in T["label/chars"][row].tolist()], shown["chars"])
    from html.parser import HTMLParser

    class Lead(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.inside, self.depth, self.text, self.on = False, 0, [], {"a": 0, "b": 0, "c": 0}
            self.tok = False

        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if tag == "div" and "ttext" in a.get("class", "").split() and "data-items" in a:
                self.inside, self.depth = True, 0
            if self.inside and tag == "div":
                self.depth += 1
            cls = a.get("class", "").split()
            self.tok = self.inside and tag == "span" and "tok" in cls
            if self.tok:
                for letter in self.on:
                    self.on[letter] += letter in cls

        def handle_endtag(self, tag):
            if self.inside and tag == "div":
                self.depth -= 1
                if self.depth == 1 and self.text and self.text[-1] != "\n":
                    self.text.append("\n")
                self.inside = self.depth > 0
            self.tok = False

        def handle_data(self, data):
            if self.tok:
                self.text.append(data.replace("\u23ce", ""))

    want_lines = tok.decode(items[f"{lead['cell']}/ids"][lead["item"]].tolist()).split("\n")[-lead["lines"]:]
    n_tokens = 0
    count = 0
    for j in range(len(shown["clean"]) - 1, -1, -1):          # tokens of the last lines
        count += shown["clean"][j] == "\n"
        if count == lead["lines"]:
            break
        n_tokens += 1
    tail = slice(len(shown["clean"]) - n_tokens, None)
    gates = (int((T["gate/l8"][row, tail, 0] > 0).sum()), int((T["gate/l9"][row, tail, 0] > 0).sum()), int((T["gate/l9"][row, tail, 1] > 0).sum()))
    for lang, page in pages.items():
        parsed = Lead()
        parsed.feed(page)
        check(f"24. {lang}: token text and transform counts of the first figure against the original token IDs",
              ("\n".join(want_lines), gates), ("".join(parsed.text).rstrip("\n"), tuple(parsed.on.values())))

    # 25-26: the Qwen3.5-4B section, when the site has it
    if os.path.exists(os.path.join(HERE, "data", "layers-4b.json")):
        four = site("layers-4b.json")["rows"]
        with open(repo("release/qwen35-4b/reader_fvu.json")) as f:
            fvu4 = json.load(f)["layers"]
        with open(repo("release/qwen35-4b/MANIFEST.json")) as f:
            manifest4 = json.load(f)["layers"]
        check("25. 4B: state FVU at resid_post.16 and MLP FVU at layer 31, position 0 dropped; transforms alive at layer 31",
              (f"{fvu4['16']['resid_post.16']['position_0_dropped']:.4f}", f"{fvu4['31']['mlp']['position_0_dropped']:.4f}",
               f"{manifest4['31']['mlp']['alive']} of {manifest4['31']['mlp']['transforms']}"),
              (four[16]["dropped"]["state_post"], four[31]["dropped"]["mlp"], four[31]["alive_text"]))
        assert args.weights_4b, "--weights-4b is needed to check the always-on counts"
        with open(os.path.join(args.weights_4b, "ALWAYS_ON.json")) as f:
            always = json.load(f)["layers"]
        best = max(always, key=lambda k: always[k]["energy_share_on_90pct"])
        check("26. 4B: always-on transforms at layer 13 (web text / training mix), and the layer with the largest share of write energy",
              (f"{len(always['13']['on_90pct'])} / {always['13']['training_mix_heldout_counts']['on_90pct']}", best, f"{always[best]['energy_share_on_90pct']:.2f}"),
              (four[13]["always_text"], facts["b4.energy_max_layer"]["display"], facts["b4.energy_max"]["display"]))

    # 27-30: the dose figure and the two count figures, from the files of their runs
    if os.path.exists(os.path.join(HERE, "data", "steer.json")):
        assert args.steer, "--steer is needed to check the dose figure"
        held = site("steer.json")
        S = load_file(os.path.join(args.steer, "steer_margins.safetensors"))
        cell, arm, alpha = "width:100", "head_o", "0.75"
        m_c, m_x, m = (S[f"margin/{cell}/{k}"].double() for k in ("m_c", "m_x", f"{arm}@{alpha}"))
        i = held["alphas"].index(alpha)
        a = held["cells"][cell]["arms"][arm]
        check(f"27. dose figure: share, mean margin and the margin of item 12 recomputed from the run's margins: {cell}, {arm}, dose {alpha}",
              (f3(float((m_c - m).mean() / (m_c - m_x).mean())), f2(float(m.mean())), f2(float(m[12]))), (a["share"][i], a["mean"][i], a["items"][i][12]))
        i1 = held["alphas"].index("1")
        check("28. dose figure: dose 1 is the demonstration's swap (share on all items, L8 transform 189, count:60), and dose 0 is the clean run (item 5)",
              (demo["shares"]["count:60"]["l8/t189"]["all"]["s"], demo["margins"]["count:60"]["clean"][5]),
              (held["cells"]["count:60"]["arms"]["l8/t189"]["share"][i1], held["cells"]["count:60"]["arms"]["l8/t189"]["items"][held["alphas"].index("0")][5]))
    if os.path.exists(os.path.join(HERE, "data", "count-curve.json")):
        assert args.steer, "--steer is needed to check the count figures"
        with open(os.path.join(args.steer, "count_curve.json")) as f:
            cc = json.load(f)
        with open(os.path.join(args.steer, "count_readout.json")) as f:
            cr = json.load(f)
        held, heldr = site("count-curve.json"), site("count-readout.json")
        check("29. count curve: the point of count 40 in texts wrapped at 100, its tokens, and the share of variance in the plane",
              (f3(cc["widths"]["100"]["projection"][40][0]), f3(cc["widths"]["100"]["projection"][40][1]), f"{cc['widths']['100']['tokens_active'][40]:,}",
               f3(sum(cc["plane"]["variance_share_of_components"][:2]))),
              (held["widths"]["100"]["x"][40], held["widths"]["100"]["y"][40], held["widths"]["100"]["tokens"][40], facts["curve.plane"]["display"]))
        check("30. count readout: threshold of transform 1749, its mean gate input and firing rate at 95 characters (width 100), R² of transform 410 (width 60)",
              (f3(cr["threshold"]["1749"]), f2(cr["widths"]["100"]["1749"]["mean_gate_input"][95]), f2(cr["widths"]["100"]["1749"]["firing_rate"][95]),
               f3(cr["widths"]["60"]["410"]["r2_gate_input_on_frame_part"])),
              (heldr["threshold"]["1749"], heldr["widths"]["100"]["1749"]["gate"][95], heldr["widths"]["100"]["1749"]["rate"][95], facts["read.t410_r2_w60"]["display"]))
    # 31-35: the trace and the geometry figures, from the files of the analyses
    if os.path.exists(os.path.join(HERE, "data", "trace.json")):
        assert args.geom, "--geom is needed to check the trace"
        g = lambda *rel: json.load(open(os.path.join(args.geom, *rel)))
        held = site("trace.json")
        kf, tr, m3 = g("line_count", "f_animation_keyframes.json"), g("line_count", "f_trace.json"), g("line_count", "m3_causal.json")
        frame = next(k for k in kf["keyframes"] if k["id"] == "resid_mid.12")
        cell = frame["cells"]["80"]
        i = cell["counts"].index(40)
        path = held["path"]
        after = next(x for x in path["stops"] if x["id"] == "resid_mid.12" and x["kind"] == "state")
        j = 40 - int(held["counts"]["80"][0])
        basis, centre = [[float(v) for v in r] for r in path["basis_in_common"]], [float(v) for v in path["centre_in_common"]]
        place = lambda xyz: [f3(sum((xyz[k] - centre[k]) * basis[d][k] for k in range(3))) for d in range(3)]
        wr = frame["write"]["cells"]["80"]["write_xyz_common"][i]
        prior = next(x for x in path["stops"] if x["kind"] == "before")
        close = lambda a, b: all(abs(float(x) - float(y)) <= 0.0015 for x, y in zip(a, b))      # the stored basis is rounded to four decimals
        check("31. trace: the cell (40 characters, width 80) in the fixed view after the write of the layer-12 mixer, and before it (the state minus the stored write)",
              True, close(place(cell["xyz_common"][i]), [after["curves"]["80"][d][j] for d in "xyz"]) and
              close(place([cell["xyz_common"][i][k] - wr[k] for k in range(3)]), [prior["curves"]["80"][d][j] for d in "xyz"]))
        if os.path.exists(os.path.join(args.geom, "line_count", "f_frames_in_common.json")) and "frame" in after:
            fr = {k["id"]: k for k in g("line_count", "f_frames_in_common.json")["keyframes"]}
            cut = next(c for x in path["stops"] if x["id"] == "resid_mid.13" for c in x["cuts"])
            planes = next(r for r in fr["resid_mid.13"]["readouts"] if r["transform"] == cut["transform"])["plane"]
            plane = planes["xy"]
            spatial = planes["xyz"]
            check("31c. trace: the rotated gate plane from the validated three-dimensional fit",
                  (True, [f"{v:.4f}" for v in spatial["unit_direction"]], f"{spatial['offset']:.4f}"),
                  (spatial["faithful"], cut["plane3d"]["normal"], cut["plane3d"]["offset"]))
            check("31b. trace: the frame of group 15458 in the view, the share of the shape it holds, and the straight cut of the layer-13 transform (direction, offset, and the analyst's verdict)",
                  ([[f3(v) for v in row] for row in fr["resid_mid.12"]["aligned_axes_in_common"][:2]], f2(fr["resid_mid.12"]["share_of_common_structure_inside_frame"]),
                   [f"{v:.4f}" for v in plane["unit_direction"]], f"{plane['offset']:.4f}", True),
                  (after["frame"]["axes"], after["frame"]["holds"], cut["direction"], cut["offset"], plane["faithful"] and cut["shape"] == "line"))
        row = tr["rows"][5]["numbers"]
        check("32. trace table: step 6, the head's share through its gate and through its memory in the three cells",
              ([f2(v) for v in row["through its gate (count)"]], [f2(v) for v in row["through its memory (width)"]]),
              (held["table"][5]["entries"][1]["shares"], held["table"][5]["entries"][2]["shares"]))
        arm = m3["targets"]["100"]["arms"]["shift:40"]
        k = held["causal"]["counts"].index("50")
        check("33. causal test: mean margin at 50 characters with the read of width 40, and the count of the bump",
              (f2(arm["mean_margin_by_count_every5"]["50"]), str(arm["bump_count"])), (held["causal"]["arms"]["shift40"][k], facts["lc.cz_bump_count"]["display"]))
    if os.path.exists(os.path.join(HERE, "data", "geom-4b.json")):
        assert args.geom, "--geom is needed to check the geometry figures"
        g = lambda *rel: json.load(open(os.path.join(args.geom, *rel)))
        held = site("geom-4b.json")
        second = g("aba_abb", "figure_frame_plane.json")["second_frame_read_by_layer15_head14"]
        aba = next(c for c in second["conditions"] if c["name"] == "task ABB")
        mine = next(c for c in held["aba"]["conditions"] if c["name"] == "task ABB")
        word = next(w for w in g("random_units", "data", "story_lethality.json")["word_map"] if w["word"] == "lethal")
        plane = g("compare_357", "figure_g9719_plane.json")["list_cells"]
        check("34. planes: the ABB cluster and a read direction of head 14; the code of 'lethal'; one cell of the comparison plane",
              ((f"{aba['mean'][0]:.1f}", f"{aba['mean'][1]:.1f}"), f3(second["head14_value_path_in_this_frame"][1]["read_direction_on_rule_axis"]),
               (f"{word['code_it_was_a'][3]:.1f}", f"{word['code_it_was_a'][1]:.1f}"), (plane["cur"][37], plane["prev"][37], f2(plane["xy"][37][0]), f2(plane["xy"][37][1]))),
              ((mine["common"], mine["rule"]), held["aba"]["reads"][1]["rule"], next((w["c4"], w["c2"]) for w in held["lethality"]["words"] if w["word"] == "lethal"),
               (held["compare"]["cells"][37]["cur"], held["compare"]["cells"][37]["prev"], held["compare"]["cells"][37]["x"], held["compare"]["cells"][37]["y"])))
        if "average" in held:
            bel = g("aba_abb", "b_belief_figure.json")
            one = next(x for x in bel["histories"] if x["types"] == "AAAABC")
            mine = next(x for x in held["average"]["histories"] if x["types"] == "AAAABC")
            check("36. histories of six lines: the place of AAAABC, its count difference, head 14's attention on the first line, the mixture R²",
                  (f2(one["plane_heldout"][0]), f2(one["plane_heldout"][1]), str(one["counts"][0] - one["counts"][1]), f2(bel["head14"]["attention_by_line_from_last_back"]["all"][-1]),
                   f2(bel["head14"]["mixture_r2_for_head14_third_item_write_heldout"])),
                  (mine["x"], mine["y"], mine["d"], held["average"]["attention"][0], facts["avg.mixture_r2"]["display"]))
        ctl = g("steer_9167", "s2_hash_control.json")["conditions"]
        check("35. the three rates of correct rules of one run", [f3(ctl[k]["correct_rule"][0]) for k in ("base", "move", "hash")], [b["value"] for b in held["steer"]["bars"]])
        dose = g("steer_state", "figure_state.json")["A_dose_on_instruction_tokens"]
        main = dose["series"]["neutral instruction sentence (the one the unit was found against)"]
        check("37. one direction on the tokens of a sentence: the fraction of outputs with a raise statement or an isinstance call by dose, the pooled-control differences and the rate with the instruction",
              ([f3(p["guard_rate"]) for p in main], [f"{dose['unit_minus_pooled_controls_at_the_same_dose'][f'n_g2879_d{d}']['diff'][0]:+.2f}" for d in (1, 2)], f3(dose["natural_prompts"][0]["guard_rate"])),
              ([p["rate"] for p in held["state"]["series"][0]["points"]], [facts["su.minus1"]["display"], facts["su.minus2"]["display"]], held["state"]["instructed"]))

    for lang, page in pages.items():
        print(f"\n{lang}: re-derive published tables and plotted values")
        check_study(args, page, facts, lang)
    print(f"\n{sum(results)} of {len(results)} checks passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
