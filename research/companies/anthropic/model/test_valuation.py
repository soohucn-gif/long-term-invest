"""Comprehensive unit & integrity tests for Anthropic (NASDAQ: ANT) valuation model."""

from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

MODEL_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = MODEL_DIR / "outputs"
if str(MODEL_DIR) not in sys.path:
    sys.path.insert(0, str(MODEL_DIR))

import valuation as val  # noqa: E402


@pytest.fixture(scope="module")
def summary() -> dict:
    json_path = OUTPUT_DIR / "valuation_summary.json"
    assert json_path.exists(), "valuation_summary.json missing — run valuation.py first"
    return json.loads(json_path.read_text(encoding="utf-8"))


def test_scenario_ordering_bear_lt_base_lt_bull(summary: dict) -> None:
    """Bear < Base < Bull across DCF GGM, Exit Mult, SOTP, and 2036E revenue/margin."""
    dcf = summary["dcf"]
    sotp = summary["sotp"]
    assert dcf["bear"]["price_pre_gov_ggm"] < dcf["base"]["price_pre_gov_ggm"] < dcf["bull"]["price_pre_gov_ggm"]
    assert dcf["bear"]["price_post_gov_ggm"] < dcf["base"]["price_post_gov_ggm"] < dcf["bull"]["price_post_gov_ggm"]
    assert dcf["bear"]["price_post_gov_exit"] < dcf["base"]["price_post_gov_exit"] < dcf["bull"]["price_post_gov_exit"]
    assert sotp["bear"]["price_post_gov"] < sotp["base"]["price_post_gov"] < sotp["bull"]["price_post_gov"]
    assert dcf["bear"]["wacc"] > dcf["base"]["wacc"] > dcf["bull"]["wacc"]
    assert dcf["bear"]["annual_rows"][-1]["revenue_b"] < dcf["base"]["annual_rows"][-1]["revenue_b"] < dcf["bull"]["annual_rows"][-1]["revenue_b"]
    assert dcf["bear"]["annual_rows"][-1]["ebit_margin"] < dcf["base"]["annual_rows"][-1]["ebit_margin"] < dcf["bull"]["annual_rows"][-1]["ebit_margin"]


def test_sotp_arithmetic_identity(summary: dict) -> None:
    """Every SOTP block satisfies exact sum(EV) + bridge - gov_discount == equity."""
    blocks = [
        summary["sotp"]["bear"],
        summary["sotp"]["base"],
        summary["sotp"]["bull"],
        summary["peer_anchored_disciplined_sotp"],
    ]
    fd_shares = summary["meta"]["primary_fd_shares_b"]
    for blk in blocks:
        seg_rev_sum = sum(s["fy27e_rev_b"] for s in blk["segments"])
        seg_ev_sum = sum(s["ev_b"] for s in blk["segments"])
        seg_share_sum = sum(s["ev_share"] for s in blk["segments"])
        assert abs(seg_rev_sum - blk["fy27e_total_rev_b"]) < 0.02
        assert abs(seg_ev_sum - blk["total_ev_b"]) < 0.05
        assert abs(seg_share_sum - 1.0) < 0.002
        assert abs((blk["total_ev_b"] + blk["net_bridge_b"]) - blk["equity_pre_gov_b"]) < 0.05
        expected_post = blk["equity_pre_gov_b"] * (1.0 - blk["governance_discount"])
        assert abs(expected_post - blk["equity_post_gov_b"]) < 0.05
        assert abs(expected_post / fd_shares - blk["price_post_gov"]) < 0.02


def test_dcf_monotonicity_wacc_and_g(summary: dict) -> None:
    """DCF price is strictly decreasing in WACC and strictly increasing in g."""
    q4 = summary["q4_rollforward"]
    base_p = val.build_scenarios()["base"]

    waccs = [0.085, 0.095, 0.105, 0.115, 0.125, 0.140]
    px_w = [
        val.run_dcf(base_p, q4["ye26_cash_b"], q4["bartz_remaining_liab_b"], wacc_override=w)["price_post_gov_ggm"]
        for w in waccs
    ]
    assert all(px_w[i] > px_w[i + 1] for i in range(len(px_w) - 1)), f"Non-monotonic in WACC: {px_w}"

    gs = [0.015, 0.020, 0.025, 0.030, 0.035, 0.040]
    px_g = [
        val.run_dcf(base_p, q4["ye26_cash_b"], q4["bartz_remaining_liab_b"], g_override=g)["price_post_gov_ggm"]
        for g in gs
    ]
    assert all(px_g[i] < px_g[i + 1] for i in range(len(px_g) - 1)), f"Non-monotonic in g: {px_g}"

    # Verify heatmap matrix matches monotonicity
    mat = summary["sensitivity"]["prices_post_gov_fd"]
    for row in mat:
        assert all(row[j] < row[j + 1] for j in range(len(row) - 1))
    for j in range(len(mat[0])):
        assert all(mat[i][j] > mat[i + 1][j] for i in range(len(mat) - 1))


def test_fd_vs_basic_dilution_bridge(summary: dict) -> None:
    """Verify share count hierarchy, greenshoe numerator/denominator match, $2.10T vs $2.87T caps, and PBF trigger."""
    comp = summary["dilution_bridge"]["components"]
    tbl = {row["basis"]: row for row in summary["dilution_bridge"]["table"]}
    ms = summary["market_snapshot"]

    assert comp["basic_incl_greenshoe_b"] < comp["ex_greenshoe_fd_424b4_b"] < comp["post_greenshoe_fd_b"]
    assert comp["post_greenshoe_fd_b"] == comp["primary_fd_b"] == pytest.approx(18.292, abs=1e-4)
    assert comp["tsm_fd_at_157_05_b"] < comp["primary_fd_b"] < comp["fd_with_pbf_2pct_b"] < comp["max_potential_shares_b"]

    # Greenshoe numerator/denominator consistency: Ex-GS uses $232.40B cash; Post-GS uses $244.52B cash!
    ex_gs = tbl["424B4 Ex-GS FD (18.145B / $232.40B cash)"]
    post_gs = tbl["Primary Post-GS FD (gross options + $5.16B)"]
    tsm = tbl["TSM FD @ $157.05 (Post-GS base)"]
    assert ex_gs["cash_sep30_b"] == pytest.approx(232.40, abs=0.01)
    assert post_gs["cash_sep30_b"] == pytest.approx(244.52, abs=0.01)
    assert abs((post_gs["cash_sep30_b"] - ex_gs["cash_sep30_b"]) - 12.12) < 0.01
    assert abs((post_gs["shares_b"] - ex_gs["shares_b"]) - 0.147) < 0.001
    # TSM vs gross-FD EV identity at $157.05
    assert abs(tsm["ev_at_157_05_b"] - post_gs["ev_at_157_05_b"]) < 0.05
    # Verify dead variable removed
    assert not hasattr(val, "GREENSHOE_NET_PROCEEDS_B")

    # Check $2.10T basic cap and $2.87T Post-GS FD cap @ $157.05
    assert 2090.0 <= ms["basic_market_cap_b"] <= 2110.0
    assert 2865.0 <= ms["fd_market_cap_b"] <= 2880.0
    assert abs(comp["options_exercise_proceeds_b"] - comp["options_gross_b"] * comp["options_waep"]) < 0.01
    assert abs(summary["meta"]["pbf_trigger_1_price"] - 124.50) < 0.01
    assert summary["meta"]["current_price"] > summary["meta"]["pbf_trigger_1_price"]
    # Terminal reinvestment & ROIC present and positive
    for k in ("bear", "base", "bull"):
        assert summary["dcf"][k]["terminal_reinv_rate_2036"] > 0
        assert summary["dcf"][k]["terminal_implied_roic_2036"] > 0
    assert summary["probability_weighted"]["bull_contribution_share"] > 0.50


def test_q4_2026_rollforward_and_bridge_consistency(summary: dict) -> None:
    """No Q4 gap: 9M26 + Q4 == FY26E $53.8B, PF cash rolls cleanly to YE2026 net cash."""
    q4 = summary["q4_rollforward"]
    assert abs(val.REV_9M26 + q4["q4_2026e_rev_b"] - val.FY26E_CONSENSUS_REV) < 0.01
    assert abs(q4["q4_ocf_b"] + q4["q4_capex_b"] + q4["q4_lease_prepayments_b"] - q4["q4_fcf_incl_prepayments_b"]) < 0.01
    assert abs(q4["pf_cash_sep30_incl_gs_b"] + q4["q4_fcf_incl_prepayments_b"] - q4["ye26_cash_b"]) < 0.01
    assert abs(q4["ye26_cash_b"] - q4["bartz_remaining_liab_b"] - q4["ye26_net_cash_after_bartz_b"]) < 0.01
    # FY26E FCF incl. prepayments should be close to consensus "breakeven" (-$3B to +$3B)
    assert -3.0 <= q4["fy26e_fcf_incl_prepayments_b"] <= 3.0
    # Verify DCF net bridge equals YE26 cash + option proceeds - Bartz rem - litigation reserve
    base_dcf = summary["dcf"]["base"]
    expected_bridge = (
        q4["ye26_cash_b"]
        + q4["option_exercise_proceeds_b"]
        - q4["bartz_remaining_liab_b"]
        - base_dcf["unaccrued_litigation_reserve_b"]
    )
    assert abs(base_dcf["net_bridge_b"] - expected_bridge) < 0.02


def test_no_double_counting_rsu_overhang_and_gov_discount(summary: dict) -> None:
    """Verify $24.1B RSU overhang sits only in GAAP memo, and gov discount applies cleanly."""
    base_dcf = summary["dcf"]["base"]
    r27, r28, r29 = base_dcf["annual_rows"][0], base_dcf["annual_rows"][1], base_dcf["annual_rows"][2]
    assert abs((r27["ebit_econ_b"] - r27["gaap_ebit_memo_b"]) - 12.05) < 0.02
    assert abs((r28["ebit_econ_b"] - r28["gaap_ebit_memo_b"]) - 12.05) < 0.02
    assert abs(r29["ebit_econ_b"] - r29["gaap_ebit_memo_b"]) < 0.01

    assert abs(
        base_dcf["equity_pre_gov_ggm_b"] * (1.0 - base_dcf["governance_discount"])
        - base_dcf["equity_post_gov_ggm_b"]
    ) < 0.05

    # Exit multiple implied g > 4.0% GDP ceiling must be flagged MEMO ONLY
    for key in ("bear", "base", "bull"):
        d = summary["dcf"][key]
        if d["implied_g_from_exit_mult"] > summary["meta"]["nominal_gdp_ceiling"]:
            assert d["exit_mult_flag"] == "MEMO ONLY (g > GDP)"
        else:
            assert d["exit_mult_flag"] == "OK (g <= GDP)"


def test_reverse_dcf_and_monte_carlo_accuracy(summary: dict) -> None:
    """Reverse-DCF solutions reproduce $157.05; Monte Carlo percentiles ordered."""
    q4 = summary["q4_rollforward"]
    base_p = val.build_scenarios()["base"]
    rd = summary["reverse_dcf"]

    px_rev = val.run_dcf(
        base_p, q4["ye26_cash_b"], q4["bartz_remaining_liab_b"],
        rev_scale=rd["implied_rev_scale_with_gov"],
    )["price_post_gov_ggm"]
    assert abs(px_rev - val.CURRENT_PRICE) < 0.20

    px_w = val.run_dcf(
        base_p, q4["ye26_cash_b"], q4["bartz_remaining_liab_b"],
        wacc_override=rd["implied_wacc_with_gov"],
    )["price_post_gov_ggm"]
    assert abs(px_w - val.CURRENT_PRICE) < 0.20

    px_nogov = val.run_dcf(
        val.ScenarioParams(**{**asdict(base_p), "governance_discount": 0.0}),
        q4["ye26_cash_b"], q4["bartz_remaining_liab_b"],
        rev_scale=rd["implied_rev_scale_no_gov"],
    )["price_post_gov_ggm"]
    assert abs(px_nogov - val.CURRENT_PRICE) < 0.20

    mc = summary["monte_carlo"]
    assert mc["n_draws"] == 10_000
    assert mc["p10"] < mc["p25"] < mc["median"] < mc["p75"] < mc["p90"]
    assert 0.0 <= mc["p_above_current_157_05"] <= 1.0
    assert 0.0 <= mc["p_above_ipo_83"] <= 1.0


def test_json_schema_and_png_artifacts(summary: dict) -> None:
    """Check required JSON sections and non-empty valid PNG output charts."""
    required_keys = [
        "meta",
        "market_snapshot",
        "q4_rollforward",
        "dilution_bridge",
        "dcf",
        "sotp",
        "peer_anchored_disciplined_sotp",
        "probability_weighted",
        "som_01_cross_check",
        "reverse_dcf",
        "monte_carlo",
        "sensitivity",
        "trading_comps",
        "frontier_lab_precedents",
        "wall_street_targets",
    ]
    for k in required_keys:
        assert k in summary, f"Missing top-level key: {k}"

    assert len(summary["trading_comps"]) >= 12
    assert len(summary["frontier_lab_precedents"]) >= 6

    png_sig = b"\x89PNG\r\n\x1a\n"
    for fname in ("football_field.png", "sensitivity_heatmap.png", "scenario_bridge.png"):
        p = OUTPUT_DIR / fname
        assert p.exists(), f"Missing chart: {fname}"
        data = p.read_bytes()
        assert data.startswith(png_sig), f"Invalid PNG header: {fname}"
        assert len(data) > 50_000, f"PNG unexpectedly small ({len(data)} bytes): {fname}"
