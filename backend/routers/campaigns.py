"""
routers/campaigns.py — Acquisition Campaign endpoints

Like macro.py, this router exposes campaign data sourced from the project
context (Campaign_Master_New_v2.xlsx + Campaign_Response_New_v2.xlsx).
The Dec-2025 dashboard CSV doesn't have campaign attribution, so for now
we serve the canonical figures and the new_member trend from the dashboard
data.

Endpoints:
  GET /api/campaigns/summary       → Oct 2024 + Oct 2025 cycle metrics
  GET /api/campaigns/spend-ramp    → Acquired vs organic post-acquisition curve
  GET /api/campaigns/new-members   → New members per month from the dashboard CSV
"""

import logging
from fastapi import APIRouter, HTTPException

from backend.database import get_db
from backend.models import (
    CampaignSummary,
    SpendRamp,
    NewMemberTrend,
)

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/campaigns", tags=["Campaigns"])


# ═══════════════════════════════════════════════════════════════════════════════
# Static data sourced from project context
# ═══════════════════════════════════════════════════════════════════════════════

CAMPAIGN_DATA = [
    {
        "campaign_id":         "CAMP-ACQ-OCT2024",
        "cycle":               "Oct 2024",
        "prospects":           2000,
        "acquired":            55,
        "conversion_rate_pct": 2.75,
        "urban_acquired":      None,
        "suburban_acquired":   None,
    },
    {
        "campaign_id":         "CAMP-ACQ-OCT2025",
        "cycle":               "Oct 2025",
        "prospects":           2000,
        "acquired":            75,
        "conversion_rate_pct": 3.75,
        "urban_acquired":      None,
        "suburban_acquired":   None,
    },
]

# Post-acquisition spend ramp (% of organic baseline)
SPEND_RAMP_DATA = [
    {"month_offset": "M+1", "acquired_index": 15.0,  "organic_index": 100.0},
    {"month_offset": "M+2", "acquired_index": 45.0,  "organic_index": 100.0},
    {"month_offset": "M+3", "acquired_index": 70.0,  "organic_index": 100.0},
    {"month_offset": "M+4", "acquired_index": 85.0,  "organic_index": 100.0},
    {"month_offset": "M+5", "acquired_index": 112.5, "organic_index": 100.0},
]


# ─── Helper ───────────────────────────────────────────────────────────────────
def _query(sql: str) -> list[dict]:
    try:
        db = get_db()
        df = db.execute(sql).df()
        return df.to_dict(orient="records")
    except Exception as e:
        log.error("Query error: %s | SQL: %s", e, sql)
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/campaigns/summary
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/summary", response_model=list[CampaignSummary])
def get_campaign_summary():
    """
    Two-cycle campaign summary — Oct 2024 and Oct 2025.
    """
    return [CampaignSummary(**c) for c in CAMPAIGN_DATA]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/campaigns/spend-ramp
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/spend-ramp", response_model=list[SpendRamp])
def get_spend_ramp():
    """
    Acquired-cohort spend ramp vs organic baseline (M+1 through M+5).
    Acquired accounts cross 100% at M+5 and continue to outspend organic by ~10–15%.
    """
    return [SpendRamp(**r) for r in SPEND_RAMP_DATA]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/campaigns/new-members
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/new-members", response_model=list[NewMemberTrend])
def get_new_member_trend():
    """
    New members per month from the dashboard CSV.
    Includes MoM % change from the prior month in the dataset.
    """
    rows = _query("""
        SELECT
            month_key,
            SUM(new_members) AS new_members,
            MIN(month)       AS month
        FROM portfolio
        GROUP BY month_key
        ORDER BY MIN(month)
    """)

    result: list[NewMemberTrend] = []
    prior: int | None = None
    for r in rows:
        cur = int(r["new_members"])
        mom = round(((cur - prior) / prior) * 100, 2) if prior else None
        result.append(NewMemberTrend(
            month_key=r["month_key"],
            new_members=cur,
            mom_pct=mom,
        ))
        prior = cur

    return result