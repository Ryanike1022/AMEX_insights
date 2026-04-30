"""
routers/holiday.py — F&B Holiday Season storyline endpoints

Endpoints:
  GET /api/holiday/uplift         → Index Nov/Dec vs Oct baseline (DEC2024 used as baseline proxy)
  GET /api/holiday/split          → Holiday vs non-holiday spend split
  GET /api/holiday/by-card        → Holiday spend per card type
  GET /api/holiday/categories     → Which categories drive holiday spend

Note: this dataset only contains DEC2024, NOV2025, DEC2025.
Pure Oct→Nov→Dec uplift cannot be computed from this CSV alone.
For the uplift story we use NOV2025 as the implied "early holiday" point
and DEC2025 as the peak — DEC2024 acts as YoY baseline.
"""

import logging
from fastapi import APIRouter, HTTPException

from backend.database import get_db
from backend.models import (
    HolidayUplift,
    HolidaySplit,
    HolidayByCard,
)

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/holiday", tags=["Holiday"])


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
# GET /api/holiday/uplift
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/uplift", response_model=list[HolidayUplift])
def get_holiday_uplift():
    """
    F&B Holiday uplift index per category.
    DEC2024 = 100 (YoY baseline). NOV2025 and DEC2025 indexed against it.

    This shows the YoY holiday lift — useful for the storyline that
    F&B Nov/Dec spend has corrected to a controlled ~1.28× / 1.108× pattern.
    """
    rows = _query("""
        SELECT
            month_key,
            category,
            SUM(total_spend_usd) AS total_spend_usd
        FROM portfolio
        GROUP BY month_key, category
        ORDER BY category, MIN(month)
    """)

    # Build a baseline lookup (DEC2024 per category)
    baseline = {
        r["category"]: r["total_spend_usd"]
        for r in rows
        if r["month_key"] == "DEC2024"
    }

    # Build prior-month lookup (NOV2025 per category) for MoM calc
    nov2025 = {
        r["category"]: r["total_spend_usd"]
        for r in rows
        if r["month_key"] == "NOV2025"
    }

    result = []
    for r in rows:
        cat = r["category"]
        spend = r["total_spend_usd"]
        base = baseline.get(cat, 0) or 1

        index = round((spend / base) * 100, 2)

        # MoM from NOV2025 to DEC2025
        mom = None
        if r["month_key"] == "DEC2025" and cat in nov2025 and nov2025[cat]:
            mom = round(((spend - nov2025[cat]) / nov2025[cat]) * 100, 2)

        result.append(HolidayUplift(
            month_key=r["month_key"],
            category=cat,
            total_spend_usd=int(spend),
            uplift_index=index,
            mom_pct=mom,
        ))

    return result


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/holiday/split
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/split", response_model=list[HolidaySplit])
def get_holiday_split():
    """
    Holiday vs non-holiday spend across the full dataset.
    Categories flagged as holiday: Travel, Retail, Dining, Lifestyle Experiences.
    """
    rows = _query("""
        SELECT
            is_holiday_category,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count
        FROM portfolio
        GROUP BY is_holiday_category
        ORDER BY total_spend_usd DESC
    """)

    total = sum(r["total_spend_usd"] for r in rows) or 1

    return [
        HolidaySplit(
            is_holiday_category=r["is_holiday_category"],
            total_spend_usd=int(r["total_spend_usd"]),
            transaction_count=int(r["transaction_count"]),
            spend_share_pct=round((r["total_spend_usd"] / total) * 100, 2),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/holiday/by-card
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/by-card", response_model=list[HolidayByCard])
def get_holiday_by_card(month_key: str = "DEC2025"):
    """
    Holiday spend split by card type for a given month.
    Default: DEC2025.
    """
    rows = _query(f"""
        SELECT
            card_type,
            month_key,
            is_holiday_category,
            SUM(total_spend_usd) AS total_spend_usd
        FROM portfolio
        WHERE month_key = '{month_key}'
        GROUP BY card_type, month_key, is_holiday_category
        ORDER BY card_type, is_holiday_category DESC
    """)

    if not rows:
        raise HTTPException(
            status_code=404,
            detail=f"No data for month_key={month_key}. Try DEC2024, NOV2025 or DEC2025."
        )

    total = sum(r["total_spend_usd"] for r in rows) or 1

    return [
        HolidayByCard(
            card_type=r["card_type"],
            month_key=r["month_key"],
            total_spend_usd=int(r["total_spend_usd"]),
            is_holiday_category=r["is_holiday_category"],
            spend_share_pct=round((r["total_spend_usd"] / total) * 100, 2),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/holiday/categories
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/categories")
def get_holiday_categories():
    """
    Which categories drive holiday spend, ranked by total holiday $.
    Useful for understanding what's actually inside the holiday wallet.
    """
    rows = _query("""
        SELECT
            category,
            is_holiday_category,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count
        FROM portfolio
        GROUP BY category, is_holiday_category
        ORDER BY total_spend_usd DESC
    """)

    return [
        {
            "category":             r["category"],
            "is_holiday_category":  r["is_holiday_category"],
            "total_spend_usd":      int(r["total_spend_usd"]),
            "transaction_count":    int(r["transaction_count"]),
        }
        for r in rows
    ]