import numpy as np

# IIR Filter
# Direct Form I
# Each sos row: [b0, b1, b2, a0, a1, a2]
# Each section internally:
#  - One accumulator
#  - Delay states for x1, x2, y1, y2 (two delay lines)
# For loop in do_filter processes each section in the chain sequentially

class IIR_Filter:
    def __init__(self, sos):
        self.sos = sos
        self.numSections = sos.shape[0]
        # Delay states: [section][x1, x2, y1, y2]
        self.states = np.zeros((self.numSections, 4))
    def do_filter(self, v):
        for s in range(self.numSections):
            b0, b1, b2, a0, a1, a2 = self.sos[s]
            x1, x2, y1, y2 = self.states[s]
            # Accumulator
            y = (b0*v + b1*x1 + b2*x2 - a1*y1 - a2*y2) / a0
            # Update delay states
            self.states[s] = [v, x1, y, y1]
            v = y
        return y