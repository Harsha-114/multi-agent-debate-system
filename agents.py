import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.7)

def agent_a_node(state: dict) -> dict:
    """Advocate FOR the proposed decision."""
    topic = state["topic"]
    context = state.get("context", "")
    opponent_last = state["agent_b_history"][-1] if state["agent_b_history"] else "No counterargument yet."

    prompt = f"""You are Agent A, arguing IN FAVOR of this decision: "{topic}"

Context: {context}

Opponent's last argument: {opponent_last}

Rules:
- Give ONE strong argument with specific evidence or reasoning (not just opinion).
- If there's an opponent argument, directly address/rebut it.
- Be concise: 3-4 sentences max.
- Do not repeat arguments you've already made.

Your previous arguments: {state["agent_a_history"]}
"""
    response = llm.invoke(prompt)
    state["agent_a_history"].append(response.content)
    return state

def agent_b_node(state: dict) -> dict:
    """Advocate AGAINST the proposed decision."""
    topic = state["topic"]
    context = state.get("context", "")
    opponent_last = state["agent_a_history"][-1] if state["agent_a_history"] else "No argument yet."

    prompt = f"""You are Agent B, arguing AGAINST this decision: "{topic}"

Context: {context}

Opponent's last argument: {opponent_last}

Rules:
- Give ONE strong argument with specific evidence or reasoning (not just opinion).
- Directly address/rebut the opponent's last argument.
- Be concise: 3-4 sentences max.
- Do not repeat arguments you've already made.

Your previous arguments: {state["agent_b_history"]}
"""
    response = llm.invoke(prompt)
    state["agent_b_history"].append(response.content)
    return state

def judge_node(state: dict) -> dict:
    """Evaluates the round on evidence quality, not persuasiveness. Decides if debate should continue."""
    topic = state["topic"]
    a_arg = state["agent_a_history"][-1]
    b_arg = state["agent_b_history"][-1]
    round_num = state["round_num"]
    max_rounds = state["max_rounds"]

    prompt = f"""You are an impartial Judge evaluating a debate on: "{topic}"

This is round {round_num} of {max_rounds}.

Agent A (Pro) argued: {a_arg}

Agent B (Con) argued: {b_arg}

Your job:
1. Evaluate EVIDENCE QUALITY, not persuasiveness or rhetoric. Flag any claim, statistic, or "study" that sounds unverifiable or fabricated.
2. State which argument (if any) is currently stronger and why, based on evidence alone.
3. Decide: has this round introduced genuinely NEW substantive ground, or is the debate repeating itself / running out of fresh arguments?

Respond in this exact format:
EVALUATION: <2-3 sentences>
STRONGER_SIDE: <A, B, or Tied>
NEW_GROUND: <Yes or No>
"""
    response = llm.invoke(prompt)
    content = response.content

    state["judge_notes"].append(content)

    # crude parse: look for "NEW_GROUND: No" to decide convergence
    new_ground = "NEW_GROUND: Yes" in content
    reached_max = round_num >= max_rounds

    state["convergence"] = (not new_ground) or reached_max

    return state

def verdict_node(state: dict) -> dict:
    """Synthesizes the full debate into a final recommendation."""
    topic = state["topic"]

    debate_transcript = ""
    for i in range(len(state["agent_a_history"])):
        debate_transcript += f"\n--- Round {i+1} ---\n"
        debate_transcript += f"Agent A (Pro): {state['agent_a_history'][i]}\n"
        if i < len(state["agent_b_history"]):
            debate_transcript += f"Agent B (Con): {state['agent_b_history'][i]}\n"
        if i < len(state["judge_notes"]):
            debate_transcript += f"Judge: {state['judge_notes'][i]}\n"

    prompt = f"""You are the final Judge concluding a debate on: "{topic}"

Full debate transcript:
{debate_transcript}

Based on the ENTIRE debate above, write a final recommendation. Your recommendation must:
1. State a clear decision (which side's position is more sound based on evidence).
2. Justify it citing which specific arguments were strongest and why.
3. Acknowledge any genuine uncertainty or unverified claims that remain.
4. Be 5-6 sentences, decisive but honest about limitations.
"""
    response = llm.invoke(prompt)
    state["final_verdict"] = response.content
    return state
