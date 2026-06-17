class LiteOracle:
    """
    Simplified symbolic oracle with 9–16 states.
    Evolves based on text patterns.
    """

    def __init__(self):
        self.state = 0
        self.max_state = 15

    def update(self, text: str):
        delta = len(text) % 3
        self.state = (self.state + delta) % self.max_state
        return self.state
