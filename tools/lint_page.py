"""Checks on the built page that need no browser.

    python -B tools/lint_page.py --repo <statescope checkout>

1. Numbers: every word of the page's text that holds a digit must occur in the source files (README.md, the model card, the
   demonstration script, the three generated tables) or among the values of the generated data files. A number that is neither is
   reported and the script fails.
2. Sentences: lists the sentences of the page's prose that are not word-for-word in the source files, for reading by eye.
3. Compare display-precision numeric literals from both pages, including quotes, code and accessibility text.
4. Report retained and unexpected English on the Korean page, and audit the interactive language table.
5. Hygiene: no machine path, no external resource, no leftover placeholder in any file of the site.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from functools import cache
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import build_page

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = {"en": "index.html", "ko": "ko/index.html"}
REL = "release/qwen35-08b-v2"
SOURCES = ["README.md", f"{REL}/MODEL_CARD.md", "demo/line_count.py", "demo/width_memory.py", "docs/l9-state-subspaces.csv", f"{REL}/layers_table.md", f"{REL}/line_count_table.md",
           f"{REL}/line_count_link_table.md"]
SOURCES_4B = ["release/qwen35-4b/layers_table.md", "release/qwen35-4b/MODEL_CARD.md"]                            # read when the page has the Qwen3.5-4B section
PAGE_DATA = ["facts.json", "layers.json", "splice.json", "demo.json"]          # the item texts are data, not claims of the page
OPTIONAL_DATA = ["layers-4b.json", "steer.json", "count-curve.json", "count-readout.json", "trace.json", "geom-4b.json",
                 "width-edit.json", "generated-lines.json", "state-subspaces.json", "code-behaviour.json", "s5-circuits.json"]
REFERENCES = os.path.join("tools", "references.json")                          # bibliographic data of the works the page refers to
ALLOWED_LINKS = ("https://github.com/mconcat/statescope", "https://huggingface.co/mconcat/statescope-qwen3.5-0.8b",
                 "https://huggingface.co/mconcat/statescope-qwen3.5-4b", "https://arxiv.org/abs/2412.06464", "https://arxiv.org/abs/2601.04480", "https://arxiv.org/abs/2502.20332",
                 "https://transformer-circuits.pub/2025/bulk-update/index.html", "https://arxiv.org/abs/2505.21364",
                 "https://arxiv.org/abs/2611.13270", "https://arxiv.org/abs/2606.06333", "https://arxiv.org/abs/2606.25234",
                 "https://statescope.ai/")           # the page's own address, in the link-preview tags only
STRIP = ".,;:!?()[]{}\"'`<>‘’“”"


class Text(HTMLParser):
    """the visible text of a page, the text alternatives in its attributes, and its prose blocks.
    An element with the attribute data-items holds text of the demonstration items (tokens and character counts): it is data, not
    a claim of the page, and tools/verify_browser.py compares it with the item files."""
    VOID = {"meta", "link", "br", "img", "input", "hr", "source", "wbr", "area", "base", "col", "embed", "track"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip, self.parts, self.blocks, self.block, self.links = 0, [], [], None, []
        self.depth, self.items_at = 0, None
        self.all_parts, self.language_text, self.exempt = [], [], Counter()
        self.context = []
        self.table_cells = {}
        self.table_no, self.row_no, self.col_no = 0, 0, 0
        self.cell_start = None
        self.base = ""

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table_no += 1
            self.row_no = 0
        elif tag == "tr":
            self.row_no += 1
            self.col_no = 0
        elif tag in ("td", "th"):
            self.col_no += 1
            self.cell_start = len(self.all_parts)
        a = dict(attrs)
        if tag == "base":
            self.base = a.get("href", "")
        category = self.context[-1] if self.context else None
        if tag in ("script", "style"):
            category = "hidden"
        elif tag == "code" or tag == "pre":
            category = "code, commands or verbatim output"
        elif "data-items" in a:
            category = "model inputs"
        elif "citation" in a.get("class", "").split():
            category = "bibliography"
        if tag not in self.VOID:
            self.context.append(category)
            self.depth += 1
            if self.items_at is None and any(key == "data-items" for key, _ in attrs):
                self.items_at = self.depth
                self.skip += 1
        if tag in ("script", "style"):
            self.skip += 1
        attributes = dict(attrs)
        described = tag == "meta" and (attributes.get("name") in {"description", "twitter:title", "twitter:description"}
                                       or attributes.get("property") in {"og:title", "og:description", "og:image:alt"})
        for key, value in attrs:
            if value and (key in ("aria-label", "alt", "title") or (key == "content" and described)):
                self.parts.append(value)
                self.all_parts.append(value)
                self.language_text.append((f"{tag}[{key}]", value))
            if key in ("href", "src") and value:
                self.links.append(value)
        if tag in ("p", "li", "dd", "figcaption") and self.block is None:
            self.block = []

    def handle_endtag(self, tag):
        if tag in ("th", "td") and self.cell_start is not None:
            self.table_cells[self.table_no, self.row_no, self.col_no] = " ".join(self.all_parts[self.cell_start:])
            self.cell_start = None
        if tag not in self.VOID:
            if self.items_at == self.depth:
                self.items_at = None
                self.skip -= 1
            self.depth -= 1
            self.context.pop()
        if tag in ("script", "style"):
            self.skip -= 1
        if tag in ("p", "li", "dd", "figcaption") and self.block is not None:
            self.blocks.append(" ".join("".join(self.block).split()))
            self.block = None

    def handle_data(self, data):
        category = self.context[-1] if self.context else None
        if category != "hidden":
            self.all_parts.append(data)
            if not category:
                self.language_text.append((f"line {self.getpos()[0]}", data))
            elif re.search("[A-Za-z]", data):
                self.exempt[category] += 1
        if self.skip:
            return
        self.parts.append(data)
        if self.block is not None:
            self.block.append(data)


def words_with_digits(text: str, lang: str = "en") -> list[str]:
    out = []
    if lang == "ko":
        # Hangul suffixes attach directly to numbers/identifiers. A tilde joins two interval ends.
        text = re.sub(r"[가-힣ㄱ-ㅎㅏ-ㅣ~∼「」『』·]+|(?<=[A-Za-z])\((?=[+-]?\d)", " ", text)
    for word in text.split():
        word = word.strip(STRIP)
        if word.endswith(("'s", "’s")):
            word = word[:-2]
        if any(ch in "0123456789" for ch in word):                            # a superscript, as in "R²", is not a number
            out.append(word)
    return out


def occurs(word: str, corpus: str) -> bool:
    """the word stands in the corpus as a whole number or name, not as a piece of a longer one.
    "layer-7" is the sources' "layer 7", "2.5%" their "2.5 %"; "width-40", "rank-64", "resid_post.15" name a width, a rank, a site by a number."""
    def whole(w: str) -> bool:
        return re.search(r"(?<![A-Za-z0-9])(?<!\d[.,])" + re.escape(w) + r"(?![A-Za-z0-9]|[.,]\d)", corpus) is not None
    if whole(word):
        return True
    m = re.fullmatch(r"(layer)-(\d+)", word)
    if m and whole(f"{m.group(1)} {m.group(2)}"):
        return True
    m = re.fullmatch(r"(?:[Ll]ayer|[Ww]idth|rank|top|resid_mid|resid_post)[-.](\d+)", word)   # a name made of a word and a number that is traceable
    if m:
        return whole(m.group(1))
    m = re.fullmatch(r"([\d.]+)%", word)
    return bool(m) and whole(f"{m.group(1)} %")


def data_values(names: list[str]) -> str:
    values = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                values.append(str(k))
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, bool) or o is None:
            pass
        elif isinstance(o, int):
            values.extend([str(o), f"{o:,}"])
        else:
            values.append(str(o))

    for name in names:
        with open(os.path.join(HERE, "data", name)) as f:
            walk(json.load(f))
    with open(os.path.join(HERE, REFERENCES)) as f:
        walk(json.load(f))
    return "\n".join(values)


def has(name: str) -> bool:
    return os.path.exists(os.path.join(HERE, "data", name))


def source_text(repo: str) -> str:
    out = []
    paths = [os.path.join(repo, rel) for rel in SOURCES]
    if has("layers-4b.json"):
        paths += [os.path.join(repo, rel) for rel in SOURCES_4B]
    for path in paths:
        with open(path) as f:
            out.append(f.read())
    return "\n".join(out)


def page_data() -> list[str]:
    return PAGE_DATA + [name for name in OPTIONAL_DATA if has(name)]


def untraceable(text: str, corpus: str, lang: str = "en") -> list[str]:
    return sorted(w for w in set(words_with_digits(text, lang)) if not occurs(w, corpus))


def generated_figure_problems(page: str, lang: str) -> list[str]:
    figure = re.search(r'<figure id="fig-lengths">(.*?)</figure>', page, re.S)
    archive = re.search(r'<details class="measurement" id="sampled-pair">(.*?)</details>', page, re.S)
    generated = build_page.data("generated-lines.json")
    problems = []
    if not figure or not all(render(generated, lang) in figure[1] for render in
                             (build_page.continuation_blocks, build_page.silhouettes)):
        problems.append("Figure 5: static text or silhouettes differ from generated-lines.json")
    if not archive or build_page.length_histograms(generated, lang) not in archive[1] or "<table>" not in archive[1]:
        problems.append("Figure 5: missing histograms or table in the collapsed measurements")
    return problems


# Preserve displayed precision, thousands separators, signs and percentages. A hyphen in
# "layer-12" or "30-39" connects parts of a label and is not a minus sign.
NUMBER = re.compile(r"(?:(?<![A-Za-z0-9.])[+−-])?(?:(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]+)*|(?<![A-Za-z0-9_.])\.[0-9]+)(?:[eE][+−-]?[0-9]+)?%?")


def number_literals(text: str) -> list[str]:
    return NUMBER.findall(text)


def report_number_sets(sets: dict[str, set[str]]) -> bool:
    en, ko = sets["en"], sets["ko"]
    print(f"Displayed numeric literals including model examples, identifiers and text alternatives: en {len(en)}, ko {len(ko)}")
    print("   Only on English page:", ", ".join(sorted(en - ko)) or "(none)")
    print("   Only on Korean page:", ", ".join(sorted(ko - en)) or "(none)")
    return en == ko


def link_problems(raw: str, parser: Text, rel: str) -> list[str]:
    problems = []
    base = urljoin("https://statescope.ai/" + rel, parser.base)
    for link in parser.links:
        if link.startswith(("//", "https:", "http:")):
            if not link.startswith(ALLOWED_LINKS):
                problems.append(f"{rel}: external resource {link}")
            continue
        if link.startswith("/"):
            problems.append(f"{rel}: root-absolute address {link}")
        url = urlsplit(urljoin(base, link))
        file = Path(HERE, url.path.lstrip("/"))
        if file.is_dir():
            file /= "index.html"
        if not file.is_file():
            problems.append(f"{rel}: missing file {link}")
        elif url.fragment:
            target = raw if file == Path(HERE, rel) else file.read_text()
            if f'id="{url.fragment}"' not in target:
                problems.append(f"{rel}: missing anchor {link}")
    return problems


@cache
def retained_english() -> re.Pattern:
    # Only the specific citation, technical label or input is exempt, even when
    # it occurs in the middle of a sentence. Unknown single-word labels fail too.
    phrases = """
residual stream|attention head|attention|MLP|logit|logsumexp|activation patching|sparse autoencoder|SAE|transcoder|steering|
mixer|GatedDeltaNet|state dictionary|MLP dictionary|group|frame|code|transform|gate|threshold|cut|
RMS|FVU|PCA|R²|BSF|MOLT|SASA|JumpReLU|tanh|Grassmannian|FineWeb-Edu|ASCII|GiB|GPU|RTX|bf16|nat|nats|
statescope|mconcat|English|JavaScript|Python|sh|python|bibtex|torch|transformers|flash-linear-attention|README|GitHub|Hugging Face|
Claude|Haiku|Geist Mono|Pretendard|MIT|Apache License, Version|Apache License|ODC-By|SIL Open Font License|Georg Lange|
Gurnee|Yang|Kautz|Hatamizadeh|Fel|Lindsey|Oldfield|Dalili|Mahdavi|Li|Webb|
et al.|
Validate the arguments at the start of the function and raise an error for invalid ones|
Describe the arguments at the start of the function and keep the code easy to read|
Write a Python function named … that …|It was a W|sun, tree, sun|sun, tree, tree|Hello World|HW|Mistake|accident|
mean(m_clean - m_patched)|mean(m_clean - m_corrupt)|raise|isinstance
""".replace("\n", "").split("|")
    with open(os.path.join(HERE, REFERENCES), encoding="utf-8") as f:
        phrases.extend(ref["title"] for ref in json.load(f)["references"])
    if has("geom-4b.json"):
        study = build_page.data("geom-4b.json")
        phrases.extend(study["state"].get("tasks", {}).values())
        phrases.extend(w["word"] for w in study["lethality"]["words"])
    literals = "|".join(re.escape(x) for x in sorted(set(phrases), key=len, reverse=True) if x)
    identifiers = (r"(?:resid_(?:mid|post)|mlp_out)(?:\.(?:L|\d+))?|(?:count|width):\d+|model(?= 옵션)|"
                   r"(?:Qwen/)?Qwen[\d.]+(?:-[\d.]+B)?|\d+(?:\.\d+)?B|L\d+|cu\d+|[ABC]{3,6}|"
                   r"[a-f0-9]{7,40}|(?:[A-Za-z0-9_./-]+\.(?:json|csv|py|md|txt|safetensors))|[a-zA-Z]")
    return re.compile(r"(?<![A-Za-z])(?:" + literals + "|" + identifiers + r")(?![A-Za-z])")


def english_findings(fragments) -> tuple[list[str], set[str]]:
    allowed = retained_english()
    bad, kept = set(), set()
    for where, value in fragments:
        if not re.search(r"[A-Za-z]", value):
            continue
        value = " ".join(value.split())
        kept.update(m.group().strip() for m in allowed.finditer(value))
        unexpected = re.findall(r"[A-Za-z]+", allowed.sub(" ", value))
        if unexpected:
            bad.add(f"{where}: {' '.join(unexpected)} — {value}")
    return sorted(bad), kept


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True)
    args = ap.parse_args()
    problems = []
    sources = source_text(args.repo)
    corpus = sources + "\n" + data_values(page_data())
    sets, slots = {}, {}
    failed = False
    for lang, rel in PAGES.items():
        raw = (Path(HERE) / rel).read_text()
        parser = Text()
        parser.feed(raw)
        page_text = "\n".join(parser.parts)
        sets[lang] = set(number_literals("\n".join(parser.all_parts)))
        template_name = "page.template.html" if lang == "en" else "page.ko.template.html"
        print(f"\n{rel}")
        words = words_with_digits(page_text, lang)
        bad = untraceable(page_text, corpus, lang)
        print(f"1. numbers: {len(words)} words with digits on the page ({len(set(words))} distinct); not traceable: {len(bad)}")
        for w in bad:
            print("   NOT TRACEABLE:", w)
        failed |= bool(bad)

        source = (Path(HERE) / "tools" / template_name).read_text()
        source = re.sub(r"<!--.*?-->", "", source, flags=re.S)
        placeholders = re.compile(r"\{\{([A-Za-z0-9_.:/|, -]+)\}\}")
        slots[lang] = Counter(placeholders.findall(source))
        template = placeholders.sub("§", source)
        typed = Text()
        typed.feed(template)
        typed_words = sorted(set(words_with_digits("\n".join(typed.parts), lang)))
        print(f"   typed in the template, not filled from a data file ({len(typed_words)} distinct; names of layers, sites, cells, models, rules and "
              "licences, bin edges and widths named in the README, and the terms 'position 0', 'share of 0', 'share of 1'): " + ", ".join(typed_words))

        if lang == "en":
            flat = " ".join(sources.replace("`", "").split())
            sentences = []
            for block in parser.blocks:
                sentences += [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`])", block) if s.strip()]
            own = [s for s in sentences if s.replace("`", "") not in flat]
            print(f"2. sentences: {len(sentences)} in the prose; {len(sentences) - len(own)} word for word in the sources; {len(own)} are the page's own wording:")
            for s in own:
                print("   -", s)

        if lang == "ko":
            with (Path(HERE) / "assets/js/ko.json").open() as f:
                catalog = json.load(f)
            labels = [(f"ko.json [{key}]", re.sub(r"\{\d+\}", "0", value)) for key, value in catalog.items()]
            bad_english, retained = english_findings(parser.language_text + labels)
            failed |= bool(bad_english)
            print(f"   unexpected English fragments (including labels and descriptions): {len(bad_english)}")
            for finding in bad_english:
                print("   UNEXPECTED ENGLISH:", finding)
            print("   Retained English terms, names, identifiers and quoted prompt material:", ", ".join(sorted(retained)))
            print("   Verbatim blocks:", dict(parser.exempt))
        if has("generated-lines.json"):
            problems.extend(f"{rel}: {msg}" for msg in generated_figure_problems(raw, lang))
        problems.extend(link_problems(raw, parser, rel))
        print(f"   {len(parser.links)} links and resources checked")

    # A translated literal could still equal today's value but drift on the next build.
    print(f"Template placeholders: en {slots['en'].total()}, ko {slots['ko'].total()}")
    for lang, other in (("en", "ko"), ("ko", "en")):
        for key, count in sorted((slots[lang] - slots[other]).items()):
            problems.append(f"{lang} template has {count} extra occurrence(s) of {{{{{key}}}}} compared to {other}")
    failed |= not report_number_sets(sets)
    for root, dirs, files in os.walk(HERE):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
        for name in files:
            path = os.path.join(root, name)
            rel = os.path.relpath(path, HERE)
            if rel.startswith(os.path.join("assets", "fonts")) or name.endswith((".woff2", ".png")):
                continue
            with open(path, errors="replace") as f:
                text = f.read()
            for needle in ("/home/", "/mnt/", "/tmp/", "{{"):
                if needle in text and not rel.startswith("tools"):
                    problems.append(f"{rel}: contains {needle!r}")
            if not rel.startswith("tools") and rel != "README.md":
                for url in re.findall(r"https?://[^\s\"'<>)]+", text):
                    if not url.startswith(ALLOWED_LINKS) and not url.startswith("http://www.w3.org/"):
                        problems.append(f"{rel}: external address {url}")
    print(f"3. hygiene: {len(problems)} problems")
    for p in problems:
        print("   PROBLEM:", p)
    failed |= bool(problems)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
