"""
agent/tools.py — Tool schemas + executors

Two halves:
  1. TOOLS         — JSON schemas Claude sees
  2. TOOL_EXECUTORS — Python functions that actually run when Claude calls a tool

Adding a new tool means:
  - Append to TOOLS
  - Append to TOOL_EXECUTORS
  Done. The agent loop in agent.py picks it up automatically.
"""

import json
import logging

import pandas as pd

from backend.database import get_db

log = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# Tool schemas — what Claude sees
# ═══════════════════════════════════════════════════════════════════════════════

TOOLS: list[dict] = [
    {
        "name": "query_portfolio_data",
        "description": (
            "Execute a read-only SQL query against the Amex portfolio DuckDB table. "
            "The table is named 'portfolio' and has these columns: row_id, month, "
            "month_key, card_type, age_group, income_band, geography, category, "
            "sub_category, is_holiday_category, is_domestic, transaction_count, "
            "active_customers, total_spend_usd, avg_ticket_usd, "
            "avg_spend_per_customer_usd, new_members. "
            "Always return aggregated results — avoid SELECT * on large row sets. "
            "Use DuckDB SQL syntax."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "sql": {
                    "type": "string",
                    "description": "A valid DuckDB SELECT or WITH statement. Read-only.",
                },
                "description": {
                    "type": "string",
                    "description": "One sentence explaining what this query computes.",
                },
            },
            "required": ["sql", "description"],
        },
    },
    {
        "name": "get_external_context",
        "description": (
            "Retrieve macro-economic, competitive, or market context to explain "
            "spend trends. Use this when you need Fed rate data, CPI, consumer "
            "confidence, competitor benchmarks (Chase Sapphire, Citi, BofA), or "
            "real-world events such as the Iran-Israel conflict / Strait of Hormuz "
            "impact on consumer spending."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": (
                        "The macro or competitive topic. Examples: "
                        "'Fed rate changes 2025', 'Iran-Israel Hormuz consumer impact'."
                    ),
                },
                "date_from": {
                    "type": "string",
                    "description": "Optional ISO date YYYY-MM-DD — start of window.",
                },
                "date_to": {
                    "type": "string",
                    "description": "Optional ISO date YYYY-MM-DD — end of window.",
                },
            },
            "required": ["topic"],
        },
    },
    {
        "name": "generate_document",
        "description": (
            "Generate a formatted Word (.docx) or Excel (.xlsx) report from "
            "structured analysis data. Call this only when the user explicitly "
            "asks for a downloadable report or document."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "doc_type": {
                    "type": "string",
                    "enum": ["docx", "xlsx"],
                    "description": "'docx' for Word, 'xlsx' for Excel.",
                },
                "title": {
                    "type": "string",
                    "description": "Document title.",
                },
                "sections": {
                    "type": "array",
                    "description": "Ordered list of content sections.",
                    "items": {
                        "type": "object",
                        "properties": {
                            "heading": {"type": "string"},
                            "content": {
                                "type": "string",
                                "description": "Markdown text or JSON table string.",
                            },
                        },
                        "required": ["heading", "content"],
                    },
                },
            },
            "required": ["doc_type", "title", "sections"],
        },
    },
]


# ═══════════════════════════════════════════════════════════════════════════════
# Tool executors — what runs when Claude calls a tool
# ═══════════════════════════════════════════════════════════════════════════════

def _execute_query_portfolio_data(sql: str, description: str) -> str:
    """Run a SQL query against DuckDB. Returns results as a JSON string."""
    log.info("[tool] query_portfolio_data — %s", description)
    try:
        db = get_db()

        # Safety guard — only SELECT or WITH allowed
        normalised = sql.strip().upper()
        if not (normalised.startswith("SELECT") or normalised.startswith("WITH")):
            return json.dumps({"error": "Only SELECT / WITH queries are permitted."})

        df: pd.DataFrame = db.execute(sql).df()

        if df.empty:
            return json.dumps({
                "rows": [],
                "row_count": 0,
                "columns": list(df.columns),
            })

        # Cap at 500 rows to keep the context window manageable
        if len(df) > 500:
            log.warning("Query returned %d rows — truncating to 500", len(df))
            df = df.head(500)

        return json.dumps(
            {
                "rows": df.to_dict(orient="records"),
                "row_count": len(df),
                "columns": list(df.columns),
            },
            default=str,
        )
    except Exception as exc:
        log.error("query_portfolio_data error: %s", exc)
        return json.dumps({"error": str(exc)})


def _execute_get_external_context(
    topic: str,
    date_from: str | None = None,
    date_to:   str | None = None,
) -> str:
    """
    Return macro / competitive context for a given topic.

    TODO: Wire this to:
      1. Supplementary_Data market sheet (DuckDB table: market_data)
      2. Anthropic web search tool for post-cutoff events

    For now returns canonical figures from the project context so the loop
    runs end-to-end.
    """
    log.info("[tool] get_external_context — topic=%s", topic)

    return json.dumps({
        "topic":     topic,
        "date_from": date_from,
        "date_to":   date_to,
        "status":    "stub — wire to market_data table and web search",
        "known_events": {
            "Iran-Israel / Hormuz Feb-Apr 2026": {
                "gas_MoM_Mar":          "+22%",
                "consumer_confidence_Apr": "91.2 (-9.3 pts)",
                "CPI_Apr":              "3.2% (+0.7pp)",
                "Fed_rate_Apr":         "3.75%",
                "Basic_tier_impact":    "Gas absorbs non-essential wallet; net -9.2% Apr",
                "Premium_tier_impact":  "International -> domestic redirect; net -1.0% Apr",
            },
            "F&B Holiday Nov-Dec": {
                "Nov_uplift": "~1.28x Oct baseline",
                "Dec_uplift": "~1.108x Nov (MoM preserved)",
            },
        },
    })


def _execute_generate_document(
    doc_type: str,
    title:    str,
    sections: list[dict],
) -> str:
    """
    Stub for document generation.

    TODO: Wire this to python-docx / xlsxwriter and write to disk.
    Return the file path so a FastAPI endpoint can serve it as a download.
    """
    log.info("[tool] generate_document — type=%s title=%s sections=%d",
             doc_type, title, len(sections))

    output_filename = f"output/{title.replace(' ', '_')}.{doc_type}"
    return json.dumps({
        "status":            "stub — wire to python-docx / xlsxwriter",
        "output_file":       output_filename,
        "sections_received": len(sections),
    })


# ── Map name → callable ──────────────────────────────────────────────────────
# The agent loop picks executors from this dict by name.
TOOL_EXECUTORS: dict[str, callable] = {
    "query_portfolio_data": lambda args: _execute_query_portfolio_data(**args),
    "get_external_context": lambda args: _execute_get_external_context(**args),
    "generate_document":    lambda args: _execute_generate_document(**args),
}