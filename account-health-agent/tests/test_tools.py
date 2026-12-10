"""Offline tests for tools.py — no LLM or Arize credentials required."""

import asyncio
import json
import sys
from pathlib import Path

import pytest
from agents.tool_context import ToolContext

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tools  # noqa: E402


def invoke(tool, account_name: str) -> str:
    args = json.dumps({"account_name": account_name})
    ctx = ToolContext(context=None, tool_name=tool.name, tool_call_id="test", tool_arguments=args)
    return asyncio.run(tool.on_invoke_tool(ctx, args))


@pytest.mark.parametrize(
    "stored,query,expected",
    [
        ("Acme Corp", "acme corp", True),
        ("Acme Corp", "Acme", True),
        ("Acme Corp", "Globex", False),
    ],
)
def test_match_name(stored, query, expected):
    assert tools._match_name(stored, query) is expected


def test_get_account_found():
    out = invoke(tools.get_account, "Acme")
    assert "Account: Acme Corp" in out
    assert "ARR: $120,000" in out


def test_get_account_not_found():
    assert "not found" in invoke(tools.get_account, "Nonexistent Inc")


def test_get_usage_reports_trend():
    out = invoke(tools.get_usage, "Acme Corp")
    assert "Monthly Active Users" in out
    assert "Trend:" in out


def test_get_tickets_newest_first():
    out = invoke(tools.get_tickets, "Acme Corp")
    dates = [line.split("]")[0].strip(" [") for line in out.splitlines()[1:]]
    assert dates == sorted(dates, reverse=True)
