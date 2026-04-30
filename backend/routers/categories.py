"""
routers/categories.py — Spend Categories endpoints

Endpoints:
  GET /api/categories/spend              → Total spend per category with share %
  GET /api/categories/mom                → Month-over-Month change per category
  GET /api/categories/sub                → Sub-category breakdown
  GET /api/categories/by-card            → Category spend split by card type
"""

import logging
from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from backend.database import get_db
from backend.models import (
    CategorySpend,
    CategoryMoM,
    SubCategorySpend,
)

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/categories", tags=["Categories"])


# ═══════════════════════════════════════════════════════════════════════════════
# Helper
# ═══════════════════════════════════════════════════════════════════════════════

def _query(sql: str) -> list[dict]:
    """Run SQL against DuckDB and return list of dicts."""
    try:
        db = get_db()
        df = db.execute(sql).df()
        return df.to_dict(orient="records")
    except Exception as e:
        log.error("Query error: %s | SQL: %s", e, sql)
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/categories/spend
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/spend", response_model=list[CategorySpend])
def get_category_spend(month_key: Optional[str] = None):
    """
    Total spend per category with share-of-wallet %.

    Optional filter:
      ?month_key=DEC2025
    """
    where = f"WHERE month_key = '{month_key}'" if month_key else ""

    rows = _query(f"""
        SELECT
            category,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count
        FROM portfolio
        {where}
        GROUP BY category
        ORDER BY total_spend_usd DESC
    """)

    total = sum(r["total_spend_usd"] for r in rows) or 1

    return [
        CategorySpend(
            category=r["category"],
            total_spend_usd=int(r["total_spend_usd"]),
            transaction_count=int(r["transaction_count"]),
            spend_share_pct=round((r["total_spend_usd"] / total) * 100, 2),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/categories/mom
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/mom", response_model=list[CategoryMoM])
def get_category_mom(
    current: str = Query("DEC2025",  description="Current month_key"),
    prior:   str = Query("NOV2025",  description="Prior month_key to compare against"),
):
    """
    Month-over-Month spend change per category.

    Defaults compare DEC2025 vs NOV2025.
    Override with ?current=DEC2025&prior=DEC2024 for YoY.
    """
    rows = _query(f"""
        WITH curr AS (
            SELECT category, SUM(total_spend_usd) AS spend
            FROM portfolio WHERE month_key = '{current}' GROUP BY category
        ),
        prev AS (
            SELECT category, SUM(total_spend_usd) AS spend
            FROM portfolio WHERE month_key = '{prior}' GROUP BY category
        )
        SELECT
            curr.category,
            curr.spend  AS current_spend,
            prev.spend  AS prior_spend
        FROM curr
        JOIN prev USING (category)
        ORDER BY curr.spend DESC
    """)

    if not rows:
        raise HTTPException(
            status_code=404,
            detail=f"No data found comparing {current} vs {prior}. "
                   f"Valid month_keys: DEC2024, NOV2025, DEC2025."
        )

    return [
        CategoryMoM(
            category=r["category"],
            current_month=current,
            prior_month=prior,
            current_spend=int(r["current_spend"]),
            prior_spend=int(r["prior_spend"]),
            mom_pct=round(((r["current_spend"] - r["prior_spend"]) / r["prior_spend"]) * 100, 2),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/categories/sub
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/sub", response_model=list[SubCategorySpend])
def get_sub_category_spend(
    category:   Optional[str] = None,
    month_key:  Optional[str] = None,
):
    """
    Sub-category drill-down with share-of-wallet %.

    Optional filters:
      ?category=Travel              → only Travel sub-categories
      ?month_key=DEC2025            → only December 2025
      ?category=Travel&month_key=DEC2025  → both
    """
    filters = []
    if category:
        filters.append(f"category = '{category}'")
    if month_key:
        filters.append(f"month_key = '{month_key}'")
    where = ("WHERE " + " AND ".join(filters)) if filters else ""

    rows = _query(f"""
        SELECT
            category,
            sub_category,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count
        FROM portfolio
        {where}
        GROUP BY category, sub_category
        ORDER BY total_spend_usd DESC
    """)

    total = sum(r["total_spend_usd"] for r in rows) or 1

    return [
        SubCategorySpend(
            category=r["category"],
            sub_category=r["sub_category"],
            total_spend_usd=int(r["total_spend_usd"]),
            transaction_count=int(r["transaction_count"]),
            spend_share_pct=round((r["total_spend_usd"] / total) * 100, 2),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/categories/by-card
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/by-card")
def get_category_by_card(category: Optional[str] = None):
    """
    Category spend split by card type — flat list.
    Useful for "which card drives the most Travel spend?" type questions.

    Optional filter:
      ?category=Travel
    """
    where = f"WHERE category = '{category}'" if category else ""

    rows = _query(f"""
        SELECT
            category,
            card_type,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count
        FROM portfolio
        {where}
        GROUP BY category, card_type
        ORDER BY category, total_spend_usd DESC
    """)

    return [
        {
            "category":           r["category"],
            "card_type":          r["card_type"],
            "total_spend_usd":    int(r["total_spend_usd"]),
            "transaction_count":  int(r["transaction_count"]),
        }
        for r in rows
    ]