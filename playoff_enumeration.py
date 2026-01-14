"""
Filename: playoff_enumeration.py
Author: Zach Swanson
Date: 2026-01-13

Description:
    Computes the probability that the Milwaukee Brewers face the San Diego
    Padres in the National League Divisional Series by enumerating remaining
    regular-season outcomes and evaluating resulting playoff seedings and
    Wild Card matchups.

Notes:
    - Remaining games are modeled as independent 50/50 outcomes.
    - The top 3 division winners are seeded 1-3 based on regular-season
      records.
    - Seeds 1 and 2 receive a bye to the Division Series.
    - Seeds 4 and 5 play a best-of-three Wild Card series; winner faces Seed 1.
    - Seeds 3 and 6 play a best-of-three Wild Card series; winner faces Seed 2.
    - Simplifying assumptions are used to reduce the state space.
    - Wild Card series are modeled as best-of-three with fixed per-game win
      probabilities based on seeding--better seed has a 55% chance to win each game.
    - Standings as of September 23, 2025:
        1. Brewers (95-62)
        2. Phillies (92-64)
        3. Dodgers (88-68)
        4. Cubs (88-68)
        5. Padres (86-71)
        6. Mets (80-76)
        7. Reds (80-76)
        8. DBacks (79-77)
    - Head-to-head remaining games:
        - Dodgers vs DBacks: 3 games
        - Cubs vs Mets: 3 games
        - Brewers vs Padres: 2 games
"""


import math
from tqdm import tqdm

def binom_pmf(n: int, k: int, p: float = 0.5) -> float:
    """
    Calculate the binomial probability mass function.
    
    :param n: Number of trials
    :param k: Number of successful trials
    :param p: Probability of success on each trial
    :return: Probability of exactly k successes in n trials"""
    return math.comb(n, k) * (p**k) * ((1 - p) ** (n - k))

def p_win_bo3(p_game: float) -> float:
    """
    Calculate the probability of winning a best-of-three series given
    the probability of winning a single game.
    
    Computation:
        P(win series) = P(WW) + P(WLW) + P(LWW)
                      = p^2 + p * (1 - p) * p + (1 - p) * p^2
                      = p^2 * (3 - 2p)
    
    :param p_game: Probability of winning a single game
    :return: Probability of winning the best-of-three series
    """
    return p_game * p_game * (3 - 2 * p_game)

# -------------------------
# Standings (Sept 23, 2025)
# Note: only tracking relevant teams for Brewers-Padres DS scenario...
#       we can ignore Mets, Reds, DBacks for seeding purposes
# -------------------------
base_wins = {
    "Brewers": 95,
    "Phillies": 92,
    "Dodgers": 88,
    "Cubs": 88,
    "Padres": 86,
}

# Tiebreak order from the table: lower number = wins tiebreak
tiebreak_rank = {
    "Brewers": 0,
    "Phillies": 1,
    "Dodgers": 2,
    "Cubs": 3,
    "Padres": 4,
}

def score(team: str, wins: int) -> int:
    """
    Compute a score for seeding comparison where higher is better.
    Applies a weighting (1000) to wins and uses tiebreak rank as a secondary 
    factor to ensure that wins dominate the ordering but tiebreaks are resolved 
    correctly.

    :param team: Team name
    :param wins: Number of wins
    :return: Computed score
    """
    # Higher score = better seed ordering
    # wins dominates; if wins tie, lower tiebreak_rank wins
    return wins * 1000 - tiebreak_rank[team]

# -------------------------
# Remaining games model
# -------------------------
# Brewers vs Padres: 2 head-to-head games remaining
# Brewers outside: 3 games vs "others"
# Padres outside: 3 games vs "others"
# Dodgers: treat all 6 remaining games as independent 50-50
# Cubs: treat all 6 remaining games as independent 50-50
# Phillies: 6 remaining games as independent 50-50

# Precompute pmfs
pmf_out3 = [binom_pmf(3, k, 0.5) for k in range(4)]  # k=0..3 - Brewers/Padres outside
pmf_6    = [binom_pmf(6, k, 0.5) for k in range(7)]  # k=0..6 - Dodgers, Cubs, Phillies
pmf_h2h2 = [binom_pmf(2, k, 0.5) for k in range(3)]  # Brewers H2H wins k=0..2

# Playoff per-game rule
P_GAME_BETTER = 0.55
P_GAME_WORSE  = 0.45
P_SERIES_BETTER = p_win_bo3(P_GAME_BETTER)  # 0.57475
P_SERIES_WORSE  = p_win_bo3(P_GAME_WORSE)   # 0.42525

# -------------------------
# Seeding logic (restricted to these 5 teams + "ignored teams" for seed 6)
# -------------------------
def west_winner(w_lad: int, w_sd: int) -> str:
    """
    Determine the NL West division winner between Dodgers and Padres,
    applying tiebreaker to Dodgers if tied.

    :param w_lad: Wins for Dodgers
    :param w_sd: Wins for Padres
    :return: Name of the division winner ("Dodgers" or "Padres")
    """
    if w_sd > w_lad:
        return "Padres"
    return "Dodgers"

def seed_division_winners(wins: dict) -> dict:
    """
    Return seeds for the 3 division winners among:
      Central: Brewers (assumed clinched)
      East: Phillies (assumed clinched)
      West: max(Dodgers, Padres) with tiebreak

    :param wins: Dictionary of team wins
    :return: Dictionary mapping team names to their seeds (1-3)
    """
    div_winners = ["Brewers", "Phillies", west_winner(wins["Dodgers"], wins["Padres"])]

    # Sort division winners best->worst by wins, then tiebreak
    div_sorted = sorted(div_winners, key=lambda t: score(t, wins[t]), reverse=True)

    seeds = {}
    for i, team in enumerate(div_sorted, start=1):
        seeds[team] = i  # seeds 1-3
    return seeds

def seed_non_division(wins: dict, div_seeds: dict) -> dict:
    """
    In this reduced model, the non-division teams among our 5 are:
      - Cubs (always non-division)
      - The West loser (Dodgers or Padres), whichever did NOT win West
    These become seeds 4 and 5 in some order.
    (Seed 6 comes from Mets/Reds/Dbacks etc, but we don't need to identify it.)

    :param wins: Dictionary of team wins
    :param div_seeds: Dictionary of division winner seeds
    :return: Dictionary mapping team names to their seeds (4-5)
    """
    west_win = "Dodgers" if div_seeds.get("Dodgers") is not None else "Padres"
    west_loser = "Padres" if west_win == "Dodgers" else "Dodgers"

    non_div = ["Cubs", west_loser]
    non_sorted = sorted(non_div, key=lambda t: score(t, wins[t]), reverse=True)

    seeds = {}
    seeds[non_sorted[0]] = 4
    seeds[non_sorted[1]] = 5
    return seeds

# -------------------------
# Enumerate all outcomes exactly
# -------------------------
p_brewers_vs_padres = 0.0

# Track some marginals for sanity checks
p_brewers_seed1 = 0.0
p_brewers_seed2 = 0.0
p_padres_seed3 = 0.0
p_padres_seed4 = 0.0
p_padres_seed5 = 0.0

for k_h2h in tqdm(range(3)):             # Brewers head-to-head wins vs Padres (0..2)
    p_h2h = pmf_h2h2[k_h2h]

    for b_out in range(4):               # Brewers outside wins (0..3)
        p_bout = pmf_out3[b_out]

        for p_out in range(4):           # Padres outside wins (0..3)
            p_pout = pmf_out3[p_out]

            for d_w in range(7):         # Dodgers wins in 6 games (0..6)
                p_d = pmf_6[d_w]

                for c_w in range(7):     # Cubs wins in 6 games (0..6)
                    p_c = pmf_6[c_w]

                    for f_w in range(7): # Phillies wins in 6 games (0..6)
                        p_f = pmf_6[f_w]

                        p_scenario = p_h2h * p_bout * p_pout * p_d * p_c * p_f

                        # Final wins
                        wins = {
                            "Brewers": base_wins["Brewers"] + k_h2h + b_out,
                            "Padres":  base_wins["Padres"]  + (2 - k_h2h) + p_out,
                            "Dodgers": base_wins["Dodgers"] + d_w,
                            "Cubs":    base_wins["Cubs"]    + c_w,
                            "Phillies":base_wins["Phillies"]+ f_w,
                        }

                        # Seed division winners (1-3)
                        div_seeds = seed_division_winners(wins)

                        # Seed non-division among our 5 (4-5)
                        non_seeds = seed_non_division(wins, div_seeds)

                        # Combine seeds for teams we track
                        seeds = {}
                        seeds.update(div_seeds)
                        seeds.update(non_seeds)

                        brewers_seed = seeds["Brewers"]
                        padres_seed = seeds["Padres"]

                        # Sanity marginals
                        if brewers_seed == 1: p_brewers_seed1 += p_scenario
                        if brewers_seed == 2: p_brewers_seed2 += p_scenario
                        if padres_seed == 3: p_padres_seed3 += p_scenario
                        if padres_seed == 4: p_padres_seed4 += p_scenario
                        if padres_seed == 5: p_padres_seed5 += p_scenario

                        # Brewers face Padres in DS?
                        # - If Brewers are #1: they play winner of 4-5.
                        #   Padres must be seed 4 or 5, and then win that WC series.
                        if brewers_seed == 1 and padres_seed in (4, 5):
                            # In 4-5 series, better seed has per-game win prob 0.55.
                            p_padres_win_series = P_SERIES_BETTER if padres_seed == 4 else P_SERIES_WORSE
                            p_brewers_vs_padres += p_scenario * p_padres_win_series

                        # - If Brewers are #2: they play winner of 3-6.
                        #   Padres must be seed 3, and then win that WC series vs seed 6.
                        #   Padres would be better seed (3 vs 6) => per-game 0.55.
                        elif brewers_seed == 2 and padres_seed == 3:
                            p_brewers_vs_padres += p_scenario * P_SERIES_BETTER

print("P(Brewers #1) =", p_brewers_seed1)
print("P(Brewers #2) =", p_brewers_seed2)
print("P(Padres #3)  =", p_padres_seed3)
print("P(Padres #4)  =", p_padres_seed4)
print("P(Padres #5)  =", p_padres_seed5)
print()
print("P(Brewers face Padres in DS) =", p_brewers_vs_padres)