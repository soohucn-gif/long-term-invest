"""Institutional valuation model for Anthropic, PBC (NASDAQ: ANT).

Valuation date: 2026-12-28 (latest close: 2026-12-24 @ $157.05).
Outputs:
  - model/outputs/valuation_summary.json
  - model/outputs/football_field.png
  - model/outputs/sensitivity_heatmap.png
  - model/outputs/scenario_bridge.png

Design principles (auditable against Stage 1 reports 01-06 & 08):
  1. Primary per-share anchor uses Fully Diluted (FD) shares (18.145B per
     Form 424B4 convention matching 04_financial_analysis.md), with explicit
     reconciliation to Post-Greenshoe FD (18.292B), Basic O/S (13.367B),
     TSM @ $157.05, PBF 2% discretionary issuance trigger ($124.50), and
     max reserve pool (20.19B memo only).
  2. When using Full-FD (gross 1.7743B options @ WAEP $2.91), +$5.163B option
     exercise proceeds are consistently added in the EV -> Equity bridge.
  3. Cash rolls forward from Sep 30, 2026 Pro Forma ($244.52B ex-$2.54B
     restricted cash) through Q4 2026E FCF (incl. lease prepayments) to
     YE2026 net cash (no Q4 gap!).
  4. Cost structure models bottom-up ALL-compute (paid inference + R&D training)
     and cloud partner rev-share — NEVER treats Note 8's 85.5% narrow metric
     as SaaS gross margin.
  5. Already-granted RSU overhang ($32.3B = $8.2B immediate + $24.1B ~2y) is
     captured in FD shares (no double-counting in FCF), while ongoing future
     SBC grants are deducted as a real economic expense in EBIT/FCF.
  6. Governance discount (-15% Bear / -12% Base / -10% Bull per report 05) is
     applied post-EV (not inside WACC) to prevent double-counting.
  7. GGM is the PRIMARY terminal value anchor; Exit Multiple cross-check
     inverts implied perpetual g and flags MEMO ONLY when implied g > GDP.
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# ---------------------------------------------------------------------------
# Paths & global constants
# ---------------------------------------------------------------------------

OUTPUT_DIR = Path(__file__).resolve().parent / "outputs"
VALUATION_DATE = "2026-12-28"
PRICE_DATE = "2026-12-24"

CURRENT_PRICE = 157.05
IPO_PRICE = 83.00
FIRST_DAY_CLOSE = 97.17
SERIES_H_PRICE = 58.90
PBF_TRIGGER_1 = 124.50  # $83.00 * 1.50
PBF_TRIGGER_2 = 186.75  # $124.50 * 1.50
NOMINAL_GDP_CEILING = 0.040  # 4.0% US nominal GDP proxy ceiling

# Share count components (billions of shares, verified vs Form 424B4 & 04/08)
CLASS_A_EX_GREENSHOE_B = 7.583104
GREENSHOE_B = 0.147000
CLASS_A_BASIC_B = CLASS_A_EX_GREENSHOE_B + GREENSHOE_B  # 7.730104
CLASS_N_BASIC_B = 5.636538
BASIC_EX_GREENSHOE_B = CLASS_A_EX_GREENSHOE_B + CLASS_N_BASIC_B  # 13.219642
BASIC_SHARES_B = CLASS_A_BASIC_B + CLASS_N_BASIC_B  # 13.366642

OPTIONS_B = 1.774343
OPTIONS_WAEP = 2.91
OPTION_PROCEEDS_B = OPTIONS_B * OPTIONS_WAEP  # $5.1633B

RSU_PRE_SEP30_B = 1.026660
RSU_POST_SEP30_B = 0.047041
RSU_TOTAL_B = RSU_PRE_SEP30_B + RSU_POST_SEP30_B  # 1.073701

AMZN_CONV_NOTES_REM_B = 1.547676  # post-$612.7M (292.77M sh) IPO conversion
DONATION_MATCH_VESTED_B = 0.553441
# Share count anchor: Nov 20, 2026 greenshoe (147M shares) was exercised in full!
# Match POST-GREENSHOE FD shares (18.292B) with POST-GREENSHOE cash ($244.520B)
# so numerator and denominator are 100% consistent. Retain 424B4 ex-greenshoe
# FD (18.145B paired with $232.400B ex-GS cash) as an explicit closed reconciliation row.
# Note: gross sum ex-GS (18.1688B) vs 424B4 headline (~18.145B) reflects ~0.024B rounding/tax-withheld netting.
EX_GREENSHOE_FD_SHARES_B = 18.145000
GROSS_SUM_EX_GREENSHOE_B = (
    BASIC_EX_GREENSHOE_B + OPTIONS_B + RSU_TOTAL_B
    + AMZN_CONV_NOTES_REM_B + DONATION_MATCH_VESTED_B
)
POST_GREENSHOE_FD_SHARES_B = EX_GREENSHOE_FD_SHARES_B + GREENSHOE_B  # 18.292000
PRIMARY_FD_SHARES_B = POST_GREENSHOE_FD_SHARES_B  # 18.292B PRIMARY ANCHOR
# Net TSM options @ $157.05 (consistent with post-GS 18.292B)
TSM_OPTION_BUYBACK_B = OPTION_PROCEEDS_B / CURRENT_PRICE
TSM_FD_SHARES_B = PRIMARY_FD_SHARES_B - TSM_OPTION_BUYBACK_B
# Public Benefit Fund 2% discretionary issuance (triggered at $124.50)
PBF_2PCT_ON_BASIC_B = BASIC_SHARES_B * 0.02  # 0.2673B
PBF_2PCT_ON_FD_B = PRIMARY_FD_SHARES_B * 0.02  # 0.3658B
FD_WITH_PBF_2PCT_B = PRIMARY_FD_SHARES_B + PBF_2PCT_ON_FD_B  # 18.6578B
# Unissued reserve pool (memo only — NOT added to DCF share count because ongoing SBC is expensed)
EIP_2026_RESERVE_B = 1.920581
ESPP_RESERVE_B = 0.128039
UNISSUED_POOL_B = EIP_2026_RESERVE_B + ESPP_RESERVE_B  # 2.048620
MAX_POTENTIAL_SHARES_B = PRIMARY_FD_SHARES_B + UNISSUED_POOL_B  # 20.3406B

# Historical / FY2026 baseline ($B) from 04_financial_analysis.md
REV_FY23 = 0.041
REV_FY24 = 0.386
REV_FY25 = 4.585
REV_9M26 = 33.242
REV_Q3_26 = 16.956
OCT_2026_ARR = 81.0
FY26E_CONSENSUS_REV = 53.800
Q4_2026E_REV = FY26E_CONSENSUS_REV - REV_9M26  # 20.558

# Cash & debt-like items ($B)
CASH_SEP30_ACTUAL_B = 131.845  # ex-$2.540B restricted cash
PF_CASH_424B4_EX_GS_B = 232.400  # incl. IPO+PP-$4.3B RSU tax withholding (matches 18.145B ex-GS FD)
# Note: 04_financial_analysis.md uses $12.12B greenshoe net (147M * ($83 - $0.56122));
# 08_catalysts notes $0 spread on greenshoe ($12.201B). We use 04's conservative $12.12B
# and document the $0.081B ($0.004/sh) spread difference!
GREENSHOE_NET_04_B = 12.120
RESTRICTED_CASH_B = 2.540
PF_CASH_SEP30_INCL_GS_B = PF_CASH_424B4_EX_GS_B + GREENSHOE_NET_04_B  # 244.520 (matches 18.292B post-GS FD)
FUNDED_DEBT_B = 0.0  # Revolver $15B undrawn; Amazon notes in FD share count!
BARTZ_LIAB_SEP30_B = 1.200  # $1.5B total - $0.3B paid in 2025

# SBC overhang memo ($B) from 04_financial_analysis.md
RSU_OVERHANG_TOTAL_B = 32.300
RSU_OVERHANG_IPO_CATCHUP_B = 8.200
RSU_OVERHANG_AMORT_2Y_B = 24.100  # ~$12.05B/yr in FY27E-FY28E

# Wall Street / External anchors ($/share) from 08_catalysts_market_access.md
WS_TARGETS = {
    "Morningstar_FairValue": 92.0,
    "Canaccord_Genuity": 135.0,
    "Bernstein": 140.0,
    "Bank_of_America": 148.0,
    "Barclays": 148.0,
    "BMO_Capital": 150.0,
    "Needham": 150.0,
    "WallStreetZen_Mean": 150.15,
    "UBS": 160.0,
    "Goldman_Sachs": 164.0,
    "Jefferies": 165.0,
    "Deutsche_Bank": 170.0,
    "JPMorgan": 175.0,
    "Morgan_Stanley": 175.0,
    "Citi": 185.0,
}

# Live-verified December 2026 Trading Comps & Frontier-Lab Precedents
# Sources: Finviz, StockAnalysis, FinanceCharts, SeekingAlpha, FullRatio,
#          Eulerpool, StockResearch, Mistral, FT, Dealroom, Luminix (Dec 2026).
TRADING_COMPS = [
    {"ticker": "MSFT", "name": "Microsoft", "group": "Hyperscaler/Platform", "mcap_b": 3470.0, "ev_b": 3337.0, "ttm_rev_b": 346.5, "ev_sales_ttm": 10.20, "ev_sales_fwd": 8.20, "ev_ebitda": 18.07, "fwd_pe": 24.36, "note": "Finviz/Eulerpool/SA (Dec 2026); EV/Sales TTM 10.20x, Fwd 8.20x"},
    {"ticker": "GOOGL", "name": "Alphabet", "group": "Hyperscaler/Platform", "mcap_b": 3560.0, "ev_b": 3459.3, "ttm_rev_b": 471.1, "ev_sales_ttm": 7.34, "ev_sales_fwd": None, "ev_ebitda": 18.79, "fwd_pe": 15.11, "note": "Finviz/StockAnalysis (Dec 24, 2026); P/E depressed by eq gains"},
    {"ticker": "AMZN", "name": "Amazon", "group": "Hyperscaler/Platform", "mcap_b": 2965.1, "ev_b": 3142.7, "ttm_rev_b": 797.5, "ev_sales_ttm": 3.94, "ev_sales_fwd": None, "ev_ebitda": 17.18, "fwd_pe": 27.00, "note": "Finviz/StockAnalysis (Dec 24, 2026); AWS + retail mix"},
    {"ticker": "META", "name": "Meta Platforms", "group": "Hyperscaler/Platform", "mcap_b": 1883.7, "ev_b": 1912.7, "ttm_rev_b": 241.6, "ev_sales_ttm": 7.92, "ev_sales_fwd": None, "ev_ebitda": None, "fwd_pe": 21.68, "note": "Finviz/FullRatio (Dec 24, 2026); TTM P/E 24.83x"},
    {"ticker": "NVDA", "name": "NVIDIA", "group": "AI Silicon", "mcap_b": 3403.9, "ev_b": 3344.9, "ttm_rev_b": 361.7, "ev_sales_ttm": 9.23, "ev_sales_fwd": None, "ev_ebitda": None, "fwd_pe": 9.83, "note": "Finviz/FinanceCharts/StockAnalysis (Dec 24, 2026); Apollo est ~8x"},
    {"ticker": "AVGO", "name": "Broadcom", "group": "AI Silicon", "mcap_b": 1905.8, "ev_b": 1935.6, "ttm_rev_b": 106.5, "ev_sales_ttm": 18.17, "ev_sales_fwd": None, "ev_ebitda": None, "fwd_pe": 34.00, "note": "Finviz/FullRatio/SA (Dec 24, 2026); TTM P/E 41.67x, Adj FY26 34x"},
    {"ticker": "ORCL", "name": "Oracle", "group": "Cloud/Software", "mcap_b": 376.9, "ev_b": 532.8, "ttm_rev_b": 77.8, "ev_sales_ttm": 6.85, "ev_sales_fwd": 5.91, "ev_ebitda": None, "fwd_pe": 20.24, "note": "Finviz/FullRatio/SA (Dec 24, 2026); high AI CapEx debt"},
    {"ticker": "PLTR", "name": "Palantir", "group": "AI Software", "mcap_b": 501.6, "ev_b": 495.0, "ttm_rev_b": 7.3, "ev_sales_ttm": 67.41, "ev_sales_fwd": 48.36, "ev_ebitda": None, "fwd_pe": 81.73, "note": "Finviz/SA/Stockrow (Dec 2026); extreme outlier multiple"},
    {"ticker": "CRWD", "name": "CrowdStrike", "group": "AI Software", "mcap_b": 238.5, "ev_b": 233.9, "ttm_rev_b": 5.75, "ev_sales_ttm": 40.72, "ev_sales_fwd": None, "ev_ebitda": None, "fwd_pe": 149.85, "note": "StockAnalysis (Dec 11, 2026); cyber SaaS premium"},
    {"ticker": "DDOG", "name": "Datadog", "group": "AI Software", "mcap_b": 71.1, "ev_b": 69.3, "ttm_rev_b": 4.28, "ev_sales_ttm": 16.20, "ev_sales_fwd": None, "ev_ebitda": None, "fwd_pe": 247.00, "note": "StockResearch/ROIC AI/Stockrow (Dec 2026)"},
    {"ticker": "SNOW", "name": "Snowflake", "group": "AI Software", "mcap_b": 98.0, "ev_b": 95.4, "ttm_rev_b": 6.00, "ev_sales_ttm": 15.90, "ev_sales_fwd": 13.40, "ev_ebitda": None, "fwd_pe": 102.85, "note": "SeekingAlpha/Nasdaq (Nov-Dec 2026); consumption model"},
    {"ticker": "NOW", "name": "ServiceNow", "group": "Enterprise SaaS", "mcap_b": 82.5, "ev_b": 88.4, "ttm_rev_b": None, "ev_sales_ttm": None, "ev_sales_fwd": None, "ev_ebitda": 28.00, "fwd_pe": 57.33, "note": "GNG/Stockrow/FullRatio (Dec 2026); >50% off 52w high"},
    {"ticker": "CRWV", "name": "CoreWeave", "group": "Neocloud", "mcap_b": 31.7, "ev_b": 93.7, "ttm_rev_b": 13.15, "ev_sales_ttm": 6.53, "ev_sales_fwd": 3.40, "ev_ebitda": 18.01, "fwd_pe": None, "note": "StockAnalysis/FinanceCharts/SA (Dec 24, 2026); FY26 guide mid $13.15B"},
    {"ticker": "NBIS", "name": "Nebius", "group": "Neocloud", "mcap_b": 27.9, "ev_b": 36.4, "ttm_rev_b": 2.19, "ev_sales_ttm": 16.63, "ev_sales_fwd": 2.91, "ev_ebitda": 28.00, "fwd_pe": 155.10, "note": "Finviz/SA/Tickeron (Dec 2026); FY27 guide $12-13B"},
    {"ticker": "SPCX", "name": "SpaceX (incl. SI)", "group": "Hybrid AI/Aero", "mcap_b": 2107.1, "ev_b": 2056.1, "ttm_rev_b": 32.04, "ev_sales_ttm": 64.18, "ev_sales_fwd": 12.45, "ev_ebitda": 175.23, "fwd_pe": None, "note": "SeekingAlpha/repo spacex 07 (Dec 24, 2026); Fwd on $165B"},
]

FRONTIER_LAB_PRECEDENTS = [
    {"name": "Anthropic IPO (2026-11-19)", "val_b": 1506.0, "arr_b": 81.0, "val_to_arr": 18.59, "status": "Public ($83 IPO, 18.145B FD)", "source": "SEC 424B4"},
    {"name": "Anthropic Spot (2026-12-24)", "val_b": 2849.7, "arr_b": 81.0, "val_to_arr": 35.18, "status": "Public ($157.05, 18.145B FD)", "source": "Nasdaq / 04"},
    {"name": "OpenAI Series G (2026-03)", "val_b": 852.0, "arr_b": 50.0, "val_to_arr": 17.04, "status": "Private ($122B round; Sept net RR ~$50B)", "source": "Allium / FT / Dealroom"},
    {"name": "OpenAI Rumored Round (2026-11)", "val_b": 1250.0, "arr_b": 50.0, "val_to_arr": 25.00, "status": "Private pre-money target (~28x net RR ask)", "source": "FutureSearch / Luminix"},
    {"name": "Databricks (2026-08)", "val_b": 190.0, "arr_b": 7.0, "val_to_arr": 27.14, "status": "Private (+80% YoY ARR)", "source": "SeekingAlpha (Nov 2026)"},
    {"name": "Mistral AI Series D (2026-09)", "val_b": 24.4, "arr_b": 1.0, "val_to_arr": 24.40, "status": "Private (>EUR21B post; YE26 target $1B)", "source": "Mistral / Specter"},
    {"name": "Thinking Machines Lab (2026-03)", "val_b": 50.0, "arr_b": None, "val_to_arr": None, "status": "Private ($5B Series B, early rev)", "source": "Presenc AI"},
    {"name": "Safe Superintelligence (2025-04)", "val_b": 32.0, "arr_b": None, "val_to_arr": None, "status": "Private (pre-revenue / stealth)", "source": "FT / Wikipedia"},
]

# ---------------------------------------------------------------------------
# Q4 2026E Roll-Forward (2026-09-30 -> 2026-12-31 YE2026 Net Cash)
# ---------------------------------------------------------------------------


def compute_q4_rollforward() -> Dict[str, float]:
    """Reconcile Q4 2026E operating cash flows, CapEx, lease prepayments, and Bartz."""
    rev = Q4_2026E_REV  # $20.558B (FY26E $53.8B - 9M26 $33.242B)
    compute = 12.335  # 60.0% of rev (Q3 was 58.2%; SpaceXAI ramps in Dec)
    cash_personnel = 0.843  # 4.1% of rev (ex-SBC; Q3 cash personnel was 3.8%)
    smp_revshare = 2.878  # 14.0% of rev (Q3 was 13.9%)
    other_cash_opex = 1.850  # 9.0% of rev (ex-$1.96B donation match; Q3 was 9.6%)
    adj_oi_ebitda = rev - compute - cash_personnel - smp_revshare - other_cash_opex

    interest_income = 1.800  # avg cash ~$185B in Q4 * ~3.9% ann / 4 (conservative)
    cash_taxes = 0.500  # state/foreign taxes (Q3 prov was $0.396B)
    ar_build = -1.700  # DSO ~42d on +$3.6B QoQ rev
    ap_offset = 1.000  # accrued compute/partner payable
    bartz_q4_payout = -0.800  # payouts initiated Nov 23 & Dec 14, 2026
    nwc_and_legal = ar_build + ap_offset + bartz_q4_payout
    ocf = adj_oi_ebitda + interest_income - cash_taxes + nwc_and_legal

    capex = -2.500  # accelerating Direct TPU/data center build
    lease_prepayments = -3.500  # 9M26 was -$1.955B; Q4 accelerates for 2027 deliveries
    fcf_trad = ocf + capex  # OCF - CapEx
    fcf_incl_prepay = ocf + capex + lease_prepayments

    ye26_cash = PF_CASH_SEP30_INCL_GS_B + fcf_incl_prepay
    bartz_rem = BARTZ_LIAB_SEP30_B + bartz_q4_payout  # $0.400B remaining
    ye26_net_cash_ex_reserve = ye26_cash - FUNDED_DEBT_B - bartz_rem

    return {
        "q4_2026e_rev_b": round(rev, 3),
        "q4_compute_b": round(compute, 3),
        "q4_cash_personnel_b": round(cash_personnel, 3),
        "q4_smp_revshare_b": round(smp_revshare, 3),
        "q4_other_cash_opex_b": round(other_cash_opex, 3),
        "q4_adj_oi_b": round(adj_oi_ebitda, 3),
        "q4_adj_oi_margin": round(adj_oi_ebitda / rev, 4),
        "q4_interest_income_b": round(interest_income, 3),
        "q4_cash_taxes_b": round(cash_taxes, 3),
        "q4_working_capital_and_bartz_b": round(nwc_and_legal, 3),
        "q4_bartz_payout_b": round(bartz_q4_payout, 3),
        "q4_ocf_b": round(ocf, 3),
        "q4_capex_b": round(capex, 3),
        "q4_lease_prepayments_b": round(lease_prepayments, 3),
        "q4_fcf_traditional_b": round(fcf_trad, 3),
        "q4_fcf_incl_prepayments_b": round(fcf_incl_prepay, 3),
        "fy26e_fcf_traditional_b": round(5.644 + fcf_trad, 3),
        "fy26e_fcf_incl_prepayments_b": round(3.689 + fcf_incl_prepay, 3),
        "pf_cash_sep30_incl_gs_b": round(PF_CASH_SEP30_INCL_GS_B, 3),
        "ye26_cash_b": round(ye26_cash, 3),
        "bartz_remaining_liab_b": round(bartz_rem, 3),
        "ye26_net_cash_after_bartz_b": round(ye26_net_cash_ex_reserve, 3),
        "option_exercise_proceeds_b": round(OPTION_PROCEEDS_B, 3),
    }


# ---------------------------------------------------------------------------
# Scenario Parameters (Bear / Base / Bull)
# ---------------------------------------------------------------------------

YEARS = list(range(2027, 2037))  # 10Y explicit forecast: 2027E-2036E


@dataclass
class ScenarioParams:
    name: str
    # WACC inputs (aligned with Dec 2026 10Y UST 5.02% & 01 Table 7-1)
    rf: float
    erp: float
    beta_unlevered: float
    debt_weight: float
    kd_pretax: float
    tax_rate: float
    terminal_g: float
    exit_ebitda_multiple: float
    # Governance & litigation (05 & 06 reports; NO double-count in WACC)
    governance_discount: float
    unaccrued_litigation_reserve_b: float
    # Revenue growth trajectories by segment (10 entries: 2027E..2036E)
    # FY26E base segments ($B): direct_api=14.526, cloud_partner=22.058, ent_code=12.374, consumer=4.842 (sum=53.800)
    direct_api_growth: List[float]
    cloud_partner_growth: List[float]
    ent_code_growth: List[float]
    consumer_growth: List[float]
    # Cost structure as % of total revenue (10 entries: 2027E..2036E)
    # NOTE: All-compute = paid inference compute + R&D training/eval/free compute
    inference_compute_pct: List[float]
    rd_training_compute_pct: List[float]
    cloud_revshare_pct: List[float]  # total rev-share / total gross revenue
    data_licensing_pct: List[float]  # report 06: 1.0%-2.5%
    safety_compliance_pct: List[float]  # report 06: 0.3%-0.6%
    cash_personnel_pct: List[float]
    other_opex_pct: List[float]
    ongoing_sbc_pct: List[float]  # NEW future grants only (avoids double-count w/ $32.3B overhang!)
    # Capital intensity & NWC (% of rev; ΔNWC % of Δrev)
    da_pct: List[float]
    capex_pct: List[float]  # incl. direct hardware & lease prepayments
    nwc_pct_of_delta_rev: float
    # SOTP FY27E EV/Sales multiples
    sotp_mult_direct_api: float
    sotp_mult_cloud_partner: float
    sotp_mult_ent_code: float
    sotp_mult_consumer: float
    # Cash tax rate schedule (10 entries; NOL/valuation allowance gradually normalizes)
    eff_tax_rate: List[float]


FY26E_SEGMENTS_B = {
    "direct_api": 14.526,     # 27.0% of $53.8B
    "cloud_partner": 22.058,  # 41.0% (Q3'26 ~40%, down from H1'26 48%)
    "ent_code": 12.374,       # 23.0% (Claude Code, Cowork, Team/Ent seats)
    "consumer": 4.842,        # 9.0%  (Pro/Max/Ultra)
}
assert abs(sum(FY26E_SEGMENTS_B.values()) - FY26E_CONSENSUS_REV) < 1e-6


def _lin(start: float, end: float, n: int) -> List[float]:
    return [float(x) for x in np.linspace(start, end, n)]


def build_scenarios() -> Dict[str, ScenarioParams]:
    """Construct Bear / Base / Bull scenarios calibrated to reports 01-06."""
    # Bear: open-weight deflation, SpaceXAI high compute cost, DoD/regulatory drag,
    # 5-7% compliance wash in 2027E, sluggish margins, higher Rf 5.50%.
    bear = ScenarioParams(
        name="Bear",
        rf=0.0550,
        erp=0.0500,
        beta_unlevered=1.55,
        debt_weight=0.08,
        kd_pretax=0.0875,
        tax_rate=0.21,
        terminal_g=0.025,
        exit_ebitda_multiple=10.0,
        governance_discount=0.15,
        unaccrued_litigation_reserve_b=5.50,
        # Total rev roughly: 27E ~$84B -> 30E ~$136B -> 31E ~$150B -> 35E ~$188B -> 36E ~$196B
        # (Close to 01 Bear 30E $80B-136B range, severely below sell-side!)
        direct_api_growth=[0.55, 0.25, 0.14, 0.08, 0.06, 0.05, 0.04, 0.035, 0.03, 0.025],
        cloud_partner_growth=[0.42, 0.18, 0.10, 0.05, 0.03, 0.025, 0.02, 0.02, 0.02, 0.02],
        ent_code_growth=[0.90, 0.45, 0.28, 0.18, 0.12, 0.09, 0.07, 0.06, 0.05, 0.04],
        consumer_growth=[0.45, 0.20, 0.10, 0.06, 0.04, 0.03, 0.03, 0.025, 0.02, 0.02],
        # High compute treadmill (total all-compute 74% -> 52.0%) + sticky channel fees (15.5% -> 14.0%)
        # After-compute-and-channel margin 2036E = 34.0%; EBIT margin 2036E = 12.2% (01 Bear: 8%-15%)
        inference_compute_pct=[0.205, 0.200, 0.198, 0.196, 0.195, 0.194, 0.192, 0.191, 0.190, 0.190],
        rd_training_compute_pct=[0.545, 0.495, 0.447, 0.409, 0.380, 0.361, 0.348, 0.339, 0.333, 0.330],
        cloud_revshare_pct=[0.155, 0.155, 0.152, 0.150, 0.148, 0.146, 0.144, 0.142, 0.141, 0.140],
        data_licensing_pct=[0.015, 0.020, 0.022, 0.025, 0.025, 0.025, 0.025, 0.025, 0.025, 0.025],
        safety_compliance_pct=[0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006, 0.006],
        cash_personnel_pct=[0.050, 0.054, 0.056, 0.058, 0.060, 0.061, 0.061, 0.062, 0.062, 0.062],
        other_opex_pct=[0.090, 0.086, 0.083, 0.081, 0.079, 0.078, 0.077, 0.076, 0.075, 0.075],
        ongoing_sbc_pct=[0.075, 0.070, 0.065, 0.061, 0.058, 0.056, 0.054, 0.052, 0.051, 0.050],
        da_pct=[0.025, 0.055, 0.085, 0.105, 0.115, 0.118, 0.116, 0.114, 0.112, 0.110],
        capex_pct=[0.320, 0.295, 0.250, 0.205, 0.170, 0.150, 0.140, 0.132, 0.128, 0.125],
        nwc_pct_of_delta_rev=0.040,
        sotp_mult_direct_api=6.0,
        sotp_mult_cloud_partner=3.5,
        sotp_mult_ent_code=9.0,
        sotp_mult_consumer=3.0,
        eff_tax_rate=[0.05, 0.08, 0.12, 0.16, 0.19, 0.21, 0.21, 0.21, 0.21, 0.21],
    )

    # Base: bridges FY26E $53.8B -> FY27E ~$124B (reflecting ~7% haircut vs $134B consensus
    # per report 06 compliance wash) -> FY28E ~$204B -> FY30E ~$343B -> FY35E ~$577B -> FY36E ~$613B
    # (Mid-way between 01 conservative SOM $205B/$370B and GS/MS bullish $854B/$950B!)
    # Citi compute+channel margin dip (28% -> 14% in 2027E -> 26.5% in 2028E) & 2036E ~46% (03 §6.4: 40-48%)
    # Base 2036E EBIT margin = 27.5% (01 Table 7-1: 22%-28%, MS 2031E: 26%!)
    base = ScenarioParams(
        name="Base",
        rf=0.0502,
        erp=0.0450,
        beta_unlevered=1.40,
        debt_weight=0.05,
        kd_pretax=0.0725,
        tax_rate=0.21,
        terminal_g=0.030,
        exit_ebitda_multiple=13.0,
        governance_discount=0.12,
        unaccrued_litigation_reserve_b=2.00,
        direct_api_growth=[1.30, 0.65, 0.36, 0.22, 0.16, 0.12, 0.10, 0.08, 0.07, 0.06],
        cloud_partner_growth=[1.05, 0.48, 0.26, 0.15, 0.10, 0.08, 0.06, 0.05, 0.045, 0.04],
        ent_code_growth=[1.80, 0.90, 0.50, 0.32, 0.22, 0.17, 0.13, 0.11, 0.09, 0.08],
        consumer_growth=[1.15, 0.55, 0.28, 0.18, 0.13, 0.10, 0.08, 0.07, 0.06, 0.05],
        # Total all-compute: 2027E 71.0% (+15.0% rev-share => 14.0% ≈ Citi 13%!)
        # 2028E 59.5% (+14.0% rev-share => 26.5% ≈ Citi 26%!) -> 2036E 43.5% (+10.5% => 46.0%!)
        inference_compute_pct=[0.180, 0.165, 0.158, 0.155, 0.154, 0.153, 0.152, 0.151, 0.150, 0.150],
        rd_training_compute_pct=[0.530, 0.430, 0.372, 0.340, 0.320, 0.307, 0.298, 0.292, 0.288, 0.285],
        cloud_revshare_pct=[0.150, 0.140, 0.132, 0.125, 0.120, 0.116, 0.112, 0.109, 0.107, 0.105],
        data_licensing_pct=[0.010, 0.012, 0.014, 0.015, 0.015, 0.015, 0.015, 0.015, 0.015, 0.015],
        safety_compliance_pct=[0.004, 0.004, 0.004, 0.004, 0.004, 0.004, 0.004, 0.004, 0.004, 0.004],
        cash_personnel_pct=[0.045, 0.046, 0.048, 0.049, 0.050, 0.051, 0.051, 0.052, 0.052, 0.052],
        other_opex_pct=[0.080, 0.076, 0.074, 0.072, 0.071, 0.070, 0.070, 0.069, 0.069, 0.069],
        ongoing_sbc_pct=[0.065, 0.058, 0.054, 0.051, 0.049, 0.047, 0.046, 0.046, 0.045, 0.045],
        # CapEx > D&A in 2027E-2029E drives deep negative FCF matching GS/TIKR/MS curve; terminal reinv = 2.0%
        da_pct=[0.025, 0.055, 0.082, 0.100, 0.108, 0.108, 0.106, 0.104, 0.102, 0.100],
        capex_pct=[0.285, 0.250, 0.205, 0.165, 0.145, 0.135, 0.130, 0.126, 0.123, 0.120],
        nwc_pct_of_delta_rev=0.035,
        sotp_mult_direct_api=10.0,
        sotp_mult_cloud_partner=6.0,
        sotp_mult_ent_code=15.0,
        sotp_mult_consumer=5.5,
        eff_tax_rate=[0.05, 0.08, 0.12, 0.16, 0.19, 0.21, 0.21, 0.21, 0.21, 0.21],
    )

    # Bull: sustained agentic labor budget capture (approaching GS/MS trajectory),
    # rapid Trainium4/TPU8i cost collapse, strong direct enterprise lock-in, Rf eases to 4.00%.
    # Bull 2036E EBIT margin = 39.2% (01 Bull: 32%-40%, AWS/GCP scale parity!)
    bull = ScenarioParams(
        name="Bull",
        rf=0.0400,
        erp=0.0425,
        beta_unlevered=1.30,
        debt_weight=0.04,
        kd_pretax=0.0600,
        tax_rate=0.21,
        terminal_g=0.035,
        exit_ebitda_multiple=16.0,
        governance_discount=0.10,
        unaccrued_litigation_reserve_b=0.40,
        # FY27E ~$144.5B -> FY28E ~$271.2B -> FY30E ~$550.4B -> FY31E ~$685.3B -> FY35E ~$1,138.0B -> FY36E ~$1,232.0B
        direct_api_growth=[1.75, 0.88, 0.50, 0.34, 0.24, 0.18, 0.14, 0.11, 0.09, 0.08],
        cloud_partner_growth=[1.35, 0.65, 0.35, 0.22, 0.15, 0.11, 0.09, 0.07, 0.06, 0.05],
        ent_code_growth=[2.30, 1.20, 0.70, 0.45, 0.32, 0.24, 0.18, 0.14, 0.12, 0.10],
        consumer_growth=[1.45, 0.75, 0.42, 0.26, 0.18, 0.14, 0.11, 0.09, 0.075, 0.06],
        inference_compute_pct=[0.160, 0.148, 0.142, 0.139, 0.138, 0.137, 0.136, 0.135, 0.135, 0.135],
        rd_training_compute_pct=[0.485, 0.390, 0.320, 0.280, 0.258, 0.244, 0.235, 0.228, 0.223, 0.220],
        cloud_revshare_pct=[0.135, 0.120, 0.108, 0.098, 0.092, 0.088, 0.085, 0.083, 0.081, 0.080],
        data_licensing_pct=[0.008, 0.009, 0.010, 0.010, 0.010, 0.010, 0.010, 0.010, 0.010, 0.010],
        safety_compliance_pct=[0.003, 0.003, 0.003, 0.003, 0.003, 0.003, 0.003, 0.003, 0.003, 0.003],
        cash_personnel_pct=[0.042, 0.043, 0.045, 0.046, 0.047, 0.048, 0.049, 0.049, 0.050, 0.050],
        other_opex_pct=[0.075, 0.073, 0.072, 0.071, 0.070, 0.070, 0.070, 0.070, 0.070, 0.070],
        ongoing_sbc_pct=[0.055, 0.050, 0.047, 0.045, 0.043, 0.042, 0.041, 0.041, 0.040, 0.040],
        da_pct=[0.025, 0.052, 0.076, 0.090, 0.095, 0.095, 0.093, 0.092, 0.091, 0.090],
        capex_pct=[0.255, 0.215, 0.170, 0.140, 0.125, 0.118, 0.114, 0.111, 0.109, 0.108],
        nwc_pct_of_delta_rev=0.030,
        sotp_mult_direct_api=14.0,
        sotp_mult_cloud_partner=8.5,
        sotp_mult_ent_code=22.0,
        sotp_mult_consumer=8.0,
        eff_tax_rate=[0.05, 0.10, 0.14, 0.18, 0.20, 0.21, 0.21, 0.21, 0.21, 0.21],
    )

    return {"bear": bear, "base": base, "bull": bull}


# ---------------------------------------------------------------------------
# WACC, DCF & SOTP Engines
# ---------------------------------------------------------------------------


def compute_wacc(p: ScenarioParams) -> Dict[str, float]:
    """Hamada-adjusted CAPM WACC (no governance premium inside WACC)."""
    de_ratio = p.debt_weight / (1.0 - p.debt_weight)
    beta_l = p.beta_unlevered * (1.0 + (1.0 - p.tax_rate) * de_ratio)
    ke = p.rf + beta_l * p.erp
    kd_after_tax = p.kd_pretax * (1.0 - p.tax_rate)
    wacc = (1.0 - p.debt_weight) * ke + p.debt_weight * kd_after_tax
    return {
        "rf": p.rf,
        "erp": p.erp,
        "beta_unlevered": p.beta_unlevered,
        "beta_levered": round(beta_l, 4),
        "debt_weight": p.debt_weight,
        "equity_weight": round(1.0 - p.debt_weight, 4),
        "ke": round(ke, 6),
        "kd_pretax": p.kd_pretax,
        "kd_after_tax": round(kd_after_tax, 6),
        "wacc": round(wacc, 6),
    }


def _implied_g_from_tv(tv_b: float, terminal_fcff_b: float, wacc: float) -> float:
    """Invert GGM: TV = FCF*(1+g)/(WACC-g) => g = (TV*WACC - FCF)/(TV + FCF)."""
    return (tv_b * wacc - terminal_fcff_b) / (tv_b + terminal_fcff_b)


def run_dcf(
    p: ScenarioParams,
    ye26_cash_b: float,
    bartz_rem_b: float,
    rev_scale: float = 1.0,
    wacc_override: float | None = None,
    g_override: float | None = None,
    margin_shift: float = 0.0,
    shares_b: float = PRIMARY_FD_SHARES_B,
) -> Dict:
    """Run 10Y DCF (2027E-2036E) with full segment build & GGM + Exit Mult cross-check."""
    wacc_info = compute_wacc(p)
    wacc = wacc_info["wacc"] if wacc_override is None else wacc_override
    g = p.terminal_g if g_override is None else g_override

    seg_prev = dict(FY26E_SEGMENTS_B)
    prev_total = sum(seg_prev.values())

    rows: List[Dict] = []
    pv_fcffs = 0.0
    cum_fcf_27_29 = 0.0

    for idx, yr in enumerate(YEARS):
        t = idx + 1  # end-of-year discounting (2027E=1 .. 2036E=10)
        seg = {
            "direct_api": seg_prev["direct_api"] * (1.0 + p.direct_api_growth[idx]),
            "cloud_partner": seg_prev["cloud_partner"] * (1.0 + p.cloud_partner_growth[idx]),
            "ent_code": seg_prev["ent_code"] * (1.0 + p.ent_code_growth[idx]),
            "consumer": seg_prev["consumer"] * (1.0 + p.consumer_growth[idx]),
        }
        seg_prev = seg
        rev = sum(seg.values()) * rev_scale

        inf_comp = rev * p.inference_compute_pct[idx]
        rd_comp = rev * p.rd_training_compute_pct[idx]
        all_comp = inf_comp + rd_comp
        revshare = rev * p.cloud_revshare_pct[idx]
        data_lic = rev * p.data_licensing_pct[idx]
        safety = rev * p.safety_compliance_pct[idx]
        cash_pers = rev * p.cash_personnel_pct[idx]
        other_opex = rev * p.other_opex_pct[idx]
        ongoing_sbc = rev * p.ongoing_sbc_pct[idx]

        # Note: all-compute economic cost includes D&A of direct hardware; D&A is
        # added back in FCFF and CapEx+lease prepayments deducted below.
        ebit_econ = (
            rev - all_comp - revshare - data_lic - safety
            - cash_pers - other_opex - ongoing_sbc
        ) + rev * margin_shift
        ebit_margin = ebit_econ / rev

        # Memo GAAP EBIT showing $24.1B RSU overhang (~$12.05B/yr FY27E-28E)
        rsu_overhang_amort = RSU_OVERHANG_AMORT_2Y_B / 2.0 if yr in (2027, 2028) else 0.0
        gaap_ebit_memo = ebit_econ - rsu_overhang_amort

        da = rev * p.da_pct[idx]
        ebitda = ebit_econ + da
        capex = rev * p.capex_pct[idx]
        delta_rev = rev - prev_total if idx > 0 else rev - FY26E_CONSENSUS_REV
        prev_total = rev
        nwc_chg = max(delta_rev, 0.0) * p.nwc_pct_of_delta_rev

        taxes = max(ebit_econ, 0.0) * p.eff_tax_rate[idx]
        nopat = ebit_econ - taxes
        fcff = nopat + da - capex - nwc_chg
        df = 1.0 / ((1.0 + wacc) ** t)
        pv_fcff = fcff * df
        pv_fcffs += pv_fcff
        if yr in (2027, 2028, 2029):
            cum_fcf_27_29 += fcff

        contrib_after_comp_and_revshare = (rev - all_comp - revshare) / rev
        rows.append({
            "year": yr,
            "direct_api_b": round(seg["direct_api"] * rev_scale, 3),
            "cloud_partner_b": round(seg["cloud_partner"] * rev_scale, 3),
            "ent_code_b": round(seg["ent_code"] * rev_scale, 3),
            "consumer_b": round(seg["consumer"] * rev_scale, 3),
            "revenue_b": round(rev, 3),
            "rev_yoy": round(delta_rev / (rev - delta_rev), 4) if (rev - delta_rev) > 0 else 0.0,
            "inference_compute_b": round(inf_comp, 3),
            "rd_training_compute_b": round(rd_comp, 3),
            "all_compute_b": round(all_comp, 3),
            "all_compute_pct": round(all_comp / rev, 4),
            "cloud_revshare_b": round(revshare, 3),
            "compute_and_channel_margin": round(contrib_after_comp_and_revshare, 4),
            "data_lic_and_safety_b": round(data_lic + safety, 3),
            "cash_personnel_b": round(cash_pers, 3),
            "other_opex_b": round(other_opex, 3),
            "ongoing_sbc_b": round(ongoing_sbc, 3),
            "ebit_econ_b": round(ebit_econ, 3),
            "ebit_margin": round(ebit_margin, 4),
            "gaap_ebit_memo_b": round(gaap_ebit_memo, 3),
            "ebitda_b": round(ebitda, 3),
            "ebitda_margin": round(ebitda / rev, 4),
            "da_b": round(da, 3),
            "capex_b": round(capex, 3),
            "nwc_chg_b": round(nwc_chg, 3),
            "nopat_b": round(nopat, 3),
            "fcff_b": round(fcff, 3),
            "fcf_margin": round(fcff / rev, 4),
            "discount_factor": round(df, 5),
            "pv_fcff_b": round(pv_fcff, 3),
        })

    # Terminal value — PRIMARY: Gordon Growth Model (GGM)
    last = rows[-1]
    if wacc <= g:
        raise ValueError(f"WACC ({wacc:.4f}) must exceed terminal g ({g:.4f})")
    tv_ggm_b = last["fcff_b"] * (1.0 + g) / (wacc - g)
    df_10 = 1.0 / ((1.0 + wacc) ** 10)
    pv_tv_ggm_b = tv_ggm_b * df_10
    ev_ggm_b = pv_fcffs + pv_tv_ggm_b

    # Bridge EV -> Equity (consistent with Full-FD gross options!)
    # Equity = EV + YE26 Cash + Option Exercise Proceeds - Funded Debt - Bartz Rem - Litigation Reserve
    net_bridge_b = (
        ye26_cash_b
        + OPTION_PROCEEDS_B
        - FUNDED_DEBT_B
        - bartz_rem_b
        - p.unaccrued_litigation_reserve_b
    )
    eq_pre_gov_ggm_b = ev_ggm_b + net_bridge_b
    eq_post_gov_ggm_b = eq_pre_gov_ggm_b * (1.0 - p.governance_discount)
    px_pre_gov_ggm = eq_pre_gov_ggm_b / shares_b
    px_post_gov_ggm = eq_post_gov_ggm_b / shares_b

    # Terminal value — CROSS-CHECK: Exit EV/EBITDA Multiple
    tv_exit_b = last["ebitda_b"] * p.exit_ebitda_multiple
    implied_g_exit = _implied_g_from_tv(tv_exit_b, last["fcff_b"], wacc)
    exit_is_memo_only = implied_g_exit > NOMINAL_GDP_CEILING
    pv_tv_exit_b = tv_exit_b * df_10
    ev_exit_b = pv_fcffs + pv_tv_exit_b
    eq_pre_gov_exit_b = ev_exit_b + net_bridge_b
    eq_post_gov_exit_b = eq_pre_gov_exit_b * (1.0 - p.governance_discount)
    px_pre_gov_exit = eq_pre_gov_exit_b / shares_b
    px_post_gov_exit = eq_post_gov_exit_b / shares_b
    implied_exit_mult_ggm = tv_ggm_b / last["ebitda_b"] if last["ebitda_b"] > 0 else float("nan")
    reinv_2036_b = last["capex_b"] - last["da_b"] + last["nwc_chg_b"]
    reinv_rate_2036 = reinv_2036_b / last["nopat_b"] if last["nopat_b"] > 0 else float("nan")
    implied_roic_2036 = g / reinv_rate_2036 if reinv_rate_2036 > 0 else float("nan")

    return {
        "scenario": p.name,
        "wacc_detail": wacc_info,
        "wacc": round(wacc, 6),
        "terminal_g": round(g, 4),
        "governance_discount": p.governance_discount,
        "unaccrued_litigation_reserve_b": p.unaccrued_litigation_reserve_b,
        "shares_b": round(shares_b, 4),
        "net_bridge_b": round(net_bridge_b, 3),
        "cum_fcf_2027_2029_b": round(cum_fcf_27_29, 3),
        "pv_fcffs_b": round(pv_fcffs, 3),
        "tv_ggm_b": round(tv_ggm_b, 3),
        "pv_tv_ggm_b": round(pv_tv_ggm_b, 3),
        "tv_share_of_ev_ggm": round(pv_tv_ggm_b / ev_ggm_b, 4),
        "implied_exit_ebitda_mult_ggm": round(implied_exit_mult_ggm, 2),
        "terminal_reinv_rate_2036": round(reinv_rate_2036, 4),
        "terminal_implied_roic_2036": round(implied_roic_2036, 4),
        "ev_ggm_b": round(ev_ggm_b, 3),
        "equity_pre_gov_ggm_b": round(eq_pre_gov_ggm_b, 3),
        "equity_post_gov_ggm_b": round(eq_post_gov_ggm_b, 3),
        "price_pre_gov_ggm": round(px_pre_gov_ggm, 2),
        "price_post_gov_ggm": round(px_post_gov_ggm, 2),
        "upside_post_gov_ggm": round(px_post_gov_ggm / CURRENT_PRICE - 1.0, 4),
        # Exit multiple cross-check
        "exit_ebitda_multiple": p.exit_ebitda_multiple,
        "tv_exit_b": round(tv_exit_b, 3),
        "pv_tv_exit_b": round(pv_tv_exit_b, 3),
        "ev_exit_b": round(ev_exit_b, 3),
        "equity_pre_gov_exit_b": round(eq_pre_gov_exit_b, 3),
        "equity_post_gov_exit_b": round(eq_post_gov_exit_b, 3),
        "price_pre_gov_exit": round(px_pre_gov_exit, 2),
        "price_post_gov_exit": round(px_post_gov_exit, 2),
        "implied_g_from_exit_mult": round(implied_g_exit, 4),
        "exit_mult_flag": "MEMO ONLY (g > GDP)" if exit_is_memo_only else "OK (g <= GDP)",
        "annual_rows": rows,
    }


def run_sotp(
    p: ScenarioParams,
    ye26_cash_b: float,
    bartz_rem_b: float,
    dcf_2027_row: Dict,
    override_multiples: Dict[str, float] | None = None,
    shares_b: float = PRIMARY_FD_SHARES_B,
    label: str | None = None,
) -> Dict:
    """Revenue-stream SOTP anchored to FY2027E segment revenue."""
    m = override_multiples or {
        "direct_api": p.sotp_mult_direct_api,
        "cloud_partner": p.sotp_mult_cloud_partner,
        "ent_code": p.sotp_mult_ent_code,
        "consumer": p.sotp_mult_consumer,
    }
    segs = [
        ("Direct API & Developer Platform", dcf_2027_row["direct_api_b"], m["direct_api"]),
        ("Cloud Partner Marketplace (AWS/GCP/Azure)", dcf_2027_row["cloud_partner_b"], m["cloud_partner"]),
        ("Enterprise Suites & Claude Code", dcf_2027_row["ent_code_b"], m["ent_code"]),
        ("Consumer Subscriptions (Pro/Max/Ultra)", dcf_2027_row["consumer_b"], m["consumer"]),
    ]
    items = []
    total_ev = 0.0
    total_rev = 0.0
    for seg_name, rev_b, mult in segs:
        ev_b = rev_b * mult
        total_ev += ev_b
        total_rev += rev_b
        items.append({
            "segment": seg_name,
            "fy27e_rev_b": round(rev_b, 3),
            "ev_sales_mult": mult,
            "ev_b": round(ev_b, 3),
            "per_share_fd": round(ev_b / shares_b, 2),
        })
    for it in items:
        it["ev_share"] = round(it["ev_b"] / total_ev, 4)

    net_bridge_b = (
        ye26_cash_b
        + OPTION_PROCEEDS_B
        - FUNDED_DEBT_B
        - bartz_rem_b
        - p.unaccrued_litigation_reserve_b
    )
    eq_pre = total_ev + net_bridge_b
    eq_post = eq_pre * (1.0 - p.governance_discount)
    return {
        "label": label or f"{p.name} SOTP",
        "scenario": p.name,
        "segments": items,
        "fy27e_total_rev_b": round(total_rev, 3),
        "blended_ev_fy27e_sales": round(total_ev / total_rev, 2),
        "total_ev_b": round(total_ev, 3),
        "net_bridge_b": round(net_bridge_b, 3),
        "equity_pre_gov_b": round(eq_pre, 3),
        "governance_discount": p.governance_discount,
        "equity_post_gov_b": round(eq_post, 3),
        "price_pre_gov": round(eq_pre / shares_b, 2),
        "price_post_gov": round(eq_post / shares_b, 2),
        "upside_post_gov": round((eq_post / shares_b) / CURRENT_PRICE - 1.0, 4),
    }


def _bisect(fn, lo: float, hi: float, tol: float = 1e-6, max_iter: int = 120) -> float:
    f_lo, f_hi = fn(lo), fn(hi)
    if f_lo * f_hi > 0:
        raise ValueError(f"Root not bracketed: f({lo})={f_lo:.4f}, f({hi})={f_hi:.4f}")
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        f_mid = fn(mid)
        if abs(f_mid) < tol or (hi - lo) < tol:
            return mid
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return 0.5 * (lo + hi)


def run_reverse_dcf(base: ScenarioParams, ye26_cash_b: float, bartz_rem_b: float) -> Dict:
    """Invert $157.05 FD ($2.85T cap) into implied revenue, margin, and WACC."""
    def px_scale(s: float, gov: float) -> float:
        p2 = ScenarioParams(**{**asdict(base), "governance_discount": gov})
        return run_dcf(p2, ye26_cash_b, bartz_rem_b, rev_scale=s)["price_post_gov_ggm"]

    mult_no_gov = _bisect(lambda s: px_scale(s, 0.0) - CURRENT_PRICE, 0.2, 10.0)
    mult_with_gov = _bisect(lambda s: px_scale(s, base.governance_discount) - CURRENT_PRICE, 0.2, 10.0)

    dcf_no_gov = run_dcf(
        ScenarioParams(**{**asdict(base), "governance_discount": 0.0}),
        ye26_cash_b, bartz_rem_b, rev_scale=mult_no_gov,
    )
    dcf_with_gov = run_dcf(base, ye26_cash_b, bartz_rem_b, rev_scale=mult_with_gov)

    def rev_at(dcf_res: Dict, yr: int) -> float:
        return next(r["revenue_b"] for r in dcf_res["annual_rows"] if r["year"] == yr)

    # Implied WACC holding Base cash flows fixed
    wacc_no_gov = _bisect(
        lambda w: run_dcf(
            ScenarioParams(**{**asdict(base), "governance_discount": 0.0}),
            ye26_cash_b, bartz_rem_b, wacc_override=w,
        )["price_post_gov_ggm"] - CURRENT_PRICE,
        0.035, 0.22,
    )
    wacc_with_gov = _bisect(
        lambda w: run_dcf(base, ye26_cash_b, bartz_rem_b, wacc_override=w)["price_post_gov_ggm"] - CURRENT_PRICE,
        0.035, 0.22,
    )

    # Implied equivalent WACC bps for Base -12% governance discount
    base_px_post = run_dcf(base, ye26_cash_b, bartz_rem_b)["price_post_gov_ggm"]
    wacc_equiv_gov = _bisect(
        lambda w: run_dcf(
            ScenarioParams(**{**asdict(base), "governance_discount": 0.0}),
            ye26_cash_b, bartz_rem_b, wacc_override=w,
        )["price_post_gov_ggm"] - base_px_post,
        0.04, 0.22,
    )
    base_wacc = compute_wacc(base)["wacc"]

    # Implied uniform EBIT margin shift (holding Base revenue fixed)
    margin_shift_no_gov = _bisect(
        lambda m: run_dcf(
            ScenarioParams(**{**asdict(base), "governance_discount": 0.0}),
            ye26_cash_b, bartz_rem_b, margin_shift=m,
        )["price_post_gov_ggm"] - CURRENT_PRICE,
        -0.15, 0.90,
    )
    margin_shift_with_gov = _bisect(
        lambda m: run_dcf(base, ye26_cash_b, bartz_rem_b, margin_shift=m)["price_post_gov_ggm"] - CURRENT_PRICE,
        -0.15, 0.90,
    )
    base_2036_ebit_m = run_dcf(base, ye26_cash_b, bartz_rem_b)["annual_rows"][-1]["ebit_margin"]
    base_2036_fcf_m = run_dcf(base, ye26_cash_b, bartz_rem_b)["annual_rows"][-1]["fcf_margin"]

    # Grid: for a given 2036E steady-state FCF margin, what 2036E rev does $157.05 imply (with -12% gov disc)?
    target_eq_pre_gov = (CURRENT_PRICE * PRIMARY_FD_SHARES_B) / (1.0 - base.governance_discount)
    net_bridge_b = ye26_cash_b + OPTION_PROCEEDS_B - FUNDED_DEBT_B - bartz_rem_b - base.unaccrued_litigation_reserve_b
    target_ev_with_gov = target_eq_pre_gov - net_bridge_b
    target_ev_no_gov = CURRENT_PRICE * PRIMARY_FD_SHARES_B - net_bridge_b

    # Solve required 2036E revenue & 2031E revenue (proportional scaling of revenue path)
    # under different constant margin shifts corresponding to target 2036E FCF margins
    margin_grid = []
    for target_fcf_m in [0.18, 0.22, 0.25, 0.30, 0.35]:
        delta_ebit = (target_fcf_m - base_2036_fcf_m) / (1.0 - 0.21)
        req_scale = _bisect(
            lambda s: run_dcf(base, ye26_cash_b, bartz_rem_b, rev_scale=s, margin_shift=delta_ebit)["price_post_gov_ggm"] - CURRENT_PRICE,
            0.2, 20.0,
        )
        res_g = run_dcf(base, ye26_cash_b, bartz_rem_b, rev_scale=req_scale, margin_shift=delta_ebit)
        margin_grid.append({
            "target_2036e_fcf_margin": round(res_g["annual_rows"][-1]["fcf_margin"], 4),
            "target_2036e_ebit_margin": round(res_g["annual_rows"][-1]["ebit_margin"], 4),
            "req_rev_scale_vs_base": round(req_scale, 3),
            "req_2031e_rev_b": round(rev_at(res_g, 2031), 1),
            "req_2036e_rev_b": round(rev_at(res_g, 2036), 1),
        })

    return {
        "current_price": CURRENT_PRICE,
        "fd_market_cap_b": round(CURRENT_PRICE * PRIMARY_FD_SHARES_B, 2),
        "target_ev_no_gov_b": round(target_ev_no_gov, 2),
        "target_ev_with_gov_12pct_b": round(target_ev_with_gov, 2),
        "implied_rev_scale_no_gov": round(mult_no_gov, 3),
        "implied_rev_scale_with_gov": round(mult_with_gov, 3),
        "req_2031e_rev_no_gov_b": round(rev_at(dcf_no_gov, 2031), 1),
        "req_2036e_rev_no_gov_b": round(rev_at(dcf_no_gov, 2036), 1),
        "req_2031e_rev_with_gov_b": round(rev_at(dcf_with_gov, 2031), 1),
        "req_2036e_rev_with_gov_b": round(rev_at(dcf_with_gov, 2036), 1),
        "implied_wacc_no_gov": round(wacc_no_gov, 6),
        "implied_wacc_with_gov": round(wacc_with_gov, 6),
        "base_wacc": round(base_wacc, 6),
        "gov_discount_12pct_equiv_wacc_bps": round((wacc_equiv_gov - base_wacc) * 10000, 1),
        "implied_ebit_margin_shift_no_gov": round(margin_shift_no_gov, 4),
        "implied_2036e_ebit_margin_no_gov": round(base_2036_ebit_m + margin_shift_no_gov, 4),
        "implied_2036e_fcf_margin_no_gov": round(base_2036_fcf_m + margin_shift_no_gov * 0.79, 4),
        "implied_ebit_margin_shift_with_gov": round(margin_shift_with_gov, 4),
        "implied_2036e_ebit_margin_with_gov": round(base_2036_ebit_m + margin_shift_with_gov, 4),
        "implied_2036e_fcf_margin_with_gov": round(base_2036_fcf_m + margin_shift_with_gov * 0.79, 4),
        "req_rev_by_fcf_margin_grid": margin_grid,
    }


def run_01_som_cross_check(base: ScenarioParams, ye26_cash_b: float, bartz_rem_b: float) -> Dict:
    """Memo cross-check using 01_industry_macro.md conservative deduplicated SOM path.

    01 Table 7-1 Base: 2030E $204.8B, 2035E $370.3B (vs our Base 2030E $343.2B, 2035E $576.5B).
    """
    base_res = run_dcf(base, ye26_cash_b, bartz_rem_b)
    r30 = next(r["revenue_b"] for r in base_res["annual_rows"] if r["year"] == 2030)
    r35 = next(r["revenue_b"] for r in base_res["annual_rows"] if r["year"] == 2035)
    # Approximate scale factor aligning 2030E & 2035E midpoint to 01's SOM
    scale = 0.5 * (204.8 / r30 + 370.3 / r35)
    som_res = run_dcf(base, ye26_cash_b, bartz_rem_b, rev_scale=scale)
    return {
        "scale_vs_base": round(scale, 3),
        "som_2027e_rev_b": som_res["annual_rows"][0]["revenue_b"],
        "som_2030e_rev_b": som_res["annual_rows"][3]["revenue_b"],
        "som_2035e_rev_b": som_res["annual_rows"][8]["revenue_b"],
        "price_pre_gov_ggm": som_res["price_pre_gov_ggm"],
        "price_post_gov_ggm": som_res["price_post_gov_ggm"],
        "upside_post_gov": som_res["upside_post_gov_ggm"],
    }


def run_monte_carlo(
    base: ScenarioParams,
    ye26_cash_b: float,
    bartz_rem_b: float,
    n_draws: int = 10_000,
    seed: int = 42,
) -> Dict:
    """Vectorized 10,000-draw Monte Carlo around Base DCF (GGM, post-gov discount)."""
    rng = np.random.default_rng(seed)

    # Extract Base revenue & cost vectors (length 10)
    base_dcf = run_dcf(base, ye26_cash_b, bartz_rem_b)
    rev_base = np.array([r["revenue_b"] for r in base_dcf["annual_rows"]])  # (10,)
    op_cost_pct_base = np.array([
        base.inference_compute_pct[i] + base.rd_training_compute_pct[i]
        + base.cloud_revshare_pct[i] + base.data_licensing_pct[i]
        + base.safety_compliance_pct[i] + base.cash_personnel_pct[i]
        + base.other_opex_pct[i] + base.ongoing_sbc_pct[i]
        for i in range(10)
    ])
    da_pct = np.array(base.da_pct)
    capex_pct = np.array(base.capex_pct)
    tax_vec = np.array(base.eff_tax_rate)

    # Correlated draws: slight positive corr between growth & margin, mild neg w/ WACC
    # Standard normal base
    z = rng.standard_normal((n_draws, 3))
    # Cholesky for [rev_scale, margin_shift, wacc]
    corr = np.array([
        [1.00,  0.30, -0.20],
        [0.30,  1.00, -0.15],
        [-0.20, -0.15, 1.00],
    ])
    L = np.linalg.cholesky(corr)
    zc = z @ L.T

    # 1. Revenue scale: lognormal centered around ~1.0 (sigma=0.30 -> ~P10=0.65x, P90=1.40x)
    rev_scale = np.clip(np.exp(-0.5 * 0.30**2 + 0.30 * zc[:, 0]), 0.40, 2.50)
    # 2. Structural EBIT margin shift: N(0, 4.5%), clipped [-12%, +12%]
    margin_shift = np.clip(0.045 * zc[:, 1], -0.12, 0.12)
    # 3. WACC: N(11.29%, 1.15%), clipped [8.2%, 15.0%]
    base_wacc = compute_wacc(base)["wacc"]
    wacc = np.clip(base_wacc + 0.0115 * zc[:, 2], 0.082, 0.150)
    # 4. Terminal g: Triangular (2.0%, 3.0%, 3.8%)
    g = rng.triangular(0.020, 0.030, 0.038, size=n_draws)
    # 5. Governance discount: Triangular (10%, 12%, 15%) per 05 report
    gov = rng.triangular(0.10, 0.12, 0.15, size=n_draws)
    # 6. Unaccrued litigation reserve: Triangular ($0.4B, $2.0B, $5.5B) per 06 report
    lit = rng.triangular(0.40, 2.00, 5.50, size=n_draws)

    # Vectorized cash flows: shape (n_draws, 10)
    rev = rev_scale[:, None] * rev_base[None, :]
    ebit_m = (1.0 - op_cost_pct_base[None, :]) + margin_shift[:, None]
    ebit = rev * ebit_m
    nopat = ebit - np.maximum(ebit, 0.0) * tax_vec[None, :]
    da = rev * da_pct[None, :]
    capex = rev * capex_pct[None, :]

    rev_prev = np.concatenate([np.full((n_draws, 1), FY26E_CONSENSUS_REV), rev[:, :-1]], axis=1)
    nwc_chg = np.maximum(rev - rev_prev, 0.0) * base.nwc_pct_of_delta_rev
    fcff = nopat + da - capex - nwc_chg

    t_idx = np.arange(1, 11)[None, :]
    df = 1.0 / ((1.0 + wacc[:, None]) ** t_idx)
    pv_fcff = np.sum(fcff * df, axis=1)

    tv_ggm = fcff[:, -1] * (1.0 + g) / (wacc - g)
    pv_tv = tv_ggm * df[:, -1]
    ev = pv_fcff + pv_tv

    eq_pre = ev + ye26_cash_b + OPTION_PROCEEDS_B - FUNDED_DEBT_B - bartz_rem_b - lit
    eq_post = eq_pre * (1.0 - gov)
    px = eq_post / PRIMARY_FD_SHARES_B

    return {
        "n_draws": n_draws,
        "seed": seed,
        "mean": round(float(np.mean(px)), 2),
        "median": round(float(np.median(px)), 2),
        "std": round(float(np.std(px)), 2),
        "p10": round(float(np.percentile(px, 10)), 2),
        "p25": round(float(np.percentile(px, 25)), 2),
        "p75": round(float(np.percentile(px, 75)), 2),
        "p90": round(float(np.percentile(px, 90)), 2),
        "p_above_current_157_05": round(float(np.mean(px > CURRENT_PRICE)), 4),
        "p_above_ipo_83": round(float(np.mean(px > IPO_PRICE)), 4),
        "p_above_morningstar_92": round(float(np.mean(px > 92.0)), 4),
        "p_below_50": round(float(np.mean(px < 50.0)), 4),
    }


def run_sensitivity_grid(base: ScenarioParams, ye26_cash_b: float, bartz_rem_b: float) -> Dict:
    """2D sensitivity grid: WACC vs Terminal g (post-governance-discount FD price)."""
    wacc_vals = [0.085, 0.095, 0.105, compute_wacc(base)["wacc"], 0.120, 0.130, 0.140]
    g_vals = [0.020, 0.025, 0.030, 0.035, 0.040]
    matrix = []
    for w in wacc_vals:
        row = []
        for g in g_vals:
            res = run_dcf(base, ye26_cash_b, bartz_rem_b, wacc_override=w, g_override=g)
            row.append(res["price_post_gov_ggm"])
        matrix.append(row)
    return {
        "wacc_labels": [f"{w*100:.2f}%" for w in wacc_vals],
        "wacc_values": [round(w, 6) for w in wacc_vals],
        "g_labels": [f"{g*100:.1f}%" for g in g_vals],
        "g_values": g_vals,
        "prices_post_gov_fd": matrix,
    }


def build_dilution_bridge(base_eq_post_b: float, base_eq_pre_b: float, gov_disc: float) -> Dict:
    """Reconcile share counts, market caps, EV, and per-share Fair Value across bases.

    Strictly pairs ex-greenshoe shares (18.145B) with ex-greenshoe cash ($232.40B)
    and post-greenshoe shares (18.292B) with post-greenshoe cash ($244.52B).
    """
    def entry(
        label: str,
        shares_b: float,
        cash_sep30_b: float = PF_CASH_SEP30_INCL_GS_B,
        opt_proceeds: float = OPTION_PROCEEDS_B,
        eq_pre_adj_b: float = 0.0,
        note: str = "",
    ) -> Dict:
        mcap_spot = CURRENT_PRICE * shares_b
        ev_spot = mcap_spot - cash_sep30_b - opt_proceeds + FUNDED_DEBT_B
        eq_pre = base_eq_pre_b + eq_pre_adj_b
        eq_post = eq_pre * (1.0 - gov_disc)
        return {
            "basis": label,
            "shares_b": round(shares_b, 4),
            "cash_sep30_b": round(cash_sep30_b, 2),
            "market_cap_at_157_05_b": round(mcap_spot, 2),
            "ev_at_157_05_b": round(ev_spot, 2),
            "base_dcf_post_gov_per_share": round(eq_post / shares_b, 2),
            "base_dcf_pre_gov_per_share": round(eq_pre / shares_b, 2),
            "note": note,
        }

    return {
        "components": {
            "class_a_ex_greenshoe_b": round(CLASS_A_EX_GREENSHOE_B, 6),
            "greenshoe_b": round(GREENSHOE_B, 6),
            "class_a_basic_b": round(CLASS_A_BASIC_B, 6),
            "class_n_basic_b": round(CLASS_N_BASIC_B, 6),
            "basic_ex_greenshoe_b": round(BASIC_EX_GREENSHOE_B, 6),
            "basic_incl_greenshoe_b": round(BASIC_SHARES_B, 6),
            "options_gross_b": round(OPTIONS_B, 6),
            "options_waep": OPTIONS_WAEP,
            "options_exercise_proceeds_b": round(OPTION_PROCEEDS_B, 3),
            "rsu_pre_sep30_b": round(RSU_PRE_SEP30_B, 6),
            "rsu_post_sep30_b": round(RSU_POST_SEP30_B, 6),
            "rsu_total_b": round(RSU_TOTAL_B, 6),
            "amzn_conv_notes_rem_b": round(AMZN_CONV_NOTES_REM_B, 6),
            "donation_match_vested_b": round(DONATION_MATCH_VESTED_B, 6),
            "gross_sum_ex_greenshoe_b": round(GROSS_SUM_EX_GREENSHOE_B, 6),
            "ex_greenshoe_fd_424b4_b": round(EX_GREENSHOE_FD_SHARES_B, 6),
            "post_greenshoe_fd_b": round(POST_GREENSHOE_FD_SHARES_B, 6),
            "primary_fd_b": round(PRIMARY_FD_SHARES_B, 6),
            "tsm_fd_at_157_05_b": round(TSM_FD_SHARES_B, 6),
            "pbf_2pct_on_basic_b": round(PBF_2PCT_ON_BASIC_B, 4),
            "pbf_2pct_on_fd_b": round(PBF_2PCT_ON_FD_B, 4),
            "fd_with_pbf_2pct_b": round(FD_WITH_PBF_2PCT_B, 4),
            "unissued_eip_espp_pool_b": round(UNISSUED_POOL_B, 6),
            "max_potential_shares_b": round(MAX_POTENTIAL_SHARES_B, 4),
            "greenshoe_net_04_b": GREENSHOE_NET_04_B,
            "greenshoe_spread_diff_04_vs_08_b": round(GREENSHOE_B * IPO_PRICE - GREENSHOE_NET_04_B, 3),
            "rsu_overhang_total_b": RSU_OVERHANG_TOTAL_B,
            "rsu_overhang_immediate_b": RSU_OVERHANG_IPO_CATCHUP_B,
            "rsu_overhang_2y_amort_b": RSU_OVERHANG_AMORT_2Y_B,
        },
        "table": [
            entry("Basic O/S (Class A+N, incl. greenshoe)", BASIC_SHARES_B, PF_CASH_SEP30_INCL_GS_B, 0.0, 0.0, "Robinhood / terminal headline; omits options/RSU/AMZN notes"),
            entry("424B4 Ex-GS FD (18.145B / $232.40B cash)", EX_GREENSHOE_FD_SHARES_B, PF_CASH_424B4_EX_GS_B, OPTION_PROCEEDS_B, -GREENSHOE_NET_04_B, "Closed pre-greenshoe reconciliation (04 headline)"),
            entry("TSM FD @ $157.05 (Post-GS base)", TSM_FD_SHARES_B, PF_CASH_SEP30_INCL_GS_B, 0.0, -OPTION_PROCEEDS_B, "Net of $5.16B/$157.05 = 32.9M buyback; zero cash added"),
            entry("Primary Post-GS FD (gross options + $5.16B)", PRIMARY_FD_SHARES_B, PF_CASH_SEP30_INCL_GS_B, OPTION_PROCEEDS_B, 0.0, "PRIMARY ANCHOR (post-Nov 20 greenshoe, $244.52B cash)"),
            entry("Post-GS FD + PBF 2% Trigger ($124.50 crossed)", FD_WITH_PBF_2PCT_B, PF_CASH_SEP30_INCL_GS_B, OPTION_PROCEEDS_B, 0.0, "Discretionary +2% PBF issuance triggered above $124.50"),
            entry("Max Potential (+EIP/ESPP unissued pool)", MAX_POTENTIAL_SHARES_B, PF_CASH_SEP30_INCL_GS_B, OPTION_PROCEEDS_B, 0.0, "MEMO ONLY — ongoing SBC expensed in EBIT/FCF"),
        ],
    }


# ---------------------------------------------------------------------------
# Charts (English-only labels/titles/legends!)
# ---------------------------------------------------------------------------

def _setup_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.5,
        "text.parse_math": False,
        "axes.edgecolor": "#CCCCCC",
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.color": "#E5E7EB",
        "grid.linewidth": 0.6,
        "figure.facecolor": "white",
        "axes.facecolor": "#FAFAFC",
    })


def plot_football_field(summary: Dict, out_path: Path) -> None:
    """Horizontal valuation football field chart (English-only)."""
    _setup_style()
    dcf = summary["dcf"]
    sotp = summary["sotp"]
    disc_sotp = summary["peer_anchored_disciplined_sotp"]
    mc = summary["monte_carlo"]
    som = summary["som_01_cross_check"]

    exit_memo = (
        dcf["bear"]["exit_mult_flag"] != "OK (g <= GDP)"
        or dcf["base"]["exit_mult_flag"] != "OK (g <= GDP)"
        or dcf["bull"]["exit_mult_flag"] != "OK (g <= GDP)"
    )
    exit_label = (
        "10Y DCF Exit Mult. [MEMO ONLY: g>GDP]"
        if exit_memo else "10Y DCF Exit Mult. (Post-Gov)"
    )

    rows = [
        ("IPO / Series H Anchors", SERIES_H_PRICE, IPO_PRICE, FIRST_DAY_CLOSE, "#64748B", False, None),
        ("Wall Street 12M Targets (n=14)", 135.0, 160.0, 185.0, "#0EA5E9", False, ("Morningstar $92", 92.0)),
        ("01 Macro SOM Base DCF (Post-Gov)", som["price_post_gov_ggm"], som["price_post_gov_ggm"], som["price_post_gov_ggm"], "#94A3B8", False, None),
        ("Peer-Anchored Disciplined SOTP", disc_sotp["price_post_gov"], disc_sotp["price_post_gov"], disc_sotp["price_post_gov"], "#DC2626", False, None),
        ("Monte Carlo 10k (P10 / Med / P90)", mc["p10"], mc["median"], mc["p90"], "#7C3AED", False, None),
        (exit_label, dcf["bear"]["price_post_gov_exit"], dcf["base"]["price_post_gov_exit"], dcf["bull"]["price_post_gov_exit"], "#9CA3AF", exit_memo, None),
        ("SOTP FY27E Rev-Stream (Post-Gov)", sotp["bear"]["price_post_gov"], sotp["base"]["price_post_gov"], sotp["bull"]["price_post_gov"], "#D97706", False, None),
        ("10Y DCF GGM (Pre-Gov, Primary)", dcf["bear"]["price_pre_gov_ggm"], dcf["base"]["price_pre_gov_ggm"], dcf["bull"]["price_pre_gov_ggm"], "#0F766E", False, None),
        ("10Y DCF GGM (Post-Gov, Primary)", dcf["bear"]["price_post_gov_ggm"], dcf["base"]["price_post_gov_ggm"], dcf["bull"]["price_post_gov_ggm"], "#1D4ED8", False, None),
    ]

    fig, ax = plt.subplots(figsize=(11.5, 6.6))
    y_pos = np.arange(len(rows))
    bar_h = 0.52
    halo = dict(facecolor="#FAFAFC", edgecolor="none", pad=1.0, alpha=0.88)

    for i, (label, lo, mid, hi, color, hatched, dot) in enumerate(rows):
        if abs(hi - lo) < 0.01:
            ax.plot(mid, i, marker="D", markersize=10, color=color, zorder=5,
                    markeredgecolor="white", markeredgewidth=1.0)
            ax.text(mid + 4.0, i, f"${mid:.2f}", va="center", ha="left",
                    fontsize=8.5, fontweight="bold", color=color, bbox=halo)
        else:
            ax.barh(
                i, hi - lo, left=lo, height=bar_h, color=color,
                alpha=0.35 if hatched else 0.78,
                edgecolor="#374151" if hatched else color,
                hatch="///" if hatched else None,
                linewidth=1.0, zorder=3,
            )
            ax.plot(mid, i, marker="o", markersize=7.5, color="white",
                    markeredgecolor="#111827", markeredgewidth=1.6, zorder=5)
            ax.text(lo - 2.5, i, f"${lo:.0f}", va="center", ha="right",
                    fontsize=8, color="#334155", bbox=halo)
            ax.text(hi + 2.5, i, f"${hi:.0f}", va="center", ha="left",
                    fontsize=8, color="#334155", bbox=halo)
            ax.text(mid, i + 0.31, f"${mid:.2f}", va="bottom", ha="center",
                    fontsize=7.6, fontweight="bold", color="#111827", bbox=halo)
        if dot:
            ax.plot(dot[1], i, marker="v", markersize=8.5, color="#B91C1C", zorder=6)
            ax.text(dot[1], i + 0.28, dot[0], va="bottom", ha="center",
                    fontsize=7.4, color="#B91C1C", fontweight="bold", bbox=halo)

    # Current price & IPO reference lines
    fd_cap_t = (CURRENT_PRICE * PRIMARY_FD_SHARES_B) / 1000.0
    ax.axvline(CURRENT_PRICE, color="#DC2626", linestyle="--", linewidth=1.8, zorder=4)
    ax.text(CURRENT_PRICE + 2.0, len(rows) - 0.32, f"Dec 24 Close: ${CURRENT_PRICE:.2f}\n(FD Cap: ${fd_cap_t:.2f}T)",
            color="#DC2626", fontsize=8.3, fontweight="bold", va="bottom", ha="left", bbox=halo)
    ax.axvline(IPO_PRICE, color="#475569", linestyle=":", linewidth=1.3, zorder=2)
    ax.text(IPO_PRICE, -0.58, f"IPO ${IPO_PRICE:.0f}", color="#475569", fontsize=7.5, ha="center", va="top")

    ax.set_yticks(y_pos)
    ax.set_yticklabels([r[0] for r in rows], fontsize=9)
    max_x = max(r[3] for r in rows)
    ax.set_xlim(0, max(260, math.ceil(max_x * 1.12 / 20) * 20))
    ax.set_ylim(-0.92, len(rows) + 0.45)
    ax.set_xlabel(f"Implied Share Price (USD / Fully Diluted Share, {PRIMARY_FD_SHARES_B:.3f}B Post-GS FD)", fontsize=10, fontweight="bold")
    ax.set_title("Anthropic, PBC (NASDAQ: ANT) — Valuation Football Field (as of Dec 28, 2026)",
                 fontsize=12.5, fontweight="bold", pad=16)
    ax.grid(axis="x", linestyle="-", alpha=0.6)
    ax.grid(axis="y", visible=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    note = (
        f"Notes: Primary anchor = {PRIMARY_FD_SHARES_B:.3f}B Post-GS FD shares + $5.16B option proceeds; "
        f"YE2026 cash = ${summary['q4_rollforward']['ye26_cash_b']:.2f}B (excl. $2.54B restricted). Gov. discount: -15%/-12%/-10%. "
        "White circle = Base/Median."
    )
    fig.text(0.015, 0.01, note, fontsize=7.3, color="#64748B")
    plt.tight_layout(rect=[0, 0.035, 1, 1])
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def plot_sensitivity_heatmap(sens: Dict, base_wacc: float, base_g: float, out_path: Path) -> None:
    """2D sensitivity heatmap: WACC vs Terminal Growth (English-only)."""
    _setup_style()
    mat = np.array(sens["prices_post_gov_fd"])
    fig, ax = plt.subplots(figsize=(9.2, 5.8))

    vmin, vmax = float(np.min(mat)), float(np.max(mat))
    base_val = float(
        mat[
            int(np.argmin([abs(w - base_wacc) for w in sens["wacc_values"]])),
            int(np.argmin([abs(g - base_g) for g in sens["g_values"]])),
        ]
    )
    norm = matplotlib.colors.TwoSlopeNorm(vmin=vmin, vcenter=base_val, vmax=vmax)
    im = ax.imshow(mat, cmap="RdYlGn", norm=norm, aspect="auto")

    ax.set_xticks(np.arange(len(sens["g_labels"])))
    ax.set_xticklabels(sens["g_labels"], fontsize=9.5, fontweight="bold")
    ax.set_yticks(np.arange(len(sens["wacc_labels"])))
    ax.set_yticklabels(sens["wacc_labels"], fontsize=9.5, fontweight="bold")
    ax.set_xlabel("Terminal Perpetuity Growth Rate (g)", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_ylabel("Base WACC (Pre-Governance Discount)", fontsize=10.5, fontweight="bold", labelpad=8)
    ax.set_title(f"ANT Base 10Y DCF (Post-Gov -12%, {PRIMARY_FD_SHARES_B:.3f}B FD) — WACC vs. Terminal Growth ($/sh)",
                 fontsize=11.5, fontweight="bold", pad=12)

    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = mat[i, j]
            diff = (val / CURRENT_PRICE - 1.0) * 100.0
            rgba = im.cmap(norm(val))
            lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
            txt_color = "#FFFFFF" if lum < 0.48 else "#111827"
            is_base = abs(sens["wacc_values"][i] - base_wacc) < 1e-4 and abs(sens["g_values"][j] - base_g) < 1e-4
            ax.text(j, i, f"${val:.2f}\n({diff:+.0f}%)", ha="center", va="center",
                    fontsize=8.3, fontweight="bold" if is_base else "normal",
                    color=txt_color)
            if is_base:
                rect = mpatches.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False,
                                          edgecolor="#1D4ED8", linewidth=2.8, zorder=5)
                ax.add_patch(rect)

    cbar = fig.colorbar(im, ax=ax, shrink=0.92, pad=0.03)
    cbar.set_label(f"Implied FD Price (Yellow ≈ Base ${base_val:.2f}; % vs. $157.05)", fontsize=8.7)
    ax.grid(False)
    fig.text(
        0.02, 0.012,
        f"Blue border = Base Case (WACC 11.29%, g 3.0% -> ${base_val:.2f}). "
        f"Color centered at Base; ALL 35 cells sit below Dec 24 close ${CURRENT_PRICE:.2f} (range {vmin/CURRENT_PRICE-1:+.0%} to {vmax/CURRENT_PRICE-1:+.0%}).",
        fontsize=7.3, color="#64748B",
    )
    plt.tight_layout(rect=[0, 0.035, 1, 1])
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


def plot_scenario_bridge(summary: Dict, out_path: Path) -> None:
    """Two-panel chart: (L) 10Y Revenue & FCF Trajectories, (R) Base DCF EV-to-Equity Bridge."""
    _setup_style()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.6), gridspec_kw={"width_ratios": [1.25, 1.0]})

    yrs = YEARS
    colors = {"bear": "#DC2626", "base": "#1D4ED8", "bull": "#059669"}
    for key in ["bear", "base", "bull"]:
        rows = summary["dcf"][key]["annual_rows"]
        revs = [r["revenue_b"] for r in rows]
        fcfs = [r["fcff_b"] for r in rows]
        ax1.plot(yrs, revs, marker="o", linewidth=2.2, markersize=4.5, color=colors[key],
                 label=f"{key.capitalize()} Revenue")
        ax1.plot(yrs, fcfs, linestyle="--", linewidth=1.6, color=colors[key], alpha=0.8,
                 label=f"{key.capitalize()} FCFF")

    ax1.axhline(0, color="#374151", linewidth=0.9)
    ax1.set_title("10Y Revenue & FCFF Trajectories (2027E–2036E, $B)", fontsize=11, fontweight="bold", pad=10)
    ax1.set_xlabel("Forecast Year", fontsize=9.5, fontweight="bold")
    ax1.set_ylabel("USD Billions ($B)", fontsize=9.5, fontweight="bold")
    ax1.set_xticks(yrs)
    ax1.set_xticklabels([f"'{str(y)[2:]}" for y in yrs], fontsize=8.5)
    ax1.legend(loc="upper left", fontsize=7.6, ncol=2, frameon=True, facecolor="white")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Panel 2: Waterfall bridge for Base DCF (GGM) from EV -> Post-Gov Equity
    b = summary["dcf"]["base"]
    q4 = summary["q4_rollforward"]
    gov_drag = -(b["equity_pre_gov_ggm_b"] - b["equity_post_gov_ggm_b"])
    opt_legal = OPTION_PROCEEDS_B - q4["bartz_remaining_liab_b"] - b["unaccrued_litigation_reserve_b"]
    steps = [
        ("PV FCFF\n(27E-36E)", b["pv_fcffs_b"], "start"),
        ("PV Terminal\nValue (GGM)", b["pv_tv_ggm_b"], "pos"),
        ("YE26 Cash\n(ex-Restr.)", q4["ye26_cash_b"], "pos"),
        ("Opt. Proc.\n- Legal*", opt_legal, "pos"),
        ("Pre-Gov\nEquity", b["equity_pre_gov_ggm_b"], "total"),
        ("Gov. Disc.\n(-12%)", gov_drag, "neg"),
        ("Post-Gov\nEquity", b["equity_post_gov_ggm_b"], "total"),
    ]

    running = 0.0
    x = np.arange(len(steps))
    for i, (lbl, val, kind) in enumerate(steps):
        if kind == "start":
            ax2.bar(i, val, color="#2563EB", width=0.62, zorder=3)
            running = val
            y_txt, va = val + 45, "bottom"
            txt = f"${val:.0f}B"
        elif kind == "total":
            ax2.bar(i, val, color="#0F172A" if i == len(steps) - 1 else "#475569", width=0.62, zorder=3)
            running = val
            y_txt, va = val + 45, "bottom"
            txt = f"${val:.0f}B"
        else:
            bottom = running if val >= 0 else running + val
            bar_h = max(abs(val), 12.0)
            ax2.bar(i, bar_h, bottom=bottom,
                    color="#059669" if val >= 0 else "#DC2626", width=0.62, zorder=3)
            running += val
            if val >= 0:
                y_txt, va = bottom + bar_h + 45, "bottom"
                txt = f"+${abs(val):.0f}B"
            else:
                y_txt, va = bottom - 45, "top"
                txt = f"-${abs(val):.0f}B"
        ax2.text(i, y_txt, txt, ha="center", va=va, fontsize=7.6, fontweight="bold", color="#111827")

    fd_mcap = CURRENT_PRICE * PRIMARY_FD_SHARES_B
    ax2.axhline(fd_mcap, color="#DC2626", linestyle="--", linewidth=1.4, zorder=4)
    ax2.text(0.05, fd_mcap + 55, f"Spot Post-GS FD MCap: ${fd_mcap:,.0f}B ($157.05)",
             color="#DC2626", fontsize=7.9, fontweight="bold")

    ax2.set_xticks(x)
    ax2.set_xticklabels([s[0] for s in steps], fontsize=7.7)
    ax2.set_ylabel("USD Billions ($B)", fontsize=9.5, fontweight="bold")
    ax2.set_title("Base Case DCF Value Bridge ($B, GGM Primary)", fontsize=11, fontweight="bold", pad=10)
    max_y = max(fd_mcap, b["equity_pre_gov_ggm_b"]) * 1.18
    ax2.set_ylim(0, max_y)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.text(0.015, 0.01,
             "*Opt. Proc. - Legal = +$5.16B option exercise proceeds - $0.40B remaining Bartz - $2.00B Base unaccrued litigation reserve = +$2.76B. "
             f"Post-Gov Equity / {PRIMARY_FD_SHARES_B:.3f}B FD = ${b['price_post_gov_ggm']:.2f}/sh.",
             fontsize=7.3, color="#64748B")
    plt.tight_layout(rect=[0, 0.035, 1, 1])
    fig.savefig(out_path, dpi=220)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main Runner
# ---------------------------------------------------------------------------

def build_full_summary() -> Dict:
    """Compute all valuation components and return JSON-serializable summary dict."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    q4 = compute_q4_rollforward()
    scenarios = build_scenarios()

    dcf_results = {
        k: run_dcf(p, q4["ye26_cash_b"], q4["bartz_remaining_liab_b"])
        for k, p in scenarios.items()
    }

    sotp_results = {
        k: run_sotp(
            p, q4["ye26_cash_b"], q4["bartz_remaining_liab_b"],
            dcf_results[k]["annual_rows"][0],
        )
        for k, p in scenarios.items()
    }

    disc_mults = {
        "direct_api": 7.5,      # GOOGL 7.34x / META 7.92x / MSFT fwd 8.20x
        "cloud_partner": 4.0,   # AMZN 3.94x / Dedale B2B SW fwd 4.7x (haircut for 30%+ channel tax)
        "ent_code": 10.0,       # MSFT 10.20x (no PLTR 48x outlier premium)
        "consumer": 3.5,        # ADBE 3.08x / AMZN 3.94x
    }
    disc_sotp = run_sotp(
        scenarios["base"], q4["ye26_cash_b"], q4["bartz_remaining_liab_b"],
        dcf_results["base"]["annual_rows"][0],
        override_multiples=disc_mults,
        label="Peer-Anchored Disciplined SOTP (Base FY27E)",
    )

    # Probability-weighted DCF & SOTP (01 Table 7-1 subjective weights: 25/50/25 — sensitivity memo!)
    prob_w = {"bear": 0.25, "base": 0.50, "bull": 0.25}
    pw_dcf_post = sum(prob_w[k] * dcf_results[k]["price_post_gov_ggm"] for k in prob_w)
    pw_dcf_pre = sum(prob_w[k] * dcf_results[k]["price_pre_gov_ggm"] for k in prob_w)
    bull_pw_share = (prob_w["bull"] * dcf_results["bull"]["price_post_gov_ggm"]) / pw_dcf_post
    pw_sotp_post = sum(prob_w[k] * sotp_results[k]["price_post_gov"] for k in prob_w)

    rev_dcf = run_reverse_dcf(scenarios["base"], q4["ye26_cash_b"], q4["bartz_remaining_liab_b"])
    som_check = run_01_som_cross_check(scenarios["base"], q4["ye26_cash_b"], q4["bartz_remaining_liab_b"])
    mc = run_monte_carlo(scenarios["base"], q4["ye26_cash_b"], q4["bartz_remaining_liab_b"])
    sens = run_sensitivity_grid(scenarios["base"], q4["ye26_cash_b"], q4["bartz_remaining_liab_b"])
    dilution = build_dilution_bridge(
        dcf_results["base"]["equity_post_gov_ggm_b"],
        dcf_results["base"]["equity_pre_gov_ggm_b"],
        scenarios["base"].governance_discount,
    )

    # Current market multiples on FD & Basic bases
    fd_mcap_b = CURRENT_PRICE * PRIMARY_FD_SHARES_B
    fd_ev_sep30_b = fd_mcap_b - PF_CASH_SEP30_INCL_GS_B - OPTION_PROCEEDS_B + FUNDED_DEBT_B
    fd_ev_ye26_b = fd_mcap_b - q4["ye26_cash_b"] - OPTION_PROCEEDS_B + FUNDED_DEBT_B + q4["bartz_remaining_liab_b"]
    basic_mcap_b = CURRENT_PRICE * BASIC_SHARES_B
    basic_ev_b = basic_mcap_b - PF_CASH_SEP30_INCL_GS_B

    summary = {
        "meta": {
            "company": "Anthropic, PBC",
            "ticker": "NASDAQ: ANT",
            "valuation_date": VALUATION_DATE,
            "price_date": PRICE_DATE,
            "current_price": CURRENT_PRICE,
            "ipo_price": IPO_PRICE,
            "first_day_close": FIRST_DAY_CLOSE,
            "primary_fd_shares_b": PRIMARY_FD_SHARES_B,
            "ex_greenshoe_fd_424b4_b": EX_GREENSHOE_FD_SHARES_B,
            "basic_shares_b": BASIC_SHARES_B,
            "pbf_trigger_1_price": PBF_TRIGGER_1,
            "pbf_trigger_2_price": PBF_TRIGGER_2,
            "nominal_gdp_ceiling": NOMINAL_GDP_CEILING,
        },
        "market_snapshot": {
            "basic_market_cap_b": round(basic_mcap_b, 2),
            "basic_ev_sep30_b": round(basic_ev_b, 2),
            "fd_market_cap_b": round(fd_mcap_b, 2),
            "fd_ev_sep30_b": round(fd_ev_sep30_b, 2),
            "fd_ev_ye26_b": round(fd_ev_ye26_b, 2),
            "fd_ev_to_fy26e_rev": round(fd_ev_ye26_b / FY26E_CONSENSUS_REV, 2),
            "fd_ev_to_oct26_arr": round(fd_ev_ye26_b / OCT_2026_ARR, 2),
            "fd_ev_to_fy27e_consensus": round(fd_ev_ye26_b / 134.0, 2),
            "fd_ev_to_fy27e_base": round(fd_ev_ye26_b / dcf_results["base"]["annual_rows"][0]["revenue_b"], 2),
            "fd_ev_to_fy28e_consensus": round(fd_ev_ye26_b / 251.0, 2),
            "fd_ev_to_fy30e_base": round(fd_ev_ye26_b / dcf_results["base"]["annual_rows"][3]["revenue_b"], 2),
            "basic_ev_to_fy27e_consensus": round(basic_ev_b / 134.0, 2),
            "net_basis_gross_adj_note": "If ~14.4% cloud partner rev-share is netted from revenue (OpenAI comparability), EV/Sales multiples step up ~17%.",
        },
        "q4_rollforward": q4,
        "dilution_bridge": dilution,
        "dcf": dcf_results,
        "sotp": sotp_results,
        "peer_anchored_disciplined_sotp": disc_sotp,
        "probability_weighted": {
            "weights": prob_w,
            "status": "SENSITIVITY MEMO (subjective weights; Bull-tail skewed)",
            "bull_contribution_share": round(bull_pw_share, 4),
            "dcf_pre_gov_ggm": round(pw_dcf_pre, 2),
            "dcf_post_gov_ggm": round(pw_dcf_post, 2),
            "dcf_post_gov_upside": round(pw_dcf_post / CURRENT_PRICE - 1.0, 4),
            "sotp_post_gov": round(pw_sotp_post, 2),
            "sotp_post_gov_upside": round(pw_sotp_post / CURRENT_PRICE - 1.0, 4),
        },
        "som_01_cross_check": {
            **som_check,
            "base_vs_01_2030e_pct": round(dcf_results["base"]["annual_rows"][3]["revenue_b"] / 204.8 - 1.0, 4),
            "base_vs_01_2035e_pct": round(dcf_results["base"]["annual_rows"][8]["revenue_b"] / 370.3 - 1.0, 4),
            "bull_vs_01_2030e_pct": round(dcf_results["bull"]["annual_rows"][3]["revenue_b"] / 397.6 - 1.0, 4),
            "bull_vs_01_2035e_pct": round(dcf_results["bull"]["annual_rows"][8]["revenue_b"] / 905.3 - 1.0, 4),
        },
        "reverse_dcf": rev_dcf,
        "monte_carlo": mc,
        "sensitivity": sens,
        "trading_comps": TRADING_COMPS,
        "frontier_lab_precedents": FRONTIER_LAB_PRECEDENTS,
        "wall_street_targets": WS_TARGETS,
    }
    return summary


def main() -> None:
    summary = build_full_summary()
    out_json = OUTPUT_DIR / "valuation_summary.json"
    out_json.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    plot_football_field(summary, OUTPUT_DIR / "football_field.png")
    plot_sensitivity_heatmap(
        summary["sensitivity"],
        summary["dcf"]["base"]["wacc"],
        summary["dcf"]["base"]["terminal_g"],
        OUTPUT_DIR / "sensitivity_heatmap.png",
    )
    plot_scenario_bridge(summary, OUTPUT_DIR / "scenario_bridge.png")

    # Compact console summary for verification
    b = summary["dcf"]["base"]
    br = summary["dcf"]["bear"]
    bu = summary["dcf"]["bull"]
    print("=== ANTHROPIC (NASDAQ: ANT) VALUATION SUMMARY ===")
    print(f"Spot: ${CURRENT_PRICE:.2f} | FD Shares: {PRIMARY_FD_SHARES_B:.3f}B | FD MCap: ${summary['market_snapshot']['fd_market_cap_b']:,.1f}B | FD EV (YE26): ${summary['market_snapshot']['fd_ev_ye26_b']:,.1f}B")
    print(f"Q4 2026E FCF (incl. prepay): ${summary['q4_rollforward']['q4_fcf_incl_prepayments_b']:.2f}B | YE26 Cash: ${summary['q4_rollforward']['ye26_cash_b']:.2f}B | Bartz Rem: ${summary['q4_rollforward']['bartz_remaining_liab_b']:.2f}B")
    print(f"WACC (Bear/Base/Bull): {br['wacc']*100:.2f}% / {b['wacc']*100:.2f}% / {bu['wacc']*100:.2f}%")
    print(f"DCF GGM Pre-Gov:  Bear ${br['price_pre_gov_ggm']:.2f} | Base ${b['price_pre_gov_ggm']:.2f} | Bull ${bu['price_pre_gov_ggm']:.2f}")
    print(f"DCF GGM Post-Gov: Bear ${br['price_post_gov_ggm']:.2f} | Base ${b['price_post_gov_ggm']:.2f} ({b['upside_post_gov_ggm']*100:+.1f}%) | Bull ${bu['price_post_gov_ggm']:.2f}")
    print(f"DCF Exit Mult:    Bear ${br['price_post_gov_exit']:.2f} (g={br['implied_g_from_exit_mult']*100:.2f}%, {br['exit_mult_flag']}) | Base ${b['price_post_gov_exit']:.2f} (g={b['implied_g_from_exit_mult']*100:.2f}%, {b['exit_mult_flag']}) | Bull ${bu['price_post_gov_exit']:.2f} (g={bu['implied_g_from_exit_mult']*100:.2f}%, {bu['exit_mult_flag']})")
    print(f"SOTP Post-Gov:    Bear ${summary['sotp']['bear']['price_post_gov']:.2f} | Base ${summary['sotp']['base']['price_post_gov']:.2f} | Bull ${summary['sotp']['bull']['price_post_gov']:.2f}")
    print(f"Disciplined SOTP: Base ${summary['peer_anchored_disciplined_sotp']['price_post_gov']:.2f}")
    print(f"01 SOM Base DCF:  Post-Gov ${summary['som_01_cross_check']['price_post_gov_ggm']:.2f} (2030E ${summary['som_01_cross_check']['som_2030e_rev_b']:.1f}B, 2035E ${summary['som_01_cross_check']['som_2035e_rev_b']:.1f}B)")
    print(f"Base FY27E Rev: ${b['annual_rows'][0]['revenue_b']:.1f}B | FY28E: ${b['annual_rows'][1]['revenue_b']:.1f}B | FY30E: ${b['annual_rows'][3]['revenue_b']:.1f}B | FY35E: ${b['annual_rows'][8]['revenue_b']:.1f}B | FY36E: ${b['annual_rows'][9]['revenue_b']:.1f}B")
    print(f"Base 27E Compute+Channel Margin: {b['annual_rows'][0]['compute_and_channel_margin']*100:.1f}% | 28E: {b['annual_rows'][1]['compute_and_channel_margin']*100:.1f}% | 27-29E Cum FCFF: ${b['cum_fcf_2027_2029_b']:.1f}B")
    print(f"Base 36E EBIT Margin: {b['annual_rows'][-1]['ebit_margin']*100:.1f}% | 36E FCF Margin: {b['annual_rows'][-1]['fcf_margin']*100:.1f}% | TV% of EV: {b['tv_share_of_ev_ggm']*100:.1f}%")
    print(f"Reverse-DCF (w/ 12% gov): scale={summary['reverse_dcf']['implied_rev_scale_with_gov']:.2f}x | 2031E=${summary['reverse_dcf']['req_2031e_rev_with_gov_b']:.0f}B | 2036E=${summary['reverse_dcf']['req_2036e_rev_with_gov_b']:.0f}B | impl WACC={summary['reverse_dcf']['implied_wacc_with_gov']*100:.2f}% | gov equiv={summary['reverse_dcf']['gov_discount_12pct_equiv_wacc_bps']:.0f} bps")
    print(f"Monte Carlo 10k: Mean ${summary['monte_carlo']['mean']:.2f} | Med ${summary['monte_carlo']['median']:.2f} | P10 ${summary['monte_carlo']['p10']:.2f} | P90 ${summary['monte_carlo']['p90']:.2f} | P(>$157.05)={summary['monte_carlo']['p_above_current_157_05']*100:.2f}%")
    print("Saved outputs to:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
