class X5LiteEngine:
    """
    X5-Lite: Lightweight cognitive enhancement layer for LLM agents.
    Provides:
    - basic oracle (9–16 states)
    - simple coherence scoring
    - Lo-Shu cycle phase tracking
    - basic decision policy
    """

    def __init__(self):
        from .oracle import LiteOracle
        from .coherence import CoherenceScorer
        from .cycle import LoShuCycle
        from .policy import DecisionPolicy

        self.oracle = LiteOracle()
        self.coherence = CoherenceScorer()
        self.cycle = LoShuCycle()
        self.policy = DecisionPolicy()

    def enhance(self, text: str):
        state = self.oracle.update(text)
        phase = self.cycle.next_phase()
        score = self.coherence.score(text)

        decision = self.policy.decide(
            text=text,
            oracle_state=state,
            coherence=score,
            phase=phase
        )

        return {
            "input": text,
            "oracle_state": state,
            "coherence": score,
            "cycle_phase": phase,
            "decision": decision
        }
