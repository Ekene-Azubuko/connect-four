# opponents.py
import random
import time

from ai import choose_best_move
from board import get_valid_moves
from heuristic import score_position


def choose_random_move(board, piece):
    """Pick any legal move at random."""
    valid_moves = get_valid_moves(board)
    col = random.choice(valid_moves)
    return col, None, 0, 0.0


def choose_greedy_move(board, piece):
    """Pick the move with the best immediate heuristic score."""
    start = time.perf_counter()
    valid_moves = get_valid_moves(board)
    best_col = valid_moves[0]
    best_score = float("-inf")

    for col in valid_moves:
        from board import copy_board, drop_piece

        temp_board = copy_board(board)
        drop_piece(temp_board, col, piece)
        score = score_position(temp_board, piece)
        if score > best_score:
            best_score = score
            best_col = col

    elapsed = time.perf_counter() - start
    return best_col, int(best_score), 0, elapsed


def choose_minimax_move(board, piece, depth, use_pruning=True):
    """Choose a move with the minimax search policy."""
    start = time.perf_counter()
    col, score, nodes = choose_best_move(board, piece, depth, use_pruning=use_pruning)
    elapsed = time.perf_counter() - start
    return col, score, nodes, elapsed


def choose_optimal_move(board, piece, depth=7, use_pruning=True):
    """Choose a stronger minimax move using a deeper search."""
    return choose_minimax_move(board, piece, depth, use_pruning=use_pruning)


def get_move_from_policy(
    board, piece, policy_name, depth=5, use_pruning=True, optimal_depth=7
):
    """Dispatch to one of the configured opponent policies."""
    policy = policy_name.lower()

    if policy == "random":
        return choose_random_move(board, piece)

    if policy == "greedy":
        return choose_greedy_move(board, piece)

    if policy == "minimax":
        return choose_minimax_move(board, piece, depth, use_pruning=use_pruning)

    if policy == "optimal":
        return choose_optimal_move(
            board, piece, depth=optimal_depth, use_pruning=use_pruning
        )

    raise ValueError(f"Unknown policy: {policy_name}")
