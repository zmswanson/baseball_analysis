# MLB Questionnaire Analysis Scripts

This repository contains Python scripts developed to answer a set of quantitative and analytical questions related to Major League Baseball decision-making. The scripts focus on probability enumeration, playoff scenario analysis, and contract valuation under uncertainty.

The code is written to favor clarity and exact enumeration over Monte Carlo simulation.

---

## Overview of Scripts

### 1. `walk_off_enumeration.py`
This script computes the probability of a walk-off win in the bottom of the ninth inning given:
- Batter-specific probabilities for strikeouts, singles, and home runs
- Simplified baserunning rules (singles advance all runners two bases)
- A fixed batting order that cycles as needed

The script enumerates all possible plate-appearance sequences that can occur before the inning ends and computes the exact probability of scoring at least three runs. A binary search is used to determine the value of a specific batter parameter that yields a target walk-off probability.

---

### 2. `playoff_enumeration.py`
This script computes the probability that the Milwaukee Brewers face the San Diego Padres in the National League Divisional Series under a specified playoff structure.

Key features:
- Exact enumeration of remaining regular-season win–loss outcomes
- Simplified modeling assumptions to reduce the state space
- Explicit handling of division winners, playoff seeding, and tiebreakers
- Incorporation of Wild Card series win probabilities

The final output is the probability of a Brewers–Padres matchup in the Divisional Series.

---

### 3. `contracts.py`
This script evaluates the break-even value of the final two years of a guaranteed pitching contract relative to a year-to-year alternative.

The model accounts for:
- Probabilistic season-ending injuries
- Injury-related reductions in future WAR
- Conversion of WAR to dollar value using a market $/WAR assumption

The script produces:
- Numerical break-even salary values
- A visualization showing how the break-even salary depends on the assumed 
market value of WAR

The plot is saved as:
```
projected_guaranteed_salary_2032_2033.png
```

---

## Requirements

The scripts require Python 3.9 or newer and the following Python libraries:

- `numpy`
- `matplotlib`
- `tqdm`

You can install them using:

```bash
pip install -r requirements.txt
```
---

## Running the Scripts Locally

Each script can be run independently from the command line:

```bash
python walk_off_enumeration.py
python playoff_enumeration.py
python contracts.py
```

Running `contracts.py` will generate a PNG figure in the working directory.

Furthermore, on a Bash-enabled system, all scripts may executed from the command
line as:

```bash
./run_all.sh
```

---

## Running with Docker (Recommended)

A Docker image is provided to ensure a reproducible environment.

### Build the image
```bash
docker build -t mlb-questionnaire .
```

### Run all scripts
```bash
docker run --rm -v "$PWD/out:/out" mlb-questionnaire:latest
```

All logs and generated outputs will be written to the `out/` directory.

---

## Notes on Methodology

- All probability calculations use **exact enumeration**, not Monte Carlo simulation.
- Simplifying assumptions are documented in the accompanying written solutions.
- Injury events and game outcomes are assumed independent unless otherwise stated.
- The scripts prioritize transparency and interpretability over computational optimization.

---

## License

This code is provided for educational and analytical purposes.
