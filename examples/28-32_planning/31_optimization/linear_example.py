"""
File: linear_example.py
Creator: Fatemehsadat Mortazavi
Purpose: Solve a small LP and integer equipment procurement illustration.
"""

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp


def main():
    # Continuous illustrative production from two sources (MWh).
    # Maximize 3*x+2*y subject to x+y<=6, 2*x+y<=8, x,y>=0.
    lp = linprog([-3, -2], A_ub=[[1, 1], [2, 1]], b_ub=[6, 8],
                 bounds=(0, None), method="highs")
    if not lp.success:
        raise RuntimeError(lp.message)
    # Integer equipment packages: minimize cost (thousand USD), installed
    # capacity at least 1 MW; packages 0.3 and 0.5 MW, cost 40 and 65.
    mip = milp([40., 65.], integrality=np.ones(2), bounds=Bounds(0, np.inf),
               constraints=LinearConstraint([[.3, .5]], [1.], [np.inf]))
    if not mip.success:
        raise RuntimeError(mip.message)
    print(f"LP: {lp.x}, objective {-lp.fun:.2f}")
    print(f"MILP: {mip.x}, cost {mip.fun:.2f} thousand USD")


if __name__ == "__main__":
    main()
