"""Phase 5 skeleton: LangGraph multi-agent quant research system.

Agents:
  - Researcher: generates alpha hypotheses
  - Backtester: will call quant-core backtest (stub for now, no fabricated metrics)
  - Risk Manager: checks backtest limits
  - Execution Trader: simulates order routing

Nothing in this file produces real performance numbers yet. Phase 5 wires
these nodes to `quant-core` and real market data.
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
    state["notes"].append("Researcher: propose a hypothesis (Phase 5 will call an LLM).")
    return state


def backtest_node(state: QuantState) -> QuantState:
    """Run the proposed signal through the backtester.

    Phase 5: call quant_core.backtest.run_backtest with real data.
    """
    state["backtest_result"] = {"status": "not_implemented"}
    state["notes"].append("Backtester: stub — wire to quant-core in Phase 5.")
    return state


def risk_node(state: QuantState) -> QuantState:
    """Evaluate risk limits once the backtester returns real metrics."""
    result = state.get("backtest_result") or {}
    if "max_drawdown" not in result:
        state["approved"] = False
        state["risk_check"] = {"status": "no_backtest"}
        state["notes"].append("Risk Manager: no backtest metrics available; blocks execution.")
        return state
    max_dd = result["max_drawdown"]
    state["approved"] = max_dd > -0.10
    state["risk_check"] = {"max_drawdown": max_dd, "approved": state["approved"]}
    state["notes"].append(f"Risk Manager: drawdown={max_dd}, approved={state['approved']}")
    return state


def trader_node(state: QuantState) -> QuantState:
    """Execution trader simulates order placement if approved."""
    if state.get("approved"):
        state["notes"].append("Trader: order simulated (paper only).")
    else:
        state["notes"].append("Trader: blocked by risk limits.")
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
