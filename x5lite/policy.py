class DecisionPolicy:
    """
    Basic decision policy:
    - high coherence → accept
    - low coherence → refine
    """

    def decide(self, text, oracle_state, coherence, phase):
        if coherence > 0.5:
            return "accept"
        return "refine"
