"""
routers/cards.py — Card Performance endpoints

Endpoints:
  GET /api/cards/spend         → Total spend per card type with share %
  GET /api/cards/heatmap       → Card × Category spend matrix
  GET /api/cards/monthly       → Spend by card × month for trend chart
  GET /api/cards/top           → Top N cards by spend
"""

import logging
from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from backend.database import get_db
from backend.models import (
    CardSpend,
    CardHeatmapRow,
)

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/cards", tags=["Cards"])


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
# GET /api/cards/spend
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/spend", response_model=list[CardSpend])
def get_card_spend(month_key: Optional[str] = None):
    """
    Spend summary per card type with share-of-wallet %.

    Optional filter:
      ?month_key=DEC2025   → filter to one month
    """
    where = f"WHERE month_key = '{month_key}'" if month_key else ""

    rows = _query(f"""
        SELECT
            card_type,
            SUM(total_spend_usd)              AS total_spend_usd,
            SUM(transaction_count)            AS transaction_count,
            SUM(active_customers)             AS active_customers,
            AVG(avg_ticket_usd)               AS avg_ticket_usd,
            AVG(avg_spend_per_customer_usd)   AS avg_spend_per_customer_usd
        FROM portfolio
        {where}
        GROUP BY card_type
        ORDER BY total_spend_usd DESC
    """)

    # Compute share of wallet
    total = sum(r["total_spend_usd"] for r in rows) or 1

    return [
        CardSpend(
            card_type=r["card_type"],
            total_spend_usd=int(r["total_spend_usd"]),
            transaction_count=int(r["transaction_count"]),
            active_customers=int(r["active_customers"]),
            avg_ticket_usd=round(float(r["avg_ticket_usd"]), 2),
            avg_spend_per_customer_usd=round(float(r["avg_spend_per_customer_usd"]), 2),
            spend_share_pct=round((r["total_spend_usd"] / total) * 100, 2),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/cards/heatmap
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/heatmap", response_model=list[CardHeatmapRow])
def get_card_category_heatmap():
    """
    Card × Category spend matrix — one row per card, one column per category.

    Field name mapping (Python-safe → display):
      Lifestyle_Experiences  →  Lifestyle Experiences
      Fuel_and_Transit       →  Fuel & Transit
    """
    rows = _query("""
        SELECT
            card_type,
            SUM(CASE WHEN category = 'Travel'                THEN total_spend_usd ELSE 0 END) AS Travel,
            SUM(CASE WHEN category = 'Retail'                THEN total_spend_usd ELSE 0 END) AS Retail,
            SUM(CASE WHEN category = 'Dining'                THEN total_spend_usd ELSE 0 END) AS Dining,
            SUM(CASE WHEN category = 'Grocery'               THEN total_spend_usd ELSE 0 END) AS Grocery,
            SUM(CASE WHEN category = 'Lifestyle Experiences' THEN total_spend_usd ELSE 0 END) AS "Lifestyle_Experiences",
            SUM(CASE WHEN category = 'Entertainment'         THEN total_spend_usd ELSE 0 END) AS Entertainment,
            SUM(CASE WHEN category = 'Fuel & Transit'        THEN total_spend_usd ELSE 0 END) AS "Fuel_and_Transit"
        FROM portfolio
        GROUP BY card_type
        ORDER BY (Travel + Retail + Dining + Grocery + "Lifestyle_Experiences" + Entertainment + "Fuel_and_Transit") DESC
    """)

    return [
        CardHeatmapRow(
            card_type=r["card_type"],
            Travel=int(r["Travel"]),
            Retail=int(r["Retail"]),
            Dining=int(r["Dining"]),
            Grocery=int(r["Grocery"]),
            Lifestyle_Experiences=int(r["Lifestyle_Experiences"]),
            Entertainment=int(r["Entertainment"]),
            Fuel_and_Transit=int(r["Fuel_and_Transit"]),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/cards/monthly
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/monthly")
def get_card_monthly_trend():
    """
    Spend by card type × month — flat list, frontend pivots into series.

    Shape:
      [
        {"card_type": "Platinum", "month_key": "DEC2024", "total_spend_usd": 28295293458},
        ...
      ]
    """
    rows = _query("""
        SELECT
            card_type,
            month_key,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count
        FROM portfolio
        GROUP BY card_type, month_key
        ORDER BY card_type, MIN(month)
    """)

    return [
        {
            "card_type":          r["card_type"],
            "month_key":          r["month_key"],
            "total_spend_usd":    int(r["total_spend_usd"]),
            "transaction_count":  int(r["transaction_count"]),
        }
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/cards/top
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/top", response_model=list[CardSpend])
def get_top_cards(limit: int = Query(3, ge=1, le=10)):
    """
    Top N cards by total spend.

    Query param:
      ?limit=5   (default 3, max 10)
    """
    rows = _query(f"""
        SELECT
            card_type,
            SUM(total_spend_usd)              AS total_spend_usd,
            SUM(transaction_count)            AS transaction_count,
            SUM(active_customers)             AS active_customers,
            AVG(avg_ticket_usd)               AS avg_ticket_usd,
            AVG(avg_spend_per_customer_usd)   AS avg_spend_per_customer_usd
        FROM portfolio
        GROUP BY card_type
        ORDER BY total_spend_usd DESC
        LIMIT {limit}
    """)

    total = sum(r["total_spend_usd"] for r in rows) or 1

    return [
        CardSpend(
            card_type=r["card_type"],
            total_spend_usd=int(r["total_spend_usd"]),
            transaction_count=int(r["transaction_count"]),
            active_customers=int(r["active_customers"]),
            avg_ticket_usd=round(float(r["avg_ticket_usd"]), 2),
            avg_spend_per_customer_usd=round(float(r["avg_spend_per_customer_usd"]), 2),
            spend_share_pct=round((r["total_spend_usd"] / total) * 100, 2),
        )
        for r in rows
    ]