# ⚖️ Multi-Agent Debate System

A LangGraph-powered agentic system where two AI agents argue opposing sides of a business or technical decision, and an impartial Judge agent evaluates the debate on **evidence quality — not persuasiveness** — before producing a final, reasoned recommendation.

**🔗 Live app:** [multi-agent-debate-system.streamlit.app](https://multi-agent-debate-system.streamlit.app/)

---

## What it does

Give the system a decision to debate (e.g. *"Should we launch with 3 SKUs instead of 1 flagship product?"*), and it will:

1. **Agent A (Pro)** argues in favor, citing evidence and reasoning
2. **Agent B (Con)** argues against, directly rebutting Agent A's point
3. **Judge** evaluates the round — flagging weak, unverifiable, or fabricated claims, and deciding whether genuinely new ground was covered
4. If the debate hasn't converged, it **loops back for another round** (up to a configurable max)
5. Once converged, a **Verdict node** synthesizes the entire debate transcript into a final, honest recommendation — including acknowledging where evidence was weak or unverifiable

This isn't a simple linear chain. It's a **cyclic, self-directing graph**: the path through the system is decided at runtime by the Judge's evaluation, not hardcoded in advance.

---

## Why this is different from a typical RAG/chatbot project

Most AI portfolio projects are single-pass RAG pipelines: retrieve → generate → done. This project demonstrates three things RAG projects don't:

- **Adversarial multi-agent orchestration** — two agents with opposing objectives, each responding directly to the other's last argument
- **A reflection/convergence loop** — the Judge decides whether to continue or stop, based on whether new substantive ground is being covered
- **Evidence-quality scrutiny over confidence** — the Judge is explicitly instructed to flag unverifiable statistics and score arguments on the strength of their evidence, not how persuasive they sound

---

## Architecture

```
                ┌─────────────┐
                │  Agent A    │  (Pro)
                │  argues     │
                └──────┬──────┘
                       │
                ┌──────▼──────┐
                │  Agent B    │  (Con)
                │  rebuts     │
                └──────┬──────┘
                       │
                ┌──────▼──────┐
                │   Judge     │  scores evidence quality,
                │             │  decides: continue or conclude?
                └──────┬──────┘
                       │
              ┌────────┴────────┐
              │                 │
      new ground found    no new ground /
      & rounds remain     max rounds hit
              │                 │
       ┌──────▼──────┐   ┌──────▼──────┐
       │  loop back  │   │   Verdict   │
       │  to Agent A │   │   node      │
       └─────────────┘   └─────────────┘
```

**State schema** (shared across all nodes):
```python
class DebateState(TypedDict):
    topic: str
    context: str
    round_num: int
    max_rounds: int
    agent_a_history: List[str]
    agent_b_history: List[str]
    judge_notes: List[str]
    convergence: bool
    final_verdict: str
```

---

## Tech Stack

- **LangGraph** — cyclic graph orchestration, conditional edges, shared state
- **LangChain** — LLM abstraction layer
- **Groq (Llama 3.3 70B)** — fast, free-tier LLM inference for all agents
- **Streamlit** — live UI showing the debate unfold round-by-round
- **Python 3.13**, managed with **uv**

---

## Running it locally

```bash
git clone https://github.com/Harsha-114/multi-agent-debate-system.git
cd multi-agent-debate-system/debate-agent
uv add langgraph langchain langchain-groq python-dotenv streamlit
```

Create a `.env` file:
```
GROQ_API_KEY=your_groq_api_key_here
```

Run it:
```bash
uv run streamlit run app.py
```

Get a free Groq API key at [console.groq.com](https://console.groq.com).

---

## Example use case

> **Topic:** "LRC should launch with 3 SKUs instead of 1 flagship SKU"
> **Context:** "LRC is a new skincare brand with limited manufacturing budget and no market presence yet."

The system debates this across 2–3 rounds, with the Judge catching things like both agents citing plausible-sounding but unverifiable market statistics — and the final verdict explicitly acknowledging that uncertainty rather than pretending false confidence.

---

## Possible extensions

- Structured JSON output from the Judge instead of parsed text, for more reliable convergence detection
- A "fact-check" tool call for the Judge to verify cited statistics against real web search results
- Support for 3+ agents debating multi-sided decisions
- Persistent debate history across sessions

---

## Author

Built by [Harsha](https://github.com/Harsha-114) while learning agentic AI system design with LangGraph.
