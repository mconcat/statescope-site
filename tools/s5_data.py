"""Build data/s5-circuits.json from the recorded StateScope S5 circuit-tracing and
polymorphic cyclic-operator measurement files.

    python3 -B tools/s5_data.py --scratch <folder with S5 JSONs> --gt4b <4B all32 JSON>
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def f3(v: float) -> str:
    s = f"{v:.3f}"
    return s[1:] if s == "-0.000" else s


def f2(v: float) -> str:
    s = f"{v:.2f}"
    return s[1:] if s == "-0.00" else s


def sf2(v: float) -> str:
    return f"{v:+.2f}"


def sf1(v: float) -> str:
    return f"{v:+.1f}"


def pct1(v: float) -> str:
    return f"{100.0 * v:.1f}%"


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def build_linecount(lc: dict, h2h: dict) -> dict:
    s9 = lc["sasa_chart_disentanglement_c_vs_W"]["resid_mid_L9_after_GDN9"]
    s12 = lc["sasa_chart_disentanglement_c_vs_W"]["resid_mid_L12_after_GDN12"]
    c930 = s9["top3_count_c_charts"][0]
    c2555 = s9["top3_count_c_charts"][1]
    c3731 = s12["top3_relative_c_minus_W_charts"][0]
    c1754 = s12["top3_relative_c_minus_W_charts"][1]
    l8_op = lc["operator_circuit_trace"]["Stage1_L8_MLP_line_start_reset_operators"][0]
    c60 = h2h["statescope_s5_l9_results"]["count:60"]["gdn"]
    steer = lc["causal_single_chart_width_steering_at_L12"]

    widths = ["40", "60", "80", "100"]
    l12_trig = lc["operator_circuit_trace"]["L12_gdn"]["enter_trigger_operators"][0]
    l12_supp = lc["operator_circuit_trace"]["L12_gdn"]["continue_line_suppressor_operators"][0]
    l21_trig = lc["operator_circuit_trace"]["L21_gdn"]["enter_trigger_operators"][0]
    l21_aux = lc["operator_circuit_trace"]["L21_gdn"]["enter_trigger_operators"][1]
    l21_supp = lc["operator_circuit_trace"]["L21_gdn"]["continue_line_suppressor_operators"][0]

    by_width = {}
    for w in widths:
        wk = f"W{w}"
        counts_gate = [k for k in l21_trig["gate_by_width_and_count"][wk]]
        counts_margin = [k for k in lc["model_newline_margin_curves_by_width"][wk]]
        by_width[w] = {
            "crossing": f"{lc['crossing_minus2_chars_by_width'][wk]:.1f}",
            "gate_counts": counts_gate,
            "l12_trig": [f3(l12_trig["gate_by_width_and_count"][wk][c]) for c in counts_gate],
            "l12_supp": [f3(l12_supp["gate_by_width_and_count"][wk][c]) for c in counts_gate],
            "l21_trig": [f3(l21_trig["gate_by_width_and_count"][wk][c]) for c in counts_gate],
            "l21_aux": [f3(l21_aux["gate_by_width_and_count"][wk][c]) for c in counts_gate],
            "l21_supp": [f3(l21_supp["gate_by_width_and_count"][wk][c]) for c in counts_gate],
            "margin_counts": counts_margin,
            "margin": [f2(lc["model_newline_margin_curves_by_width"][wk][c]) for c in counts_margin],
        }

    steer_counts = list(steer["curves"]["clean_W100"].keys())
    delta_2x = steer["margin_at_c44_chart_edit_2x"] - steer["margin_at_c44_clean_w100"]
    ratio_runner = c3731["r2_c_minus_W_oof"] / c1754["r2_c_minus_W_oof"]

    rows = [
        [
            "L9 full residual (1,024 directions)",
            f3(s9["raw_1024d_ceiling"]["r2_c_w100_oof"]),
            f3(s9["raw_1024d_ceiling"]["r2_W_confound_free_oof"]),
            f3(s9["raw_1024d_ceiling"]["r2_c_minus_W_oof"]),
            "—",
        ],
        [
            "L9 SASA group 930 (6 directions)",
            f3(c930["r2_c_w100_oof"]),
            f3(c930["r2_W_confound_free_oof"]),
            f3(c930["r2_c_minus_W_oof"]),
            f3(c930["cos_grad_c_vs_grad_W_in_6d"]),
        ],
        [
            "L9 runner-up group 2555 (6 directions)",
            f3(c2555["r2_c_w100_oof"]),
            f3(c2555["r2_W_confound_free_oof"]),
            f3(c2555["r2_c_minus_W_oof"]),
            f3(c2555["cos_grad_c_vs_grad_W_in_6d"]),
        ],
        [
            "L12 full residual (1,024 directions)",
            f3(s12["raw_1024d_ceiling"]["r2_c_w100_oof"]),
            f3(s12["raw_1024d_ceiling"]["r2_W_confound_free_oof"]),
            f3(s12["raw_1024d_ceiling"]["r2_c_minus_W_oof"]),
            "—",
        ],
        [
            "L12 SASA group 3731 (6 directions)",
            f3(c3731["r2_c_w100_oof"]),
            f3(c3731["r2_W_confound_free_oof"]),
            f3(c3731["r2_c_minus_W_oof"]),
            f3(c3731["cos_grad_c_vs_grad_W_in_6d"]),
        ],
        [
            "L12 runner-up group 1754 (6 directions)",
            f3(c1754["r2_c_w100_oof"]),
            f3(c1754["r2_W_confound_free_oof"]),
            f3(c1754["r2_c_minus_W_oof"]),
            f3(c1754["cos_grad_c_vs_grad_W_in_6d"]),
        ],
    ]

    return {
        "docs_total": str(lc["corpus_summary"]["n_docs_total"]),
        "docs_eval": str(lc["corpus_summary"]["n_oof_eval_docs"]),
        "widths": widths,
        "chart_dim": "6",
        "model_dim": "1,024",
        "fast_groups": "4,096",
        "slow_groups": "512",
        "slow_window": "32",
        "molt_ops": "1,536",
        "molt_active": "8",
        "molt_rank": "6",
        "l8_op": str(l8_op["op_id"]),
        "l8_first": f3(l8_op["pi_line_first"]),
        "l8_mid": f3(l8_op["pi_mid_line"]),
        "l9_chart": str(c930["chart_id"]),
        "l9_r2_c": f3(c930["r2_c_w100_oof"]),
        "l9_ceil_c": f3(s9["raw_1024d_ceiling"]["r2_c_w100_oof"]),
        "l9_r2_w": f3(c930["r2_W_confound_free_oof"]),
        "l9_molt_share": f3(c60["s5_full_molt_share_of_sublayer"]),
        "l9_top4_share": f3(c60["topk_pure_sparse_share_of_sublayer"]["top4_rank24"]),
        "l9_top4_count": "4",
        "l9_top4_rank": "24",
        "l12_chart": str(c3731["chart_id"]),
        "l12_cos_cw": f3(c3731["cos_grad_c_vs_grad_W_in_6d"]),
        "l12_r2_cmw": f3(c3731["r2_c_minus_W_oof"]),
        "l12_ceil_cmw": f3(s12["raw_1024d_ceiling"]["r2_c_minus_W_oof"]),
        "l12_runner_chart": str(c1754["chart_id"]),
        "l12_runner_r2": f3(c1754["r2_c_minus_W_oof"]),
        "l12_ratio": f"{ratio_runner:.1f}",
        "l12_op_trig": str(l12_trig["op_id"]),
        "l12_op_supp": str(l12_supp["op_id"]),
        "l21_op_trig": str(l21_trig["op_id"]),
        "l21_op_aux": str(l21_aux["op_id"]),
        "l21_op_supp": str(l21_supp["op_id"]),
        "level": "-2",
        "cross_40": by_width["40"]["crossing"],
        "cross_60": by_width["60"]["crossing"],
        "cross_80": by_width["80"]["crossing"],
        "cross_100": by_width["100"]["crossing"],
        "c34": "34",
        "c44": "44",
        "c50": "50",
        "c74": "74",
        "c90": "90",
        "l21_w40_c34": by_width["40"]["l21_trig"][3],
        "l21_w60_c50": by_width["60"]["l21_trig"][5],
        "l21_w80_c74": by_width["80"]["l21_trig"][8],
        "l21_w100_c90": by_width["100"]["l21_trig"][10],
        "edit_norm": f3(steer["edit_norm"]),
        "c44_clean": f2(steer["margin_at_c44_clean_w100"]),
        "c44_1x": f2(steer["margin_at_c44_chart_edit_1x"]),
        "c44_2x": f2(steer["margin_at_c44_chart_edit_2x"]),
        "c44_delta_2x": sf2(delta_2x),
        "c44_rand_2x": f2(steer["margin_at_c44_random_control_2x"]),
        "by_width": by_width,
        "steer": {
            "counts": steer_counts,
            "clean": [f2(steer["curves"]["clean_W100"][c]) for c in steer_counts],
            "edit1x": [f2(steer["curves"]["edit_chart_W40_1x"][c]) for c in steer_counts],
            "edit2x": [f2(steer["curves"]["edit_chart_W40_2x"][c]) for c in steer_counts],
            "rand2x": [f2(steer["curves"]["random_6d_2x"][c]) for c in steer_counts],
        },
        "rows": rows,
    }


def build_polymorphic(top4: dict, coords: dict, mech: dict, ms: dict, clamp: dict, gt4b: dict) -> dict:
    m_top = top4["months_Z12"]
    w_top = top4["weekdays_Z7"]
    m_mech = mech["families"]["months_Z12"]
    w_mech = mech["families"]["weekdays_Z7"]

    doses_keys = ["-4.0x", "-3.0x", "-2.0x", "-1.0x", "+0.0x", "+1.0x", "+2.0x", "+3.0x", "+4.0x", "+6.0x"]
    dose_nums = ["-4", "-3", "-2", "-1", "0", "1", "2", "3", "4", "6"]

    ko_weekdays = ["월", "화", "수", "목", "금", "토", "일"]
    en_months = [f"{i + 1} {s}" for i, s in enumerate(coords["months_Z12"]["short"])]
    ko_months = [f"{i + 1}월" for i in range(12)]

    domains = {}
    for key, fam, labels_en, labels_ko, step_deg in (
        ("months", "months_Z12", en_months, ko_months, 30.0),
        ("weekdays", "weekdays_Z7", coords["weekdays_Z7"]["short"], ko_weekdays, 51.43),
    ):
        c_fam = coords[fam]
        f_mech = mech["families"][fam]
        f_top = top4[fam]
        sweep = ms["experiment_1_multistep_steering"][fam]["scalar_multiplier_sweep_on_minus_prompt"]
        N = len(c_fam["vals"])
        pts = []
        for i in range(N):
            ix, iy = c_fam["in_2d"][i]
            nx, ny = c_fam["in_2d"][(i + 1) % N]
            px, py = c_fam["in_2d"][(i - 1) % N]
            w414 = c_fam["op_writes_2d"]["414"][i]
            w1368 = c_fam["op_writes_2d"]["1368"][i]
            pts.append({
                "index": str(i + 1),
                "name": c_fam["vals"][i],
                "label_en": labels_en[i],
                "label_ko": labels_ko[i],
                "next_name": c_fam["vals"][(i + 1) % N],
                "prev_name": c_fam["vals"][(i - 1) % N],
                "x": f3(ix),
                "y": f3(iy),
                "dx_plus": f3(0.42 * (nx - ix)),
                "dy_plus": f3(0.42 * (ny - iy)),
                "dx_minus": f3(0.42 * (px - ix)),
                "dy_minus": f3(0.42 * (py - iy)),
                "out_414_norm": f3((w414[0] ** 2 + w414[1] ** 2) ** 0.5),
                "out_1368_norm": f3((w1368[0] ** 2 + w1368[1] ** 2) ** 0.5),
            })

        dose_points = []
        for dk, dn in zip(doses_keys, dose_nums):
            entry = sweep[dk]
            hit_p1 = entry["step_hit_rates"].get("+1", 0.0)
            hit_m1 = entry["step_hit_rates"].get("-1", 0.0)
            dose_points.append({
                "dose": dn,
                "deg": sf1(entry["mean_phase_deg"]),
                "steps": sf2(entry["mean_phase_steps"]),
                "acc_plus1": pct1(hit_p1),
                "acc_minus1": pct1(hit_m1),
            })

        domains[key] = {
            "n": str(N),
            "step_deg": f"{step_deg:.1f}",
            "g0": str(c_fam["g0"]),
            "h0": str(c_fam["h0"]),
            "h1": str(c_fam["h1"]),
            "plane_share": f3(f_top["g0_2d_plane_energy_share"]),
            "pi414_plus": f3(f_mech["template_firing"]["C1"]["pi414_plus"]),
            "pi1368_minus": f3(f_mech["template_firing"]["C1"]["pi1368_minus"]),
            "cos_414_m0": f3(f_mech["cos_W414_vs_M0_orthogonality"]),
            "atan_deg": f"{f_mech['implied_arctan_deg_414_over_M0']:.1f}",
            "base_minus_acc_p1": pct1(f_mech["logit_phase_full_minus"]["top1_acc_plus1"]),
            "swap_deg": sf1(f_mech["logit_phase_minus_with_ONLY_414_1368_swapped_to_plus"]["mean_shift_deg"]),
            "swap_acc": pct1(f_mech["logit_phase_minus_with_ONLY_414_1368_swapped_to_plus"]["top1_acc_plus1"]),
            "points": pts,
            "doses": dose_points,
        }

    m_p2m_414 = next(x["indiv_share"] for x in m_top["directions"]["p2m"]["individual_eval"] if x["op_id"] == 414)
    m_m2p_1368 = next(x["indiv_share"] for x in m_top["directions"]["m2p"]["individual_eval"] if x["op_id"] == 1368)
    m_m2p_shift_2 = m_top["directions"]["m2p"]["cumulative_eval"][1]["cum_shift"]
    w_p2m_414 = next(x["indiv_share"] for x in w_top["directions"]["p2m"]["individual_eval"] if x["op_id"] == 414)
    w_m2p_1368 = next(x["indiv_share"] for x in w_top["directions"]["m2p"]["individual_eval"] if x["op_id"] == 1368)
    w_m2p_shift_2 = w_top["directions"]["m2p"]["cumulative_eval"][1]["cum_shift"]

    c_seasons = clamp["clamped_unseen_domains"]["seasons_Z4"]
    c_ord = clamp["clamped_unseen_domains"]["ordinal_words_7"]
    c_num = clamp["clamped_unseen_domains"]["number_words_9"]
    e2_num = ms["experiment_2a_unseen_natural_domains_polymorphism"]["number_words_9"]
    ngon = clamp["synthetic_ngon_2p5x"]
    swings = [ngon[k]["total_swing_deg"] for k in ("Z5", "Z8", "Z10", "Z16")]

    l9_4b = gt4b["layers"]["9"]["circular_and_causal"]["months_Z12"]
    l23_4b = gt4b["layers"]["23"]["circular_and_causal"]["months_Z12"]
    l26_4b = gt4b["layers"]["26"]["circular_and_causal"]["months_Z12"]

    rows = [
        [
            "Months, 2-operator swap (414 and 1368)",
            "12",
            "30.0",
            domains["months"]["base_minus_acc_p1"],
            domains["months"]["swap_acc"],
            domains["months"]["swap_deg"],
            sf2(m_m2p_shift_2),
        ],
        [
            "Weekdays, 2-operator swap (414 and 1368)",
            "7",
            "51.4",
            domains["weekdays"]["base_minus_acc_p1"],
            domains["weekdays"]["swap_acc"],
            domains["weekdays"]["swap_deg"],
            sf2(w_m2p_shift_2),
        ],
        [
            "Seasons, operator 414 clamped (3×)",
            "4",
            "90.0",
            pct1(c_seasons["orig_acc_plus1"]),
            pct1(c_seasons["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
            "—",
            sf2(c_seasons["clamped_op414_steering"]["gain_3.0x"]["logit_margin_shift"]),
        ],
        [
            "Ordinal words, operator 414 clamped (3×)",
            "5",
            "—",
            pct1(c_ord["orig_acc_plus1"]),
            pct1(c_ord["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
            "—",
            sf2(c_ord["clamped_op414_steering"]["gain_3.0x"]["logit_margin_shift"]),
        ],
        [
            "Number words, operator 414 clamped (3×)",
            "7",
            "—",
            pct1(c_num["orig_acc_plus1"]),
            pct1(c_num["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
            "—",
            sf2(c_num["clamped_op414_steering"]["gain_3.0x"]["logit_margin_shift"]),
        ],
        [
            "Synthetic rings, 414 vs 1368 (2.5×)",
            "5 to 16",
            "22.5 to 72.0",
            "—",
            "—",
            f"{min(swings):.1f} to {max(swings):.1f}",
            "—",
        ],
    ]

    return {
        "layer_08b": "19",
        "n_pair_ops": "2",
        "op_next": "414",
        "op_prev": "1368",
        "dir_plus": "+1",
        "dir_minus": "-1",
        "step_pm1": "±1",
        "asymptote_deg": "90°",
        "asymptote_pm": "±90°",
        "dose_1x": "1×",
        "dose_2x": "2×",
        "clamp_dose": "3×",
        "dose_min": "-4×",
        "dose_max": "+6×",
        "months_n": "12",
        "months_step": "30.0°",
        "months_step_plus": "+30.0°",
        "months_step_minus": "-30.0°",
        "months_g0": domains["months"]["g0"],
        "months_h0": domains["months"]["h0"],
        "months_h1": domains["months"]["h1"],
        "months_plane": domains["months"]["plane_share"],
        "months_pi414": domains["months"]["pi414_plus"],
        "months_pi1368": domains["months"]["pi1368_minus"],
        "months_share_414": f3(m_p2m_414),
        "months_share_1368": f3(m_m2p_1368),
        "months_cos_m0": domains["months"]["cos_414_m0"],
        "months_atan": f"{domains['months']['atan_deg']}°",
        "months_swap_deg": f"{domains['months']['swap_deg']}°",
        "months_swap_acc": domains["months"]["swap_acc"],
        "months_deg_m4": f"{domains['months']['doses'][0]['deg']}°",
        "months_deg_p1": f"{domains['months']['doses'][5]['deg']}°",
        "months_deg_p6": f"{domains['months']['doses'][9]['deg']}°",
        "weekdays_n": "7",
        "weekdays_step": "51.4°",
        "weekdays_step_plus": "+51.4°",
        "weekdays_step_minus": "-51.4°",
        "weekdays_g0": domains["weekdays"]["g0"],
        "weekdays_h0": domains["weekdays"]["h0"],
        "weekdays_h1": domains["weekdays"]["h1"],
        "weekdays_plane": domains["weekdays"]["plane_share"],
        "weekdays_pi414": domains["weekdays"]["pi414_plus"],
        "weekdays_pi1368": domains["weekdays"]["pi1368_minus"],
        "weekdays_share_414": f3(w_p2m_414),
        "weekdays_share_1368": f3(w_m2p_1368),
        "weekdays_cos_m0": domains["weekdays"]["cos_414_m0"],
        "weekdays_atan": f"{domains['weekdays']['atan_deg']}°",
        "weekdays_swap_deg": f"{domains['weekdays']['swap_deg']}°",
        "weekdays_swap_acc": domains["weekdays"]["swap_acc"],
        "weekdays_deg_m4": f"{domains['weekdays']['doses'][0]['deg']}°",
        "weekdays_deg_p6": f"{domains['weekdays']['doses'][9]['deg']}°",
        "seasons_n": "4",
        "seasons_base": pct1(c_seasons["orig_acc_plus1"]),
        "seasons_steered": pct1(c_seasons["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
        "seasons_shift": sf2(c_seasons["clamped_op414_steering"]["gain_3.0x"]["logit_margin_shift"]),
        "ord_base": pct1(c_ord["orig_acc_plus1"]),
        "ord_steered": pct1(c_ord["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
        "ord_shift": sf2(c_ord["clamped_op414_steering"]["gain_3.0x"]["logit_margin_shift"]),
        "num_base": pct1(c_num["orig_acc_plus1"]),
        "num_steered": pct1(c_num["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
        "num_shift": sf2(c_num["clamped_op414_steering"]["gain_3.0x"]["logit_margin_shift"]),
        "num_2op_share": pct1(e2_num["only_2ops_causal_share"]),
        "ngon_5": "5",
        "ngon_8": "8",
        "ngon_10": "10",
        "ngon_16": "16",
        "ngon_dose": "2.5×",
        "ngon_swing_low": f"{min(swings):.1f}°",
        "ngon_swing_high": f"{max(swings):.1f}°",
        "b4_l9": "9",
        "b4_l23": "23",
        "b4_l26": "26",
        "b4_l9_r2": f3(l9_4b["nested_loo_in_r2"]),
        "b4_l23_top4": f3(l23_4b["mean_top4_causal_share"]),
        "b4_l23_gh": f3(l23_4b["mean_g_to_h_chart_mediated_share"]),
        "b4_l26_r2": f3(l26_4b["nested_loo_delta_r2"]),
        "domains": domains,
        "rows": rows,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scratch", required=True, type=Path)
    ap.add_argument("--gt4b", required=True, type=Path)
    args = ap.parse_args()

    lc = load_json(args.scratch / "full_linecount_circuit_trace_s5.json")
    h2h = load_json(args.scratch / "s5_l9_linecount_head_to_head.json")
    top4 = load_json(args.scratch / "top4_operators_geometry_s42.json")
    coords = load_json(args.scratch / "s5_circle_coords_for_site.json")
    mech = load_json(args.scratch / "polymorphic_z12_vs_z7_mechanism.json")
    ms = load_json(args.scratch / "multistep_and_polymorphic_steering.json")
    clamp = load_json(args.scratch / "clamped_and_iterative_steering_addendum.json")
    gt4b = load_json(args.gt4b)

    payload = {
        "linecount": build_linecount(lc, h2h),
        "polymorphic": build_polymorphic(top4, coords, mech, ms, clamp, gt4b),
    }
    out = HERE / "data" / "s5-circuits.json"
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(HERE)}  {out.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
