class LoShuCycle:
    """
    9-phase cognitive rhythm.
    """

    def __init__(self):
        self.phase = 0

    def next_phase(self):
        self.phase = (self.phase + 1) % 9
        return self.phase
