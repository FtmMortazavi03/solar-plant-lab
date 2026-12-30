"""
File: spare_parts.py
Creator: Fatemehsadat Mortazavi
Purpose: Illustrative Poisson lead-time demand and stock coverage.
"""

from scipy.stats import poisson


if __name__ == "__main__":
    mean_demand = 5 * 30/365
    target = 0.95
    for stock in range(3):
        print(f"Stock={stock}: coverage={poisson.cdf(stock, mean_demand):.6f}")
    print("Minimum stock for the assumed target:", int(poisson.ppf(target, mean_demand)))
