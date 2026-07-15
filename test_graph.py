from graph import build_graph

app = build_graph()

initial_state = {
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

result = app.invoke(initial_state)

print("="*60)
print("FINAL VERDICT:")
print(result["final_verdict"])
print("="*60)
print(f"\nTotal rounds debated: {result['round_num']}")