"""
agent/agent.py — The agent loop

What this file does:
  1. Sends the user's message + history + tool schemas to Claude (streaming)
  2. Streams text tokens out as they arrive (yields SSE strings)
  3. When Claude requests tools, runs them concurrently
  4. Feeds tool results back to Claude
  5. Loops until Claude returns end_turn

Model:    claude-haiku-4-5  ($1/$5 per million in/out tokens — cheapest tier)
Streaming: yes (SSE-formatted async generator)
Tools:    3 — see agent/tools.py

Docs:
  - SDK:       https://platform.claude.com/docs/en/api/sdks/python
  - Tool use:  https://docs.anthropic.com/en/docs/build-with-claude/tool-use
  - Streaming: https://platform.claude.com/docs/en/build-with-claude/streaming
  - Models:    https://platform.claude.com/docs/en/about-claude/models/overview
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import uuid
from typing import AsyncGenerator

from anthropic import AsyncAnthropic
from dotenv import load_dotenv

from backend.agent.prompts import SYSTEM_PROMPT
from backend.agent.tools   import TOOLS, TOOL_EXECUTORS

load_dotenv()

# ── Logging ──────────────────────────────────────────────────────────────────
log = logging.getLogger(__name__)

# ── Constants ────────────────────────────────────────────────────────────────
MODEL      = "claude-haiku-4-5"   # cheapest, fast, tool-capable
MAX_TOKENS = 4096

# ── Anthropic client (async) ─────────────────────────────────────────────────
_client: AsyncAnthropic | None = None


def get_client() -> AsyncAnthropic:
    """Lazy singleton — avoids requiring the API key at import time."""
    global _client
    if _client is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY not set. Add it to your .env file."
            )
        _client = AsyncAnthropic(api_key=api_key)
    return _client


# ── In-memory session store {session_id: [messages]} ────────────────────────
# For production, replace with Redis:
#   import redis.asyncio as redis
#   r = redis.from_url(os.environ["REDIS_URL"])
_sessions: dict[str, list[dict]] = {}


# ═══════════════════════════════════════════════════════════════════════════════
# Internal helpers
# ═══════════════════════════════════════════════════════════════════════════════

def _sse(payload: dict) -> str:
    """Format a dict as an SSE data line."""
    return f"data: {json.dumps(payload)}\n\n"


async def _run_one_tool(block) -> tuple[dict, list[str]]:
    """
    Execute a single tool_use block.

    Returns:
      tool_result_dict   — to append to message history as a tool_result
      sse_events         — list of SSE strings to yield to the frontend
    """
    name:    str  = block.name
    args:    dict = block.input
    tool_id: str  = block.id

    sse_events: list[str] = []

    # Tell the frontend the tool started
    sse_events.append(_sse({
        "type":  "tool_start",
        "name":  name,
        "input": args,
    }))

    # Run the executor (blocking) in a thread pool — keeps the event loop free
    executor = TOOL_EXECUTORS.get(name)
    if executor is None:
        result_str = json.dumps({"error": f"Unknown tool: {name}"})
    else:
        loop = asyncio.get_event_loop()
        result_str = await loop.run_in_executor(None, executor, args)

    # Tell the frontend the tool finished (truncated preview)
    sse_events.append(_sse({
        "type":    "tool_result",
        "name":    name,
        "preview": result_str[:400],
    }))

    tool_result = {
        "type":        "tool_result",
        "tool_use_id": tool_id,
        "content":     result_str,
    }
    return tool_result, sse_events


# ═══════════════════════════════════════════════════════════════════════════════
# Public entry point
# ═══════════════════════════════════════════════════════════════════════════════

async def run_agent(
    user_message: str,
    session_id:   str | None = None,
) -> AsyncGenerator[str, None]:
    """
    Core agentic loop.

    Yields SSE-formatted strings so a FastAPI StreamingResponse can pipe them
    straight to the frontend.

    SSE event shapes:
      {"type": "session",     "session_id": "..."}            sent first
      {"type": "text",        "text": "..."}                  streamed token
      {"type": "tool_start",  "name": "...", "input": {...}}  tool call begin
      {"type": "tool_result", "name": "...", "preview": "..."}tool call end
      {"type": "done"}                                         agent finished
      {"type": "error",       "message": "..."}                something blew up
    """
    sid = session_id or str(uuid.uuid4())
    history = _sessions.setdefault(sid, [])
    history.append({"role": "user", "content": user_message})

    yield _sse({"type": "session", "session_id": sid})

    try:
        client = get_client()

        # ── The agent loop ───────────────────────────────────────────────────
        while True:

            async with client.messages.stream(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=history,
            ) as stream:

                # Forward text deltas as they arrive
                async for event in stream:
                    if (
                        event.type == "content_block_delta"
                        and event.delta.type == "text_delta"
                    ):
                        yield _sse({"type": "text", "text": event.delta.text})

                # Wait for the assembled message (needed to read tool_use blocks)
                final_message = await stream.get_final_message()

            # Append the assistant turn to history
            history.append({
                "role":    "assistant",
                "content": [b.model_dump() for b in final_message.content],
            })

            stop_reason = final_message.stop_reason

            # ── End of conversation turn ─────────────────────────────────────
            if stop_reason == "end_turn":
                break

            # ── Unexpected stop — bail out cleanly ───────────────────────────
            if stop_reason != "tool_use":
                log.warning("Unexpected stop_reason: %s", stop_reason)
                break

            # ── Run all tool calls concurrently ──────────────────────────────
            tool_blocks = [
                b for b in final_message.content if b.type == "tool_use"
            ]

            outcomes = await asyncio.gather(
                *[_run_one_tool(b) for b in tool_blocks]
            )

            # Yield tool SSE events to the frontend
            tool_results: list[dict] = []
            for result, sse_events in outcomes:
                tool_results.append(result)
                for evt in sse_events:
                    yield evt

            # Feed all tool results back to Claude as a single user turn
            history.append({"role": "user", "content": tool_results})
            # → loop continues; Claude will read results and decide next step

        yield _sse({"type": "done"})

    except Exception as exc:
        log.error("Agent error: %s", exc, exc_info=True)
        yield _sse({"type": "error", "message": str(exc)})


# ── Session helpers (used by FastAPI endpoint) ───────────────────────────────

def clear_session(session_id: str) -> None:
    """Clear conversation history for a session."""
    _sessions.pop(session_id, None)
    log.info("Session %s cleared", session_id)


def get_session_messages(session_id: str) -> list[dict]:
    """Return the full message history for a session (for debugging)."""
    return _sessions.get(session_id, [])


# ═══════════════════════════════════════════════════════════════════════════════
# Smoke test — run directly: python -m backend.agent.agent
# ═══════════════════════════════════════════════════════════════════════════════

async def _smoke_test() -> None:
    """
    Quick local test. Run from project root:
       python -m backend.agent.agent
    """
    from backend.database import init_db
    init_db()   # load DuckDB so query_portfolio_data works

    print("=== Agent smoke test ===\n")
    question = "What was the total spend in Dec 2025 and how does it compare to Dec 2024?"
    print(f"Q: {question}\n")
    print("─" * 60)

    async for chunk in run_agent(question):
        if not chunk.startswith("data: "):
            continue
        payload = json.loads(chunk[6:])

        match payload["type"]:
            case "session":
                print(f"[session: {payload['session_id'][:8]}…]\n")
            case "text":
                print(payload["text"], end="", flush=True)
            case "tool_start":
                print(f"\n\n[→ TOOL] {payload['name']}")
                print(f"   args: {json.dumps(payload['input'], indent=2)[:200]}")
            case "tool_result":
                print(f"[← RESULT] {payload['preview'][:120]}…\n")
            case "done":
                print("\n\n" + "─" * 60)
                print("[✓ done]")
            case "error":
                print(f"\n[✗ ERROR] {payload['message']}")


if __name__ == "__main__":
    asyncio.run(_smoke_test())