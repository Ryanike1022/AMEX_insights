"""
routers/macro.py — Iran-Israel / Hormuz Macro Impact endpoints

The macro storyline (Feb–Apr 2026) describes spend behaviour that is NOT in
the Dec 2025 dashboard CSV. Per the project context, this data lives in the
larger Transaction_Data_New_v5.csv (286,555 rows, Sep 2024 – Apr 2026).

For now, this router exposes the canonical figures from the project context
as structured endpoints — these can be swapped for live SQL once the v5
transactions are loaded into a second DuckDB table.

Endpoints:
  GET /api/macro/tiers        → Spend index per tier (Basic/Standard/Premium/Portfolio)
  GET /api/macro/wallet       → Net wallet MoM impact (Feb→Mar, Mar→Apr)
  GET /api/macro/themes       → 3 narrative themes (Fuel Squeeze, Trade-Down, Premium Redirect)
  GET /api/macro/context      → Macro environment (CPI, Fed rate, consumer confidence)
"""

import logging
from fastapi import APIRouter

from backend.models import MacroTierImpact

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/macro", tags=["Macro"])


# ═══════════════════════════════════════════════════════════════════════════════
# Static data sourced from project context
# (Replace with SQL once v5 transactions are loaded)
# ═══════════════════════════════════════════════════════════════════════════════

TIER_INDEX = [
    # Jan 2026 = 100 baseline, monthly index
    {"month": "Jan 2026", "tier": "Basic",     "spend_index": 100.0},
    {"month": "Feb 2026", "tier": "Basic",     "spend_index": 101.0},
    {"month": "Mar 2026", "tier": "Basic",     "spend_index": 106.7},
    {"month": "Apr 2026", "tier": "Basic",     "spend_index": 96.9},

    {"month": "Jan 2026", "tier": "Standard",  "spend_index": 100.0},
    {"month": "Feb 2026", "tier": "Standard",  "spend_index": 102.0},
    {"month": "Mar 2026", "tier": "Standard",  "spend_index": 106.8},
    {"month": "Apr 2026", "tier": "Standard",  "spend_index": 99.5},

    {"month": "Jan 2026", "tier": "Premium",   "spend_index": 100.0},
    {"month": "Feb 2026", "tier": "Premium",   "spend_index": 103.0},
    {"month": "Mar 2026", "tier": "Premium",   "spend_index": 110.1},
    {"month": "Apr 2026", "tier": "Premium",   "spend_index": 109.0},

    {"month": "Jan 2026", "tier": "Portfolio", "spend_index": 100.0},
    {"month": "Feb 2026", "tier": "Portfolio", "spend_index": 102.0},
    {"month": "Mar 2026", "tier": "Portfolio", "spend_index": 107.9},
    {"month": "Apr 2026", "tier": "Portfolio", "spend_index": 102.1},
]

# Net wallet MoM impact (from project context)
WALLET_IMPACT = [
    {"tier": "Basic",     "feb_to_mar_pct":  5.6,  "mar_to_apr_pct": -9.2,
     "mechanism": "Gas absorbs non-essential wallet; net contraction"},
    {"tier": "Standard",  "feb_to_mar_pct":  4.7,  "mar_to_apr_pct": -6.8,
     "mechanism": "Grocery + gas up; airline + dining down; net contraction"},
    {"tier": "Premium",   "feb_to_mar_pct":  6.9,  "mar_to_apr_pct": -1.0,
     "mechanism": "International travel cancelled; domestic substitution; flat net"},
    {"tier": "Portfolio", "feb_to_mar_pct":  5.8,  "mar_to_apr_pct": -5.4,
     "mechanism": "Mar > Feb; Apr < Mar"},
]

NARRATIVE_THEMES = [
    {
        "theme":    "The Fuel Squeeze",
        "tier":     "Basic",
        "key_metric": "Gas +22% MoM in Mar; Sub-Urban Boomers +54%",
        "summary":  "Gas absorbs non-essential wallet. Dining and entertainment "
                    "compressed to fund fuel. Net wallet -9.2% in Apr.",
    },
    {
        "theme":    "The Cautious Trade-Down",
        "tier":     "Standard",
        "key_metric": "Grocery +12%, International airline -32%",
        "summary":  "Grocery premiumisation. Casual dining falls while fine dining "
                    "holds. Net wallet -6.8% in Apr.",
    },
    {
        "theme":    "The Premium Redirect",
        "tier":     "Premium",
        "key_metric": "Intl Airline -35%, Domestic Hotel +8%, Fine Dining +4%",
        "summary":  "No wallet expansion — international spend redirected to "
                    "domestic fine dining, hotels, car rental. "
                    "Delta Reserve only card positive in Apr (+4.6%). Net -1.0%.",
    },
]

MACRO_CONTEXT = {
    "Apr 2026": {
        "cpi_yoy_pct":              3.2,
        "cpi_mom_change_pp":        0.7,
        "consumer_confidence":      91.2,
        "consumer_confidence_drop": -9.3,
        "unemployment_pct":         4.3,
        "fed_funds_rate_pct":       3.75,
        "industry_delinquency_pct": 3.15,
    },
    "Mar 2026": {
        "gas_mom_pct":              22.0,
        "fed_funds_rate_pct":       3.75,
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/macro/tiers
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/tiers", response_model=list[MacroTierImpact])
def get_tier_impact():
    """
    Spend index by tier across the macro window (Jan–Apr 2026).
    Jan 2026 = 100. Includes MoM % change where computable.
    """
    # Compute MoM by tier as a second pass
    by_tier: dict[str, list[dict]] = {}
    for row in TIER_INDEX:
        by_tier.setdefault(row["tier"], []).append(row)

    result: list[MacroTierImpact] = []
    for tier, points in by_tier.items():
        for i, p in enumerate(points):
            mom = None
            if i > 0:
                prior = points[i - 1]["spend_index"]
                mom = round(((p["spend_index"] - prior) / prior) * 100, 2)
            result.append(MacroTierImpact(
                month=p["month"],
                tier=tier,
                spend_index=p["spend_index"],
                mom_pct=mom,
            ))
    return result


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/macro/wallet
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/wallet")
def get_wallet_impact():
    """
    Net wallet MoM impact by tier — Feb→Mar and Mar→Apr.
    """
    return WALLET_IMPACT


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/macro/themes
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/themes")
def get_macro_themes():
    """
    Three narrative themes describing how each tier responded to the macro shock:
    Fuel Squeeze (Basic), Cautious Trade-Down (Standard), Premium Redirect (Premium).
    """
    return NARRATIVE_THEMES


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/macro/context
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/context")
def get_macro_context():
    """
    Macro environment numbers — CPI, Fed rate, consumer confidence,
    industry delinquency. Sourced from supplementary market data.
    """
    return MACRO_CONTEXT