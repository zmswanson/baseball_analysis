"""
Filename: contracts.py
Author: Zach Swanson
Date: 2026-01-13

Description:
    Evaluates the break-even guaranteed salary for the final two years of an
    eight-year pitching contract relative to a year-to-year alternative,
    accounting for injury risk and expected WAR value.

Notes:
    - Injuries are modeled as independent season-ending events.
    - Injury reduces projected WAR in the following season.
    - WAR is converted to dollar value using a constant $/WAR assumption.
"""
import matplotlib.pyplot as plt
import numpy as np

def salary_ev(injured_salary: float, healthy_salary: float, injury_prob: float) -> float:
    """
    Calculate expected value of year-to-year salary considering injury probability.
    
    :param injured_salary: Salary if injured
    :param healthy_salary: Salary if healthy
    :param injury_prob: Probability of injury
    :return: Expected salary value
    """
    return (injured_salary * injury_prob) + (healthy_salary * (1 - injury_prob))

def war_ev(projected_war: float, injury_prob: float, injury_reduction: float) -> float:
    """
    Calculate expected value WAR considering injury probability with WAR reduction
    in case of injury the previous season.
    
    :param projected_war: Projected WAR if healthy
    :param injury_prob: Probability of injury
    :param injury_reduction: WAR reduction if injured
    :return: Expected WAR value
    """
    return (
        (1 - injury_prob) * (
            injury_prob * (projected_war - injury_reduction) +
            (1 - injury_prob) * projected_war
        )
    )

def break_even_X(
        war_market_value: float,
        guaranteed_salary_26_31: float,
        y2y_salary_26_31: float,
        war_32_33: float
) -> float:
    """
    Project guaranteed salary for each season2032-2033 based on WAR market values.

    :param war_market_value: Market value per WAR in $M/WAR
    :param guaranteed_salary_26_31: Total guaranteed salary for 2026-2031 in $M
    :param y2y_salary_26_31: Total year-to-year salary for 2026-2031 in $M
    :param war_32_33: Combined expected WAR value for 2032-2033
    :return: Break-even guaranteed salary for 2032-2033 in $M
    """
    return (
        war_32_33 * war_market_value + y2y_salary_26_31 - guaranteed_salary_26_31
    ) / 2.0


war_projections = [3.2, 3.5, 3.7, 3.4, 3.2, 3.0, 2.8, 2.6]
salaries_y2y = [
    (0.80, 0.80), (0.85, 0.85), (0.90, 0.90), 
    (2.80, 4.80), (5.25, 9.00), (9.10, 15.60)
]  # (injured, healthy)
salaries_guaranteed = [2.00, 2.50, 4.50, 7.50, 10.50, 14.50]
injury_probability = 0.20
injury_war_reduction = 1.5

guaranteed_salary_26_31 = sum(salaries_guaranteed[:len(salaries_y2y)])
print(f"Guaranteed Salary 2026-2031: ${guaranteed_salary_26_31}M")

y2y_salary_26_31 = sum(salary_ev(s[0], s[1], injury_probability) for s in salaries_y2y)
print(f"Year-to-Year Salary 2026-2031: ${y2y_salary_26_31:.2f}M")

war_32_33 = sum(
    war_ev(war_proj, injury_probability, injury_war_reduction)
    for war_proj in war_projections[len(salaries_y2y):]
)
print(f"Expected WAR 2032-2033: {war_32_33:.2f}")


market_war_values = np.arange(1, 11.5, 0.5)
guaranteed_salaries_32_33 = [
    break_even_X(market_war, guaranteed_salary_26_31, y2y_salary_26_31, war_32_33)
    for market_war in market_war_values
]

guaranteed_salary_WARmv_8 = break_even_X(8.0, guaranteed_salary_26_31, y2y_salary_26_31, war_32_33)
print(f"Break-even guaranteed salary for 2032-2033 at WAR market value $8M/WAR: "
      f"${guaranteed_salary_WARmv_8:.2f}M"
)

# Generate plot of projected guaranteed salary vs market WAR value
plt.figure(figsize=(10, 6))
plt.plot(market_war_values, guaranteed_salaries_32_33, marker='o')
plt.title("Projected Guaranteed Salary for 2032-2033 vs Market WAR Value")
plt.xlabel("Market WAR Value (Million $ per WAR)")
plt.ylabel("Projected Guaranteed Salary for 2032-2033 (Million $)")
plt.grid(True)
plt.xticks(market_war_values)
plt.xlim(1, 11)
plt.annotate(f"${guaranteed_salary_WARmv_8:.2f}M at WAR mv=8",
             xy=(8, guaranteed_salary_WARmv_8),
             xytext=(8-1, guaranteed_salary_WARmv_8 + 2),
             arrowprops=dict(facecolor='black', arrowstyle='->', lw=2.0),
             horizontalalignment='center',
             bbox=dict(boxstyle="round,pad=0.5", fc="white", ec="black", lw=1)
)
plt.axhline(0, color='red', linestyle='--', lw=1.5)

plt.savefig("projected_guaranteed_salary_2032_2033.png")