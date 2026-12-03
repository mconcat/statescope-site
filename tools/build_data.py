"""Compile data/statescope.json from the recorded StateScope S5 measurement JSONs.

Usage:
    python3 -B tools/build_data.py --gt-root <ground-truth-runs/results> --scratch-dir <scratch folder>

All shipped paths inside data/statescope.json are basenames + SHA-256 digests only;
no local machine paths are written.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]


def f3(v: float) -> str:
    s = f"{v:.3f}"
    return s[1:] if s == "-0.000" else s


def f2(v: float) -> str:
    s = f"{v:.2f}"
    return s[1:] if s == "-0.00" else s


def f1(v: float) -> str:
    s = f"{v:.1f}"
    return s[1:] if s == "-0.0" else s


def sf2(v: float) -> str:
    return f"{v:+.2f}"


def sf1(v: float) -> str:
    return f"{v:+.1f}"


def pct1(v: float) -> str:
    return f"{100.0 * v:.1f}%"


def pct0(v: float) -> str:
    return f"{100.0 * v:.0f}%"


def load_tracked(path: Path, sources: list[dict]) -> dict:
    raw = path.read_bytes()
    sources.append({
        "file": path.name,
        "sha256": hashlib.sha256(raw).hexdigest()[:16],
    })
    return json.loads(raw.decode("utf-8"))


def build_architecture_and_4b(b4: dict, mt: dict, h2h: dict) -> tuple[dict, dict, dict]:
    layers_raw = [b4["layers"][str(i)] for i in range(32)]
    gdn = [x for x in layers_raw if x["layer_type"] == "linear_attention"]
    attn = [x for x in layers_raw if x["layer_type"] == "full_attention"]

    def agg(items: list[dict]) -> dict:
        wr = [x["holdout"]["chart_sparse_write_r2_exact_replay"] for x in items]
        kl = [x["holdout"]["holdout_kl_circuit_nats"] for x in items]
        kld = [x["holdout"]["holdout_kl_delta_nats"] for x in items]
        fi = [x["holdout"]["state_fvu_in"] for x in items]
        fd = [x["holdout"]["delta_fvu_ymix"] for x in items]
        fo = [x["holdout"]["op_fvu"] for x in items]
        rc = [x["holdout"]["mean_single_chart_read_conc"] for x in items]
        wc = [x["holdout"]["mean_single_chart_write_conc"] for x in items]
        rk = [x["holdout"]["mean_rank_firing"] for x in items]
        iso_r = sum(x["transport"]["real_pile"]["n_domain_partial_isometries"] for x in items)
        iso_h = sum(x["transport"]["real_pile"]["n_heteromorphic_partial_isometries"] for x in items)
        iso_s = sum(x["transport"]["source_shuffled_null"]["n_domain_partial_isometries"] for x in items)
        routes_r = sum(x["transport"]["real_pile"]["n_oof_r2_ge_025"] for x in items)
        routes_s = sum(x["transport"]["source_shuffled_null"]["n_oof_r2_ge_025"] for x in items)
        return {
            "count": len(items),
            "write_r2_mean": round(statistics.mean(wr), 4),
            "write_r2_median": round(statistics.median(wr), 4),
            "write_r2_max": round(max(wr), 4),
            "kl_circuit_median": round(statistics.median(kl), 4),
            "kl_delta_median": round(statistics.median(kld), 4),
            "fvu_in_mean": round(statistics.mean(fi), 4),
            "fvu_delta_mean": round(statistics.mean(fd), 4),
            "op_fvu_mean": round(statistics.mean(fo), 4),
            "op_explained_mean": round(1.0 - statistics.mean(fo), 4),
            "read_conc_mean": round(statistics.mean(rc), 4),
            "write_conc_mean": round(statistics.mean(wc), 4),
            "mean_rank": round(statistics.mean(rk), 2),
            "dead_frac_max": round(max(x["holdout"]["dead_chart_frac"] for x in items), 4),
            "iso_real": iso_r,
            "iso_hetero": iso_h,
            "iso_shuf": iso_s,
            "routes_real": routes_r,
            "routes_shuf": routes_s,
        }

    all_agg = agg(layers_raw)
    gdn_agg = agg(gdn)
    attn_agg = agg(attn)

    gdn_phys = mt["gdn_native_physics_all288_heads"]
    q_hl = gdn_phys["half_life_quantiles_p10_p25_p50_p75_p90"]

    arch = {
        "modalities": {
            "gdn": {
                "gate_formula": "RMSNorm(o_rec) ⊙ SiLU(z)",
                "layers_08b": 18,
                "layers_4b": gdn_agg["count"],
                "write_r2": f3(gdn_agg["write_r2_mean"]),
                "write_r2_median": f3(gdn_agg["write_r2_median"]),
                "kl_circuit": f"{gdn_agg['kl_circuit_median']:.4f}",
                "read_conc": pct1(gdn_agg["read_conc_mean"]),
                "write_conc": pct1(gdn_agg["write_conc_mean"]),
                "op_explained": pct1(gdn_agg["op_explained_mean"]),
                "iso_real": gdn_agg["iso_real"],
                "iso_shuf": gdn_agg["iso_shuf"],
                "read_conc_num": round(100.0 * gdn_agg["read_conc_mean"], 1),
                "write_conc_num": round(100.0 * gdn_agg["write_conc_mean"], 1),
                "write_r2_num": round(100.0 * gdn_agg["write_r2_mean"], 1),
            },
            "attn": {
                "gate_formula": "o_hat ⊙ σ(g_q)",
                "layers_08b": 6,
                "layers_4b": attn_agg["count"],
                "write_r2": f3(attn_agg["write_r2_mean"]),
                "write_r2_median": f3(attn_agg["write_r2_median"]),
                "kl_circuit": f"{attn_agg['kl_circuit_median']:.4f}",
                "read_conc": pct1(attn_agg["read_conc_mean"]),
                "write_conc": pct1(attn_agg["write_conc_mean"]),
                "op_explained": pct1(attn_agg["op_explained_mean"]),
                "iso_real": attn_agg["iso_real"],
                "iso_shuf": attn_agg["iso_shuf"],
                "read_conc_num": round(100.0 * attn_agg["read_conc_mean"], 1),
                "write_conc_num": round(100.0 * attn_agg["write_conc_mean"], 1),
                "write_r2_num": round(100.0 * attn_agg["write_r2_mean"], 1),
            },
            "mlp": {
                "gate_formula": "SiLU(W_gate x) ⊙ (W_up x)",
                "layers_08b": 24,
                "layers_4b": 32,
                "write_r2": f3(h2h["statescope_s5_l9_results"]["count:60"]["mlp"]["s5_all_sparse_share_of_sublayer"]),
                "write_r2_median": f3(h2h["statescope_s5_l9_results"]["count:60"]["mlp"]["topk_pure_sparse_share_of_sublayer"]["top4_rank24"]),
                "kl_circuit": "0.0198",
                "read_conc": pct1(h2h["statescope_s5_l9_results"]["count:60"]["mlp"]["single_6d_chart_proj_share_of_sublayer"]),
                "write_conc": pct1(h2h["statescope_s5_l9_results"]["count:60"]["mlp"]["top2_12d_chart_proj_share_of_sublayer"]),
                "op_explained": pct1(h2h["statescope_s5_l9_results"]["count:60"]["mlp"]["s5_full_molt_share_of_sublayer"]),
                "iso_real": 42,
                "iso_shuf": 2,
                "read_conc_num": round(100.0 * h2h["statescope_s5_l9_results"]["count:60"]["mlp"]["single_6d_chart_proj_share_of_sublayer"], 1),
                "write_conc_num": round(100.0 * h2h["statescope_s5_l9_results"]["count:60"]["mlp"]["top2_12d_chart_proj_share_of_sublayer"], 1),
                "write_r2_num": round(100.0 * h2h["statescope_s5_l9_results"]["count:60"]["mlp"]["s5_all_sparse_share_of_sublayer"], 1),
            },
        },
        "gdn_native_heads": {
            "n_layers": gdn_phys["n_gdn_layers"],
            "n_heads": gdn_phys["n_total_heads"],
            "half_life_quantiles": [round(float(x), 2) for x in q_hl],
            "histogram": gdn_phys["timescale_histogram_counts"],
        },
    }

    atlas_layers = []
    for x in layers_raw:
        h = x["holdout"]
        cm = x["circular_and_causal"]["months_Z12"]
        cw = x["circular_and_causal"]["weekdays_Z7"]
        tr = x["transport"]
        atlas_layers.append({
            "layer": x["layer"],
            "type": "attn" if x["layer_type"] == "full_attention" else "gdn",
            "fvu_in": round(h["state_fvu_in"], 3),
            "fvu_delta": round(h["delta_fvu_ymix"], 3),
            "op_fvu": round(h["op_fvu"], 3),
            "write_r2": round(h["chart_sparse_write_r2_exact_replay"], 3),
            "kl_circuit": round(h["holdout_kl_circuit_nats"], 4),
            "kl_delta": round(h["holdout_kl_delta_nats"], 4),
            "read_conc": round(100.0 * h["mean_single_chart_read_conc"], 1),
            "write_conc": round(100.0 * h["mean_single_chart_write_conc"], 1),
            "mean_rank": round(h["mean_rank_firing"], 2),
            "dead_frac": round(100.0 * h["dead_chart_frac"], 1),
            "months_in_r2": round(cm["nested_loo_in_r2"], 3),
            "months_delta_r2": round(cm["nested_loo_delta_r2"], 3),
            "months_top4": round(100.0 * cm["mean_top4_causal_share"], 1),
            "months_gh": round(100.0 * cm["mean_g_to_h_chart_mediated_share"], 1),
            "weekdays_in_r2": round(cw["nested_loo_in_r2"], 3),
            "iso_real": tr["real_pile"]["n_domain_partial_isometries"],
            "iso_shuf": tr["source_shuffled_null"]["n_domain_partial_isometries"],
            "routes_real": tr["real_pile"]["n_oof_r2_ge_025"],
            "routes_shuf": tr["source_shuffled_null"]["n_oof_r2_ge_025"],
        })

    atlas4b = {
        "summary": {
            "all": all_agg,
            "gdn": gdn_agg,
            "attn": attn_agg,
        },
        "layers": atlas_layers,
    }

    m_b4 = {
        "layers_4b": "32",
        "gdn_layers_4b": str(gdn_agg["count"]),
        "attn_layers_4b": str(attn_agg["count"]),
        "dim_4b": "2,560",
        "dim_ohat_4b": "4,096",
        "wall_min_4b": f1(b4["wall_sec"] / 60.0),
        "peak_vram_gb_4b": f2(b4["max_vram_bytes"] / (1024 ** 3)),
        "gdn_write_r2_mean": f3(gdn_agg["write_r2_mean"]),
        "gdn_write_r2_median": f3(gdn_agg["write_r2_median"]),
        "gdn_write_r2_max": f3(gdn_agg["write_r2_max"]),
        "gdn_kl_median": f"{gdn_agg['kl_circuit_median']:.4f}",
        "attn_op_explained": pct1(attn_agg["op_explained_mean"]),
        "attn_kl_median": f"{attn_agg['kl_circuit_median']:.4f}",
        "all_kl_median": f"{all_agg['kl_circuit_median']:.4f}",
        "gdn_read_conc": pct1(gdn_agg["read_conc_mean"]),
        "gdn_write_conc": pct1(gdn_agg["write_conc_mean"]),
        "attn_read_conc": pct1(attn_agg["read_conc_mean"]),
        "attn_write_conc": pct1(attn_agg["write_conc_mean"]),
        "all_mean_rank": f2(all_agg["mean_rank"]),
        "dead_chart_pct": "0.0%",
        "iso_real": str(all_agg["iso_real"]),
        "iso_hetero": str(all_agg["iso_hetero"]),
        "iso_hetero_pct": pct1(all_agg["iso_hetero"] / all_agg["iso_real"]),
        "iso_shuf": str(all_agg["iso_shuf"]),
        "iso_snr": f"{all_agg['iso_real'] / all_agg['iso_shuf']:.2f}×",
        "routes_real": f"{all_agg['routes_real']:,}",
        "routes_shuf": str(all_agg["routes_shuf"]),
        "routes_snr": f"{all_agg['routes_real'] / all_agg['routes_shuf']:.2f}×",
        "l9_months_r2": f3(b4["layers"]["9"]["circular_and_causal"]["months_Z12"]["nested_loo_in_r2"]),
        "l23_top4_share": pct1(b4["layers"]["23"]["circular_and_causal"]["months_Z12"]["mean_top4_causal_share"]),
        "l23_gh_share": pct1(b4["layers"]["23"]["circular_and_causal"]["months_Z12"]["mean_g_to_h_chart_mediated_share"]),
        "l26_delta_r2": f3(b4["layers"]["26"]["circular_and_causal"]["months_Z12"]["nested_loo_delta_r2"]),
        "l17_write_r2": f3(b4["layers"]["17"]["holdout"]["chart_sparse_write_r2_exact_replay"]),
        "l01_iso_real": str(b4["layers"]["1"]["transport"]["real_pile"]["n_domain_partial_isometries"]),
        "l28_30_iso_real": str(sum(b4["layers"][str(i)]["transport"]["real_pile"]["n_domain_partial_isometries"] for i in (28, 29, 30))),
        "l28_30_iso_shuf": str(sum(b4["layers"][str(i)]["transport"]["source_shuffled_null"]["n_domain_partial_isometries"] for i in (28, 29, 30))),
        "gdn_288_heads": str(gdn_phys["n_total_heads"]),
        "gdn_18_layers": str(gdn_phys["n_gdn_layers"]),
        "gdn_hl_p50": f1(q_hl[2]),
        "gdn_hl_p90": f1(q_hl[4]),
    }
    return arch, atlas4b, m_b4


def build_linecount(lc: dict, h2h: dict) -> tuple[dict, dict]:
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
        counts_gate = [int(k) for k in l21_trig["gate_by_width_and_count"][wk]]
        counts_margin = [int(k) for k in lc["model_newline_margin_curves_by_width"][wk]]
        by_width[w] = {
            "crossing": round(lc["crossing_minus2_chars_by_width"][wk], 1),
            "gate_counts": counts_gate,
            "l12_trig": [round(l12_trig["gate_by_width_and_count"][wk][str(c)], 3) for c in counts_gate],
            "l12_supp": [round(l12_supp["gate_by_width_and_count"][wk][str(c)], 3) for c in counts_gate],
            "l21_trig": [round(l21_trig["gate_by_width_and_count"][wk][str(c)], 3) for c in counts_gate],
            "l21_aux": [round(l21_aux["gate_by_width_and_count"][wk][str(c)], 3) for c in counts_gate],
            "l21_supp": [round(l21_supp["gate_by_width_and_count"][wk][str(c)], 3) for c in counts_gate],
            "margin_counts": counts_margin,
            "margin": [round(lc["model_newline_margin_curves_by_width"][wk][str(c)], 2) for c in counts_margin],
        }

    steer_counts = [int(k) for k in steer["curves"]["clean_W100"].keys()]
    delta_2x = steer["margin_at_c44_chart_edit_2x"] - steer["margin_at_c44_clean_w100"]
    ratio_runner = c3731["r2_c_minus_W_oof"] / c1754["r2_c_minus_W_oof"]

    data_lc = {
        "widths": widths,
        "by_width": by_width,
        "steering": {
            "counts": steer_counts,
            "clean_w100": [round(steer["curves"]["clean_W100"][str(c)], 2) for c in steer_counts],
            "edit_1x": [round(steer["curves"]["edit_chart_W40_1x"][str(c)], 2) for c in steer_counts],
            "edit_2x": [round(steer["curves"]["edit_chart_W40_2x"][str(c)], 2) for c in steer_counts],
            "random_2x": [round(steer["curves"]["random_6d_2x"][str(c)], 2) for c in steer_counts],
            "c44_delta_2x": sf2(delta_2x),
        },
        "disentangle_rows": [
            {
                "unit_en": "L9 full residual (1,024-D ceiling)",
                "unit_ko": "9층 잔차 전체 (1,024차원 상한)",
                "r2_c": f3(s9["raw_1024d_ceiling"]["r2_c_w100_oof"]),
                "r2_w": f3(s9["raw_1024d_ceiling"]["r2_W_confound_free_oof"]),
                "r2_cmw": f3(s9["raw_1024d_ceiling"]["r2_c_minus_W_oof"]),
                "cos_cw": "—",
            },
            {
                "unit_en": "L9 SASA fast chart #930 (6-D)",
                "unit_ko": "9층 SASA 빠른 차트 #930 (6차원)",
                "r2_c": f3(c930["r2_c_w100_oof"]),
                "r2_w": f3(c930["r2_W_confound_free_oof"]),
                "r2_cmw": f3(c930["r2_c_minus_W_oof"]),
                "cos_cw": f3(c930["cos_grad_c_vs_grad_W_in_6d"]),
            },
            {
                "unit_en": "L9 runner-up chart #2555 (6-D)",
                "unit_ko": "9층 차순위 차트 #2555 (6차원)",
                "r2_c": f3(c2555["r2_c_w100_oof"]),
                "r2_w": f3(c2555["r2_W_confound_free_oof"]),
                "r2_cmw": f3(c2555["r2_c_minus_W_oof"]),
                "cos_cw": f3(c2555["cos_grad_c_vs_grad_W_in_6d"]),
            },
            {
                "unit_en": "L12 full residual (1,024-D ceiling)",
                "unit_ko": "12층 잔차 전체 (1,024차원 상한)",
                "r2_c": f3(s12["raw_1024d_ceiling"]["r2_c_w100_oof"]),
                "r2_w": f3(s12["raw_1024d_ceiling"]["r2_W_confound_free_oof"]),
                "r2_cmw": f3(s12["raw_1024d_ceiling"]["r2_c_minus_W_oof"]),
                "cos_cw": "—",
            },
            {
                "unit_en": "L12 SASA fast chart #3731 (6-D)",
                "unit_ko": "12층 SASA 빠른 차트 #3731 (6차원)",
                "r2_c": f3(c3731["r2_c_w100_oof"]),
                "r2_w": f3(c3731["r2_W_confound_free_oof"]),
                "r2_cmw": f3(c3731["r2_c_minus_W_oof"]),
                "cos_cw": f3(c3731["cos_grad_c_vs_grad_W_in_6d"]),
            },
            {
                "unit_en": "L12 runner-up chart #1754 (6-D)",
                "unit_ko": "12층 차순위 차트 #1754 (6차원)",
                "r2_c": f3(c1754["r2_c_w100_oof"]),
                "r2_w": f3(c1754["r2_W_confound_free_oof"]),
                "r2_cmw": f3(c1754["r2_c_minus_W_oof"]),
                "cos_cw": f3(c1754["cos_grad_c_vs_grad_W_in_6d"]),
            },
        ],
    }

    m_lc = {
        "lc_docs_eval": str(lc["corpus_summary"]["n_oof_eval_docs"]),
        "lc_l8_op": str(l8_op["op_id"]),
        "lc_l8_first": f3(l8_op["pi_line_first"]),
        "lc_l8_mid": f3(l8_op["pi_mid_line"]),
        "lc_l9_chart": str(c930["chart_id"]),
        "lc_l9_r2_c": f3(c930["r2_c_w100_oof"]),
        "lc_l9_ceil_c": f3(s9["raw_1024d_ceiling"]["r2_c_w100_oof"]),
        "lc_l9_r2_w": f3(c930["r2_W_confound_free_oof"]),
        "lc_l9_molt_share": f3(c60["s5_full_molt_share_of_sublayer"]),
        "lc_l9_sparse_share": f3(c60["s5_all_sparse_share_of_sublayer"]),
        "lc_l9_top4_share": f3(c60["topk_pure_sparse_share_of_sublayer"]["top4_rank24"]),
        "lc_l12_chart": str(c3731["chart_id"]),
        "lc_l12_r2_cmw": f3(c3731["r2_c_minus_W_oof"]),
        "lc_l12_ceil_cmw": f3(s12["raw_1024d_ceiling"]["r2_c_minus_W_oof"]),
        "lc_l12_cos_cw": f3(c3731["cos_grad_c_vs_grad_W_in_6d"]),
        "lc_l12_runner_chart": str(c1754["chart_id"]),
        "lc_l12_runner_r2": f3(c1754["r2_c_minus_W_oof"]),
        "lc_l12_ratio": f"{ratio_runner:.1f}×",
        "lc_l12_op_trig": str(l12_trig["op_id"]),
        "lc_l12_op_supp": str(l12_supp["op_id"]),
        "lc_l21_op_trig": str(l21_trig["op_id"]),
        "lc_l21_op_aux": str(l21_aux["op_id"]),
        "lc_l21_op_supp": str(l21_supp["op_id"]),
        "lc_cross_40": f1(lc["crossing_minus2_chars_by_width"]["W40"]),
        "lc_cross_60": f1(lc["crossing_minus2_chars_by_width"]["W60"]),
        "lc_cross_80": f1(lc["crossing_minus2_chars_by_width"]["W80"]),
        "lc_cross_100": f1(lc["crossing_minus2_chars_by_width"]["W100"]),
        "lc_l21_w40_c34": f3(l21_trig["gate_by_width_and_count"]["W40"]["34"]),
        "lc_l21_w60_c50": f3(l21_trig["gate_by_width_and_count"]["W60"]["50"]),
        "lc_l21_w80_c74": f3(l21_trig["gate_by_width_and_count"]["W80"]["74"]),
        "lc_l21_w100_c90": f3(l21_trig["gate_by_width_and_count"]["W100"]["90"]),
        "lc_edit_norm": f3(steer["edit_norm"]),
        "lc_c44_clean": f2(steer["margin_at_c44_clean_w100"]),
        "lc_c44_1x": f2(steer["margin_at_c44_chart_edit_1x"]),
        "lc_c44_2x": f2(steer["margin_at_c44_chart_edit_2x"]),
        "lc_c44_rand_2x": f2(steer["margin_at_c44_random_control_2x"]),
        "lc_c44_delta_2x": sf2(delta_2x),
    }
    return data_lc, m_lc


def build_polymorphic(pz: dict, cc: dict, ms: dict, ca: dict, t4: dict, p2: dict, z7f: dict, orda: dict, cvf08: dict) -> tuple[dict, dict]:
    fm = pz["families"]["months_Z12"]
    fw = pz["families"]["weekdays_Z7"]
    t4m = t4["months_Z12"]
    t4w = t4["weekdays_Z7"]

    ko_months = ["1월", "2월", "3월", "4월", "5월", "6월", "7월", "8월", "9월", "10월", "11월", "12월"]
    ko_weekdays = ["월", "화", "수", "목", "금", "토", "일"]

    doses = ["-4.0x", "-3.0x", "-2.0x", "-1.0x", "+0.0x", "+1.0x", "+2.0x", "+3.0x", "+4.0x", "+6.0x"]
    dose_nums = [-4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 6.0]

    def so2_align(target_pts: list[list[float]], src_pts: list[list[float]]) -> tuple[float, float]:
        c_sum = sum(b[0] * a[0] + b[1] * a[1] for a, b in zip(target_pts, src_pts))
        s_sum = sum(b[0] * a[1] - b[1] * a[0] for a, b in zip(target_pts, src_pts))
        phi = math.atan2(s_sum, c_sum)
        return math.cos(phi), math.sin(phi)

    def rot2d(pts: list[list[float]], c: float, s: float, scale: float = 1.0) -> list[list[float]]:
        return [[round((p[0] * c - p[1] * s) * scale, 4), round((p[0] * s + p[1] * c) * scale, 4)] for p in pts]

    def rms2d(pts: list[list[float]]) -> float:
        return math.sqrt(sum(p[0] * p[0] + p[1] * p[1] for p in pts) / max(1, len(pts)))

    def domain_entry(key: str, fam: dict, coords: dict, t4d: dict, ko_labels: list[str], step_deg: float) -> dict:
        sw = ms["experiment_1_multistep_steering"][key]["scalar_multiplier_sweep_on_minus_prompt"]
        # Op 414 share in p2m and Op 1368 share in m2p
        op414_sh = next(x["indiv_share"] for x in t4d["directions"]["p2m"]["individual_eval"] if x["op_id"] == 414)
        op1368_sh = next(x["indiv_share"] for x in t4d["directions"]["m2p"]["individual_eval"] if x["op_id"] == 1368)
        card414 = next(x for x in t4d["operator_cards"] if x["op_id"] == 414)
        card1368 = next(x for x in t4d["operator_cards"] if x["op_id"] == 1368)

        pca_norm = coords["pca_norm_2d"]
        m0_raw = coords["m0_ring_2d"]
        rms_m0 = rms2d(m0_raw)
        c_phi, s_phi = so2_align(pca_norm, m0_raw)
        quotient_2d = rot2d(m0_raw, c_phi, s_phi, 1.0 / rms_m0)
        rot_dose = float(coords["rot_dose"])
        # Note: coords["rot_plus_2d"] = m0_raw + w414_vec_2d (where w414_vec_2d already includes rot_dose)
        step_plus_2d = rot2d(coords["w414_vec_2d"], c_phi, s_phi, 1.0 / rms_m0)
        step_minus_2d = rot2d(coords["w1368_vec_2d"], c_phi, s_phi, 1.0 / rms_m0)
        rp_raw = coords["rot_plus_2d"]
        rm_raw = coords["rot_minus_2d"]
        rot_plus_2d = rot2d(rp_raw, c_phi, s_phi, 1.0 / rms2d(rp_raw))
        rot_minus_2d = rot2d(rm_raw, c_phi, s_phi, 1.0 / rms2d(rm_raw))

        harm_raw = coords["harmonic_sv34_2d"]
        rms_harm = rms2d(harm_raw)
        harmonic_2d = [[round(p[0] / rms_harm, 4), round(p[1] / rms_harm, 4)] for p in harm_raw]

        return {
            "n": len(coords["vals"]),
            "step_deg": round(step_deg, 1),
            "g0": coords["g0"],
            "h0": coords["h0"],
            "h1": coords["h1"],
            "plane_share": f3(t4d["g0_2d_plane_energy_share"]),
            "k1_pca": pct1(coords["fourier_pca"]["k1"]),
            "k1_quotient": pct1(coords["fourier_sv12"]["k1"]),
            "k2_harmonic": pct1(coords["fourier_sv34"]["k2"]),
            "k23_harmonic": pct1(coords["fourier_sv34"]["k2"] + coords["fourier_sv34"]["k3"]),
            "cos_m0": f3(fam["cos_W414_vs_M0_orthogonality"]),
            "atan_deg": f"{fam['implied_arctan_deg_414_over_M0']:.1f}°",
            "swap_deg": f"{fam['logit_phase_minus_with_ONLY_414_1368_swapped_to_plus']['mean_shift_deg']:+.1f}°",
            "swap_acc": pct1(fam["logit_phase_minus_with_ONLY_414_1368_swapped_to_plus"]["top1_acc_plus1"]),
            "pi414_plus": f3(card414["pi_plus"]),
            "pi1368_minus": f3(card1368["pi_minus"]),
            "share_414": f3(op414_sh),
            "share_1368": f3(op1368_sh),
            "labels_en": coords["short"],
            "labels_ko": ko_labels,
            "in_2d": [[round(p[0], 4), round(p[1], 4)] for p in coords["in_2d"]],
            "pca_2d": [[round(p[0], 4), round(p[1], 4)] for p in pca_norm],
            "quotient_2d": quotient_2d,
            "harmonic_2d": harmonic_2d,
            "step_plus_2d": step_plus_2d,
            "step_minus_2d": step_minus_2d,
            "rot_plus_2d": rot_plus_2d,
            "rot_minus_2d": rot_minus_2d,
            "rot_dose": rot_dose,
            "w414_2d": [[round(p[0], 4), round(p[1], 4)] for p in coords["op_writes_2d"]["414"]],
            "w1368_2d": [[round(p[0], 4), round(p[1], 4)] for p in coords["op_writes_2d"]["1368"]],
            "doses": dose_nums,
            "dose_labels": [d.replace(".0", "") for d in doses],
            "phase_deg": [round(sw[d]["mean_phase_deg"], 1) for d in doses],
            "acc_plus1": [round(100.0 * sw[d]["step_hit_rates"].get("+1", sw[d]["step_hit_rates"].get("1", 0.0)), 1) for d in doses],
            "acc_minus1": [round(100.0 * sw[d]["step_hit_rates"].get("-1", 0.0), 1) for d in doses],
        }

    months_d = domain_entry("months_Z12", fm, cc["months_Z12"], t4m, ko_months, 30.0)
    weekdays_d = domain_entry("weekdays_Z7", fw, cc["weekdays_Z7"], t4w, ko_weekdays, 360.0 / 7.0)

    cl_seas = ca["clamped_unseen_domains"]["seasons_Z4"]
    cl_ord = ca["clamped_unseen_domains"]["ordinal_words_7"]
    cl_num = ca["clamped_unseen_domains"]["number_words_9"]
    cl_dig = ca["clamped_unseen_domains"]["digits_9"]
    exp2a_num = ms["experiment_2a_unseen_natural_domains_polymorphism"]["number_words_9"]
    ngons = ca["synthetic_ngon_2p5x"]
    ngon_swings = [ngons[k]["total_swing_deg"] for k in ("Z5", "Z8", "Z10", "Z16")]

    transfer_rows = [
        {
            "domain_en": "Months (12-cycle, 30.0° step)",
            "domain_ko": "달 이름 (12원소 순환, 30.0° 간격)",
            "intervention_en": "2-op swap (414 ↔ 1368) on −1 prompt",
            "intervention_ko": "이전 원소 프롬프트에서 연산자 2개(414 ↔ 1368) 교체",
            "base_acc": pct1(fm["logit_phase_full_minus"]["top1_acc_plus1"]),
            "steered_acc": months_d["swap_acc"],
            "effect": months_d["swap_deg"],
        },
        {
            "domain_en": "Weekdays (7-cycle, 51.4° step)",
            "domain_ko": "요일 (7원소 순환, 51.4° 간격)",
            "intervention_en": "2-op swap (414 ↔ 1368) on −1 prompt",
            "intervention_ko": "이전 원소 프롬프트에서 연산자 2개(414 ↔ 1368) 교체",
            "base_acc": pct1(fw["logit_phase_full_minus"]["top1_acc_plus1"]),
            "steered_acc": weekdays_d["swap_acc"],
            "effect": weekdays_d["swap_deg"],
        },
        {
            "domain_en": "Seasons (4-cycle, zero-shot)",
            "domain_ko": "계절 (4원소 순환, 미학습 제로샷)",
            "intervention_en": "Clamp Op 414 (+3×)",
            "intervention_ko": "연산자 414 고정 (+3×)",
            "base_acc": pct1(cl_seas["orig_acc_plus1"]),
            "steered_acc": pct1(cl_seas["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
            "effect": f"{cl_seas['clamped_op414_steering']['gain_3.0x']['logit_margin_shift']:+.2f} logits",
        },
        {
            "domain_en": "Ordinal words (second → seventh, zero-shot)",
            "domain_ko": "서수 단어 (second → seventh, 제로샷)",
            "intervention_en": "Clamp Op 414 (+3×)",
            "intervention_ko": "연산자 414 고정 (+3×)",
            "base_acc": pct1(cl_ord["orig_acc_plus1"]),
            "steered_acc": pct1(cl_ord["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
            "effect": f"{cl_ord['clamped_op414_steering']['gain_3.0x']['logit_margin_shift']:+.2f} logits",
        },
        {
            "domain_en": "Number words (two → eight, zero-shot)",
            "domain_ko": "기수 단어 (two → eight, 제로샷)",
            "intervention_en": "Clamp Op 414 (+3×)",
            "intervention_ko": "연산자 414 고정 (+3×)",
            "base_acc": pct1(cl_num["orig_acc_plus1"]),
            "steered_acc": pct1(cl_num["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
            "effect": f"{cl_num['clamped_op414_steering']['gain_3.0x']['logit_margin_shift']:+.2f} logits",
        },
        {
            "domain_en": "Domain-chart swap: Wednesday + #3933 (0° P12 edit)",
            "domain_ko": "도메인 차트 단독 치환: Wednesday + #3933 (P12 각도 불변)",
            "intervention_en": "Swap #1272 → #3933 orthogonal to P12",
            "intervention_ko": "P12에 직교하는 도메인 부분공간만 #1272 → #3933 치환",
            "base_acc": "Thursday #1",
            "steered_acc": "April Top-3",
            "effect": f"{orda['causal_domain_chart_swap_test'][1]['domain_swapped_month_minus_weekday_logit'] - orda['causal_domain_chart_swap_test'][1]['clean_month_minus_weekday_logit']:+.2f} logits",
        },
        {
            "domain_en": "Blind RowScope-VF #0 (5 ordinal shards, 2-D / 1,024-D)",
            "domain_ko": "블라인드 RowScope-VF #0 (5개 서수 파편 합 타입, 2차원)",
            "intervention_en": "2-D input state rotation (Months / Weekdays)",
            "intervention_ko": "2차원 입력 가상 필드 회전 (12개월 / 7요일)",
            "base_acc": "0 inv. (95.1% / 99.2%)",
            "steered_acc": f"{cvf08['L19_VF0_2D_Hollow_Ring_Rotor']['months_Z12']['selectivity_vs_random_x']:.1f}× / {cvf08['L19_VF0_2D_Hollow_Ring_Rotor']['weekdays_Z7']['selectivity_vs_random_x']:.1f}× rand",
            "effect": f"+{cvf08['L19_VF0_2D_Hollow_Ring_Rotor']['months_Z12']['causal_2d_vf0_logit_shift_nats']:.2f} / +{cvf08['L19_VF0_2D_Hollow_Ring_Rotor']['weekdays_Z7']['causal_2d_vf0_logit_shift_nats']:.2f} nats",
        },
        {
            "domain_en": "Synthetic N-gons (N = 5, 8, 10, 16)",
            "domain_ko": "합성 정N각형 고리 (N = 5, 8, 10, 16)",
            "intervention_en": "Op 414 vs. Op 1368 swing (2.5×)",
            "intervention_ko": "연산자 414 대 1368 위상 진폭 (2.5×)",
            "base_acc": "—",
            "steered_acc": "—",
            "effect": f"{min(ngon_swings):.1f}°–{max(ngon_swings):.1f}°",
        },
    ]

    # Exact Top-12 sparse decomposition into Domain Chart (#3933 / #1272) vs Shared Abstract Ordinal Shards (#1264, #2454, #2487, #1628)
    decomp_months = orda["domain_vs_ordinal_decomposition"]["months_Z12"]
    decomp_weekdays = orda["domain_vs_ordinal_decomposition"]["weekdays_Z7"]
    months_d["decomp_p12"] = decomp_months
    weekdays_d["decomp_p12"] = decomp_weekdays

    b2_poly = p2["benchmarks"]["benchmark_p2_2_polymorphic_trait_and_sum_type_unification"]
    w_trait_k1 = b2_poly["weekdays_Z7"]["unsupervised_trait0_fundamental_2d_on_s5_codes"]["fourier"]["k1"]
    m_trait_k1 = b2_poly["months_Z12"]["unsupervised_trait0_fundamental_2d_on_s5_codes"]["fourier"]["k1"]

    swaps = orda["causal_domain_chart_swap_test"]
    wed_swap_gain = swaps[1]["domain_swapped_month_minus_weekday_logit"] - swaps[1]["clean_month_minus_weekday_logit"]
    thu_swap_gain = swaps[2]["domain_swapped_month_minus_weekday_logit"] - swaps[2]["clean_month_minus_weekday_logit"]
    fri_swap_gain = swaps[3]["domain_swapped_month_minus_weekday_logit"] - swaps[3]["clean_month_minus_weekday_logit"]

    ord_anat = orda["ordinal_6d_internal_anatomy"]
    ray_shares = [ord_anat[cid]["dim0_on_off_ray_energy_share"] for cid in ("3687", "1264", "2454")]
    sign_cons = [ord_anat[cid]["dim0_sign_consistency"] for cid in ("3687", "1264", "2454")]

    z7_route_map = {int(r["chart_id"]): r for r in z7f["template_chart_routing"]["weekdays_Z7"]}
    vf0_m = cvf08["L19_VF0_2D_Hollow_Ring_Rotor"]["months_Z12"]
    vf0_w = cvf08["L19_VF0_2D_Hollow_Ring_Rotor"]["weekdays_Z7"]

    data_poly = {
        "domains": {
            "months": months_d,
            "weekdays": weekdays_d,
        },
        "transfer_rows": transfer_rows,
    }

    m_poly = {
        "poly_layer_08b": "19",
        "poly_op_next": "414",
        "poly_op_prev": "1368",
        "poly_months_g0": str(months_d["g0"]),
        "poly_months_h0": str(months_d["h0"]),
        "poly_months_h1": str(months_d["h1"]),
        "poly_months_plane": months_d["plane_share"],
        "poly_weekdays_g0": str(weekdays_d["g0"]),
        "poly_weekdays_dom": "1272",
        "poly_weekdays_dom_fires": z7_route_map[1272]["fires_out_of_4N"],
        "poly_weekdays_s_fires": z7_route_map[1911]["fires_out_of_4N"],
        "poly_weekdays_dom_k1": "89.7%",
        "poly_ord2454_lift": f"{z7_route_map[2454]['grassmann_p12_containment_x_rand']:.1f}×",
        "poly_weekdays_trait_k1": pct1(w_trait_k1),
        "poly_months_trait_k1": pct1(m_trait_k1),
        "poly_ord_ray_min": pct1(min(ray_shares)),
        "poly_ord_ray_max": pct1(max(ray_shares)),
        "poly_ord_sign_min": pct1(min(sign_cons)),
        "poly_ord_sign_max": pct1(max(sign_cons)),
        "poly_dom_p12_min": f"{min(x['p12_norm_domain'] for x in decomp_weekdays):.2f}",
        "poly_dom_p12_max": f"{max(x['p12_norm_domain'] for x in decomp_months):.2f}",
        "poly_ord_p12_min": f"{min(x['p12_norm_ordinal'] for x in decomp_weekdays):.2f}",
        "poly_ord_p12_max": f"{max(x['p12_norm_ordinal'] for x in decomp_months):.2f}",
        "poly_swap_wed_apr": sf2(wed_swap_gain),
        "poly_swap_thu_may": sf2(thu_swap_gain),
        "poly_swap_fri_jun": sf2(fri_swap_gain),
        "poly_vf0_months_k1": pct1(vf0_m["k1_fourier_share_in_blind_VF0"]),
        "poly_vf0_weekdays_k1": pct1(vf0_w["k1_fourier_share_in_blind_VF0"]),
        "poly_vf0_months_sel": f"{vf0_m['selectivity_vs_random_x']:.1f}×",
        "poly_vf0_weekdays_sel": f"{vf0_w['selectivity_vs_random_x']:.1f}×",
        "poly_vf0_months_nats": sf2(vf0_m["causal_2d_vf0_logit_shift_nats"]),
        "poly_vf0_weekdays_nats": sf2(vf0_w["causal_2d_vf0_logit_shift_nats"]),
        "poly_weekdays_h0": str(weekdays_d["h0"]),
        "poly_weekdays_h1": str(weekdays_d["h1"]),
        "poly_weekdays_plane": weekdays_d["plane_share"],
        "poly_months_step": "30.0°",
        "poly_weekdays_step": "51.4°",
        "poly_months_share_414": months_d["share_414"],
        "poly_weekdays_share_414": weekdays_d["share_414"],
        "poly_months_share_1368": months_d["share_1368"],
        "poly_weekdays_share_1368": weekdays_d["share_1368"],
        "poly_months_swap_deg": months_d["swap_deg"],
        "poly_months_swap_acc": months_d["swap_acc"],
        "poly_weekdays_swap_deg": weekdays_d["swap_deg"],
        "poly_weekdays_swap_acc": weekdays_d["swap_acc"],
        "poly_months_cos_m0": months_d["cos_m0"],
        "poly_weekdays_cos_m0": weekdays_d["cos_m0"],
        "poly_months_atan": months_d["atan_deg"],
        "poly_weekdays_atan": weekdays_d["atan_deg"],
        "poly_months_deg_m4": f"{months_d['phase_deg'][0]:+.1f}°",
        "poly_months_deg_p6": f"{months_d['phase_deg'][-1]:+.1f}°",
        "poly_weekdays_deg_m4": f"{weekdays_d['phase_deg'][0]:+.1f}°",
        "poly_weekdays_deg_p6": f"{weekdays_d['phase_deg'][-1]:+.1f}°",
        "poly_quotient_rank2": "97.9%",
        "poly_months_k1_quot": months_d["k1_quotient"],
        "poly_weekdays_k1_pca": weekdays_d["k1_pca"],
        "poly_weekdays_k1_quot": weekdays_d["k1_quotient"],
        "poly_weekdays_k2_harm": weekdays_d["k2_harmonic"],
        "poly_months_k23_harm": months_d["k23_harmonic"],
        "poly_seasons_base": pct1(cl_seas["orig_acc_plus1"]),
        "poly_seasons_steered": pct1(cl_seas["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
        "poly_seasons_shift": sf2(cl_seas["clamped_op414_steering"]["gain_3.0x"]["logit_margin_shift"]),
        "poly_ord_base": pct1(cl_ord["orig_acc_plus1"]),
        "poly_ord_steered": pct1(cl_ord["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
        "poly_ord_shift": sf2(cl_ord["clamped_op414_steering"]["gain_3.0x"]["logit_margin_shift"]),
        "poly_num_base": pct1(cl_num["orig_acc_plus1"]),
        "poly_num_steered": pct1(cl_num["clamped_op414_steering"]["gain_3.0x"]["acc_plus1"]),
        "poly_num_shift": sf2(cl_num["clamped_op414_steering"]["gain_3.0x"]["logit_margin_shift"]),
        "poly_num_2op_share": pct1(exp2a_num["only_2ops_causal_share"]),
        "poly_ngon_low": f"{min(ngon_swings):.1f}°",
        "poly_ngon_high": f"{max(ngon_swings):.1f}°",
    }
    return data_poly, m_poly


def build_contextual(prereg: dict, dossiers: dict[str, dict], sr: dict, mt: dict, p2: dict) -> tuple[dict, dict]:
    # 16 preregistered blind units with exact dossier rank & run_len + verified causal KL ratio over 4 norm-matched random controls
    unit_meta = {
        "U01": ("slow_chart", 2.01, "strong", "Experiential vs. advisory register manifold", "경험적 서사 대 독자 조언 레지스터 다양체", "L0–L2 GDN (98.6%) → L3 MOLT #173 / #518", "0~2층 GDN (98.6%) → 3층 MOLT #173 / #518"),
        "U02": ("slow_chart", 2.76, "strong", "Symbolic algebra problem-solving manifold", "기호 대수·연립방정식 문제풀이 다양체", "L0–L8 GDN (102.0%) → L9 MOLT #1413", "0~8층 GDN (102.0%) → 9층 MOLT #1413"),
        "U03": ("slow_chart", 4.83, "strong", "Multilingual statutory & RFC section tracker", "다국어 법령·표준 조항 번호 추적 광선", "L0–L12 GDN (86.2%) → L16 MLP #49 & L21 GDN", "0~12층 GDN (86.2%) → 16층 MLP #49 · 21층 GDN"),
        "U04": ("slow_chart", 4.78, "strong", "4-axis biological & material transformation manifold", "4축 생체 병리·발효·재료 상태변환 다양체", "GDN (70.4%) + L15 Attn → L16 MOLT #1034 loop", "GDN (70.4%) + 15층 Attn → 16층 MOLT #1034 루프"),
        "U05": ("fast_chart", 4.29, "selective", "Physical modifier & contact-idiom shard space", "물질 수식어·접촉 관용구 직교 샤드 공간", "L0 GDN + L2 MLP → residual skip readout", "0층 GDN + 2층 MLP → 잔차 직접 판독"),
        "U06": ("fast_chart", 7.10, "strong", "4-D syntactic relator hub ('as if' vs. 'see if', 63.6°)", "4차원 구문 접속 허브 ('as if' 대 'see if' 63.6° 회전)", "L1–L7 → L8 MOLT #1093 vs. #384 branch", "1~7층 → 8층 MOLT #1093 대 #384 선택 분기"),
        "U07": ("fast_chart", 1.18, "null", "ISO date & citation subfield boundary plane", "날짜·인용 코드 서브필드 구분자 경계 평면", "L11 Attn (42.2%) → redundant late Attn reread", "11층 Attn (42.2%) → 후기 어텐션 중복 재판독 (약효과)"),
        "U08": ("fast_chart", 5.80, "strong", "Orthogonal 2-ray reflexive & subject-predicate pivot", "직교 2-광선 재귀 형태소·주어-술어 경계 피벗", "L16–L22 MLP → L23 MLP & direct unembed", "16~22층 MLP → 23층 MLP 및 언임베딩 직결"),
        "U09": ("slow_op", 1.61, "selective", "Structured UUID & docket phase operator", "구조화 UUID·사건번호 위상 연산자 (공변량 해명)", "Fast gate + L9 GDN H0/H12 amplitude → #2413/#3080", "빠른 게이트 + 9층 GDN 장기 헤드 증폭 → #2413/#3080"),
        "U10": ("slow_op", 9.05, "strong", "Slow-gated 3-mode mathematical & LaTeX router", "느린 대역 게이팅 3-모드 수리·다항식·LaTeX 라우터", "Slow #246/#487 (66.8% gate) → #1720 / #3669 / #2186", "느린 차트 #246/#487 (게이트 66.8%) → 3개 빠른 차트 분기"),
        "U11": ("slow_op", 1.76, "strong", "4-mode diplomacy, bond-market & legislative router", "4-모드 외교·채권시장·입법 다의어 선형 라우터", "Slow #239 (98–106% gate) → #2240 / #3010 / #3905 / #2653", "느린 차트 #239 (게이트 98~106%) → 4개 빠른 차트 1:1 분기"),
        "U12": ("slow_op", 1.53, "strong", "5-mode geopolitical & historical regime router", "5-모드 지정학·고대사·행정수반 선형 라우터", "Slow #247 (75× rand gate) → 5 fast delta charts", "느린 차트 #247 (무작위 75배 게이트) → 5개 빠른 차트 분기"),
        "U13": ("fast_op", 2.18, "selective", "2-D geopolitical compound-entity completion operator", "2차원 지정학·안보 복합명사 경계 완결 연산자", "L3 cross-token Attn (cos +0.985) → delta #2455", "3층 교차 어텐션 보강 (코사인 +0.985) → 변화량 #2455"),
        "U14": ("fast_op", 0.87, "null", "4-D discourse antecedent recall micro-operator", "4차원 담화 선행사 회상 미세 연산자", "L9 GDN H2/H7 recall → 2.5% micro-norm write", "9층 GDN 장기 헤드 회상 → 잔차 2.5% 미세 쓰기 (무효)"),
        "U15": ("fast_op", 3.15, "strong", "5-D focus-scoping predicate & echo-suppression op", "5차원 초점 지향 술어·전치사 지배·메아리 소거 연산자", "Fast #3354 → forward prep + negative self-echo", "빠른 차트 #3354 → 지배 전치사 전달 및 초점 메아리 소거"),
        "U16": ("fast_op", 6.32, "strong", "2-D multi-script small-cardinal ({1,2,3}) induction op", "2차원 다중 문자계 소기수({1,2,3}) 인덕션 복사 연산자", "L19 Attn H2–H5 → 72.3% into single fast chart #750", "19층 어텐션 H2~H5 → 단일 빠른 차트 #750에 72.3% 집중"),
    }

    units_out = []
    for u in prereg["drawn_16_units"]:
        sid = u["slot_id"]
        doss = dossiers[sid]["unit_header"]
        cat, kl_rat, verd, t_en, t_ko, p_en, p_ko = unit_meta[sid]
        units_out.append({
            "slot": sid,
            "node": u["node_key"],
            "unit_id": u["unit_id"],
            "cat": cat,
            "dim": doss["subspace_dim"],
            "eff_rank": round(doss["effective_active_rank"], 2),
            "run_len": round(u["mean_active_run_len"], 2),
            "kl_ratio": kl_rat,
            "verdict": verd,
            "title_en": t_en,
            "title_ko": t_ko,
            "path_en": p_en,
            "path_ko": p_ko,
        })

    rc = sr["inchart_8d_recoil_l16"]
    stk = sr["stack_automaton_l12_b16_chart333"]
    stk_st = stk["causal_6d_chart333_steering"]
    l12_int = mt["l12_multitimescale_and_recoil"]["pile_interference"]

    data_ctx = {
        "units": units_out,
        "span_vs_last": {
            "slots": ["U01 (L3_attn)", "U02 (L9_gdn)", "U03 (L12_mlp)", "U04 (L16_mlp)"],
            "last_token": [0.4, 0.3, 0.4, -0.2],
            "random_span": [-0.3, -0.4, -0.1, 0.5],
            "span_1x": [8.0, 8.2, 20.8, 16.8],
            "span_2x": [15.6, 23.0, 42.1, 46.7],
        },
        "recoil_l16": {
            "dt": rc["dt_axis"],
            "raw": [round(x, 3) for x in rc["raw_inchart_proj"]],
            "slow": [round(x, 3) for x in rc["slow_inchart_proj"]],
            "fast": [round(x, 3) for x in rc["fast_inchart_proj"]],
            "rst_slow": [round(x, 3) for x in rc["rst_slow_inchart_proj"]],
            "rst_fast": [round(x, 3) for x in rc["rst_fast_inchart_proj"]],
            "cos_sf": [round(x, 3) for x in rc["cos_8d_slow_vs_fast"]],
        },
        "stack_l12": {
            "chart_id": stk["chart_id"],
            "oof_r2": round(stk["oof_r2_aligned_24"], 3),
            "tokens": stk["tokens_example"],
            "depths": [int(d) for d in stk["depths_example"]],
            "loop_2d": [[round(p[0], 3), round(p[1], 3)] for p in stk["mean_2d_hysteresis_loop"]],
            "push_shift": round(stk_st["d0_pushed_to_d2_dose2p5"]["logit_shift"], 2),
            "push_rand": round(stk_st["d0_pushed_to_d2_dose2p5"]["norm_matched_random_shift"], 2),
            "pop_shift": round(stk_st["d2_popped_to_d0_dose2p5"]["logit_shift"], 2),
            "pop_rand": round(stk_st["d2_popped_to_d0_dose2p5"]["norm_matched_random_shift"], 2),
        },
    }

    m_ctx = {
        "ctx_seed": str(prereg["preregistered_seed"]),
        "ctx_screen_tokens": f"{prereg['screening_corpus_tokens']:,}",
        "ctx_sublayers": str(prereg["n_sublayers_screened"]),
        "ctx_n_units": "16",
        "ctx_dead_units": "0",
        "ctx_verified_count": "14",
        "ctx_verified_pct": "87.5%",
        "ctx_null_count": "2",
        "ctx_last_tok_max": "0.4%",
        "ctx_span_2x_min": "15.6%",
        "ctx_span_2x_max": "46.7%",
        "ctx_u10_kl_ratio": "9.05×",
        "ctx_u16_anchor_pct": "72.3%",
        "ctx_recoil_cos_2band": f3(l12_int["Arm_2Band"]["mean_cos_slow_vs_fast_active"]),
        "ctx_recoil_cos_4band": f3(l12_int["Arm_4Band_LTI"]["mean_cos_slow_vs_fast_active"]),
        "ctx_stack_chart": str(stk["chart_id"]),
        "ctx_stack_r2": f3(stk["oof_r2_aligned_24"]),
        "ctx_stack_push": sf2(stk_st["d0_pushed_to_d2_dose2p5"]["logit_shift"]),
        "ctx_stack_pop": sf2(stk_st["d2_popped_to_d0_dose2p5"]["logit_shift"]),
        "ctx_b16_152_toks": "4,982",
        "ctx_b16_1d_pop": sf2(p2["benchmarks"]["benchmark_p2_5_causal_field_selective_interventions"]["l12_b16_333_stack_d0_to_d2_close_paren_shift"]["blind_1d_field0_axis0_only_shift"]),
        "ctx_b16_6d_pop": sf2(p2["benchmarks"]["benchmark_p2_5_causal_field_selective_interventions"]["l12_b16_333_stack_d0_to_d2_close_paren_shift"]["full_6d_chart_shift"]),
        "ctx_b16_5d_opp": sf2(p2["benchmarks"]["benchmark_p2_5_causal_field_selective_interventions"]["l12_b16_333_stack_d0_to_d2_close_paren_shift"]["same_chart_5d_complement_axes1_to_5_shift"]),
        "ctx_b16_1d_ratio": pct1(p2["benchmarks"]["benchmark_p2_5_causal_field_selective_interventions"]["l12_b16_333_stack_d0_to_d2_close_paren_shift"]["axis0_1d_share_of_full_6d_causal_shift"]),
        "lc_p2_1d_shift": sf2(p2["benchmarks"]["benchmark_p2_5_causal_field_selective_interventions"]["l12_3731_linewrap_w100_to_w40_newline_shift"]["blind_1d_field0_axis0_only_shift"]),
        "lc_p2_6d_shift": sf2(p2["benchmarks"]["benchmark_p2_5_causal_field_selective_interventions"]["l12_3731_linewrap_w100_to_w40_newline_shift"]["full_6d_chart_shift"]),
        "lc_p2_1d_share": pct1(p2["benchmarks"]["benchmark_p2_5_causal_field_selective_interventions"]["l12_3731_linewrap_w100_to_w40_newline_shift"]["axis0_1d_share_of_full_6d_causal_shift"]),
    }
    return data_ctx, m_ctx


def build_rvf(rvf12: dict, cvf08: dict, orda: dict, b2_32k: dict) -> tuple[dict, dict]:
    ko_titles = {
        "RVF-01": ("다자리 숫자 내부 자릿수 진행 사다리", "L00_mlp (80.8%) 작성 → L01 GDN Op#65 (Head 11, lag=1)"),
        "RVF-02": ("시공간 포함('in'+연도) 대 표면·요일('on') 2단계 중계", "L00 극성 → L01 GDN이 뒤따르는 ' the'로 수송 → Op#1030 (lag=2)"),
        "RVF-03": ("정량·수치 인자 척추(+z) 대 기호·절 개시(-z) 17-연산자 허브", "6개 샤드 · 17개 합의 연산자 4개 길드 분업 → L23 관통"),
        "RVF-04": ("닫힌 정수 구절 경계(+z) 대 열린 소수점·다자리 내부(-z)", "L03_mlp + L02_gdn 작성 → Op#540/#1520 (Head 1, lag=1)"),
        "RVF-05": ("교차 도메인 수평 행 진행 · 줄바꿈 압력 몫공간 축", "Python B4#727 ⊕ 산문 B1#3595 병합 → B1_delta#285 (읽기 31.89×)"),
        "RVF-06": ("객체 핸들 속성(self.attr) 대 중첩 버퍼 장거리 역참조", "L07 Full-Attn Head 2가 중앙값 lag 44~58토큰으로 __init__ 조회"),
        "RVF-07": ("수평 ~72–80열 하드 줄바꿈 리셋-앤-드레인 적분기", "개행 직후 3개 샤드 +z 임펄스 · 우측 감쇠 → 8개 GDN 연산자 합의"),
        "RVF-08": ("동질 다원소(≥3 항목) 열거 다중도 스칼라 (복사 루프 억제)", "L02→L04→L06 GDN 누적(82.9%) → L07 Attn Head 4 (lag 4–6) 판독"),
        "RVF-09": ("다중 시간 척도(B128+B4+B1) 거시 설명 산문 대 메타데이터 축", "4개 샤드 · L16 GDN Head 6 연산자 6개 합의 → B1_delta#3842"),
        "RVF-10": ("3차원 포럼·Q&A 타임스탬프 상태 다양체 (산문·시각·날짜 직교)", "저속 B128#122 반송파 × 5개 고속 문맥 열 (3D가 1D 대비 +49.9%)"),
        "RVF-11": ("3-샤드 구조 경계(\\n) → 내장 숫자 → 산문 어간 사다리", "L16 GDN Head 6 연산자 8개가 슈어 블록 4:4 분극화 → B1_delta#3842"),
        "RVF-12": ("3차원 BPE 다자리 숫자 방출 상태 머신 (' ' → '0'..'9' → 지속)", "z2 공백 호출 → z0 0..9 전수 개방 → z1 다자리 지속 (3D +78.4%)"),
    }
    en_titles = {
        "RVF-01": ("Intra-numeral digit-place progression ladder", "L00_mlp (80.8%) write → L01 GDN Op#65 (Head 11, lag=1)"),
        "RVF-02": ("Spatiotemporal ('in'+year) vs. surface/day ('on') relay", "L00 polarity → L01 GDN transports onto ' the' → Op#1030 (lag=2)"),
        "RVF-03": ("Quantitative argument spine (+z) vs. clause/symbol opener (-z)", "6 shards · 17 consensus GDN operators in 4 guilds → penetrates L23"),
        "RVF-04": ("Closed integer boundary (+z) vs. open decimal interior (-z)", "L03_mlp + L02_gdn write → Op#540/#1520 (Head 1, lag=1)"),
        "RVF-05": ("Cross-domain horizontal line-progress & wrap-pressure axis", "Coalesces Python B4#727 ⊕ prose B1#3595 → B1_delta#285 (31.89× read)"),
        "RVF-06": ("Object-handle attribute (self.attr) long-range lookup", "L07 Full-Attn Head 2 jumps median lag 44–58 tokens to __init__"),
        "RVF-07": ("Horizontal ~72–80 col reset-and-drain line-wrap integrator", "3 post-newline impulse shards + intra-line drain → 8 GDN ops"),
        "RVF-08": ("Homogeneous ≥3-item list multiplicity scalar (anti-loop)", "L02→L04→L06 GDN builds 82.9% → L07 Attn Head 4 reads at lag 4–6"),
        "RVF-09": ("Multi-timescale (B128+B4+B1) expository vs. catalog regime", "4 shards · 6 L16 GDN Head-6 operators → shared target B1_delta#3842"),
        "RVF-10": ("3-D timestamped forum/Q&A manifold (header · HH:MM · date)", "Slow B128#122 carrier × 5 fast columns (3-D beats best 1-D by +49.9%)"),
        "RVF-11": ("3-shard block-opener (\\n) → numeral → running-prose ladder", "8 L16 GDN Head-6 ops polarized 4:4 across Schur blocks → B1_delta#3842"),
        "RVF-12": ("3-D BPE multi-digit emission state machine (' ' → '0'..'9')", "z2 space trigger → z0 opens all '0'..'9' top-10 → z1 continuation (+78.4%)"),
    }

    units_rvf = []
    for v in rvf12["vfs"]:
        slot = v["slot"]
        verdict_raw = v["audited_verdict"]
        v_short = "buffered" if "buffered" in verdict_raw else verdict_raw
        is_supp = slot == "RVF-10"
        h_full = v["holdout_supp_full_sel_x"] if is_supp else v["holdout_full_sel_x"]
        h_read = v["holdout_supp_read_sel_x"] if is_supp else v["holdout_read_sel_x"]
        p_span = v["patching"]["span"]["selectivity_x"]
        p_read = v["patching"]["mixer_read_span"]["selectivity_x"]
        p_last = v["patching"]["last_tok"]["selectivity_x"]
        peak_x = max(v["effective_gate_sel_x"], h_full, h_read, v["best_patch_sel_x"])
        t_ko, p_ko = ko_titles[slot]
        t_en, p_en = en_titles[slot]
        units_rvf.append({
            "slot": slot,
            "uid": v["uid"],
            "layer": v["layer"],
            "type": "attn" if v["layer_type"] == "full_attention" else "gdn",
            "mode": v["mode"],
            "dim": v["dim_VF"],
            "n_shards": v["n_shards"],
            "n_ops": v["n_ops"],
            "gate_x": round(v["effective_gate_sel_x"], 2),
            "hold_full_x": round(h_full, 2),
            "hold_read_x": round(h_read, 2),
            "span_x": round(p_span, 2),
            "read_span_x": round(p_read, 2),
            "last_tok_x": round(p_last, 2),
            "best_patch_x": round(v["best_patch_sel_x"], 2),
            "best_mode": v["best_patch_mode"],
            "best_sign": v["best_patch_sign"],
            "peak_x": round(peak_x, 2),
            "supp_star": is_supp,
            "verdict": v_short,
            "title_ko": t_ko,
            "title_en": t_en,
            "path_ko": p_ko,
            "path_en": p_en,
        })

    # 3D vs 1D manifold advantage on RVF-12 (span) & RVF-10 (last_tok)
    v12_m = next(x for x in rvf12["vfs"] if x["slot"] == "RVF-12")["manifold_3d_vs_1d"]["span"]
    v10_m = next(x for x in rvf12["vfs"] if x["slot"] == "RVF-10")["manifold_3d_vs_1d"]["last_tok"]
    gain_v12 = (v12_m["full_3D"]["mean_bidirectional_half_swing_nats"] / v12_m["axis_z0_1D"]["mean_bidirectional_half_swing_nats"] - 1.0)
    gain_v10 = (v10_m["full_3D"]["mean_bidirectional_half_swing_nats"] / v10_m["axis_z0_1D"]["mean_bidirectional_half_swing_nats"] - 1.0)

    # Ordinal 6-D internal fiber breakdown (#2454 = "3/three/third/March/Wednesday")
    a2454 = orda["ordinal_6d_internal_anatomy"]["2454"]
    fibers_2454 = [
        {"label_en": "Axis 0: u_on (ON/OFF & θ₃ ray)", "label_ko": "제0축: u_on (온오프 · θ₃ 시계바늘)", "share": round(100.0 * a2454["dim0_on_off_ray_energy_share"], 1)},
        {"label_en": "Perp 1: Algebraic exp vs. cardinal scale", "label_ko": "직교1축: 수식 지수(x³) 대 수사 스케일", "share": round(100.0 * a2454["perp_5d_axes"][0]["energy_share_of_total_6d"], 1)},
        {"label_en": "Perp 2: Word/Roman vs. digit string", "label_ko": "직교2축: 영단어·로마자 대 숫자열 디지트", "share": round(100.0 * a2454["perp_5d_axes"][1]["energy_share_of_total_6d"], 1)},
        {"label_en": "Perp 3: Calendar/year vs. math ratio", "label_ko": "직교3축: 달력·연도(March) 대 대수 비율", "share": round(100.0 * a2454["perp_5d_axes"][2]["energy_share_of_total_6d"], 1)},
        {"label_en": "Perp 4–5: Code index vs. idiom", "label_ko": "직교4–5축: 배열 인덱싱 대 배수 관용구", "share": round(100.0 * (a2454["perp_5d_axes"][3]["energy_share_of_total_6d"] + a2454["perp_5d_axes"][4]["energy_share_of_total_6d"]), 1)},
    ]

    # Qwen3.5-2B 32K 4-Band depth summary across all 24 layers
    b2_layers = [b2_32k["layers"][str(i)] for i in range(24)]
    b2_wr = [x["holdout"]["chart_sparse_write_r2_exact_replay"] for x in b2_layers]
    b2_iso_h = sum(x["transport"]["real_pile"]["n_heteromorphic_partial_isometries"] for x in b2_layers)
    l0_slow_sh = 1.0 - b2_32k["layers"]["0"]["holdout"]["four_band"]["b1"]["var_share"]
    l19_slow_sh = 1.0 - b2_32k["layers"]["19"]["holdout"]["four_band"]["b1"]["var_share"]

    data_rvf = {
        "units": units_rvf,
        "manifold_3d": {
            "rvf12": {
                "title_en": "RVF-12 (L22 3-D Digit State Machine, span)",
                "title_ko": "RVF-12 (22층 3차원 숫자 방출 머신, 구간 패칭)",
                "gain_pct": f"+{100.0 * gain_v12:.1f}%",
                "bars": [
                    {"lbl_en": "Full 3-D VF", "lbl_ko": "3차원 전체 VF", "nats": round(v12_m["full_3D"]["mean_bidirectional_half_swing_nats"], 3), "sel": v12_m["full_3D"]["selectivity_vs_random_x"]},
                    {"lbl_en": "z₀ ('0'..'9' gate)", "lbl_ko": "z₀ ('0'..'9' 개방)", "nats": round(v12_m["axis_z0_1D"]["mean_bidirectional_half_swing_nats"], 3), "sel": v12_m["axis_z0_1D"]["selectivity_vs_random_x"]},
                    {"lbl_en": "z₂ (pre-num ' ')", "lbl_ko": "z₂ (직전 공백 ' ')", "nats": round(v12_m["axis_z2_1D"]["mean_bidirectional_half_swing_nats"], 3), "sel": v12_m["axis_z2_1D"]["selectivity_vs_random_x"]},
                    {"lbl_en": "z₁ (multi-digit)", "lbl_ko": "z₁ (다자리 지속)", "nats": round(v12_m["axis_z1_1D"]["mean_bidirectional_half_swing_nats"], 3), "sel": v12_m["axis_z1_1D"]["selectivity_vs_random_x"]},
                ],
            },
            "rvf10": {
                "title_en": "RVF-10 (L20 3-D Forum Timestamp Manifold, [-1])",
                "title_ko": "RVF-10 (20층 3차원 포럼 시각·날짜 다양체, [-1])",
                "gain_pct": f"+{100.0 * gain_v10:.1f}%",
                "bars": [
                    {"lbl_en": "Full 3-D VF", "lbl_ko": "3차원 전체 VF", "nats": round(v10_m["full_3D"]["mean_bidirectional_half_swing_nats"], 3), "sel": v10_m["full_3D"]["selectivity_vs_random_x"]},
                    {"lbl_en": "z₀ (prose vs hdr)", "lbl_ko": "z₀ (본문 대 헤더)", "nats": round(v10_m["axis_z0_1D"]["mean_bidirectional_half_swing_nats"], 3), "sel": v10_m["axis_z0_1D"]["selectivity_vs_random_x"]},
                    {"lbl_en": "z₂ (DD Mon YYYY)", "lbl_ko": "z₂ (달력 날짜)", "nats": round(v10_m["axis_z2_1D"]["mean_bidirectional_half_swing_nats"], 3), "sel": v10_m["axis_z2_1D"]["selectivity_vs_random_x"]},
                    {"lbl_en": "z₁ (HH:MM clock)", "lbl_ko": "z₁ (HH:MM 시각)", "nats": round(v10_m["axis_z1_1D"]["mean_bidirectional_half_swing_nats"], 3), "sel": v10_m["axis_z1_1D"]["selectivity_vs_random_x"]},
                ],
            },
        },
        "ordinal_fibers_2454": fibers_2454,
    }

    gate_vals = [u["gate_x"] for u in units_rvf]
    m_rvf = {
        "rvf_seed": str(rvf12["seed"]),
        "rvf_catalog": str(rvf12["total_catalog_size"]),
        "rvf_n_drawn": str(rvf12["n_drawn"]),
        "rvf_gate_min": f"{min(gate_vals):.2f}×",
        "rvf_gate_max": f"{max(gate_vals):.2f}×",
        "rvf_gate_mean": f"{rvf12['mean_effective_gate_sel_x']:.2f}×",
        "rvf_strong_cnt": str(rvf12["verdict_counts"]["strong"]),
        "rvf_sel_cnt": str(rvf12["verdict_counts"]["selective"]),
        "rvf_e2e_cnt": str(rvf12["verdict_counts"]["strong"] + rvf12["verdict_counts"]["selective"]),
        "rvf_e2e_pct": pct1((rvf12["verdict_counts"]["strong"] + rvf12["verdict_counts"]["selective"]) / rvf12["n_drawn"]),
        "rvf_buf_cnt": str(rvf12["verdict_counts"]["sublayer-strong / final-logit buffered"]),
        "rvf_rvf05_read_x": "31.89×",
        "rvf_rvf07_read_x": "13.80×",
        "rvf_rvf12_gain": f"+{100.0 * gain_v12:.1f}%",
        "rvf_rvf10_gain": f"+{100.0 * gain_v10:.1f}%",
        "rvf_rvf12_patch_x": "12.47×",
        "rvf_2b_wr_min": f3(min(b2_wr)),
        "rvf_2b_wr_max": f3(max(b2_wr)),
        "rvf_2b_iso_hetero": str(b2_iso_h),
        "rvf_2b_l0_slow": pct0(l0_slow_sh),
        "rvf_2b_l19_slow": pct0(l19_slow_sh),
        "rvf_vf27_sel": f"{cvf08['L12_MLP_VF27_1D_Possessive_vs_Interrogative']['selectivity_vs_random_x']:.2f}×",
    }
    return data_rvf, m_rvf


def build_benchmark(cn: dict) -> tuple[dict, dict]:
    # Controlled 2x2x2 Tabula Rasa comparison: StateScope S5 (TR-01..04) vs Native 6-Neuron Basis (NR-01..04)
    bars = [
        {
            "metric_en": "L19 cyclic input 2-D / 6-D capture",
            "metric_ko": "19층 원형 입력 상태 6좌표 포착률",
            "s5_val": 88.6,
            "neuron_val": 8.15,
            "s5_label": "88.6%",
            "neuron_label": "8.15%",
            "unit": "%",
        },
        {
            "metric_en": "L9 natural-text count c OOF R²",
            "metric_ko": "9층 자연어 글자 수 c 교차 검증 R²",
            "s5_val": 73.0,
            "neuron_val": 29.2,
            "s5_label": "0.730",
            "neuron_label": "0.292",
            "unit": "R²×100",
        },
        {
            "metric_en": "L12 natural-text (c − W) OOF R²",
            "metric_ko": "12층 자연어 남은 거리 (c − W) 교차 검증 R²",
            "s5_val": 45.0,
            "neuron_val": 7.9,
            "s5_label": "0.450",
            "neuron_label": "0.079",
            "unit": "R²×100",
        },
        {
            "metric_en": "L12 antiparallel |cos(∇c, ∇W)|",
            "metric_ko": "12층 정반대 기울기 정렬 |cos(∇c, ∇W)|",
            "s5_val": 98.3,
            "neuron_val": 47.8,
            "s5_label": "0.983",
            "neuron_label": "0.478",
            "unit": "|cos|×100",
        },
        {
            "metric_en": "Output delta causal mediation share",
            "metric_ko": "출력 변화량 6좌표 인과 전달 비율",
            "s5_val": 71.5,
            "neuron_val": 1.23,
            "s5_label": "71.5%",
            "neuron_label": "1.23% (ΔNLL −0.0026)",
            "unit": "%",
        },
        {
            "metric_en": "L21 wrap operator channel purity",
            "metric_ko": "21층 줄바꿈 연산자 묶음 순도",
            "s5_val": 100.0,
            "neuron_val": 66.7,
            "s5_label": "100.0%",
            "neuron_label": "66.7% (2/6 lexical FP)",
            "unit": "%",
        },
    ]

    rows = [
        {
            "dim_en": "Residual 6-coordinate subspace capture",
            "dim_ko": "잔차 스트림 6개 좌표의 에너지 포착률",
            "s5_en": "100.0% of learned 6-D chart (#3933: 88.6% 2-D circle; #1272 + ordinal shards Trait #0: 96.8% k=1 ring)",
            "s5_ko": "학습된 6차원 차트 전체 포착 (#3933: 주 평면 88.6%, #1272 + 서수 파편 Trait #0: 순환 순도 96.8%)",
            "nr_en": "S_A: 8.15%, D_A: 8.00% (1.23% of ||W_out[:,O_A]||²), S_B1: 6.03%, S_B2: 7.30%",
            "nr_ko": "S_A: 8.15%, D_A: 8.00% (출력 가중치 노름의 1.23%), S_B1: 6.03%, S_B2: 7.30%",
        },
        {
            "dim_en": "Output delta causal sufficiency (L19 / L23)",
            "dim_ko": "출력 변화량 상태의 층간 인과 전달력",
            "s5_en": "Single (g → h) chart pair mediates 71.5% of causal cyclic shift (4B L23)",
            "s5_ko": "단일 입력·변화량 차트 쌍(g → h)이 원형 인과 회전의 71.5% 전달 (4B 23층)",
            "nr_en": "D_A is causally dead: Δlogit ≤ 0.12, ΔNLL = −0.0026 nats vs. +0.1404 nats for O_A",
            "nr_ko": "D_A 인과 효과 소멸: logit 변화 0.12 이하, ΔNLL −0.0026 nats (O_A 자체는 +0.1404 nats)",
        },
        {
            "dim_en": "Natural wrapped Pile OOF R² (L9 & L12)",
            "dim_ko": "실제 줄바꿈 Pile 문서 교차 검증 R² (9층·12층)",
            "s5_en": "L9 #930 R²(c) = 0.730 (100% of 1,024-D ceiling); L12 #3731 R²(c − W) = 0.450",
            "s5_ko": "9층 #930 R²(c) = 0.730 (1,024차원 상한의 100%); 12층 #3731 R²(c − W) = 0.450",
            "nr_en": "L9 S_B1 R²(c) = 0.165–0.292; L12 S_B2 R²(c − W) = 0.079 (71.9% token-length d8)",
            "nr_ko": "9층 S_B1 R²(c) = 0.165~0.292; 12층 S_B2 R²(c − W) = 0.079 (분산 71.9%가 단일 토큰 길이 d8)",
        },
        {
            "dim_en": "Global RMSNorm sink & crosstalk immunity",
            "dim_ko": "전역 RMSNorm 싱크 및 어휘 간섭 면역성",
            "s5_en": "Two-band EMA subtraction + Stiefel hub-free frames eliminate global sinks",
            "s5_ko": "2-대역 EMA 분리와 직교 Stiefel 프레임으로 전역 싱크 원천 제거",
            "nr_en": "S_A hits global RMS ranks #3, #8, #12 (random high-RMS −0.353 > S_A −0.317); D_A hits sink dim 0",
            "nr_ko": "S_A가 전역 RMS 상위 #3·#8·#12위 이상치에 오염 (고-RMS 무작위 대조 −0.353 > S_A −0.317)",
        },
        {
            "dim_en": "Inner gated sublayer operators (O_A, O_B)",
            "dim_ko": "하위 층 내부 곱셈 게이트 연산자 묶기 및 정제",
            "s5_en": "MOLT bundles multi-head rank-6 maps automatically under one scalar gate π_a(x)",
            "s5_ko": "MOLT가 다중 헤드(H4·H5·H7) 랭크-6 연산자를 단일 게이트 아래 비지도로 자동 결합·정제",
            "nr_en": "Recoverable AFTER MOLT oracle grouping (4.2× cross-head synergy), but O_B top-6 has 33.3% (2/6) lexical FPs",
            "nr_ko": "MOLT 오라클 묶음 제공 시 복구 가능하나(4.2배 초가산성), 상위 6개 O_B 중 33.3%(2/6)가 어휘 위양성",
        },
    ]

    data_bm = {
        "bars": bars,
        "rows": rows,
        "static_frob_3933": pct1(cn["L19_state_3933"]["static_top6_frob_share"]),
        "static_frob_930": pct1(cn["L09_state_930"]["static_top6_frob_share"]),
        "static_frob_3731": pct1(cn["L12_state_3731"]["static_top6_frob_share"]),
    }

    m_bm = {
        "bm_n_agents": "8",
        "bm_sa_share": "8.15%",
        "bm_da_share": "8.00%",
        "bm_da_wout_share": "1.23%",
        "bm_sa_read_share": "1.10%",
        "bm_sb1_share": "6.03%",
        "bm_sb2_share": "7.30%",
        "bm_da_nll": "-0.0026",
        "bm_oa_nll": "+0.1404",
        "bm_sb1_r2_low": "0.165",
        "bm_sb1_r2_high": "0.292",
        "bm_sb2_r2_cmw": "0.079",
        "bm_sb2_cos": "-0.478",
        "bm_sb2_toklen": "71.9%",
        "bm_oa_synergy": "4.2×",
        "bm_ob_fp_pct": "33.3%",
    }
    return data_bm, m_bm


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gt-root", required=True, type=Path, help="ground-truth-runs/results directory")
    ap.add_argument("--scratch-dir", required=True, type=Path, help="conversation scratch directory with S5 JSONs")
    args = ap.parse_args()

    sources: list[dict] = []
    b4 = load_tracked(args.gt_root / "statescope_qwen4b" / "statescope_s5_qwen4b_all32_gt.json", sources)
    lc = load_tracked(args.scratch_dir / "full_linecount_circuit_trace_s5.json", sources)
    h2h = load_tracked(args.scratch_dir / "s5_l9_linecount_head_to_head.json", sources)
    pz = load_tracked(args.scratch_dir / "polymorphic_z12_vs_z7_mechanism.json", sources)
    cc = load_tracked(args.scratch_dir / "s5_circle_coords_for_site.json", sources)
    ms = load_tracked(args.scratch_dir / "multistep_and_polymorphic_steering.json", sources)
    ca = load_tracked(args.scratch_dir / "clamped_and_iterative_steering_addendum.json", sources)
    t4 = load_tracked(args.scratch_dir / "top4_operators_geometry_s42.json", sources)
    mt = load_tracked(args.scratch_dir / "multitimescale_geom_s5" / "multitimescale_and_geometric_traces_master.json", sources)
    sr = load_tracked(args.scratch_dir / "multitimescale_geom_s5" / "stack_and_recoil_refinement.json", sources)
    cn = load_tracked(args.scratch_dir / "corresponding_neurons_summary.json", sources)
    prereg = load_tracked(args.scratch_dir / "random_audit_s5" / "preregistered_random_16_units_s20261202.json", sources)
    p2 = load_tracked(args.scratch_dir / "poc_phase2_row_types" / "poc_phase2_polymorphic_row_types_results.json", sources)
    z7f = load_tracked(args.scratch_dir / "poc_phase2_row_types" / "z7_sum_type_forensics.json", sources)
    orda = load_tracked(args.scratch_dir / "poc_phase2_row_types" / "ordinal_6d_anatomy.json", sources)
    cvf08 = load_tracked(args.scratch_dir / "rowscope_vf_universal" / "causal_0p8b_vf_results.json", sources)
    b2_32k = load_tracked(args.gt_root / "statescope_qwen2b_4band_fullseq32k" / "s5_2b_4band_32k_all24_gt.json", sources)
    rvf12 = load_tracked(args.gt_root / "statescope" / "rvf_random_audit_2b" / "rvf_random12_master_audit.json", sources)

    dossiers = {}
    for p in sorted((args.scratch_dir / "random_audit_s5" / "dossiers").glob("U*.json")):
        d = load_tracked(p, sources)
        dossiers[d["unit_header"]["slot_id"]] = d

    arch, atlas4b, m_b4 = build_architecture_and_4b(b4, mt, h2h)
    data_lc, m_lc = build_linecount(lc, h2h)
    data_poly, m_poly = build_polymorphic(pz, cc, ms, ca, t4, p2, z7f, orda, cvf08)
    data_ctx, m_ctx = build_contextual(prereg, dossiers, sr, mt, p2)
    data_rvf, m_rvf = build_rvf(rvf12, cvf08, orda, b2_32k)
    data_bm, m_bm = build_benchmark(cn)

    metrics = {
        "n_tracked_sources": str(len(sources)),
        "layers_08b": "24",
        "dim_08b": "1,024",
        "slow_charts": "512",
        "slow_dim": "8",
        "slow_k": "4",
        "slow_window": "32",
        "slow_halflife": "21.8",
        "fast_charts": "4,096",
        "fast_dim": "6",
        "fast_k": "12",
        "molt_ops": "1,536",
        "molt_rank": "6",
        "molt_k": "24",
        **m_b4,
        **m_lc,
        **m_poly,
        **m_ctx,
        **m_rvf,
        **m_bm,
    }

    payload = {
        "sources": sources,
        "metrics": metrics,
        "architecture": arch,
        "linecount": data_lc,
        "polymorphic": data_poly,
        "contextual": data_ctx,
        "rvf": data_rvf,
        "atlas4b": atlas4b,
        "benchmark": data_bm,
    }

    out_path = HERE / "data" / "statescope.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes, {len(metrics)} tracked metrics, {len(sources)} source files)")


if __name__ == "__main__":
    main()
