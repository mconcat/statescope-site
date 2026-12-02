# StateScope Project Site

Static bilingual (`en` + `ko`) research monograph and interactive circuit explorer for **StateScope: Coupled Subspace Charts and Sparse Operators for Hybrid Language Models** ([statescope.ai](https://statescope.ai/) · [statescope.ai/ko/](https://statescope.ai/ko/)).

Plain HTML, CSS, and zero-dependency ES modules (`assets/js/svg.js`, `assets/js/app.js`) with self-hosted variable fonts (`Pretendard` and `Geist Mono` under the SIL Open Font License). No runtime build step, no external requests, and no analytics.

```sh
python3 -m http.server --directory . 8000
# Open http://127.0.0.1:8000/ and http://127.0.0.1:8000/ko/
```

## Structure

- `data/statescope.json` — Unified ground-truth dataset compiled deterministically by `tools/build_data.py` from 28 SHA-256-tracked StateScope S5 measurement JSON files (no machine paths are written).
- `tools/en.template.html` and `tools/ko.template.html` — English and Korean templates sharing the exact same `{{m|...}}` metric tokens and `{{table|...}}` table generators.
- `tools/build_page.py` — Standard-library static builder outputting `index.html` and `ko/index.html`.
- `assets/css/site.css` — Responsive light, dark, and print design system.
- `assets/js/svg.js` and `assets/js/app.js` — Six interactive SVG visualizations:
  1. Coupled `2-Band SASA + 6-D MOLT` hybrid sublayer schematic & native `GatedDeltaNet` timescale histogram (`#fig-arch`)
  2. End-to-end dynamic line-counting gate X-crossings & single-chart (`#3731`) causal width steering (`#fig-linecount`)
  3. Generic polymorphic cyclic attention operators (`#414` / `#1368`) & `±90°` Lie-algebra tangent curves (`#fig-polymorphic`)
  4. Preregistered 16-unit blind audit, topic-switch boundary recoil, and nested bracket stack automaton (`#fig-contextual`)
  5. Full 32-layer `Qwen3.5-4B` depth atlas (`24 GatedDeltaNet + 8 Full-Attention` layers, `#fig-atlas4b`)
  6. Controlled `2 × 2 × 2` Tabula Rasa benchmark (`StateScope S5` vs. oracle-matched native 6-neuron bundles, `#fig-benchmark`)

## Rebuilding & Verification

```sh
python3 -B tools/build_data.py --gt-root <ground-truth-runs/results> --scratch-dir <s5-json-folder>
python3 -B tools/build_page.py
python3 -B tools/lint_site.py
python3 -B tools/verify_site.py [--shots <screenshot-dir>] [--update-card]
```
