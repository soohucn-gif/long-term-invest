#!/usr/bin/env python3
"""
Unit & Integrity Tests for SpaceX (NASDAQ: SPCX) Valuation Model.
Run via: /home/antigravity/.venv/bin/pytest research/companies/spacex/model/test_valuation.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

MODEL_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = MODEL_DIR / "outputs"
JSON_PATH = OUTPUT_DIR / "valuation_summary.json"

if str(MODEL_DIR) not in sys.path:
    sys.path.insert(0, str(MODEL_DIR))

import valuation as val  # noqa: E402


def _assert_no_nan_inf(obj, path="root"):
    if isinstance(obj, float):
        assert math.isfinite(obj), f"Non-finite float at {path}: {obj}"
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _assert_no_nan_inf(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            _assert_no_nan_inf(item, f"{path}[{idx}]")


@pytest.fixture(scope="module")
def summary():
    assert JSON_PATH.exists(), f"Missing {JSON_PATH}; run valuation.py first."
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def test_json_schema_and_finite_values(summary):
    required_keys = [
        "metadata",
        "market_snapshot",
        "macro_and_credit_inputs",
        "commitments_and_dilution",
        "historical_financials_b",
        "wacc_scenarios",
        "sotp",
        "dcf",
        "governance_discount_sensitivity",
        "pro_forma_bridge_sensitivity",
        "trading_comps",
        "precedent_benchmarks",
        "sell_side_targets",
        "sensitivities",
        "monte_carlo",
    ]
    for key in required_keys:
        assert key in summary, f"Missing required top-level key: {key}"

    _assert_no_nan_inf(summary)
    assert summary["market_snapshot"]["current_price"] == pytest.approx(155.15, abs=1e-6)
    assert summary["metadata"]["ticker"] == "NASDAQ: SPCX"


def test_scenario_ordering_bear_lt_base_lt_bull(summary):
    sotp = summary["sotp"]
    assert sotp["bear"]["enterprise_value_b"] < sotp["base"]["enterprise_value_b"] < sotp["bull"]["enterprise_value_b"]
    assert sotp["bear"]["per_share_pre_gov"] < sotp["base"]["per_share_pre_gov"] < sotp["bull"]["per_share_pre_gov"]
    assert sotp["bear"]["per_share_post_gov"] < sotp["base"]["per_share_post_gov"] < sotp["bull"]["per_share_post_gov"]

    dcf = summary["dcf"]
    assert dcf["bear"]["total_ev_gordon_b"] < dcf["base"]["total_ev_gordon_b"] < dcf["bull"]["total_ev_gordon_b"]
    assert dcf["bear"]["per_share_pre_gov_gordon"] < dcf["base"]["per_share_pre_gov_gordon"] < dcf["bull"]["per_share_pre_gov_gordon"]
    assert dcf["bear"]["per_share_post_gov_gordon"] < dcf["base"]["per_share_post_gov_gordon"] < dcf["bull"]["per_share_post_gov_gordon"]
    assert dcf["bear"]["per_share_post_gov_exit"] < dcf["base"]["per_share_post_gov_exit"] < dcf["bull"]["per_share_post_gov_exit"]


def test_sotp_arithmetic_identities(summary):
    for scen in ("bear", "base", "bull"):
        s = summary["sotp"][scen]
        parts_sum = sum(p["ev_b"] for p in s["parts"].values())
        opt_sum = s["parts"]["optionality_starmind_ai1"]["ev_b"] + s["parts"]["optionality_deepspace_cislunar"]["ev_b"]
        assert parts_sum == pytest.approx(s["enterprise_value_b"], rel=1e-9, abs=1e-6)
        assert opt_sum == pytest.approx(s["optionality_ev_b"], rel=1e-9, abs=1e-6)
        assert s["core_ev_b"] + s["optionality_ev_b"] == pytest.approx(s["enterprise_value_b"], rel=1e-9, abs=1e-6)

        eq_pre = s["enterprise_value_b"] + s["net_cash_b"]
        assert eq_pre == pytest.approx(s["equity_value_pre_gov_b"], rel=1e-9, abs=1e-6)
        assert eq_pre / s["shares_b"] == pytest.approx(s["per_share_pre_gov"], rel=1e-9, abs=1e-6)

        gov_amt = eq_pre * s["gov_discount_rate"]
        assert gov_amt == pytest.approx(s["gov_discount_amount_b"], rel=1e-9, abs=1e-6)
        eq_post = eq_pre - gov_amt
        assert eq_post == pytest.approx(s["equity_value_post_gov_b"], rel=1e-9, abs=1e-6)
        assert eq_post / s["shares_b"] == pytest.approx(s["per_share_post_gov"], rel=1e-9, abs=1e-6)
        assert s["per_share_post_gov"] < s["per_share_pre_gov"]


def test_dcf_arithmetic_and_reinvestment_sanity(summary):
    for scen in ("bear", "base", "bull"):
        d = summary["dcf"][scen]
        assert d["pv_fcff_sum_b"] + d["pv_tv_gordon_b"] == pytest.approx(d["core_ev_gordon_b"], rel=1e-9, abs=1e-6)
        assert d["core_ev_gordon_b"] + d["optionality_ev_b"] == pytest.approx(d["total_ev_gordon_b"], rel=1e-9, abs=1e-6)
        assert d["total_ev_gordon_b"] + d["net_cash_b"] == pytest.approx(d["equity_pre_gov_gordon_b"], rel=1e-9, abs=1e-6)
        assert d["equity_pre_gov_gordon_b"] / d["shares_b"] == pytest.approx(d["per_share_pre_gov_gordon"], rel=1e-9, abs=1e-6)
        assert d["equity_post_gov_gordon_b"] / d["shares_b"] == pytest.approx(d["per_share_post_gov_gordon"], rel=1e-9, abs=1e-6)
        assert len(d["schedule"]) == 10
        assert d["schedule"][0]["year"] == 2027
        assert d["schedule"][-1]["year"] == 2036

        # Year 10 CapEx/D&A should sit near steady-state reinvestment (~1.0x)
        last = d["schedule"][-1]
        ratio = last["capex_b"] / last["da_b"]
        assert 0.85 <= ratio <= 1.25, f"{scen} 2036E CapEx/DA ratio out of range: {ratio:.2f}"


def test_dcf_monotonicity_wacc_and_tgr():
    base_assump = val.get_dcf_assumptions("base")

    # Higher WACC -> strictly lower EV & per-share value
    waccs = [0.085, 0.095, 0.105, 0.115, 0.125, 0.135]
    evs_w = [val.run_dcf(base_assump, wacc_override=w)["total_ev_gordon_b"] for w in waccs]
    for i in range(len(evs_w) - 1):
        assert evs_w[i] > evs_w[i + 1], f"WACC monotonicity violated at {waccs[i]} -> {waccs[i+1]}"

    # Higher terminal growth g -> strictly higher EV & per-share value
    tgrs = [0.015, 0.020, 0.025, 0.030, 0.035, 0.040]
    evs_g = [val.run_dcf(base_assump, tgr_override=g)["total_ev_gordon_b"] for g in tgrs]
    for i in range(len(evs_g) - 1):
        assert evs_g[i] < evs_g[i + 1], f"TGR monotonicity violated at {tgrs[i]} -> {tgrs[i+1]}"


def test_monte_carlo_ordering_and_bounds(summary):
    mc = summary["monte_carlo"]
    assert mc["n_draws"] == 10000
    p = mc["post_gov_per_share"]
    assert p["p5"] <= p["p10"] <= p["p25"] <= p["p50"] <= p["p75"] <= p["p90"] <= p["p95"]
    assert p["p50"] == p["median"]
    assert 0.0 <= p["prob_above_current_price_pct"] <= 100.0
    assert p["mean"] < mc["pre_gov_per_share"]["mean"]


def test_sensitivity_center_matches_base_dcf(summary):
    base_ps = round(summary["dcf"]["base"]["per_share_post_gov_gordon"], 2)
    m1 = summary["sensitivities"]["wacc_vs_tgr"]["per_share_post_gov_15pct"]
    m2 = summary["sensitivities"]["si_scale_vs_starlink_margin"]["per_share_post_gov_15pct"]
    assert m1[2][2] == pytest.approx(base_ps, abs=0.02)
    assert m2[2][2] == pytest.approx(base_ps, abs=0.02)


def test_png_charts_exist_and_non_empty():
    png_names = ["football_field.png", "sensitivity_heatmap.png", "scenario_bridge.png"]
    for name in png_names:
        path = OUTPUT_DIR / name
        assert path.exists(), f"Missing PNG chart: {path}"
        data = path.read_bytes()
        assert len(data) > 50_000, f"PNG chart suspiciously small ({len(data)} bytes): {path}"
        assert data[:8] == b"\x89PNG\r\n\x1a\n", f"Invalid PNG header: {path}"


def test_verifier_audit_reconciliations(summary):
    ms = summary["market_snapshot"]
    # Q4 2026E FCF roll-forward gap exact match
    assert ms["q4_2026_fcf_adj_b"] == pytest.approx(-28.028, abs=1e-3)
    assert ms["ye2026_net_cash_b"] == pytest.approx(ms["net_cash_b"] + ms["q4_2026_fcf_adj_b"], abs=1e-3)
    assert summary["dcf"]["base"]["net_cash_b"] == pytest.approx(ms["ye2026_net_cash_b"], abs=1e-3)

    # SOTP calibrated bounds
    assert summary["sotp"]["bear"]["parts"]["si_cursor_grok_sw"]["ev_b"] < 60.0
    assert summary["sotp"]["base"]["parts"]["si_x_platform"]["multiple"] <= 4.0
    pa = summary["peer_anchored_disciplined_sotp"]
    assert pa["per_share_post_gov"] < summary["sotp"]["base"]["per_share_post_gov"]
    assert pa["net_cash_b"] == pytest.approx(ms["ye2026_net_cash_b"], abs=1e-3)

    # SI 4-yr GPU maint stress strictly below Base DCF
    stress = summary["sensitivities"]["si_gpu_4yr_maint_stress"]["cases"]
    base_ps = summary["dcf"]["base"]["per_share_post_gov_gordon"]
    assert len(stress) == 2
    assert stress[0]["post_gov_15pct_per_share"] < base_ps
    assert stress[1]["post_gov_15pct_per_share"] < stress[0]["post_gov_15pct_per_share"]

    # EIP/ESPP reserved pool disclosed & Citi updated to $280
    assert summary["commitments_and_dilution"]["eip_espp_reserved_pool_b"] == pytest.approx(0.3249, abs=1e-4)
    citi = [x for x in summary["sell_side_targets"]["items"] if x["firm"] == "Citi"][0]
    assert citi["pt"] == pytest.approx(280.0, abs=1e-6)

