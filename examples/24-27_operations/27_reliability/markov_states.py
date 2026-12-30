"""
File: markov_states.py
Creator: Fatemehsadat Mortazavi
Purpose: Explore repairable-system Markov probabilities and constrained repair crews.
"""

import numpy as np
from scipy.linalg import expm

from solar_plant_lab.reliability import count_state_generator, two_state_probability


def main():
    failure_rate, repair_rate = 1/10000, 1/72
    print("One component at 720 h:", two_state_probability(failure_rate, repair_rate, 720))
    q = count_state_generator(3, failure_rate, repair_rate, repair_crews=1)
    initial = np.array([0, 0, 0, 1])
    print("Q:\n", q)
    print("Component-count distribution at 720 h:", initial @ expm(q*720))


if __name__ == "__main__":
    main()
