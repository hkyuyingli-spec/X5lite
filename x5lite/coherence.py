class CoherenceScorer:
    """
    Simple 1D coherence score based on text smoothness.
    """

    def score(self, text: str):
        if not text:
            return 0.0
        return min(1.0, len(set(text.split())) / 10)
