"""
routers/segments.py — Customer Segments endpoints

Endpoints:
  GET /api/segments/age           → Spend by age group (generation)
  GET /api/segments/geography     → Spend by Urban/Suburban/Rural
  GET /api/segments/income        → Spend by income band
  GET /api/segments/cross         → Age × Geography matrix
"""

import logging
from fastapi import APIRouter, HTTPException
from typing import Optional

from backend.database import get_db
from backend.models import (
    AgeGroupSpend,
    GeographySpend,
    IncomeBandSpend,
)

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/segments", tags=["Segments"])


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
# GET /api/segments/age
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/age", response_model=list[AgeGroupSpend])
def get_age_group_spend(month_key: Optional[str] = None):
    """
    Spend by generation: Gen Z, Millennials, Gen X, Boomers, Silent.

    Optional filter:
      ?month_key=DEC2025
    """
    where = f"WHERE month_key = '{month_key}'" if month_key else ""

    rows = _query(f"""
        SELECT
            age_group,
            SUM(total_spend_usd)            AS total_spend_usd,
            SUM(transaction_count)          AS transaction_count,
            SUM(active_customers)           AS active_customers,
            AVG(avg_spend_per_customer_usd) AS avg_spend_per_customer_usd
        FROM portfolio
        {where}
        GROUP BY age_group
        ORDER BY total_spend_usd DESC
    """)

    total = sum(r["total_spend_usd"] for r in rows) or 1

    return [
        AgeGroupSpend(
            age_group=r["age_group"],
            total_spend_usd=int(r["total_spend_usd"]),
            transaction_count=int(r["transaction_count"]),
            active_customers=int(r["active_customers"]),
            avg_spend_per_customer_usd=round(float(r["avg_spend_per_customer_usd"]), 2),
            spend_share_pct=round((r["total_spend_usd"] / total) * 100, 2),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/segments/geography
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/geography", response_model=list[GeographySpend])
def get_geography_spend(month_key: Optional[str] = None):
    """
    Spend by geography type: Urban, Suburban, Rural.
    """
    where = f"WHERE month_key = '{month_key}'" if month_key else ""

    rows = _query(f"""
        SELECT
            geography,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count,
            SUM(active_customers)   AS active_customers
        FROM portfolio
        {where}
        GROUP BY geography
        ORDER BY total_spend_usd DESC
    """)

    total = sum(r["total_spend_usd"] for r in rows) or 1

    return [
        GeographySpend(
            geography=r["geography"],
            total_spend_usd=int(r["total_spend_usd"]),
            transaction_count=int(r["transaction_count"]),
            active_customers=int(r["active_customers"]),
            spend_share_pct=round((r["total_spend_usd"] / total) * 100, 2),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/segments/income
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/income", response_model=list[IncomeBandSpend])
def get_income_band_spend(month_key: Optional[str] = None):
    """
    Spend by income band: <$50K, $50K-$100K, $100K-$200K, $200K-$500K, $500K+.
    """
    where = f"WHERE month_key = '{month_key}'" if month_key else ""

    rows = _query(f"""
        SELECT
            income_band,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count
        FROM portfolio
        {where}
        GROUP BY income_band
        ORDER BY total_spend_usd DESC
    """)

    total = sum(r["total_spend_usd"] for r in rows) or 1

    return [
        IncomeBandSpend(
            income_band=r["income_band"],
            total_spend_usd=int(r["total_spend_usd"]),
            transaction_count=int(r["transaction_count"]),
            spend_share_pct=round((r["total_spend_usd"] / total) * 100, 2),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/segments/cross
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/cross")
def get_cross_segment(
    primary:   str = "age_group",
    secondary: str = "geography",
):
    """
    Cross-tab two segment dimensions. Defaults to age × geography.

    Valid values for both params:
      age_group, geography, income_band, card_type, category

    Example:
      ?primary=income_band&secondary=card_type
    """
    valid = {"age_group", "geography", "income_band", "card_type", "category"}
    if primary not in valid or secondary not in valid:
        raise HTTPException(
            status_code=400,
            detail=f"primary and secondary must be one of: {sorted(valid)}"
        )
    if primary == secondary:
        raise HTTPException(status_code=400, detail="primary and secondary must differ")

    rows = _query(f"""
        SELECT
            {primary}    AS primary_dim,
            {secondary}  AS secondary_dim,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count
        FROM portfolio
        GROUP BY {primary}, {secondary}
        ORDER BY total_spend_usd DESC
    """)

    return [
        {
            "primary_dim":        r["primary_dim"],
            "secondary_dim":      r["secondary_dim"],
            "total_spend_usd":    int(r["total_spend_usd"]),
            "transaction_count":  int(r["transaction_count"]),
        }
        for r in rows
    ]