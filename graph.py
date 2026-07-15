from langgraph.graph import StateGraph, END
from state import DebateState
from agents import agent_a_node, agent_b_node, judge_node, verdict_node

def increment_round(state: dict) -> dict:
    state["round_num"] += 1
    return state

def route_after_judge(state: dict) -> str:
    """Conditional edge: decide whether to loop back or move to verdict."""
    if state["convergence"]:
        return "verdict"
    else:
        return "continue_debate"

def build_graph():
    graph = StateGraph(DebateState)

    graph.add_node("agent_a", agent_a_node)
    graph.add_node("agent_b", agent_b_node)
    graph.add_node("judge", judge_node)
    graph.add_node("increment_round", increment_round)
    graph.add_node("verdict", verdict_node)

    graph.set_entry_point("agent_a")
    graph.add_edge("agent_a", "agent_b")
    graph.add_edge("agent_b", "judge")

    graph.add_conditional_edges(
        "judge",
        route_after_judge,
        {
            "continue_debate": "increment_round",
            "verdict": "verdict"
        }
    )

    graph.add_edge("increment_round", "agent_a")
    graph.add_edge("verdict", END)

    return graph.compile()
