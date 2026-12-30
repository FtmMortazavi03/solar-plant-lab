"""
File: iv_correction.py
Creator: Fatemehsadat Mortazavi
Purpose: Evaluate the illustrative chapter 26 STC power correction.
"""

from solar_plant_lab.acceptance import stc_power_estimate


if __name__ == "__main__":
    estimate = stc_power_estimate(402, 800, 48, -0.0035)
    print(f"Estimated STC maximum power: {estimate:.3f} W")
    print(f"Difference versus 550 Wp nameplate: {100*(estimate/550-1):.3f}%")
    print("Approximate scalar MPP correction, not full IEC 60891 curve translation.")
