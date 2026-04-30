"""
routers/overview.py — Portfolio Overview endpoints

Endpoints:
  GET /api/overview/kpis          → KPI cards (spend, txn, customers, new members per month)
  GET /api/overview/monthly       → Monthly trend data for line/bar chart
  GET /api/overview/categories    → Spend by category × month for stacked bar chart
  GET /api/overview/summary       → Single summary object for the dashboard header
"""

import logging
from fastapi import APIRouter, HTTPException
from typing import Optional

from backend.database import get_db
from backend.models import (
    PortfolioKPI,
    MonthlyTrend,
    CategoryMonthly,
)

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/overview", tags=["Overview"])


# ═══════════════════════════════════════════════════════════════════════════════
# Helper — run a query and return rows as list of dicts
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
# GET /api/overview/kpis
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/kpis", response_model=list[PortfolioKPI])
def get_portfolio_kpis():
    """
    Returns KPI totals per month — spend, transactions, customers, new members.
    Also computes MoM and YoY % change where data is available.

    Months in dataset: DEC2024, NOV2025, DEC2025
    MoM:  NOV2025 → DEC2025
    YoY:  DEC2024 → DEC2025
    """
    rows = _query("""
        SELECT
            month_key,
            month,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count,
            SUM(active_customers)   AS active_customers,
            SUM(new_members)        AS new_members
        FROM portfolio
        GROUP BY month_key, month
        ORDER BY month
    """)

    # Lookup table for change calculations
    spend_by_key = {r["month_key"]: r["total_spend_usd"] for r in rows}

    result = []
    for r in rows:
        key = r["month_key"]

        # MoM: NOV2025 → DEC2025
        mom = None
        if key == "DEC2025" and "NOV2025" in spend_by_key:
            prior = spend_by_key["NOV2025"]
            mom = round(((r["total_spend_usd"] - prior) / prior) * 100, 2)

        # YoY: DEC2024 → DEC2025
        yoy = None
        if key == "DEC2025" and "DEC2024" in spend_by_key:
            prior_year = spend_by_key["DEC2024"]
            yoy = round(((r["total_spend_usd"] - prior_year) / prior_year) * 100, 2)

        result.append(PortfolioKPI(
            month_key=key,
            month=str(r["month"]),
            total_spend_usd=int(r["total_spend_usd"]),
            transaction_count=int(r["transaction_count"]),
            active_customers=int(r["active_customers"]),
            new_members=int(r["new_members"]),
            mom_spend_pct=mom,
            yoy_spend_pct=yoy,
        ))

    return result


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/overview/monthly
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/monthly", response_model=list[MonthlyTrend])
def get_monthly_trend():
    """
    Monthly totals ordered chronologically for the trend chart.
    Order: DEC2024 → NOV2025 → DEC2025
    """
    rows = _query("""
        SELECT
            month_key,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count,
            SUM(active_customers)   AS active_customers,
            SUM(new_members)        AS new_members
        FROM portfolio
        GROUP BY month_key
        ORDER BY MIN(month)
    """)

    return [
        MonthlyTrend(
            month_key=r["month_key"],
            total_spend_usd=int(r["total_spend_usd"]),
            transaction_count=int(r["transaction_count"]),
            active_customers=int(r["active_customers"]),
            new_members=int(r["new_members"]),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/overview/categories
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/categories", response_model=list[CategoryMonthly])
def get_category_monthly(month_key: Optional[str] = None):
    """
    Spend by category × month for the stacked bar chart.

    Optional query param:
      ?month_key=DEC2025   → filter to a single month only
    """
    where = f"WHERE month_key = '{month_key}'" if month_key else ""

    rows = _query(f"""
        SELECT
            month_key,
            category,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count
        FROM portfolio
        {where}
        GROUP BY month_key, category
        ORDER BY MIN(month), total_spend_usd DESC
    """)

    return [
        CategoryMonthly(
            month_key=r["month_key"],
            category=r["category"],
            total_spend_usd=int(r["total_spend_usd"]),
            transaction_count=int(r["transaction_count"]),
        )
        for r in rows
    ]


# ═══════════════════════════════════════════════════════════════════════════════
# GET /api/overview/summary
# ═══════════════════════════════════════════════════════════════════════════════

@router.get("/summary")
def get_summary():
    """
    Single flat object for the dashboard header bar.
    Returns 3-month portfolio total, Dec 2025 snapshot,
    YoY (DEC2024 vs DEC2025) and MoM (NOV2025 vs DEC2025) changes.
    """
    rows = _query("""
        SELECT
            month_key,
            SUM(total_spend_usd)    AS total_spend_usd,
            SUM(transaction_count)  AS transaction_count,
            SUM(active_customers)   AS active_customers,
            SUM(new_members)        AS new_members
        FROM portfolio
        GROUP BY month_key
    """)

    by_key = {r["month_key"]: r for r in rows}

    dec24 = by_key.get("DEC2024", {})
    dec25 = by_key.get("DEC2025", {})
    nov25 = by_key.get("NOV2025", {})

    # YoY December
    yoy_pct = None
    if dec24 and dec25:
        yoy_pct = round(
            ((dec25["total_spend_usd"] - dec24["total_spend_usd"])
             / dec24["total_spend_usd"]) * 100, 2
        )

    # MoM Nov → Dec 2025
    mom_pct = None
    if nov25 and dec25:
        mom_pct = round(
            ((dec25["total_spend_usd"] - nov25["total_spend_usd"])
             / nov25["total_spend_usd"]) * 100, 2
        )

    # 3-month portfolio total
    total_3m = sum(r["total_spend_usd"] for r in rows)

    return {
        "total_spend_3m_usd":           int(total_3m),
        "dec_2025_spend_usd":           int(dec25.get("total_spend_usd", 0)),
        "dec_2025_transactions":        int(dec25.get("transaction_count", 0)),
        "dec_2025_active_customers":    int(dec25.get("active_customers", 0)),
        "dec_2025_new_members":         int(dec25.get("new_members", 0)),
        "yoy_spend_pct":                yoy_pct,
        "mom_spend_pct":                mom_pct,
        "months_available":             sorted(by_key.keys()),
    }