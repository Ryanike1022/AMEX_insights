"""
models.py — Pydantic response models
Defines the exact shape of every API response.
Routers import these and wrap their query results in them.

One model per router section:
  - Overview      → PortfolioKPI, MonthlyTrend, CategoryMonthly
  - Cards         → CardSpend, CardHeatmapRow
  - Categories    → CategorySpend, CategoryMoM, SubCategorySpend
  - Segments      → AgeGroupSpend, GeographySpend, IncomeBandSpend
  - Holiday       → HolidayUplift, HolidaySplit, HolidayByCard
  - Macro         → MacroTierImpact, MacroCategoryShift
  - Campaigns     → CampaignSummary, SpendRamp, NewMemberTrend
"""

from pydantic import BaseModel
from typing import Optional


# ═══════════════════════════════════════════════════════════════════════════════
# Shared / Generic
# ═══════════════════════════════════════════════════════════════════════════════

class StatusResponse(BaseModel):
    """Generic health check / status response."""
    status: str
    message: str


# ═══════════════════════════════════════════════════════════════════════════════
# Overview  →  /api/overview
# ═══════════════════════════════════════════════════════════════════════════════

class PortfolioKPI(BaseModel):
    """
    Top-level KPI numbers shown at the top of the dashboard.
    One row per month.
    """
    month_key: str                          # e.g. "DEC2025"
    month: str                              # e.g. "2025-12-01"
    total_spend_usd: int
    transaction_count: int
    active_customers: int
    new_members: int
    mom_spend_pct: Optional[float] = None   # MoM % change, null for first month
    yoy_spend_pct: Optional[float] = None   # YoY % change, null if no prior year data


class MonthlyTrend(BaseModel):
    """
    Monthly spend trend for the line / bar chart.
    """
    month_key: str
    total_spend_usd: int
    transaction_count: int
    active_customers: int
    new_members: int


class CategoryMonthly(BaseModel):
    """
    Spend by category per month — used for the stacked bar chart.
    """
    month_key: str
    category: str
    total_spend_usd: int
    transaction_count: int


# ═══════════════════════════════════════════════════════════════════════════════
# Cards  →  /api/cards
# ═══════════════════════════════════════════════════════════════════════════════

class CardSpend(BaseModel):
    """
    Spend summary per card type — bar charts and card tiles.
    """
    card_type: str
    total_spend_usd: int
    transaction_count: int
    active_customers: int
    avg_ticket_usd: float
    avg_spend_per_customer_usd: float
    spend_share_pct: Optional[float] = None     # % of total portfolio spend


class CardHeatmapRow(BaseModel):
    """
    One row of the card × category spend matrix.
    Field names use underscores — frontend maps back to display names.
    """
    card_type: str
    Travel: int
    Retail: int
    Dining: int
    Grocery: int
    Lifestyle_Experiences: int
    Entertainment: int
    Fuel_and_Transit: int


# ═══════════════════════════════════════════════════════════════════════════════
# Categories  →  /api/categories
# ═══════════════════════════════════════════════════════════════════════════════

class CategorySpend(BaseModel):
    """
    Total spend per category across all months.
    """
    category: str
    total_spend_usd: int
    transaction_count: int
    spend_share_pct: Optional[float] = None


class CategoryMoM(BaseModel):
    """
    Month-over-Month spend change per category.
    Used for the horizontal bar chart showing Nov → Dec change.
    """
    category: str
    current_month: str
    prior_month: str
    current_spend: int
    prior_spend: int
    mom_pct: float


class SubCategorySpend(BaseModel):
    """
    Spend drilled down to sub-category level.
    """
    category: str
    sub_category: str
    total_spend_usd: int
    transaction_count: int
    spend_share_pct: Optional[float] = None


# ═══════════════════════════════════════════════════════════════════════════════
# Segments  →  /api/segments
# ═══════════════════════════════════════════════════════════════════════════════

class AgeGroupSpend(BaseModel):
    """
    Spend breakdown by generation / age group.
    """
    age_group: str              # Gen Z, Millennials, Gen X, Boomers, Silent
    total_spend_usd: int
    transaction_count: int
    active_customers: int
    avg_spend_per_customer_usd: float
    spend_share_pct: Optional[float] = None


class GeographySpend(BaseModel):
    """
    Spend breakdown by geography type.
    """
    geography: str              # Urban, Suburban, Rural
    total_spend_usd: int
    transaction_count: int
    active_customers: int
    spend_share_pct: Optional[float] = None


class IncomeBandSpend(BaseModel):
    """
    Spend breakdown by income band.
    """
    income_band: str            # <$50K, $50K-$100K, $100K-$200K, $200K-$500K, $500K+
    total_spend_usd: int
    transaction_count: int
    spend_share_pct: Optional[float] = None


# ═══════════════════════════════════════════════════════════════════════════════
# Holiday  →  /api/holiday
# ═══════════════════════════════════════════════════════════════════════════════

class HolidayUplift(BaseModel):
    """
    F&B and Retail uplift for Nov and Dec vs Oct baseline.
    Used for the index chart (Oct = 100).
    """
    month_key: str
    category: str
    total_spend_usd: int
    uplift_index: Optional[float] = None    # Oct = 100, Nov/Dec indexed against it
    mom_pct: Optional[float] = None


class HolidaySplit(BaseModel):
    """
    Holiday vs non-holiday spend split across the full dataset.
    """
    is_holiday_category: str    # "Y" or "N"
    total_spend_usd: int
    transaction_count: int
    spend_share_pct: Optional[float] = None


class HolidayByCard(BaseModel):
    """
    Holiday spend breakdown by card type and month.
    """
    card_type: str
    month_key: str
    total_spend_usd: int
    is_holiday_category: str
    spend_share_pct: Optional[float] = None


# ═══════════════════════════════════════════════════════════════════════════════
# Macro  →  /api/macro
# ═══════════════════════════════════════════════════════════════════════════════

class MacroTierImpact(BaseModel):
    """
    Spend index by tier for the Iran-Israel / Hormuz macro storyline.
    Jan 2026 = 100 baseline. Simulated data — not in the CSV directly.
    """
    month: str                  # e.g. "Jan 2026"
    tier: str                   # Basic, Standard, Premium, Portfolio
    spend_index: float          # Jan = 100
    mom_pct: Optional[float] = None


class MacroCategoryShift(BaseModel):
    """
    Category-level spend shift during the macro event window (Feb–Apr 2026).
    """
    category: str
    sub_category: Optional[str] = None
    card_type: str
    month_key: str
    total_spend_usd: int
    mom_pct: Optional[float] = None


# ═══════════════════════════════════════════════════════════════════════════════
# Campaigns  →  /api/campaigns
# ═══════════════════════════════════════════════════════════════════════════════

class CampaignSummary(BaseModel):
    """
    Top-level campaign metrics per acquisition cycle.
    """
    campaign_id: str            # e.g. "CAMP-ACQ-OCT2024"
    cycle: str                  # e.g. "Oct 2024"
    prospects: int
    acquired: int
    conversion_rate_pct: float
    urban_acquired: Optional[int] = None
    suburban_acquired: Optional[int] = None


class SpendRamp(BaseModel):
    """
    Post-acquisition spend ramp — acquired vs organic baseline.
    """
    month_offset: str           # "M+1", "M+2", "M+3", "M+4", "M+5"
    acquired_index: float       # % of organic baseline spend
    organic_index: float        # always 100.0


class NewMemberTrend(BaseModel):
    """
    New member count by month — used on overview and campaign tabs.
    """
    month_key: str
    new_members: int
    mom_pct: Optional[float] = None