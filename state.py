from typing import TypedDict, List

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