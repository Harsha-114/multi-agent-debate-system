from agents import agent_a_node, agent_b_node

test_state = {
    "topic": "LRC should launch with 3 SKUs instead of 1 flagship SKU",
    "context": "LRC is a new skincare brand with limited manufacturing budget and no market presence yet.",
    "round_num": 1,
    "max_rounds": 3,
    "agent_a_history": [],
    "agent_b_history": [],
    "judge_notes": [],
    "convergence": False,
    "final_verdict": ""
}

test_state = agent_a_node(test_state)
print("AGENT A:\n", test_state["agent_a_history"][-1])
print("\n" + "="*50 + "\n")

test_state = agent_b_node(test_state)
print("AGENT B:\n", test_state["agent_b_history"][-1])