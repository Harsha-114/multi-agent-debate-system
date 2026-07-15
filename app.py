import streamlit as st
from graph import build_graph

st.set_page_config(page_title="Debate Agent", layout="wide", page_icon="⚖️")

# --- Custom styling ---
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1.5rem 0 0.5rem 0;
    }
    .main-header h1 {
        font-size: 2.2rem;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        text-align: center;
        color: #888;
        font-size: 0.95rem;
        margin-bottom: 2rem;
    }
    .round-label {
        background: linear-gradient(90deg, #2b2b40, #1a1a2e);
        color: #e0e0e0;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
        margin: 1.5rem 0 1rem 0;
        letter-spacing: 0.5px;
    }
    .agent-card {
        border-radius: 12px;
        padding: 1.2rem;
        height: 100%;
        border-left: 4px solid;
    }
    .agent-a-card {
        background: rgba(46, 160, 67, 0.08);
        border-left-color: #2ea043;
    }
    .agent-b-card {
        background: rgba(248, 81, 73, 0.08);
        border-left-color: #f85149;
    }
    .agent-label {
        font-weight: 700;
        font-size: 0.95rem;
        margin-bottom: 0.6rem;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }
    .judge-card {
        background: rgba(210, 168, 60, 0.08);
        border-left: 4px solid #d2a83c;
        border-radius: 12px;
        padding: 1.2rem;
        margin: 1rem 0;
    }
    .verdict-box {
        background: linear-gradient(135deg, rgba(88, 101, 242, 0.12), rgba(88, 101, 242, 0.04));
        border: 1px solid rgba(88, 101, 242, 0.3);
        border-radius: 16px;
        padding: 2rem;
        margin-top: 1.5rem;
    }
    .verdict-box h2 {
        margin-top: 0;
    }
    .stat-row {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }
    .stat-box {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 10px;
        padding: 0.8rem 1.2rem;
        text-align: center;
        flex: 1;
    }
    .stat-box .num {
        font-size: 1.4rem;
        font-weight: 700;
    }
    .stat-box .label {
        font-size: 0.75rem;
        color: #888;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.markdown("""
<div class="main-header">
    <h1>⚖️ Multi-Agent Debate System</h1>
</div>
<p class="subtitle">Two AI agents argue opposing sides. A judge scores evidence quality — not persuasiveness. A reasoned verdict follows.</p>
""", unsafe_allow_html=True)

# --- Input form ---
with st.form("debate_form"):
    topic = st.text_input(
        "Decision to debate",
        placeholder="e.g. LRC should launch with 3 SKUs instead of 1 flagship SKU"
    )
    context = st.text_area(
        "Context / constraints",
        placeholder="e.g. LRC is a new skincare brand with limited manufacturing budget and no market presence yet.",
        height=80
    )
    col_a, col_b = st.columns([3, 1])
    with col_a:
        max_rounds = st.slider("Max debate rounds", min_value=1, max_value=5, value=3)
    with col_b:
        st.write("")
        st.write("")
        submitted = st.form_submit_button("🚀 Start Debate", use_container_width=True)

if submitted:
    if not topic.strip():
        st.error("Please enter a topic to debate.")
        st.stop()

    initial_state = {
        "topic": topic,
        "context": context,
        "round_num": 1,
        "max_rounds": max_rounds,
        "agent_a_history": [],
        "agent_b_history": [],
        "judge_notes": [],
        "convergence": False,
        "final_verdict": ""
    }

    app = build_graph()

    st.divider()
    status = st.empty()

    round_num_display = 1
    a_placeholder = None
    b_placeholder = None

    for step_output in app.stream(initial_state):
        node_name = list(step_output.keys())[0]
        node_state = step_output[node_name]

        if node_name == "agent_a":
            status.info(f"🟢 Agent A is building its case — Round {round_num_display}")
            st.markdown(f'<div class="round-label">ROUND {round_num_display}</div>', unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"""
                <div class="agent-card agent-a-card">
                    <div class="agent-label">🟢 AGENT A · PRO</div>
                    {node_state["agent_a_history"][-1]}
                </div>
                """, unsafe_allow_html=True)
            b_placeholder = col2

        elif node_name == "agent_b":
            status.info(f"🔴 Agent B is countering — Round {round_num_display}")
            with b_placeholder:
                st.markdown(f"""
                <div class="agent-card agent-b-card">
                    <div class="agent-label">🔴 AGENT B · CON</div>
                    {node_state["agent_b_history"][-1]}
                </div>
                """, unsafe_allow_html=True)

        elif node_name == "judge":
            status.info(f"⚖️ Judge is scoring evidence quality — Round {round_num_display}")
            st.markdown(f"""
            <div class="judge-card">
                <div class="agent-label">⚖️ JUDGE'S EVALUATION</div>
                {node_state["judge_notes"][-1].replace(chr(10), "<br>")}
            </div>
            """, unsafe_allow_html=True)
            round_num_display += 1

        elif node_name == "verdict":
            status.success("✅ Debate concluded")

            st.markdown(f"""
            <div class="stat-row">
                <div class="stat-box">
                    <div class="num">{node_state['round_num']}</div>
                    <div class="label">Rounds Debated</div>
                </div>
                <div class="stat-box">
                    <div class="num">{len(node_state['agent_a_history']) + len(node_state['agent_b_history'])}</div>
                    <div class="label">Total Arguments</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class="verdict-box">
                <h2>🏛️ Final Verdict</h2>
                {node_state["final_verdict"].replace(chr(10), "<br>")}
            </div>
            """, unsafe_allow_html=True)

    status.empty()