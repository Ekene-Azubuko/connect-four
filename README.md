# Connect Four

A small Connect Four project focused on classic game AI ideas.

The repo includes:

- A terminal version where you play against a minimax AI
- A `pygame` desktop GUI for the same game
- Analysis scripts for testing minimax depth, pruning, and performance
- A Q-learning experiment for comparing learned play against minimax

## Project Layout

- [main.py](/Users/ekene/Documents/connect-four/main.py): terminal game against the minimax AI
- [gui.py](/Users/ekene/Documents/connect-four/gui.py): `pygame` desktop GUI
- [analysis.py](/Users/ekene/Documents/connect-four/analysis.py): analysis runs for depth/performance and pruning vs no pruning
- [q_compare.py](/Users/ekene/Documents/connect-four/q_compare.py): trains a Q-learning agent and compares it against minimax
- [ai.py](/Users/ekene/Documents/connect-four/ai.py): minimax + alpha-beta pruning
- [heuristic.py](/Users/ekene/Documents/connect-four/heuristic.py): board evaluation heuristic
- [board.py](/Users/ekene/Documents/connect-four/board.py): shared game rules and board helpers
- [q_learning.py](/Users/ekene/Documents/connect-four/q_learning.py): Q-learning training and action selection
- [opponents.py](/Users/ekene/Documents/connect-four/opponents.py): reusable opponent policies for experiments

## Getting Started

### 1. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

`pygame` is only needed for the GUI. The terminal game and most analysis code use the Python standard library.

### 3. Run the project

Terminal version:

```bash
python main.py
```

Desktop GUI:

```bash
python gui.py
```

In the GUI:

- Click a column to drop your piece
- Click `New Game` to reset
- Press `R` to reset from the keyboard

## How To Run Analysis

The main analysis entry point is:

```bash
python analysis.py
```

This currently runs two experiment groups:

1. Depth vs performance
2. Pruning vs no pruning

The output includes:

- Wins
- Draws
- Losses
- Average nodes searched per AI move
- Average time per AI move

### Tuning the analysis

Edit the configuration values near the top of [analysis.py](/Users/ekene/Documents/connect-four/analysis.py):

- `DEPTH_TESTS`
- `GAMES_PER_MATCHUP`
- `AI_POLICY`
- `AI_USE_PRUNING`
- `AI_PLAYS_AS`
- `OPPONENTS_FOR_DEPTH_ANALYSIS`
- `OPTIMAL_OPPONENT_DEPTH`
- `PRUNING_TEST_DEPTH`
- `PRUNING_TEST_GAMES`
- `PRUNING_TEST_OPPONENT`
- `PRUNING_TEST_OPPONENT_DEPTH`

## Q-Learning Comparison

To train the Q-learning agent and compare it against minimax:

```bash
python q_compare.py
```

This script:

- Trains a Q-learning agent against a random opponent
- Fine-tunes it against a greedy opponent
- Runs evaluation games in both play orders against minimax

You can tune the training and evaluation settings near the top of [q_compare.py](/Users/ekene/Documents/connect-four/q_compare.py).

## Notes

- The terminal game and GUI both share the same board logic and minimax AI. You can adjust AI_DEPTH to change difficulty (lower means easier and higher means more difficult)
- The minimax AI uses a heuristic evaluation from [heuristic.py](/Users/ekene/Documents/connect-four/heuristic.py) and supports alpha-beta pruning.
- Analysis and Q-learning scripts can take a while if you increase episode counts or evaluation games.
