"""
Filename: walk_off_enumeration.py
Author: Zach Swanson
Date: 2026-01-13

Description:
    Enumerates all possible plate-appearance sequences in the bottom of the
    ninth inning under simplified baserunning rules to compute the exact
    probability of a walk-off win. Uses binary search to solve for the value
    of a batter-specific single probability that yields a target win rate.

Notes:
    - Singles advance all runners exactly two bases.
    - No walks, errors, or stolen bases are allowed.
    - The inning is deterministically bounded at seven plate appearances.
"""


from tqdm import tqdm
import numpy as np
from dataclasses import dataclass
from typing import Tuple, List

@dataclass
class GameState:
    outs: int
    bases: list  # [1st, 2nd, 3rd]
    runs: int

def get_batter_probabilities(p: float) -> List[Tuple[float, float, float]]:
    """
    Define probabilities for strikeout, single, and homerun of next 9 batters given the probability
    of a single, 'p', for batters 4 and 5.

    :param p: Probability of a single for batters 4 and 5
    :return: List of tuples representing probabilities for each batter
    """
    return [
        (0.60, 0.30, 0.10),  # Batter 1
        (0.60, 0.30, 0.10),  # Batter 2
        (0.60, 0.25, 0.15),  # Batter 3
        (0.90 - p, p, 0.10), # Batter 4
        (0.90 - p, p, 0.10), # Batter 5
        (0.60, 0.25, 0.15),  # Batter 6
        (0.60, 0.30, 0.10),  # Batter 7
        (0.60, 0.30, 0.10),  # Batter 8
        (0.60, 0.30, 0.10),  # Batter 9
    ]

def advance_runners(prev_state: GameState, outcome: str) -> GameState:
    """
    Update the game state, (outs, bases, runs) based on the outcome of the at-bat.
    :param prev_state: Previous game state
    :param outcome: Outcome of the at-bat ('K', 'S', 'HR')
    :return: New game state after the at-bat
    """
    if outcome == 'K':
        return GameState(prev_state.outs + 1, prev_state.bases.copy(), prev_state.runs)
    elif outcome == 'S':
        # Advance runners 2 bases on single, i.e. runner on 1st to 3rd, 2nd to home, 3rd to home
        new_runs = prev_state.runs + prev_state.bases[1] + prev_state.bases[2] 
        new_bases = [1, 0, prev_state.bases[0]]
        return GameState(prev_state.outs, new_bases, new_runs)
    elif outcome == 'HR':
        # all runners + batter score
        new_runs = prev_state.runs + sum(prev_state.bases) + 1
        return GameState(prev_state.outs, [0, 0, 0], new_runs)

def simulate_inning(p: float) -> float:
    """
    Simulate the inning given the probability of a single, 'p', for batters 4 and 5.
    
    :param p: Probability of a single for batters 4 and 5
    :return: Accumulated probability of winning the inning.
    """
    probs = get_batter_probabilities(p)
    outcomes = ['K', 'S', 'HR']

    # Accumulated probability of winning passed globally to each recursive call...
    # Works well enough for this implementation, but should be refactored for
    # thread safety if needed.
    total_prob_win = 0.0

    # Recursive simulation of the inning
    def simulate(state: GameState, batter_idx: int, prob_acc: float) -> None:
        """
        Recursive function to simulate the inning. Given the current state, batter index, and 
        accumulated probability, this function explores all possible outcomes until the inning ends 
        and updates the accumulated probability of winning.
        
        :param state: Current game state (outs, bases, runs)
        :param batter_idx: Index of the current batter
        :param prob_acc: Accumulated probability of reaching this state
        :return: None
        """
        nonlocal total_prob_win # only accumulate winning probabilities here
        if state.outs >= 3:
            return
        if state.runs >= 3:  # team walks off with 3+ runs (from down 2)
            total_prob_win += prob_acc
            return
        if batter_idx >= 9:
            batter_idx = 0  # cycle back to first batter
        strike_p, single_p, hr_p = probs[batter_idx]
        for outcome, outcome_p in zip(outcomes, [strike_p, single_p, hr_p]):
            new_state = advance_runners(state, outcome)
            simulate(new_state, batter_idx + 1, prob_acc * outcome_p)

    initial_state = GameState(outs=0, bases=[0, 0, 0], runs=0)
    simulate(initial_state, batter_idx=0, prob_acc=1.0)
    return total_prob_win

# Use binary search to find the value of p that gives approximately 20% win probability
def find_p_for_target_win_prob(target_prob: float = 0.20, max_iter: int = 100, tolerance: float = 0.001) -> float:
    low, high = 0.0, 0.9  # p must be in range [0, 0.9]
    best_p = 0.0
    for _ in tqdm(range(max_iter)):
        mid = (low + high) / 2.0
        win_prob = simulate_inning(mid)
        
        if abs(win_prob - target_prob) < tolerance:
            return mid
        if win_prob < target_prob:
            low = mid
        else:
            high = mid
        best_p = mid
    
    print(f"Warning: Did not converge to target probability within {max_iter} iterations.")
    return best_p

best_p = find_p_for_target_win_prob(tolerance=1e-6)
print(f"Optimal p for 20% win probability: {best_p:.6f}")