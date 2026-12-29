#!/usr/bin/env python3
"""
SpaceX (NASDAQ: SPCX) Institutional Valuation Model
As of December 28, 2026 (Market Close Anchor: December 24, 2026 = $155.15)

Components:
1. SOTP (Sum-of-the-Parts) across 7 economic buckets:
   - Launch Services (External Space: Falcon 9/Heavy, Dragon, external Starship)
   - Starlink Connectivity (Consumer, Enterprise/Aviation/Maritime, D2C)
   - Starshield / Gov & Defense
   - SI: AI Compute & Cloud Infra (Colossus I/II GPU rentals)
   - SI: AI Software & Frontier Models (Cursor / Grok Build + Grok API/Subs)
   - SI: X Platform (Social & Advertising)
   - Deep-Space & Starmind Orbital AI Optionality (probability-weighted real options)
   Reconciled cleanly: EV -> + Cash & Marketable Securities -> - Debt & Finance Leases
   -> Pre-Governance-Discount Equity Value -> Governance Discount Sensitivity (0%-25%)
   -> Per-Share Value (Basic Current 13.581B + Pro-Forma Dilution Sensitivity).
   Pro-forma Apollo $51.3B ($43.6B financed principal, 8.28%) & EchoStar/Grain obligations
   modeled explicitly as balance-sheet sensitivity (avoiding double-counting).

2. 3-Scenario 10-Year DCF (2027E-2036E: Bear / Base / Bull):
   - Bottom-up segment revenue build, EBIT/EBITDA margin ramp, explicit CapEx
     (Starship + Starlink V3 + AI GPU/DC cycle), D&A, NWC, FCF.
   - CAPM/WACC anchored to Dec 2026 macro rates (10Y UST 5.02%, Fed 4.00%-4.25%,
     secondary debt YTM ~7.0%-8.0% / CDS ~287-300 bps).
   - Terminal Value with BOTH Gordon Growth and Exit EV/EBITDA cross-check.
   - Note: Governance discount applied transparently post-valuation (NO double-counting
     inside WACC).

3. Trading Comps (verified late-Dec 2026 via Finviz/StockAnalysis/GuruFocus/Multiples.vc).
4. Precedent & Market Benchmarks (IPO, xAI, Cursor, EchoStar, sell-side SOTP targets).
5. 2D Sensitivity Tables & 10,000-Draw Monte Carlo Simulation.
6. Publication-grade English-only Matplotlib PNG charts & structured JSON summary.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.patches import Patch
import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# Paths & Constants (Anchored to 04_financial_analysis.md & 08_catalysts)
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CURRENT_PRICE = 155.15  # 2026-12-24 Nasdaq close [MarketChameleon / SpaceX IR]
# Q3 2026 Form 10-Q cover page (2026-10-15): 8,246,541,218 Class A + 5,334,522,491 Class B
SHARES_BASIC_B = 13.581063709
# Balance sheet reconciliation (2026-09-30, Form 8-K / 10-Q Q3 2026, $B)
CASH_AND_ST_SEC_B = 89.855  # $51.294B cash & equiv + $38.561B short-term marketable sec
DEBT_AND_LEASES_B = 38.844  # Carrying debt + finance leases (incl. $25.0B notes + $12.897B Valor)
NET_CASH_B = CASH_AND_ST_SEC_B - DEBT_AND_LEASES_B  # +$51.011B (Q3 2026 reported BS)
FCF_9M_2026_ACTUAL_B = -34.972  # 9M 2026 actual FCF [Form 8-K Q3 2026 / 04_financial_analysis.md]
FY2026E_FCF_BASE_B = -63.000
Q4_2026E_FCF_ADJ_B = round(FY2026E_FCF_BASE_B - FCF_9M_2026_ACTUAL_B, 3)  # -$28.028B roll-forward gap
YE2026_NET_CASH_B = round(NET_CASH_B + Q4_2026E_FCF_ADJ_B, 3)  # +$22.983B (Jan 1, 2027 DCF anchor)

CURRENT_MKTCAP_B = CURRENT_PRICE * SHARES_BASIC_B
CURRENT_EV_B = CURRENT_MKTCAP_B - NET_CASH_B  # Reported Q3 BS basis for market multiples ($2,056.09B)

# Off-balance / pending commitments & dilution ($B and B shares)
COMMITMENTS = {
    "apollo_gpu_lease_equipment_max_b": 51.30,
    "apollo_gpu_lease_prepayment_15pct_b": 7.70,
    "apollo_gpu_lease_financed_principal_b": 43.60,
    "apollo_lease_rate_pct": 8.28,
    "apollo_lease_term_years": 5,
    "echostar_cash_debt_payoff_max_b": 8.50,
    "echostar_interest_support_2027_b": 0.80,
    "echostar_pending_shares_b": 0.2618,  # Fixed at $42.40/sh post-split, est. close Nov 30, 2027
    "grain_800mhz_est_cash_b": 8.00,  # Media est., est. close H1 2027
    "cursor_s8_shares_b": 0.0711,  # RSUs/options registered on Form S-8
    "trump_accounts_initial_company_shares_b": 0.0092,  # Dec 21, 2026 initial batch
    "eip_espp_reserved_pool_b": 0.3249,  # 2024 EIP 300.9M + ESPP 24.0M [2026-06-15 Form 8-K] — ungranted memo only
    "musk_performance_shares_b": 1.30207,  # 1.0B Mars + 0.30207B Orbital AI (contingent)
    "non_cancelable_commitments_q3_2026_b": 37.80,
}

SHARES_NEAR_TERM_FD_B = (
    SHARES_BASIC_B
    + COMMITMENTS["echostar_pending_shares_b"]
    + COMMITMENTS["cursor_s8_shares_b"]
    + COMMITMENTS["trump_accounts_initial_company_shares_b"]
)
SHARES_POOL_CAP_B = SHARES_NEAR_TERM_FD_B + COMMITMENTS["eip_espp_reserved_pool_b"]  # 14.2481B memo
SHARES_EXTREME_FD_B = SHARES_NEAR_TERM_FD_B + COMMITMENTS["musk_performance_shares_b"]  # 15.2252B
SHARES_POOL_EXTREME_B = SHARES_POOL_CAP_B + COMMITMENTS["musk_performance_shares_b"]  # 15.5501B memo

# Historical actuals (recast consolidated, $B) [Form 424B4 & Q3 2026 8-K/10-Q]
HISTORICAL = {
    "FY2023A": {"rev": 10.387, "space": 3.557, "conn": 3.869, "si": 2.961, "adj_ebitda": 3.821, "ebit": -3.505, "capex": 4.415, "fcf": 0.105},
    "FY2024A": {"rev": 14.015, "space": 3.796, "conn": 7.599, "si": 2.620, "adj_ebitda": 5.350, "ebit": 0.466, "capex": 11.163, "fcf": -5.387},
    "FY2025A": {"rev": 18.674, "space": 4.086, "conn": 11.387, "si": 3.201, "adj_ebitda": 6.584, "ebit": -2.589, "capex": 20.737, "fcf": -13.952},
    "TTM_Q3_2026": {"rev": 32.043, "space": 4.157, "conn": 16.024, "si": 11.862, "adj_ebitda": 14.945, "ebit": -0.668, "capex": 54.960, "fcf": -39.198},
    "Q3_2026A": {"rev": 14.575, "space": 1.767, "conn": 5.248, "si": 7.560, "adj_ebitda": 8.809, "ebit": 2.791, "capex": 19.593, "fcf": -9.962},
    "FY2026E_base": {"rev": 49.00, "space": 5.10, "conn_comm": 15.70, "starshield": 3.20, "si_compute": 20.70, "si_sw": 2.40, "si_x": 1.90, "capex": 85.50, "fcf": -63.00},
}

DEFAULT_GOV_DISCOUNT = 0.15  # Mid-low of 15%-25% recommended by 05_management_governance.md
TAX_RATE = 0.21
YEARS = list(range(2027, 2037))  # 10-year explicit forecast: 2027E-2036E


# ---------------------------------------------------------------------------
# 1. WACC Derivation (Dec 2026 Macro Regime)
# ---------------------------------------------------------------------------
def compute_wacc(
    rf: float,
    erp: float,
    beta_unlevered: float,
    pre_tax_kd: float,
    debt_to_total_cap: float,
    tax_rate: float = TAX_RATE,
    extra_equity_spread: float = 0.0,
) -> Dict[str, float]:
    """Compute CAPM cost of equity, Hamada-levered beta, and WACC."""
    equity_weight = 1.0 - debt_to_total_cap
    d_to_e = debt_to_total_cap / equity_weight
    beta_levered = beta_unlevered * (1.0 + (1.0 - tax_rate) * d_to_e)
    ke = rf + beta_levered * erp + extra_equity_spread
    kd_after_tax = pre_tax_kd * (1.0 - tax_rate)
    wacc = equity_weight * ke + debt_to_total_cap * kd_after_tax
    return {
        "rf": rf,
        "erp": erp,
        "beta_unlevered": beta_unlevered,
        "d_to_e": d_to_e,
        "beta_levered": beta_levered,
        "ke": ke,
        "pre_tax_kd": pre_tax_kd,
        "kd_after_tax": kd_after_tax,
        "debt_weight": debt_to_total_cap,
        "equity_weight": equity_weight,
        "wacc": wacc,
    }


SCENARIO_WACC_PARAMS = {
    # Rf grounded in 01_industry_macro.md (Dec 21, 2026 10Y UST = 5.02%, Fed = 4.00%-4.25%)
    # Kd grounded in 04_financial_analysis.md (secondary bond YTM 7.0%-8.0%, CDS ~287-300bps, Apollo 8.28%)
    "bear": dict(rf=0.0550, erp=0.0525, beta_unlevered=1.40, pre_tax_kd=0.0900, debt_to_total_cap=0.12),
    "base": dict(rf=0.0502, erp=0.0450, beta_unlevered=1.30, pre_tax_kd=0.0760, debt_to_total_cap=0.08),
    "bull": dict(rf=0.0400, erp=0.0425, beta_unlevered=1.22, pre_tax_kd=0.0650, debt_to_total_cap=0.06),
}


# ---------------------------------------------------------------------------
# 2. Trading Comps (Verified Late-Dec 2026) & Precedent Benchmarks
# ---------------------------------------------------------------------------
TRADING_COMPS = {
    "aerospace_defense": [
        {"ticker": "LMT", "name": "Lockheed Martin", "ev_ebitda_ttm": 14.48, "ev_sales_ttm": 2.01, "ev_sales_fwd": None, "note": "Finviz/SA Dec 2026 (SA EV/EBITDA 16.12x)"},
        {"ticker": "NOC", "name": "Northrop Grumman", "ev_ebitda_ttm": 15.49, "ev_sales_ttm": 2.19, "ev_sales_fwd": None, "note": "Finviz Dec 23, 2026"},
        {"ticker": "RTX", "name": "RTX Corp", "ev_ebitda_ttm": 20.96, "ev_sales_ttm": 3.30, "ev_sales_fwd": None, "note": "Finviz Dec 2026 (SA EV/EBITDA 18.57x)"},
        {"ticker": "LHX", "name": "L3Harris Tech", "ev_ebitda_ttm": 15.51, "ev_sales_ttm": 2.58, "ev_sales_fwd": None, "note": "Finviz Dec 2026"},
        {"ticker": "RKLB", "name": "Rocket Lab (pf IRDM)", "ev_ebitda_ttm": None, "ev_sales_ttm": 38.08, "ev_sales_fwd": 13.44, "note": "Finviz / SA Dec 19, 2026 (FY27E pf Iridium)"},
    ],
    "satellite_telecom": [
        {"ticker": "TMUS", "name": "T-Mobile US", "ev_ebitda_ttm": 8.45, "ev_sales_ttm": 3.15, "ev_sales_fwd": None, "note": "Finviz Dec 2026 (SA 8.38x)"},
        {"ticker": "VZ", "name": "Verizon", "ev_ebitda_ttm": 7.54, "ev_sales_ttm": 2.86, "ev_sales_fwd": None, "note": "Finviz Dec 2026 (SA 7.74x)"},
        {"ticker": "T", "name": "AT&T", "ev_ebitda_ttm": 7.28, "ev_sales_ttm": None, "ev_sales_fwd": None, "note": "StockAnalysis Dec 2026"},
        {"ticker": "VSAT", "name": "Viasat", "ev_ebitda_ttm": 9.69, "ev_sales_ttm": 2.95, "ev_sales_fwd": None, "note": "Finviz Dec 2026 (SA 10.33x)"},
        {"ticker": "ETL.PA", "name": "Eutelsat (OneWeb)", "ev_ebitda_ttm": 5.68, "ev_sales_ttm": 2.90, "ev_sales_fwd": None, "note": "Derived EV EUR 3.59B / FY26 Adj EBITDA EUR 632.4M, Rev EUR 1.24B"},
        {"ticker": "ASTS", "name": "AST SpaceMobile", "ev_ebitda_ttm": None, "ev_sales_ttm": 71.48, "ev_sales_fwd": 24.64, "note": "GuruFocus TTM P/S Dec 21, 2026; SA FY27E range 8.67x-53.57x"},
    ],
    "ai_cloud_software": [
        {"ticker": "NVDA", "name": "NVIDIA", "ev_ebitda_ttm": 13.75, "ev_sales_ttm": 9.24, "ev_sales_fwd": None, "note": "Finviz Dec 2026 (Mkt Cap $3.41T, EV $3.37T)"},
        {"ticker": "MSFT", "name": "Microsoft", "ev_ebitda_ttm": 17.22, "ev_sales_ttm": 10.20, "ev_sales_fwd": None, "note": "Finviz Dec 24, 2026 (Mkt Cap $3.47T, EV $3.53T)"},
        {"ticker": "GOOGL", "name": "Alphabet", "ev_ebitda_ttm": 18.60, "ev_sales_ttm": 7.34, "ev_sales_fwd": None, "note": "Finviz Dec 2026 (Mkt Cap $3.60T, EV $3.49T)"},
        {"ticker": "AMZN", "name": "Amazon", "ev_ebitda_ttm": 16.93, "ev_sales_ttm": 3.94, "ev_sales_fwd": None, "note": "Finviz Dec 2026"},
        {"ticker": "ORCL", "name": "Oracle", "ev_ebitda_ttm": 13.14, "ev_sales_ttm": 6.85, "ev_sales_fwd": 8.28, "note": "Finviz / SA Dec 16, 2026 (8.28x is Fwd EV/EBITDA)"},
        {"ticker": "CRWV", "name": "CoreWeave", "ev_ebitda_ttm": 17.35, "ev_sales_ttm": 9.38, "ev_sales_fwd": None, "note": "GuruFocus/Finviz Dec 2026 (Mkt Cap ~$30B, high debt)"},
        {"ticker": "ANT", "name": "Anthropic", "ev_ebitda_ttm": None, "ev_sales_ttm": 42.10, "ev_sales_fwd": None, "note": "Multiples.vc Dec 2026 ($2.1T-$2.15T Cap, $54B LTM rev)"},
    ],
}

PRECEDENT_BENCHMARKS = [
    {"event": "2025-12 Final Private Tender", "date": "2025-12-13", "per_share": 84.20, "valuation_b": 800.0, "basis": "Pre-split $421 / 5 (pre-xAI merger)"},
    {"event": "2026-02 xAI All-Stock Merger", "date": "2026-02-02", "per_share": None, "valuation_b": 1250.0, "basis": "SpaceX $1.0T + xAI $250B (~78x FY25 AI rev)"},
    {"event": "2026-06 Nasdaq IPO (SPCX)", "date": "2026-06-12", "per_share": 135.00, "valuation_b": 1770.0, "basis": "Gross $86.25B / Net $85.68B (638.9M sh)"},
    {"event": "2026-06 Post-IPO ATH (Intraday)", "date": "2026-06-16", "per_share": 225.64, "valuation_b": 2974.0, "basis": "~13.18B sh pre-Cursor"},
    {"event": "2026-08 Post-IPO ATL (Intraday)", "date": "2026-08-03", "per_share": 104.83, "valuation_b": 1382.0, "basis": "Post-IPO lockup & launch volatility"},
    {"event": "2026-08 Cursor (Anysphere) Acq.", "date": "2026-08-14", "per_share": None, "valuation_b": 60.0, "basis": "Nominal $60B / GAAP $42.5B (~15x Jun ARR $4B)"},
    {"event": "2026-12-24 Current Close Anchor", "date": "2026-12-24", "per_share": 155.15, "valuation_b": round(CURRENT_MKTCAP_B, 1), "basis": "13.581B Class A+B sh; EV $2.056T"},
]

SELL_SIDE_TARGETS = [
    {"firm": "BNP Paribas", "rating": "Underperform", "pt": 100.0},
    {"firm": "TD Cowen", "rating": "Buy", "pt": 224.0},
    {"firm": "Stifel", "rating": "Buy", "pt": 225.0},
    {"firm": "UBS", "rating": "Buy", "pt": 230.0},
    {"firm": "Wells Fargo", "rating": "Overweight", "pt": 240.0},
    {"firm": "Goldman Sachs", "rating": "Buy", "pt": 245.0},
    {"firm": "Citi", "rating": "Buy", "pt": 280.0},
    {"firm": "Barclays", "rating": "Overweight", "pt": 300.0},
    {"firm": "Morgan Stanley", "rating": "Overweight", "pt": 300.0},
    {"firm": "Cantor Fitzgerald", "rating": "Overweight", "pt": 345.0},
    {"firm": "J.P. Morgan", "rating": "Overweight", "pt": 500.0},
    {"firm": "Raymond James", "rating": "Strong Buy", "pt": 800.0},
]


# ---------------------------------------------------------------------------
# 3. SOTP Model (FY2028E Normalized Forward Basis + FY2027E Cross-Check)
# ---------------------------------------------------------------------------
def build_sotp_scenario(
    launch_rev: float,
    launch_ev_s: float,
    starlink_rev: float,
    starlink_ebitda_margin: float,
    starlink_ev_ebitda: float,
    starshield_rev: float,
    starshield_ev_s: float,
    si_compute_rev: float,
    si_compute_ev_s: float,
    si_sw_rev: float,
    si_sw_ev_s: float,
    x_rev: float,
    x_ev_s: float,
    starmind_prob: float,
    starmind_npv: float,
    deepspace_prob: float,
    deepspace_npv: float,
    gov_discount: float = DEFAULT_GOV_DISCOUNT,
    net_cash_b: float = NET_CASH_B,
    shares_b: float = SHARES_BASIC_B,
) -> Dict[str, Any]:
    """
    Compute SOTP Enterprise Value -> Equity Value -> Per-Share Value.
    Metrics are anchored on FY2028E forward run-rate for high-growth segments
    (discounted 0 years in headline SOTP multiple comparison, with FY2027E
    implied multiples cross-checked in report). Wait: to stay strictly
    consistent with Valuation Date Dec 2026, Base SOTP uses FY2027E revenue/EBITDA
    for near-term cash-flow businesses and explicit growth-adjusted forward multiples.
    """
    parts = {
        "launch_services": {
            "rev_2027e_b": launch_rev,
            "multiple_type": "EV/Sales (FY27E)",
            "multiple": launch_ev_s,
            "ev_b": launch_rev * launch_ev_s,
        },
        "starlink_connectivity": {
            "rev_2027e_b": starlink_rev,
            "ebitda_margin": starlink_ebitda_margin,
            "ebitda_2027e_b": starlink_rev * starlink_ebitda_margin,
            "multiple_type": "EV/EBITDA (FY27E)",
            "multiple": starlink_ev_ebitda,
            "ev_b": starlink_rev * starlink_ebitda_margin * starlink_ev_ebitda,
        },
        "starshield_gov_defense": {
            "rev_2027e_b": starshield_rev,
            "multiple_type": "EV/Sales (FY27E)",
            "multiple": starshield_ev_s,
            "ev_b": starshield_rev * starshield_ev_s,
        },
        "si_ai_compute_infra": {
            "rev_2027e_b": si_compute_rev,
            "multiple_type": "EV/Sales (FY27E)",
            "multiple": si_compute_ev_s,
            "ev_b": si_compute_rev * si_compute_ev_s,
        },
        "si_cursor_grok_sw": {
            "rev_2027e_b": si_sw_rev,
            "multiple_type": "EV/Sales (FY27E)",
            "multiple": si_sw_ev_s,
            "ev_b": si_sw_rev * si_sw_ev_s,
        },
        "si_x_platform": {
            "rev_2027e_b": x_rev,
            "multiple_type": "EV/Sales (FY27E)",
            "multiple": x_ev_s,
            "ev_b": x_rev * x_ev_s,
        },
        "optionality_starmind_ai1": {
            "prob": starmind_prob,
            "npv_if_success_b": starmind_npv,
            "multiple_type": "Prob-Weighted Real Option",
            "multiple": starmind_prob,
            "ev_b": starmind_prob * starmind_npv,
        },
        "optionality_deepspace_cislunar": {
            "prob": deepspace_prob,
            "npv_if_success_b": deepspace_npv,
            "multiple_type": "Prob-Weighted Real Option",
            "multiple": deepspace_prob,
            "ev_b": deepspace_prob * deepspace_npv,
        },
    }

    total_ev_b = sum(p["ev_b"] for p in parts.values())
    core_ev_b = total_ev_b - parts["optionality_starmind_ai1"]["ev_b"] - parts["optionality_deepspace_cislunar"]["ev_b"]
    optionality_ev_b = parts["optionality_starmind_ai1"]["ev_b"] + parts["optionality_deepspace_cislunar"]["ev_b"]

    eq_pre_gov_b = total_ev_b + net_cash_b
    ps_pre_gov = eq_pre_gov_b / shares_b

    gov_discount_amt_b = eq_pre_gov_b * gov_discount
    eq_post_gov_b = eq_pre_gov_b - gov_discount_amt_b
    ps_post_gov = eq_post_gov_b / shares_b

    total_rev_2027e_b = launch_rev + starlink_rev + starshield_rev + si_compute_rev + si_sw_rev + x_rev
    return {
        "parts": parts,
        "total_rev_2027e_b": total_rev_2027e_b,
        "core_ev_b": core_ev_b,
        "optionality_ev_b": optionality_ev_b,
        "enterprise_value_b": total_ev_b,
        "net_cash_b": net_cash_b,
        "equity_value_pre_gov_b": eq_pre_gov_b,
        "per_share_pre_gov": ps_pre_gov,
        "upside_pre_gov_pct": (ps_pre_gov / CURRENT_PRICE - 1.0) * 100.0,
        "gov_discount_rate": gov_discount,
        "gov_discount_amount_b": gov_discount_amt_b,
        "equity_value_post_gov_b": eq_post_gov_b,
        "per_share_post_gov": ps_post_gov,
        "upside_post_gov_pct": (ps_post_gov / CURRENT_PRICE - 1.0) * 100.0,
        "shares_b": shares_b,
        "implied_ev_sales_2027e": total_ev_b / total_rev_2027e_b,
        "per_share_near_term_fd_post_gov": eq_post_gov_b / SHARES_NEAR_TERM_FD_B,
        "per_share_extreme_fd_post_gov": eq_post_gov_b / SHARES_EXTREME_FD_B,
    }


SOTP_INPUTS = {
    # Bear: Starship V3 delayed, ARPU/churn hits Starlink, 90-day SI cancel cuts FY27E cloud to $65B,
    # CRWV-like leveraged multiple compression (3.5x), Cursor written down vs $60B deal ($42.25B ~ GAAP $42.5B),
    # X discounted to 2.0x legacy ad multiple, 0 optionality.
    "bear": dict(
        launch_rev=5.5, launch_ev_s=5.0,
        starlink_rev=21.0, starlink_ebitda_margin=0.56, starlink_ev_ebitda=22.0,
        starshield_rev=4.8, starshield_ev_s=10.0,
        si_compute_rev=65.0, si_compute_ev_s=3.5,
        si_sw_rev=6.5, si_sw_ev_s=6.5,
        x_rev=1.8, x_ev_s=2.0,
        starmind_prob=0.0, starmind_npv=0.0,
        deepspace_prob=0.0, deepspace_npv=0.0,
        gov_discount=0.25,  # Upper bound of 15%-25% in stress/conflict scenario
    ),
    # Base: Balanced ramp (total FY27E $146.4B vs Street $165B-$183B & Q1 27 ann. $140B).
    # Mature telecom TMUS trades ~8.5x EV/EBITDA (5% growth, 40% margin). Starlink grows >50% w/ 63% margin;
    # 38x FY27E EBITDA = $586.5B (23.9x FY27E Sales; ~10.5x FY30E Sales / ~18x FY30E EBITDA).
    # Starshield: 20x FY27E Sales = $116B (vs defense prime 2.4x, but ~40%+ growth & space monopoly).
    # SI Compute: 7.0x FY27E Sales on $98B (discount vs CRWV 9.4x & MSFT 10.2x due to Customer B 90-day clause & CapEx).
    # Cursor+Grok: 18.0x FY27E Sales on $9.5B (vs ANT 42.1x LTM, Cursor deal ~15x Jun ARR $4B).
    # X Platform: 3.5x FY27E Sales on $2.1B ($7.35B, reflecting stagnant ads & EU DSA overhang vs GOOGL 7.34x).
    "base": dict(
        launch_rev=6.5, launch_ev_s=9.0,
        starlink_rev=24.5, starlink_ebitda_margin=0.63, starlink_ev_ebitda=38.0,
        starshield_rev=5.8, starshield_ev_s=20.0,
        si_compute_rev=98.0, si_compute_ev_s=7.0,
        si_sw_rev=9.5, si_sw_ev_s=18.0,
        x_rev=2.1, x_ev_s=3.5,
        starmind_prob=0.12, starmind_npv=500.0,
        deepspace_prob=0.15, deepspace_npv=100.0,
        gov_discount=0.15,
    ),
    # Bull: Full Starship V3 cadence, 13 GW SI close to plan ($145B compute rev @ 9.5x),
    # D2C spectrum breakout, Cursor+Grok $14B @ 25x, X 5.5x ads, Starmind 25% weight.
    "bull": dict(
        launch_rev=8.0, launch_ev_s=15.0,
        starlink_rev=29.0, starlink_ebitda_margin=0.66, starlink_ev_ebitda=48.0,
        starshield_rev=7.2, starshield_ev_s=28.0,
        si_compute_rev=145.0, si_compute_ev_s=9.5,
        si_sw_rev=14.0, si_sw_ev_s=25.0,
        x_rev=2.4, x_ev_s=5.5,
        starmind_prob=0.25, starmind_npv=1000.0,
        deepspace_prob=0.30, deepspace_npv=200.0,
        gov_discount=0.10,  # Narrower discount if capital allocation proves high ROIC
    ),
}

# Peer-Anchored Disciplined SOTP sensitivity (bridging main SOTP down toward Base DCF)
PEER_ANCHORED_SOTP_INPUT = dict(
    launch_rev=6.5, launch_ev_s=6.0,
    starlink_rev=24.5, starlink_ebitda_margin=0.63, starlink_ev_ebitda=25.0,
    starshield_rev=5.8, starshield_ev_s=14.0,
    si_compute_rev=98.0, si_compute_ev_s=5.5,
    si_sw_rev=9.5, si_sw_ev_s=9.5,
    x_rev=2.1, x_ev_s=3.0,
    starmind_prob=0.0, starmind_npv=0.0,
    deepspace_prob=0.0, deepspace_npv=0.0,
    gov_discount=0.15,
    net_cash_b=YE2026_NET_CASH_B,
)


# ---------------------------------------------------------------------------
# 4. 10-Year 3-Scenario DCF Model (2027E-2036E)
# ---------------------------------------------------------------------------
def interp_path(points: List[float]) -> np.ndarray:
    """Return 10-year numpy array from explicit anchor points."""
    assert len(points) == 10, f"Expected 10 annual points, got {len(points)}"
    return np.array(points, dtype=float)


def get_dcf_assumptions(scenario: str) -> Dict[str, Any]:
    """
    Explicit 2027E-2036E segment revenue, EBIT margin, D&A, CapEx, and NWC build.
    Grounded in:
      - 01_industry_macro.md (TAM/SOM bounds for external launch, satcom, D2C, defense)
      - 03_business_competition.md (Amazon Leo/ASTS competition, Starlink ARPU/V3 deflation)
      - 04_financial_analysis.md (Q3 2026 actuals, Q4 CapEx $35-40B, Apollo $51.3B 2027 lease,
        GPU 4-5 yr short depreciation life, deferred rev NWC dynamics)
      - Note: 2027E CapEx includes cash PP&E + financed Apollo GPU asset additions (treating
        FCFF neutrally w.r.t. financing method so debt/lease principal is NOT double-counted).
    """
    if scenario == "base":
        return {
            "name": "Base Case",
            "launch_rev": interp_path([6.5, 8.2, 10.0, 11.8, 13.4, 14.8, 16.0, 17.0, 17.9, 18.7]),
            "starlink_rev": interp_path([24.5, 34.5, 45.0, 56.0, 67.5, 78.5, 88.5, 97.0, 104.5, 111.0]),
            "starshield_rev": interp_path([5.8, 8.2, 11.0, 14.0, 17.0, 19.8, 22.4, 24.7, 26.8, 28.6]),
            "si_compute_rev": interp_path([98.0, 145.0, 178.0, 198.0, 212.0, 224.0, 234.0, 243.0, 251.0, 258.0]),
            "si_sw_rev": interp_path([9.5, 14.5, 20.0, 26.0, 32.0, 37.5, 42.5, 47.0, 51.0, 54.5]),
            "x_rev": interp_path([2.1, 2.3, 2.5, 2.7, 2.9, 3.0, 3.1, 3.2, 3.3, 3.4]),
            # Segment EBIT margins (post-D&A & post-recurring SBC; anchored to Q3 2026 normalized:
            # Connectivity ex-refund ~42.1%, SI ex-$1.22B Cursor acq SBC ~21.8%, Space -0.4%)
            "launch_ebit_m": interp_path([0.05, 0.11, 0.16, 0.20, 0.23, 0.25, 0.26, 0.27, 0.27, 0.27]),
            "starlink_ebit_m": interp_path([0.42, 0.43, 0.44, 0.44, 0.43, 0.43, 0.42, 0.42, 0.41, 0.41]),
            "starshield_ebit_m": interp_path([0.33, 0.34, 0.35, 0.35, 0.35, 0.34, 0.34, 0.33, 0.33, 0.33]),
            "si_compute_ebit_m": interp_path([0.21, 0.23, 0.25, 0.26, 0.26, 0.25, 0.25, 0.24, 0.24, 0.24]),
            "si_sw_ebit_m": interp_path([0.14, 0.22, 0.29, 0.34, 0.37, 0.39, 0.40, 0.41, 0.42, 0.42]),
            "x_ebit_m": interp_path([0.15, 0.18, 0.20, 0.22, 0.23, 0.24, 0.24, 0.25, 0.25, 0.25]),
            # D&A % of segment rev (Q3 2026: Space 10.5%, Conn 18.8%, SI 32.7% tapering w/ scale)
            "space_da_pct": interp_path([0.12, 0.12, 0.11, 0.11, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10]),
            "conn_da_pct": interp_path([0.18, 0.16, 0.15, 0.14, 0.13, 0.12, 0.12, 0.11, 0.11, 0.11]),
            "si_da_pct": interp_path([0.26, 0.25, 0.23, 0.21, 0.20, 0.19, 0.18, 0.18, 0.17, 0.17]),
            # Total CapEx ($B): FY2027E includes Apollo $51.3B GPU facility additions + cash CapEx;
            # tapers to ~1.0x D&A in 2036E (steady-state reinvestment consistency: D&A ~$71B vs CapEx ~$71B)
            "capex_space_conn": interp_path([16.0, 17.5, 17.0, 16.5, 16.5, 16.5, 16.5, 17.0, 17.0, 17.5]),
            "capex_si": interp_path([108.0, 96.0, 74.0, 62.0, 56.0, 54.0, 53.0, 53.0, 53.5, 54.0]),
            "nwc_pct_delta_rev": interp_path([-0.03, -0.02, -0.01, 0.00, 0.01, 0.01, 0.01, 0.01, 0.01, 0.01]),
            "terminal_growth": 0.030,
            "exit_ev_ebitda_multiple": 11.5,  # Rate-regime-adjusted blend (defense 15x, telecom 8x, cloud 13x)
            "optionality_ev_b": 75.0,  # Ring-fenced prob-weighted Starmind ($60B) + Cislunar ($15B)
            "gov_discount": 0.15,
            "wacc_params": SCENARIO_WACC_PARAMS["base"],
        }
    if scenario == "bear":
        return {
            "name": "Bear Case",
            "launch_rev": interp_path([5.5, 6.2, 7.0, 7.8, 8.5, 9.1, 9.6, 10.0, 10.4, 10.7]),
            "starlink_rev": interp_path([21.0, 26.0, 31.0, 35.5, 40.0, 44.0, 47.5, 50.5, 53.0, 55.0]),
            "starshield_rev": interp_path([4.8, 5.8, 6.8, 7.8, 8.7, 9.5, 10.2, 10.8, 11.3, 11.7]),
            "si_compute_rev": interp_path([65.0, 82.0, 92.0, 98.0, 101.0, 103.0, 105.0, 106.0, 107.0, 108.0]),
            "si_sw_rev": interp_path([6.5, 8.5, 10.5, 12.0, 13.2, 14.2, 15.0, 15.6, 16.1, 16.5]),
            "x_rev": interp_path([1.8, 1.8, 1.8, 1.9, 1.9, 1.9, 1.9, 2.0, 2.0, 2.0]),
            "launch_ebit_m": interp_path([-0.06, 0.00, 0.05, 0.09, 0.12, 0.14, 0.15, 0.16, 0.16, 0.16]),
            "starlink_ebit_m": interp_path([0.35, 0.34, 0.33, 0.32, 0.31, 0.31, 0.30, 0.30, 0.29, 0.29]),
            "starshield_ebit_m": interp_path([0.25, 0.25, 0.24, 0.23, 0.23, 0.22, 0.22, 0.21, 0.21, 0.21]),
            "si_compute_ebit_m": interp_path([0.08, 0.11, 0.13, 0.14, 0.15, 0.15, 0.15, 0.15, 0.14, 0.14]),
            "si_sw_ebit_m": interp_path([0.00, 0.08, 0.15, 0.19, 0.22, 0.24, 0.25, 0.26, 0.26, 0.26]),
            "x_ebit_m": interp_path([0.08, 0.09, 0.10, 0.10, 0.11, 0.11, 0.12, 0.12, 0.12, 0.12]),
            "space_da_pct": interp_path([0.14, 0.14, 0.13, 0.13, 0.12, 0.12, 0.12, 0.11, 0.11, 0.11]),
            "conn_da_pct": interp_path([0.19, 0.18, 0.17, 0.16, 0.15, 0.14, 0.14, 0.13, 0.13, 0.13]),
            "si_da_pct": interp_path([0.27, 0.26, 0.24, 0.22, 0.21, 0.20, 0.19, 0.19, 0.18, 0.18]),
            # Rational CFO CapEx throttle if Customer B cancels in H1 2027 (still commits $72B in FY27E
            # incl. Apollo + signed obligations, then slashes growth CapEx to maintenance ~$23B-$25B)
            "capex_space_conn": interp_path([14.0, 12.5, 11.5, 11.0, 10.5, 10.0, 10.0, 10.0, 10.0, 10.0]),
            "capex_si": interp_path([72.0, 50.0, 36.0, 29.0, 26.0, 25.0, 24.0, 23.5, 23.5, 23.5]),
            "nwc_pct_delta_rev": interp_path([0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.02]),
            "terminal_growth": 0.020,
            "exit_ev_ebitda_multiple": 8.0,
            "optionality_ev_b": 0.0,
            "gov_discount": 0.25,
            "wacc_params": SCENARIO_WACC_PARAMS["bear"],
        }
    if scenario == "bull":
        return {
            "name": "Bull Case",
            "launch_rev": interp_path([8.0, 11.0, 14.2, 17.5, 20.5, 23.0, 25.5, 27.8, 30.0, 32.0]),
            "starlink_rev": interp_path([29.0, 44.0, 62.0, 82.0, 102.0, 121.0, 138.0, 153.0, 166.0, 178.0]),
            "starshield_rev": interp_path([7.2, 10.8, 15.0, 19.5, 24.5, 29.5, 34.5, 39.0, 43.0, 46.5]),
            "si_compute_rev": interp_path([145.0, 235.0, 300.0, 350.0, 385.0, 412.0, 434.0, 452.0, 468.0, 482.0]),
            "si_sw_rev": interp_path([14.0, 23.0, 34.0, 46.0, 58.0, 70.0, 81.0, 91.0, 100.0, 108.0]),
            "x_rev": interp_path([2.4, 2.8, 3.2, 3.6, 4.0, 4.4, 4.7, 5.0, 5.3, 5.5]),
            "launch_ebit_m": interp_path([0.12, 0.20, 0.26, 0.30, 0.33, 0.35, 0.36, 0.36, 0.37, 0.37]),
            "starlink_ebit_m": interp_path([0.44, 0.46, 0.48, 0.49, 0.50, 0.50, 0.49, 0.49, 0.48, 0.48]),
            "starshield_ebit_m": interp_path([0.36, 0.38, 0.40, 0.41, 0.41, 0.40, 0.40, 0.40, 0.39, 0.39]),
            "si_compute_ebit_m": interp_path([0.24, 0.27, 0.30, 0.31, 0.32, 0.32, 0.31, 0.31, 0.30, 0.30]),
            "si_sw_ebit_m": interp_path([0.20, 0.30, 0.38, 0.43, 0.46, 0.48, 0.49, 0.50, 0.50, 0.50]),
            "x_ebit_m": interp_path([0.20, 0.25, 0.28, 0.30, 0.32, 0.33, 0.33, 0.34, 0.34, 0.34]),
            "space_da_pct": interp_path([0.12, 0.11, 0.10, 0.09, 0.09, 0.09, 0.08, 0.08, 0.08, 0.08]),
            "conn_da_pct": interp_path([0.16, 0.14, 0.12, 0.11, 0.10, 0.10, 0.09, 0.09, 0.09, 0.09]),
            "si_da_pct": interp_path([0.23, 0.21, 0.19, 0.18, 0.17, 0.16, 0.16, 0.15, 0.15, 0.15]),
            "capex_space_conn": interp_path([17.5, 20.0, 20.0, 20.0, 20.0, 20.5, 21.0, 21.5, 22.0, 22.5]),
            "capex_si": interp_path([148.0, 142.0, 118.0, 102.0, 94.0, 91.0, 90.0, 90.0, 90.5, 91.0]),
            "nwc_pct_delta_rev": interp_path([-0.04, -0.03, -0.02, -0.01, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00]),
            "terminal_growth": 0.035,
            "exit_ev_ebitda_multiple": 14.0,
            "optionality_ev_b": 310.0,  # Starmind 25%x$1,000B + Cislunar 30%x$200B
            "gov_discount": 0.10,
            "wacc_params": SCENARIO_WACC_PARAMS["bull"],
        }
    raise ValueError(f"Unknown scenario: {scenario}")


def run_dcf(
    assumptions: Dict[str, Any],
    wacc_override: float | None = None,
    tgr_override: float | None = None,
    si_rev_scale: float = 1.0,
    starlink_margin_shift: float = 0.0,
    gov_discount_override: float | None = None,
    exit_mult_override: float | None = None,
    net_cash_b: float = YE2026_NET_CASH_B,
    shares_b: float = SHARES_BASIC_B,
) -> Dict[str, Any]:
    """Run 10-year unlevered FCFF DCF with Gordon Growth & Exit EV/EBITDA cross-check."""
    wacc_info = compute_wacc(**assumptions["wacc_params"])
    wacc = wacc_info["wacc"] if wacc_override is None else wacc_override
    tgr = assumptions["terminal_growth"] if tgr_override is None else tgr_override
    gov_disc = assumptions["gov_discount"] if gov_discount_override is None else gov_discount_override
    exit_mult = assumptions["exit_ev_ebitda_multiple"] if exit_mult_override is None else exit_mult_override

    if wacc <= tgr + 0.005:
        raise ValueError(f"WACC ({wacc:.4f}) must exceed terminal growth ({tgr:.4f}) by >0.5%.")

    launch_r = assumptions["launch_rev"]
    starlink_r = assumptions["starlink_rev"]
    starshield_r = assumptions["starshield_rev"]
    si_comp_r = assumptions["si_compute_rev"] * si_rev_scale
    si_sw_r = assumptions["si_sw_rev"] * si_rev_scale
    x_r = assumptions["x_rev"]

    total_rev = launch_r + starlink_r + starshield_r + si_comp_r + si_sw_r + x_r

    starlink_m = np.clip(assumptions["starlink_ebit_m"] + starlink_margin_shift, 0.05, 0.70)

    ebit = (
        launch_r * assumptions["launch_ebit_m"]
        + starlink_r * starlink_m
        + starshield_r * assumptions["starshield_ebit_m"]
        + si_comp_r * assumptions["si_compute_ebit_m"]
        + si_sw_r * assumptions["si_sw_ebit_m"]
        + x_r * assumptions["x_ebit_m"]
    )
    da = (
        launch_r * assumptions["space_da_pct"]
        + (starlink_r + starshield_r) * assumptions["conn_da_pct"]
        + (si_comp_r + si_sw_r + x_r) * assumptions["si_da_pct"]
    )
    ebitda = ebit + da
    nopat = ebit * (1.0 - TAX_RATE)

    # CapEx scales sub-linearly with SI revenue scale to keep asset intensity realistic
    capex_si_scaled = assumptions["capex_si"] * (0.35 + 0.65 * si_rev_scale)
    capex = assumptions["capex_space_conn"] + capex_si_scaled

    rev_prev = np.concatenate([[HISTORICAL["FY2026E_base"]["rev"]], total_rev[:-1]])
    delta_rev = total_rev - rev_prev
    delta_nwc = delta_rev * assumptions["nwc_pct_delta_rev"]

    fcff = nopat + da - capex - delta_nwc

    # Mid-year discounting convention for operating cash flows, end-year for terminal value
    t_idx = np.arange(1, 11, dtype=float)
    df_mid = (1.0 + wacc) ** (-(t_idx - 0.5))
    pv_fcff = fcff * df_mid
    sum_pv_fcff = float(np.sum(pv_fcff))

    # Gordon Growth Terminal Value (applied at year 10 end)
    tv_gordon = float(fcff[-1] * (1.0 + tgr) / (wacc - tgr))
    pv_tv_gordon = tv_gordon / ((1.0 + wacc) ** 10.0)

    # Exit EV/EBITDA Cross-Check (applied to year 10 EBITDA)
    tv_exit = float(ebitda[-1] * exit_mult)
    pv_tv_exit = tv_exit / ((1.0 + wacc) ** 10.0)

    opt_ev = float(assumptions["optionality_ev_b"])

    core_ev_gordon = sum_pv_fcff + pv_tv_gordon
    total_ev_gordon = core_ev_gordon + opt_ev
    eq_pre_gov_gordon = total_ev_gordon + net_cash_b
    ps_pre_gov_gordon = eq_pre_gov_gordon / shares_b
    eq_post_gov_gordon = eq_pre_gov_gordon * (1.0 - gov_disc)
    ps_post_gov_gordon = eq_post_gov_gordon / shares_b

    core_ev_exit = sum_pv_fcff + pv_tv_exit
    total_ev_exit = core_ev_exit + opt_ev
    eq_pre_gov_exit = total_ev_exit + net_cash_b
    ps_pre_gov_exit = eq_pre_gov_exit / shares_b
    eq_post_gov_exit = eq_pre_gov_exit * (1.0 - gov_disc)
    ps_post_gov_exit = eq_post_gov_exit / shares_b

    # Implied perpetuity growth of Exit Multiple TV
    implied_tgr_from_exit = (tv_exit * wacc - fcff[-1]) / (tv_exit + fcff[-1])
    # Implied exit multiple of Gordon Growth TV
    implied_exit_mult_from_gordon = tv_gordon / ebitda[-1]

    schedule = []
    for i, yr in enumerate(YEARS):
        schedule.append({
            "year": yr,
            "launch_rev_b": round(float(launch_r[i]), 2),
            "starlink_rev_b": round(float(starlink_r[i]), 2),
            "starshield_rev_b": round(float(starshield_r[i]), 2),
            "si_compute_rev_b": round(float(si_comp_r[i]), 2),
            "si_sw_rev_b": round(float(si_sw_r[i]), 2),
            "x_rev_b": round(float(x_r[i]), 2),
            "total_rev_b": round(float(total_rev[i]), 2),
            "ebit_b": round(float(ebit[i]), 2),
            "ebit_margin_pct": round(float(ebit[i] / total_rev[i] * 100.0), 2),
            "da_b": round(float(da[i]), 2),
            "ebitda_b": round(float(ebitda[i]), 2),
            "ebitda_margin_pct": round(float(ebitda[i] / total_rev[i] * 100.0), 2),
            "nopat_b": round(float(nopat[i]), 2),
            "capex_b": round(float(capex[i]), 2),
            "delta_nwc_b": round(float(delta_nwc[i]), 2),
            "fcff_b": round(float(fcff[i]), 2),
            "fcf_margin_pct": round(float(fcff[i] / total_rev[i] * 100.0), 2),
            "pv_fcff_b": round(float(pv_fcff[i]), 2),
        })

    return {
        "scenario": assumptions["name"],
        "wacc_details": {k: round(v, 5) for k, v in wacc_info.items()},
        "wacc_used": wacc,
        "terminal_growth": tgr,
        "exit_ev_ebitda_multiple": exit_mult,
        "gov_discount_rate": gov_disc,
        "optionality_ev_b": opt_ev,
        "net_cash_b": net_cash_b,
        "shares_b": shares_b,
        "pv_fcff_sum_b": sum_pv_fcff,
        "terminal_value_gordon_b": tv_gordon,
        "pv_tv_gordon_b": pv_tv_gordon,
        "tv_pct_of_core_ev_gordon": pv_tv_gordon / core_ev_gordon * 100.0,
        "implied_exit_mult_from_gordon": implied_exit_mult_from_gordon,
        "core_ev_gordon_b": core_ev_gordon,
        "total_ev_gordon_b": total_ev_gordon,
        "equity_pre_gov_gordon_b": eq_pre_gov_gordon,
        "per_share_pre_gov_gordon": ps_pre_gov_gordon,
        "upside_pre_gov_gordon_pct": (ps_pre_gov_gordon / CURRENT_PRICE - 1.0) * 100.0,
        "equity_post_gov_gordon_b": eq_post_gov_gordon,
        "per_share_post_gov_gordon": ps_post_gov_gordon,
        "upside_post_gov_gordon_pct": (ps_post_gov_gordon / CURRENT_PRICE - 1.0) * 100.0,
        "terminal_value_exit_b": tv_exit,
        "pv_tv_exit_b": pv_tv_exit,
        "implied_tgr_from_exit": implied_tgr_from_exit,
        "total_ev_exit_b": total_ev_exit,
        "equity_pre_gov_exit_b": eq_pre_gov_exit,
        "per_share_pre_gov_exit": ps_pre_gov_exit,
        "equity_post_gov_exit_b": eq_post_gov_exit,
        "per_share_post_gov_exit": ps_post_gov_exit,
        "upside_post_gov_exit_pct": (ps_post_gov_exit / CURRENT_PRICE - 1.0) * 100.0,
        "per_share_near_term_fd_post_gov_gordon": eq_post_gov_gordon / SHARES_NEAR_TERM_FD_B,
        "per_share_extreme_fd_post_gov_gordon": eq_post_gov_gordon / SHARES_EXTREME_FD_B,
        "schedule": schedule,
    }


# ---------------------------------------------------------------------------
# 5. Governance Discount & Dilution / Apollo Lease Sensitivity
# ---------------------------------------------------------------------------
def build_governance_sensitivity(dcf_base_pre_gov_eq: float, sotp_base_pre_gov_eq: float) -> List[Dict[str, Any]]:
    rows = []
    for disc in [0.00, 0.10, 0.15, 0.20, 0.25]:
        dcf_eq = dcf_base_pre_gov_eq * (1.0 - disc)
        sotp_eq = sotp_base_pre_gov_eq * (1.0 - disc)
        rows.append({
            "gov_discount_pct": round(disc * 100.0, 1),
            "dcf_base_eq_b": round(dcf_eq, 2),
            "dcf_base_per_share": round(dcf_eq / SHARES_BASIC_B, 2),
            "dcf_vs_spot_pct": round((dcf_eq / SHARES_BASIC_B / CURRENT_PRICE - 1.0) * 100.0, 2),
            "sotp_base_eq_b": round(sotp_eq, 2),
            "sotp_base_per_share": round(sotp_eq / SHARES_BASIC_B, 2),
            "sotp_vs_spot_pct": round((sotp_eq / SHARES_BASIC_B / CURRENT_PRICE - 1.0) * 100.0, 2),
        })
    return rows


def build_pro_forma_bridge_sensitivity(base_ev_post_gov_note: float, base_eq_post_gov_b: float) -> List[Dict[str, Any]]:
    """
    Show incremental impact of Q4 2026E FCF roll-forward, pending obligations & dilution
    vs Q3 2026 reported balance sheet.
    Note: In DCF, Q4 2026E FCF (-$28.028B) is already deducted via YE2026_NET_CASH_B (+$22.983B),
    and Apollo & spectrum investments are captured in 2027E+ CapEx. In static SOTP, deducting
    Apollo debt WITHOUT crediting GPU earning asset would double-count, so labeled as stress only.
    Ungranted EIP/ESPP reserved pool is memo-only to avoid double-counting recurring SBC in EBIT.
    """
    apollo_prin = COMMITMENTS["apollo_gpu_lease_financed_principal_b"]
    apollo_prepay = COMMITMENTS["apollo_gpu_lease_prepayment_15pct_b"]
    echostar_cash = COMMITMENTS["echostar_cash_debt_payoff_max_b"] + COMMITMENTS["echostar_interest_support_2027_b"]
    grain_cash = COMMITMENTS["grain_800mhz_est_cash_b"]
    q4_fcf = Q4_2026E_FCF_ADJ_B  # -$28.028B
    eq_ye26 = base_eq_post_gov_b + q4_fcf * (1.0 - DEFAULT_GOV_DISCOUNT)

    return [
        {
            "basis": "Reported Q3 2026 BS (Static SOTP Primary)",
            "net_cash_adj_b": 0.0,
            "shares_b": round(SHARES_BASIC_B, 4),
            "post_gov_eq_b": round(base_eq_post_gov_b, 2),
            "per_share": round(base_eq_post_gov_b / SHARES_BASIC_B, 2),
            "note": "Cash+ST $89.86B - Debt/Leases $38.84B = +$51.01B; 13.581B sh",
        },
        {
            "basis": "+ Q4 2026E FCF Roll-Forward (YE2026 Net Cash +$22.98B)",
            "net_cash_adj_b": round(q4_fcf, 3),
            "shares_b": round(SHARES_BASIC_B, 4),
            "post_gov_eq_b": round(eq_ye26, 2),
            "per_share": round(eq_ye26 / SHARES_BASIC_B, 2),
            "note": "FY26E FCF -$63.00B minus 9M26 actual -$34.972B = -$28.028B (already in DCF!)",
        },
        {
            "basis": "+ Near-Term Dilution (EchoStar + Cursor S-8 + Trump Accts)",
            "net_cash_adj_b": round(q4_fcf, 3),
            "shares_b": round(SHARES_NEAR_TERM_FD_B, 4),
            "post_gov_eq_b": round(eq_ye26, 2),
            "per_share": round(eq_ye26 / SHARES_NEAR_TERM_FD_B, 2),
            "note": "+261.8M EchoStar + 71.1M Cursor S-8 + 9.2M Trump Accts (+2.5% sh)",
        },
        {
            "basis": "+ Spectrum Cash Commitments (EchoStar $9.3B + Grain ~$8.0B)",
            "net_cash_adj_b": round(q4_fcf - (echostar_cash + grain_cash), 2),
            "shares_b": round(SHARES_NEAR_TERM_FD_B, 4),
            "post_gov_eq_b": round(eq_ye26 - (echostar_cash + grain_cash) * (1.0 - DEFAULT_GOV_DISCOUNT), 2),
            "per_share": round((eq_ye26 - (echostar_cash + grain_cash) * (1.0 - DEFAULT_GOV_DISCOUNT)) / SHARES_NEAR_TERM_FD_B, 2),
            "note": "Assumes spectrum licenses yield NPV >= cost; stress check only",
        },
        {
            "basis": "Stress: Deduct Apollo $43.6B Principal + $7.7B Prepay (No Asset Credit)",
            "net_cash_adj_b": round(q4_fcf - (apollo_prin + apollo_prepay), 2),
            "shares_b": round(SHARES_NEAR_TERM_FD_B, 4),
            "post_gov_eq_b": round(eq_ye26 - (apollo_prin + apollo_prepay), 2),
            "per_share": round((eq_ye26 - (apollo_prin + apollo_prepay)) / SHARES_NEAR_TERM_FD_B, 2),
            "note": "Conservative floor; GPUs already in DCF CapEx / SOTP asset base",
        },
        {
            "basis": "Memo: Pool Cap incl. 2024 EIP/ESPP Reserved (0.3249B sh)",
            "net_cash_adj_b": round(q4_fcf, 3),
            "shares_b": round(SHARES_POOL_CAP_B, 4),
            "post_gov_eq_b": round(eq_ye26, 2),
            "per_share": round(eq_ye26 / SHARES_POOL_CAP_B, 2),
            "note": "Ungranted pool per 2026-06-15 8-K; NOT in primary DCF to avoid double-counting SBC",
        },
        {
            "basis": "Extreme Dilution incl. Musk 1.302B Perf Shares (ex-ungranted pool)",
            "net_cash_adj_b": round(q4_fcf, 3),
            "shares_b": round(SHARES_EXTREME_FD_B, 4),
            "post_gov_eq_b": round(eq_ye26, 2),
            "per_share": round(eq_ye26 / SHARES_EXTREME_FD_B, 2),
            "note": "Only vests at extreme Mars/100 TW & $0.5T-$7.5T mkt cap hurdles",
        },
        {
            "basis": "Memo: Max Pool + Musk Contingent (15.550B sh)",
            "net_cash_adj_b": round(q4_fcf, 3),
            "shares_b": round(SHARES_POOL_EXTREME_B, 4),
            "post_gov_eq_b": round(eq_ye26, 2),
            "per_share": round(eq_ye26 / SHARES_POOL_EXTREME_B, 2),
            "note": "Theoretical ceiling; memo only (do not double-count with SBC expense)",
        },
    ]


# ---------------------------------------------------------------------------
# 6. 2D Sensitivity Matrices
# ---------------------------------------------------------------------------
def build_sensitivities(base_assumptions: Dict[str, Any]) -> Dict[str, Any]:
    base_wacc = compute_wacc(**base_assumptions["wacc_params"])["wacc"]
    wacc_grid = [round(base_wacc + d, 5) for d in (-0.020, -0.010, 0.000, 0.010, 0.020)]
    tgr_grid = [0.020, 0.025, 0.030, 0.035, 0.040]
    wacc_tgr_matrix = []
    for w in wacc_grid:
        row = []
        for g in tgr_grid:
            res = run_dcf(base_assumptions, wacc_override=w, tgr_override=g)
            row.append(round(res["per_share_post_gov_gordon"], 2))
        wacc_tgr_matrix.append(row)

    si_scales = [0.60, 0.80, 1.00, 1.20, 1.40]
    sl_margin_shifts = [-0.10, -0.05, 0.00, 0.05, 0.08]
    si_sl_matrix = []
    for s in si_scales:
        row = []
        for m_shift in sl_margin_shifts:
            res = run_dcf(base_assumptions, si_rev_scale=s, starlink_margin_shift=m_shift)
            row.append(round(res["per_share_post_gov_gordon"], 2))
        si_sl_matrix.append(row)

    # Implied WACC equivalent to -15% gov discount (no double-counting check)
    base_pre_gov = run_dcf(base_assumptions)["per_share_pre_gov_gordon"]
    base_post_gov = run_dcf(base_assumptions)["per_share_post_gov_gordon"]
    eq_wacc = base_wacc
    for trial_w in np.linspace(base_wacc, 0.16, 400):
        val = run_dcf(base_assumptions, wacc_override=float(trial_w), gov_discount_override=0.0)["per_share_pre_gov_gordon"]
        if val <= base_post_gov:
            eq_wacc = float(trial_w)
            break

    # Reverse-DCF: what is priced in at $155.15?
    bull_assumptions = get_dcf_assumptions("bull")

    def solve_implied_wacc(assump: Dict[str, Any], gov_disc: float) -> float:
        for tw in np.linspace(0.055, 0.145, 900):
            if tw <= assump["terminal_growth"] + 0.006:
                continue
            ps = run_dcf(assump, wacc_override=float(tw), gov_discount_override=gov_disc)["per_share_post_gov_gordon"]
            if ps <= CURRENT_PRICE:
                return round(float(tw) * 100.0, 2)
        return float("nan")

    def solve_implied_si_scale(assump: Dict[str, Any], gov_disc: float) -> Tuple[float, float]:
        for s in np.linspace(1.0, 4.0, 600):
            res = run_dcf(assump, si_rev_scale=float(s), gov_discount_override=gov_disc)
            if res["per_share_post_gov_gordon"] >= CURRENT_PRICE:
                return round(float(s), 2), round(res["schedule"][-1]["total_rev_b"], 1)
        return float("nan"), float("nan")

    si_s_pre, rev36_pre = solve_implied_si_scale(base_assumptions, 0.0)
    si_s_post, rev36_post = solve_implied_si_scale(base_assumptions, 0.15)

    # Stress test: 2036E SI maintenance CapEx under shorter 4-year GPU refresh cycle (Memo Only)
    # Note: Base SI CapEx in 2036E is $54.0B (~17.1% of SI rev), reflecting blended asset life
    # (long-lived land/shells/power 15-30yr + GPUs 4-5yr). Below tests $75B blended & $89B extreme.
    def compute_si_maint_stress(si_capex_2036_target: float, label: str) -> Dict[str, Any]:
        stressed = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in base_assumptions.items()}
        # Ramp SI maintenance CapEx smoothly over 2032E-2036E (indices 5..9) while keeping D&A matched in 2036E
        base_2036_si_capex = float(base_assumptions["capex_si"][-1])
        delta_2036 = si_capex_2036_target - base_2036_si_capex
        ramp = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
        stressed["capex_si"] = base_assumptions["capex_si"] + delta_2036 * ramp
        # Note: in unlevered FCFF, incremental CapEx (with EBIT unchanged) directly cuts cash flow;
        # matching D&A in steady-state (real economic wear-and-tear) cancels out (+DA - DA), leaving
        # net tax shield of higher D&A if EBIT falls. Here we show pure cash-drag (holding EBIT constant)
        # AND note after-tax impact cleanly in prose.
        base_res = run_dcf(base_assumptions)
        st_res = run_dcf(stressed)
        return {
            "label": label,
            "si_capex_2036_b": round(si_capex_2036_target, 1),
            "delta_si_capex_2036_b": round(delta_2036, 1),
            "fcff_2036_b": st_res["schedule"][-1]["fcff_b"],
            "delta_fcff_2036_b": round(st_res["schedule"][-1]["fcff_b"] - base_res["schedule"][-1]["fcff_b"], 2),
            "pre_gov_per_share": round(st_res["per_share_pre_gov_gordon"], 2),
            "post_gov_15pct_per_share": round(st_res["per_share_post_gov_gordon"], 2),
            "delta_post_gov_per_share": round(st_res["per_share_post_gov_gordon"] - base_res["per_share_post_gov_gordon"], 2),
            "vs_spot_pct": round(st_res["upside_post_gov_gordon_pct"], 2),
        }

    si_gpu_4yr_maint_stress = {
        "note": "Memo stress: Base 2036E SI CapEx=$54.0B (blended power/shell 15-30yr + GPU 4-5yr). Pure cash-drag test holding EBIT flat.",
        "base_si_capex_2036_b": 54.0,
        "base_post_gov_15pct_per_share": round(base_post_gov, 2),
        "cases": [
            compute_si_maint_stress(75.0, "Blended Shorter-Cycle ($75B/yr 2036E SI CapEx)"),
            compute_si_maint_stress(89.0, "Red-Team 4-Yr Pure-GPU Extreme ($89B/yr 2036E SI CapEx)"),
        ],
    }

    return {
        "wacc_vs_tgr": {
            "wacc_labels": [f"{w*100:.2f}%" for w in wacc_grid],
            "wacc_values": wacc_grid,
            "tgr_labels": [f"{g*100:.1f}%" for g in tgr_grid],
            "tgr_values": tgr_grid,
            "per_share_post_gov_15pct": wacc_tgr_matrix,
        },
        "si_scale_vs_starlink_margin": {
            "si_scale_labels": [f"{s:.1f}x" for s in si_scales],
            "si_scale_values": si_scales,
            "starlink_margin_shift_labels": [f"{(0.42+m)*100:.0f}% (~{m*100:+.0f}pp)" for m in sl_margin_shifts],
            "starlink_margin_shifts": sl_margin_shifts,
            "per_share_post_gov_15pct": si_sl_matrix,
        },
        "gov_discount_wacc_equivalence": {
            "base_wacc_pct": round(base_wacc * 100.0, 2),
            "base_pre_gov_per_share": round(base_pre_gov, 2),
            "base_post_15pct_gov_per_share": round(base_post_gov, 2),
            "equivalent_wacc_pct": round(eq_wacc * 100.0, 2),
            "implied_wacc_bps_spread": round((eq_wacc - base_wacc) * 10000.0, 0),
        },
        "reverse_dcf_at_spot": {
            "spot_price": CURRENT_PRICE,
            "implied_wacc_base_cf_0pct_gov": solve_implied_wacc(base_assumptions, 0.0),
            "implied_wacc_base_cf_15pct_gov": solve_implied_wacc(base_assumptions, 0.15),
            "implied_wacc_bull_cf_0pct_gov": solve_implied_wacc(bull_assumptions, 0.0),
            "implied_wacc_bull_cf_10pct_gov": solve_implied_wacc(bull_assumptions, 0.10),
            "implied_si_scale_base_wacc_0pct_gov": si_s_pre,
            "implied_2036e_rev_base_wacc_0pct_gov_b": rev36_pre,
            "implied_si_scale_base_wacc_15pct_gov": si_s_post,
            "implied_2036e_rev_base_wacc_15pct_gov_b": rev36_post,
        },
        "si_gpu_4yr_maint_stress": si_gpu_4yr_maint_stress,
    }


# ---------------------------------------------------------------------------
# 7. Monte Carlo Simulation (10,000 Draws)
# ---------------------------------------------------------------------------
def run_monte_carlo(base_assumptions: Dict[str, Any], n_draws: int = 10000, seed: int = 42) -> Dict[str, Any]:
    """
    Correlated/independent realistic factor draws over Base DCF:
      - WACC: Normal(10.9%, 1.15%), clipped [8.2%, 14.5%]
      - Terminal Growth: Normal(3.0%, 0.55%), clipped [1.5%, 4.2%]
      - SI Revenue Scale: Lognormal centered ~0.98 (captures 90-day cancel downside & 13GW+ upside)
      - Starlink EBIT Margin Shift: Normal(0.0, 0.045), clipped [-0.12, +0.09]
      - SI EBIT Margin Shift: Normal(0.0, 0.045), clipped [-0.12, +0.10]
      - Optionality EV ($B): Triangular(0, 65, 360)
      - Governance Discount: Uniform(0.10, 0.25)
    """
    rng = np.random.default_rng(seed)

    base_wacc = compute_wacc(**base_assumptions["wacc_params"])["wacc"]
    wacc_draws = np.clip(rng.normal(base_wacc, 0.0115, n_draws), 0.082, 0.145)
    tgr_draws = np.clip(rng.normal(0.030, 0.0055, n_draws), 0.015, 0.042)
    # Mild negative correlation between SI success and governance discount? Keep independent/conservative
    si_scale_draws = np.clip(rng.lognormal(mean=-0.03, sigma=0.25, size=n_draws), 0.45, 1.85)
    sl_m_shift_draws = np.clip(rng.normal(0.0, 0.045, n_draws), -0.12, 0.09)
    si_m_shift_draws = np.clip(rng.normal(0.0, 0.045, n_draws), -0.12, 0.10)
    opt_draws = rng.triangular(0.0, 65.0, 360.0, size=n_draws)
    gov_draws = rng.uniform(0.10, 0.25, size=n_draws)

    # Vectorize DCF across all 10,000 draws for instant execution
    t_idx = np.arange(1, 11, dtype=float)[None, :]  # (1, 10)
    df_mid = (1.0 + wacc_draws[:, None]) ** (-(t_idx - 0.5))  # (N, 10)
    df_end10 = (1.0 + wacc_draws) ** (-10.0)

    launch_r = base_assumptions["launch_rev"][None, :]
    starlink_r = base_assumptions["starlink_rev"][None, :]
    starshield_r = base_assumptions["starshield_rev"][None, :]
    si_comp_r = base_assumptions["si_compute_rev"][None, :] * si_scale_draws[:, None]
    si_sw_r = base_assumptions["si_sw_rev"][None, :] * si_scale_draws[:, None]
    x_r = base_assumptions["x_rev"][None, :]
    tot_rev = launch_r + starlink_r + starshield_r + si_comp_r + si_sw_r + x_r

    sl_m = np.clip(base_assumptions["starlink_ebit_m"][None, :] + sl_m_shift_draws[:, None], 0.05, 0.70)
    si_cm = np.clip(base_assumptions["si_compute_ebit_m"][None, :] + si_m_shift_draws[:, None], -0.05, 0.40)
    si_sm = np.clip(base_assumptions["si_sw_ebit_m"][None, :] + si_m_shift_draws[:, None], -0.10, 0.55)

    ebit = (
        launch_r * base_assumptions["launch_ebit_m"][None, :]
        + starlink_r * sl_m
        + starshield_r * base_assumptions["starshield_ebit_m"][None, :]
        + si_comp_r * si_cm
        + si_sw_r * si_sm
        + x_r * base_assumptions["x_ebit_m"][None, :]
    )
    da = (
        launch_r * base_assumptions["space_da_pct"][None, :]
        + (starlink_r + starshield_r) * base_assumptions["conn_da_pct"][None, :]
        + (si_comp_r + si_sw_r + x_r) * base_assumptions["si_da_pct"][None, :]
    )
    nopat = ebit * (1.0 - TAX_RATE)
    capex = base_assumptions["capex_space_conn"][None, :] + base_assumptions["capex_si"][None, :] * (0.35 + 0.65 * si_scale_draws[:, None])

    rev_prev = np.concatenate([np.full((n_draws, 1), HISTORICAL["FY2026E_base"]["rev"]), tot_rev[:, :-1]], axis=1)
    delta_nwc = (tot_rev - rev_prev) * base_assumptions["nwc_pct_delta_rev"][None, :]
    fcff = nopat + da - capex - delta_nwc

    pv_fcff = np.sum(fcff * df_mid, axis=1)
    denom = np.maximum(wacc_draws - tgr_draws, 0.015)
    tv = fcff[:, -1] * (1.0 + tgr_draws) / denom
    pv_tv = tv * df_end10

    total_ev = pv_fcff + pv_tv + opt_draws
    eq_pre = total_ev + YE2026_NET_CASH_B
    eq_post = eq_pre * (1.0 - gov_draws)
    ps_pre = eq_pre / SHARES_BASIC_B
    ps_post = eq_post / SHARES_BASIC_B

    pcts = [5, 10, 25, 50, 75, 90, 95]
    return {
        "n_draws": n_draws,
        "seed": seed,
        "post_gov_per_share": {
            "mean": round(float(np.mean(ps_post)), 2),
            "std": round(float(np.std(ps_post)), 2),
            "median": round(float(np.median(ps_post)), 2),
            **{f"p{p}": round(float(np.percentile(ps_post, p)), 2) for p in pcts},
            "prob_above_current_price_pct": round(float(np.mean(ps_post > CURRENT_PRICE) * 100.0), 2),
            "prob_above_ipo_135_pct": round(float(np.mean(ps_post > 135.0) * 100.0), 2),
            "prob_above_200_pct": round(float(np.mean(ps_post > 200.0) * 100.0), 2),
            "prob_below_100_pct": round(float(np.mean(ps_post < 100.0) * 100.0), 2),
        },
        "pre_gov_per_share": {
            "mean": round(float(np.mean(ps_pre)), 2),
            "median": round(float(np.median(ps_pre)), 2),
            "p10": round(float(np.percentile(ps_pre, 10)), 2),
            "p25": round(float(np.percentile(ps_pre, 25)), 2),
            "p75": round(float(np.percentile(ps_pre, 75)), 2),
            "p90": round(float(np.percentile(ps_pre, 90)), 2),
            "prob_above_current_price_pct": round(float(np.mean(ps_pre > CURRENT_PRICE) * 100.0), 2),
        },
        "assumptions": {
            "wacc": f"Normal({base_wacc*100:.2f}%, 1.15%) clipped [8.2%, 14.5%]",
            "terminal_growth": "Normal(3.0%, 0.55%) clipped [1.5%, 4.2%]",
            "si_revenue_scale": "Lognormal(mu=-0.03, sigma=0.25) clipped [0.45x, 1.85x]",
            "starlink_ebit_margin_shift": "Normal(0, 4.5pp) clipped [-12pp, +9pp]",
            "si_ebit_margin_shift": "Normal(0, 4.5pp) clipped [-12pp, +10pp]",
            "optionality_ev_b": "Triangular($0B, $65B, $360B)",
            "governance_discount": "Uniform(10%, 25%)",
        },
    }


# ---------------------------------------------------------------------------
# 8. Chart Generation (English-Only Labels, Agg Backend, Clean IB Styling)
# ---------------------------------------------------------------------------
NAVY = "#0B2545"
BLUE = "#1D5B79"
TEAL = "#2A9D8F"
AMBER = "#D99B26"
RED = "#C1121F"
SLATE = "#5C6B73"
LIGHT_GRAY = "#E8ECEF"


def setup_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "text.parse_math": False,
        "axes.edgecolor": "#CCCCCC",
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.color": "#E5E7EB",
        "grid.linewidth": 0.6,
        "grid.linestyle": "--",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "xtick.color": "#333333",
        "ytick.color": "#333333",
        "axes.titlesize": 12.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "legend.frameon": True,
        "legend.facecolor": "white",
        "legend.edgecolor": "#DDDDDD",
    })


def plot_football_field(summary: Dict[str, Any], out_path: Path) -> None:
    setup_style()
    dcf_b = summary["dcf"]["bear"]
    dcf_m = summary["dcf"]["base"]
    dcf_u = summary["dcf"]["bull"]
    sotp_b = summary["sotp"]["bear"]
    sotp_m = summary["sotp"]["base"]
    sotp_u = summary["sotp"]["bull"]
    mc = summary["monte_carlo"]["post_gov_per_share"]

    # Order bottom -> top
    items = [
        ("52W Trading Range\n(Post-IPO)", 104.83, 225.64, CURRENT_PRICE, SLATE, False, False),
        ("Wall Street Targets\n(BNP to JPM; RJ $800*)", 100.0, 500.0, 254.10, "#7C3AED", True, False),
        ("Monte Carlo (10k)\nP10-P90, Post-Gov", mc["p10"], mc["p90"], mc["median"], AMBER, False, False),
        ("SOTP Valuation\nPost-Gov Discount", sotp_b["per_share_post_gov"], sotp_u["per_share_post_gov"], sotp_m["per_share_post_gov"], BLUE, False, False),
        ("SOTP Valuation\nPre-Gov Discount", sotp_b["per_share_pre_gov"], sotp_u["per_share_pre_gov"], sotp_m["per_share_pre_gov"], "#64A6BD", False, False),
        ("10Y DCF (Exit Mult.)\nMEMO ONLY (g>GDP)", dcf_b["per_share_post_gov_exit"], dcf_u["per_share_post_gov_exit"], dcf_m["per_share_post_gov_exit"], "#9AA5B1", False, True),
        ("10Y DCF (GGM)\nPost-Gov Discount", dcf_b["per_share_post_gov_gordon"], dcf_u["per_share_post_gov_gordon"], dcf_m["per_share_post_gov_gordon"], TEAL, False, False),
        ("10Y DCF (GGM)\nPre-Gov Discount", dcf_b["per_share_pre_gov_gordon"], dcf_u["per_share_pre_gov_gordon"], dcf_m["per_share_pre_gov_gordon"], NAVY, False, False),
    ]

    fig, ax = plt.subplots(figsize=(12.2, 6.9), dpi=200)
    y_pos = np.arange(len(items))

    # Plot bars (Exit Multiple styled hatched/muted as Memo Only)
    for idx, (label, lo, hi, mid, color, clipped, is_memo) in enumerate(items):
        cap_hi = min(hi, 480.0)
        bar_width = cap_hi - lo
        ax.barh(
            idx, bar_width, left=lo, height=0.52, color=color,
            alpha=0.52 if is_memo else 0.86,
            edgecolor="#4A5568" if is_memo else "white",
            linestyle="--" if is_memo else "-",
            linewidth=1.0 if is_memo else 0.8,
            hatch="///" if is_memo else None,
            zorder=3,
        )
        if idx == 2:  # Highlight P25-P75 IQR on MC
            ax.barh(idx, mc["p75"] - mc["p25"], left=mc["p25"], height=0.52, color="#B7791F", alpha=0.95, edgecolor="white", linewidth=0.8, zorder=4)
        # Midpoint / Base marker
        ax.plot(mid, idx, marker="D", markersize=6.8, color="white", markeredgecolor="#111111", markeredgewidth=1.2, zorder=5)

        # Annotations (place low-end label to the right inside bar when lo < 38 to avoid colliding with y-axis ticks)
        if lo < 38.0:
            ax.text(lo + 4.5, idx, f"${lo:,.0f}", va="center", ha="left", fontsize=8.0, color="#111111" if is_memo else "white", fontweight="bold", zorder=6)
        else:
            ax.text(lo - 5.0, idx, f"${lo:,.0f}", va="center", ha="right", fontsize=8.5, color="#222222", fontweight="bold")
        if clipped:
            ax.annotate("", xy=(495, idx), xytext=(476, idx), arrowprops=dict(arrowstyle="->", color=color, lw=2.0), zorder=6)
            ax.text(474, idx + 0.31, "JPM $500 / RJ $800 ->", va="bottom", ha="right", fontsize=7.8, color=color, fontweight="bold")
        else:
            ax.text(cap_hi + 6, idx, f"${hi:,.0f}", va="center", ha="left", fontsize=8.5, color="#222222", fontweight="bold")
        ax.text(mid, idx + 0.30, f"${mid:,.0f}", va="bottom", ha="center", fontsize=8.0, color="#111111", fontweight="bold")

    # Mark Peer-Anchored Disciplined SOTP Base on the SOTP Post-Gov row (index 3)
    pa = summary["peer_anchored_disciplined_sotp"]["per_share_post_gov"]
    ax.plot(pa, 3, marker="o", markersize=6.4, color=RED, markeredgecolor="white", markeredgewidth=1.1, zorder=6)
    ax.text(pa, 3 - 0.34, f"Peer-Anch. ${pa:.0f}", va="top", ha="center", fontsize=7.1, color=RED, fontweight="bold")

    # Anchor vertical lines (zorder of textbox > line so dashed line does NOT strike through text)
    ax.axvline(CURRENT_PRICE, color=RED, linestyle="--", linewidth=1.8, zorder=4)
    ax.text(CURRENT_PRICE, len(items) - 0.36, f"Dec 24 Close\n${CURRENT_PRICE:.2f}", color=RED, fontsize=8.6, fontweight="bold", ha="center", va="bottom",
            bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFF5F5", edgecolor=RED, lw=1.0), zorder=10)

    ax.axvline(135.0, color="#555555", linestyle=":", linewidth=1.3, zorder=2)
    ax.text(135.0, -0.78, "IPO $135", color="#555555", fontsize=7.8, ha="center", va="top")

    ax.set_yticks(y_pos)
    ax.set_yticklabels([x[0] for x in items], fontsize=9.2, fontweight="bold", color="#222222")
    ax.set_xlim(0, 520)
    ax.set_ylim(-0.95, len(items) + 0.45)
    ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax.set_xlabel("Implied Equity Value per Share (USD, 13.581B Basic Class A+B Shares)", fontsize=10, fontweight="bold", labelpad=8)
    ax.set_title("SpaceX (NASDAQ: SPCX) — Valuation Football Field (as of Dec 28, 2026)", pad=18, color=NAVY)
    ax.grid(axis="y", visible=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.text(
        0.02, 0.011,
        "Source: SpaceX Form 424B4 / Q3 2026 10-Q, Dec 2026 Comps, Model Estimates. "
        "DCF uses YE2026 PF net cash (+$22.98B after -$28.03B Q4E FCF); SOTP uses Q3 BS (+$51.01B).\n"
        "Hatched bar = MEMO ONLY (implied g 4.9%-7.2% > GDP). Red dot = Peer-Anchored SOTP Base ($73). "
        "*Sell-side avg $254 (StockAnalysis 43 analysts); max RJ $800.",
        fontsize=7.1, color="#555555",
    )
    plt.tight_layout(rect=[0.0, 0.048, 1.0, 0.98])
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_sensitivity_heatmap(summary: Dict[str, Any], out_path: Path) -> None:
    setup_style()
    w_t = summary["sensitivities"]["wacc_vs_tgr"]
    s_m = summary["sensitivities"]["si_scale_vs_starlink_margin"]
    base_ps = summary["dcf"]["base"]["per_share_post_gov_gordon"]

    mat1 = np.array(w_t["per_share_post_gov_15pct"], dtype=float)
    mat2 = np.array(s_m["per_share_post_gov_15pct"], dtype=float)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.8), dpi=200)

    # Center diverging colormap around Base Case ($57.65) for crisp cell-by-cell contrast
    # (All cells in this realistic range sit below Dec 24 close $155.15, noted explicitly!)
    all_vals = np.concatenate([mat1.ravel(), mat2.ravel()])
    vmin = max(30.0, float(np.floor(all_vals.min() / 5.0) * 5.0))
    vmax = float(np.ceil(all_vals.max() / 5.0) * 5.0)
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list(
        "coral_white_teal", ["#E07A5F", "#F7DDD4", "#F8F9FA", "#CBEAE4", TEAL]
    )
    norm = matplotlib.colors.TwoSlopeNorm(vmin=vmin, vcenter=base_ps, vmax=vmax)

    im1 = ax1.imshow(mat1, cmap=cmap, norm=norm, aspect="auto")
    ax1.set_xticks(np.arange(len(w_t["tgr_labels"])))
    ax1.set_xticklabels(w_t["tgr_labels"], fontsize=9, fontweight="bold")
    ax1.set_yticks(np.arange(len(w_t["wacc_labels"])))
    ax1.set_yticklabels(w_t["wacc_labels"], fontsize=9, fontweight="bold")
    ax1.set_xlabel("Terminal Growth Rate (g)", fontsize=10, fontweight="bold", labelpad=8)
    ax1.set_ylabel("WACC (Pre-Gov-Discount)", fontsize=10, fontweight="bold", labelpad=8)
    ax1.set_title("A. WACC vs. Terminal Growth ($/Share)", fontsize=11.2, color=NAVY, pad=10)
    ax1.grid(False)
    for i in range(mat1.shape[0]):
        for j in range(mat1.shape[1]):
            val = mat1[i, j]
            fw = "bold" if (i == 2 and j == 2) else "normal"
            ax1.text(j, i, f"${val:.0f}", ha="center", va="center", fontsize=9.3, color="#111111", fontweight=fw)
            if i == 2 and j == 2:
                rect = plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, edgecolor=NAVY, linewidth=2.5)
                ax1.add_patch(rect)

    im2 = ax2.imshow(mat2, cmap=cmap, norm=norm, aspect="auto")
    ax2.set_xticks(np.arange(len(s_m["starlink_margin_shifts"])))
    ax2.set_xticklabels([f"{m*100:+.0f}pp" for m in s_m["starlink_margin_shifts"]], fontsize=9, fontweight="bold")
    ax2.set_yticks(np.arange(len(s_m["si_scale_labels"])))
    ax2.set_yticklabels(s_m["si_scale_labels"], fontsize=9, fontweight="bold")
    ax2.set_xlabel("Starlink EBIT Margin Shift vs. Base (~41-44%)", fontsize=10, fontweight="bold", labelpad=8)
    ax2.set_ylabel("SI (AI Compute + SW) Revenue Scale vs. Base", fontsize=10, fontweight="bold", labelpad=8)
    ax2.set_title("B. SI Revenue Scale vs. Starlink Margin ($/Share)", fontsize=11.2, color=NAVY, pad=10)
    ax2.grid(False)
    for i in range(mat2.shape[0]):
        for j in range(mat2.shape[1]):
            val = mat2[i, j]
            fw = "bold" if (i == 2 and j == 2) else "normal"
            ax2.text(j, i, f"${val:.0f}", ha="center", va="center", fontsize=9.3, color="#111111", fontweight=fw)
            if i == 2 and j == 2:
                rect = plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, edgecolor=NAVY, linewidth=2.5)
                ax2.add_patch(rect)

    cbar = fig.colorbar(im2, ax=[ax1, ax2], fraction=0.025, pad=0.025)
    cbar.set_label(f"Post-15% Gov Discount $/Share (Center = Base ${base_ps:.2f})", fontsize=8.8, fontweight="bold")
    cbar.ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))

    fig.suptitle(f"SpaceX (NASDAQ: SPCX) — Base DCF 2D Sensitivity (Post-15% Gov Disc | Spot: ${CURRENT_PRICE:.2f})", fontsize=12.8, fontweight="bold", color=NAVY, y=0.97)
    fig.text(
        0.02, 0.015,
        f"Note: Colors centered on Base Case (${base_ps:.2f}); teal = above Base, coral = below Base. ALL cells lie below Dec 24 close (${CURRENT_PRICE:.2f}). "
        f"Navy box = Base (WACC {summary['dcf']['base']['wacc_used']*100:.2f}%, g 3.0%, SI 1.0x, SL 0pp). 13.581B basic sh; YE2026 PF net cash +$22.98B.",
        fontsize=7.4, color="#555555",
    )
    fig.subplots_adjust(left=0.07, right=0.89, bottom=0.14, top=0.85, wspace=0.28)
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_scenario_bridge(summary: Dict[str, Any], out_path: Path) -> None:
    setup_style()
    sotp_m = summary["sotp"]["base"]
    p = sotp_m["parts"]

    # Left panel: SOTP Waterfall Bridge ($/share) with crisp non-overlapping labels
    steps = [
        ("Launch\n(Ext)", p["launch_services"]["ev_b"] / SHARES_BASIC_B, "pos"),
        ("Starlink\nConn.", p["starlink_connectivity"]["ev_b"] / SHARES_BASIC_B, "pos"),
        ("Starshield\nGov", p["starshield_gov_defense"]["ev_b"] / SHARES_BASIC_B, "pos"),
        ("SI\nCompute", p["si_ai_compute_infra"]["ev_b"] / SHARES_BASIC_B, "pos"),
        ("Cursor /\nGrok SW", p["si_cursor_grok_sw"]["ev_b"] / SHARES_BASIC_B, "pos"),
        ("X\nPlat.", p["si_x_platform"]["ev_b"] / SHARES_BASIC_B, "pos"),
        ("Real\nOptions", sotp_m["optionality_ev_b"] / SHARES_BASIC_B, "opt"),
        ("Net\nCash", sotp_m["net_cash_b"] / SHARES_BASIC_B, "pos"),
        ("Pre-Gov\nTotal", sotp_m["per_share_pre_gov"], "total"),
        ("Gov Disc\n(-15%)", -sotp_m["gov_discount_amount_b"] / SHARES_BASIC_B, "neg"),
        ("Post-Gov\nFair Val", sotp_m["per_share_post_gov"], "final"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.6, 6.1), dpi=200, gridspec_kw={"width_ratios": [1.15, 1.0]})

    running = 0.0
    xs = np.arange(len(steps))
    for i, (lbl, val, kind) in enumerate(steps):
        if kind in ("total", "final"):
            bottom, height = 0.0, val
            color = NAVY if kind == "total" else TEAL
            running = val
        elif kind == "neg":
            bottom, height = running + val, -val
            color = RED
            running += val
        elif kind == "opt":
            bottom, height = running, val
            color = AMBER
            running += val
        else:
            bottom, height = running, val
            color = BLUE
            running += val
        ax1.bar(i, height, bottom=bottom, width=0.66, color=color, edgecolor="white", linewidth=0.7, zorder=3)
        y_text = bottom + height + 2.8 if kind != "neg" else bottom - 3.5
        va = "bottom" if kind != "neg" else "top"
        txt = f"${val:.1f}" if kind in ("total", "final") else (f"-${abs(val):.1f}" if kind == "neg" else f"+${val:.1f}")
        if abs(val) >= 1.0:
            ax1.text(i, y_text, txt, ha="center", va=va, fontsize=6.9, fontweight="bold", color="#222222")

    ax1.axhline(CURRENT_PRICE, color=RED, linestyle="--", linewidth=1.4, zorder=4, label=f"Dec 24 Close: ${CURRENT_PRICE:.2f}")
    ax1.set_xticks(xs)
    ax1.set_xticklabels([s[0] for s in steps], fontsize=7.2, fontweight="bold")
    ax1.set_ylim(0, max(CURRENT_PRICE, sotp_m["per_share_pre_gov"]) * 1.13)
    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax1.set_ylabel("Per-Share Value (USD)", fontsize=9.8, fontweight="bold")
    ax1.set_title("A. Base SOTP EV-to-Equity Waterfall ($/Share)", fontsize=11.4, color=NAVY, pad=10)
    ax1.legend(loc="upper left", fontsize=8.3)
    ax1.grid(axis="x", visible=False)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right panel: DCF 10-Year Revenue (bars) & Unlevered FCF (lines) across Bear/Base/Bull
    yrs = np.array(YEARS)
    rev_base = [r["total_rev_b"] for r in summary["dcf"]["base"]["schedule"]]
    fcf_bear = [r["fcff_b"] for r in summary["dcf"]["bear"]["schedule"]]
    fcf_base = [r["fcff_b"] for r in summary["dcf"]["base"]["schedule"]]
    fcf_bull = [r["fcff_b"] for r in summary["dcf"]["bull"]["schedule"]]

    ax2_rev = ax2.twinx()
    ax2_rev.bar(yrs, rev_base, width=0.58, color="#DCE6F1", edgecolor="#B7CBE0", linewidth=0.6, alpha=0.85, label="Base Total Revenue ($B, right)", zorder=1)
    ax2_rev.set_ylim(0, 580)
    ax2_rev.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}B"))
    ax2_rev.set_ylabel("Base Case Total Revenue ($B)", fontsize=9.5, color=SLATE, fontweight="bold")
    ax2_rev.grid(False)
    ax2_rev.spines["top"].set_visible(False)

    ax2.set_zorder(ax2_rev.get_zorder() + 1)
    ax2.patch.set_visible(False)
    ax2.plot(yrs, fcf_bull, color=TEAL, marker="^", markersize=5.2, linewidth=2.1, label="Bull FCFF ($B)")
    ax2.plot(yrs, fcf_base, color=NAVY, marker="o", markersize=5.2, linewidth=2.3, label="Base FCFF ($B)")
    ax2.plot(yrs, fcf_bear, color=RED, marker="v", markersize=5.2, linewidth=2.0, linestyle="--", label="Bear FCFF ($B)")
    ax2.axhline(0, color="#333333", linewidth=1.0, linestyle="-")
    ax2.set_xticks(yrs)
    ax2.set_xticklabels([f"'{str(y)[2:]}" for y in yrs], fontsize=8.5, fontweight="bold")
    ax2.set_ylim(-95, 285)
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}B"))
    ax2.set_ylabel("Unlevered Free Cash Flow — FCFF ($B)", fontsize=9.5, fontweight="bold")
    ax2.set_xlabel("Forecast Fiscal Year", fontsize=9.5, fontweight="bold")
    ax2.set_title("B. 10Y DCF Revenue Build & FCFF Inflection (2027E-2036E)", fontsize=11.4, color=NAVY, pad=10)
    ax2.spines["top"].set_visible(False)

    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2_rev.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=7.8)

    fig.suptitle("SpaceX (NASDAQ: SPCX) — SOTP Value Bridge & 10-Year Cash Flow Profile", fontsize=13, fontweight="bold", color=NAVY, y=0.97)
    fig.text(
        0.02, 0.015,
        "Source: SpaceX Q3 2026 10-Q, Form 424B4, Apollo Dec 2026 8-K, Model Forecasts. "
        "Note: 2027E CapEx includes Apollo $51.3B GPU facility additions; Base FCFF turns positive by 2029E as GPU CapEx normalizes.",
        fontsize=7.4, color="#555555",
    )
    plt.tight_layout(rect=[0.0, 0.035, 1.0, 0.93])
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 9. Main Runner
# ---------------------------------------------------------------------------
def build_valuation_summary() -> Dict[str, Any]:
    sotp_results = {k: build_sotp_scenario(**v) for k, v in SOTP_INPUTS.items()}
    peer_anchored_sotp = build_sotp_scenario(**PEER_ANCHORED_SOTP_INPUT)
    dcf_results = {k: run_dcf(get_dcf_assumptions(k)) for k in ("bear", "base", "bull")}

    sensitivities = build_sensitivities(get_dcf_assumptions("base"))
    monte_carlo = run_monte_carlo(get_dcf_assumptions("base"), n_draws=10000, seed=42)

    gov_sens = build_governance_sensitivity(
        dcf_results["base"]["equity_pre_gov_gordon_b"],
        sotp_results["base"]["equity_value_pre_gov_b"],
    )
    pf_bridge = build_pro_forma_bridge_sensitivity(
        sotp_results["base"]["enterprise_value_b"],
        sotp_results["base"]["equity_value_post_gov_b"],
    )

    sell_side_pts = [x["pt"] for x in SELL_SIDE_TARGETS]
    summary = {
        "metadata": {
            "company": "Space Exploration Technologies Corp. (SpaceX)",
            "ticker": "NASDAQ: SPCX",
            "valuation_date": "2026-12-28",
            "market_close_anchor_date": "2026-12-24",
            "currency": "USD",
            "units": "Billions ($B) unless otherwise specified; per-share in USD",
        },
        "market_snapshot": {
            "current_price": CURRENT_PRICE,
            "shares_basic_b": SHARES_BASIC_B,
            "shares_near_term_fd_b": round(SHARES_NEAR_TERM_FD_B, 6),
            "shares_pool_cap_memo_b": round(SHARES_POOL_CAP_B, 6),
            "shares_extreme_fd_b": round(SHARES_EXTREME_FD_B, 6),
            "shares_pool_extreme_memo_b": round(SHARES_POOL_EXTREME_B, 6),
            "market_cap_b": round(CURRENT_MKTCAP_B, 2),
            "cash_and_st_sec_b": CASH_AND_ST_SEC_B,
            "debt_and_leases_b": DEBT_AND_LEASES_B,
            "net_cash_b": round(NET_CASH_B, 3),
            "q4_2026_fcf_adj_b": Q4_2026E_FCF_ADJ_B,
            "ye2026_net_cash_b": YE2026_NET_CASH_B,
            "enterprise_value_b": round(CURRENT_EV_B, 2),
            "ev_ttm_sales": round(CURRENT_EV_B / HISTORICAL["TTM_Q3_2026"]["rev"], 2),
            "ev_ttm_adj_ebitda": round(CURRENT_EV_B / HISTORICAL["TTM_Q3_2026"]["adj_ebitda"], 2),
            "ev_fy2026e_sales": round(CURRENT_EV_B / HISTORICAL["FY2026E_base"]["rev"], 2),
            "ev_fy2027e_base_sales": round(CURRENT_EV_B / sotp_results["base"]["total_rev_2027e_b"], 2),
            "ev_fy2027e_consensus_sales_165b": round(CURRENT_EV_B / 165.2, 2),
            "ev_fy2027e_consensus_sales_183b": round(CURRENT_EV_B / 183.2, 2),
        },
        "macro_and_credit_inputs": {
            "fed_funds_range": "4.00%-4.25% (Dec 9, 2026 2nd hike)",
            "ust_10y_yield": 0.0502,
            "brent_crude_usd": 90.0,
            "erp_damodaran_2026_anchor": 0.0450,
            "secondary_bond_ytm_range": "7.0%-8.0% (Nov 2026)",
            "cds_5y_bps": "287-300 bps (~5x IG avg)",
            "apollo_gpu_lease_rate": 0.0828,
            "tax_rate": TAX_RATE,
        },
        "commitments_and_dilution": COMMITMENTS,
        "historical_financials_b": HISTORICAL,
        "wacc_scenarios": {k: {m: round(v, 5) for m, v in compute_wacc(**p).items()} for k, p in SCENARIO_WACC_PARAMS.items()},
        "sotp": sotp_results,
        "peer_anchored_disciplined_sotp": peer_anchored_sotp,
        "dcf": dcf_results,
        "governance_discount_sensitivity": gov_sens,
        "pro_forma_bridge_sensitivity": pf_bridge,
        "trading_comps": TRADING_COMPS,
        "precedent_benchmarks": PRECEDENT_BENCHMARKS,
        "sell_side_targets": {
            "items": SELL_SIDE_TARGETS,
            "min": min(sell_side_pts),
            "max": max(sell_side_pts),
            "median": float(np.median(sell_side_pts)),
            "sample_mean": round(float(np.mean(sell_side_pts)), 2),
            "consensus_external_means": {"tipranks_33": 266.07, "stockanalysis_43": 254.10, "tikr": 251.00, "marketbeat": 246.77},
        },
        "sensitivities": sensitivities,
        "monte_carlo": monte_carlo,
    }
    return summary


def main() -> None:
    summary = build_valuation_summary()
    json_path = OUTPUT_DIR / "valuation_summary.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    plot_football_field(summary, OUTPUT_DIR / "football_field.png")
    plot_sensitivity_heatmap(summary, OUTPUT_DIR / "sensitivity_heatmap.png")
    plot_scenario_bridge(summary, OUTPUT_DIR / "scenario_bridge.png")

    print("=== SpaceX (NASDAQ: SPCX) Valuation Summary ===")
    print(f"Spot Close (2026-12-24): ${CURRENT_PRICE:.2f} | Mkt Cap: ${CURRENT_MKTCAP_B:,.1f}B | EV: ${CURRENT_EV_B:,.1f}B")
    for name in ("bear", "base", "bull"):
        d = summary["dcf"][name]
        s = summary["sotp"][name]
        print(
            f"[{name.upper()}] WACC={d['wacc_used']*100:.2f}% | "
            f"DCF(GGM) Pre=${d['per_share_pre_gov_gordon']:.2f} / Post(-{d['gov_discount_rate']*100:.0f}%)=${d['per_share_post_gov_gordon']:.2f} "
            f"(Exit=${d['per_share_post_gov_exit']:.2f}) | "
            f"SOTP Pre=${s['per_share_pre_gov']:.2f} / Post(-{s['gov_discount_rate']*100:.0f}%)=${s['per_share_post_gov']:.2f}"
        )
    mc = summary["monte_carlo"]["post_gov_per_share"]
    print(
        f"[MONTE CARLO 10k Post-Gov] Mean=${mc['mean']:.2f} | Median=${mc['median']:.2f} | "
        f"P10=${mc['p10']:.2f} / P25=${mc['p25']:.2f} / P75=${mc['p75']:.2f} / P90=${mc['p90']:.2f} | "
        f"P(>$155.15)={mc['prob_above_current_price_pct']:.1f}%"
    )
    print(f"Outputs written to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
