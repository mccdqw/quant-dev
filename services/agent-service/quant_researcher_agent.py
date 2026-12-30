"""Phase 5 skeleton: LangGraph multi-agent quant research system.

Agents:
  - Researcher: generates alpha hypotheses
  - Risk Manager: checks position/risk limits
  - Execution Trader: simulates order routing

Tools available to agents: backtester, risk engine, market data fetch.
"""

from __future__ import annotations

from typing import TypedDict

from langgraph.graph import StateGraph, END


class QuantState(TypedDict):
    hypothesis: str
    backtest_result: dict | None
    risk_check: dict | None
    approved: bool
    notes: list[str]


def researcher_node(state: QuantState) -> QuantState:
    """Generate an alpha hypothesis."""
    state["notes"] = state.get("notes", [])
    state["notes"].append("Researcher: proposed mean-reversion signal on SPY")
    return state


def backtest_node(state: QuantState) -> QuantState:
    """Run the proposed signal through the backtester."""
    state["backtest_result"] = {
        "sharpe": 1.2,
        "max_drawdown": -0.08,
        "total_return": 0.15,
    }
    state["notes"].append("Backtester: simulated signal, Sharpe=1.20")
    return state


def risk_node(state: QuantState) -> QuantState:
    """Risk manager evaluates limits."""
    result = state.get("backtest_result") or {}
    max_dd = result.get("max_drawdown", 0)
    state["approved"] = max_dd > -0.10  # simple drawdown gate
    state["risk_check"] = {"max_drawdown": max_dd, "approved": state["approved"]}
    state["notes"].append(f"Risk Manager: drawdown={max_dd}, approved={state['approved']}")
    return state


def trader_node(state: QuantState) -> QuantState:
    """Execution trader simulates order placement if approved."""
    if state.get("approved"):
        state["notes"].append("Trader: order simulated and placed")
    else:
        state["notes"].append("Trader: blocked by risk limits")
    return state


def build_graph():
    workflow = StateGraph(QuantState)

    workflow.add_node("researcher", researcher_node)
    workflow.add_node("backtest", backtest_node)
    workflow.add_node("risk", risk_node)
    workflow.add_node("trader", trader_node)

    workflow.set_entry_point("researcher")
    workflow.add_edge("researcher", "backtest")
    workflow.add_edge("backtest", "risk")
    workflow.add_edge("risk", "trader")
    workflow.add_edge("trader", END)

    return workflow.compile()


if __name__ == "__main__":
    app = build_graph()
    initial_state: QuantState = {
        "hypothesis": "",
        "backtest_result": None,
        "risk_check": None,
        "approved": False,
        "notes": [],
    }
    final = app.invoke(initial_state)
    for note in final["notes"]:
        print(note)