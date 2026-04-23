# ai.py

from math import inf

from board import (
    CENTER_COL,
    PLAYER_ONE,
    PLAYER_TWO,
    copy_board,
    drop_piece,
    get_terminal_status,
    get_valid_moves,
)
from heuristic import score_position


NODES_EVALUATED = 0


def get_opponent(piece):
    """Return the opposing player's piece value."""
    if piece == PLAYER_ONE:
        return PLAYER_TWO
    return PLAYER_ONE


def order_moves(valid_moves):
    """Sort moves so the search examines stronger columns first."""
    # Searching the center first usually improves play and pruning.
    return sorted(valid_moves, key=lambda col: abs(col - CENTER_COL))


def choose_best_move(board, piece, depth, use_pruning=True):
    """Choose the strongest move available from a board state."""
    global NODES_EVALUATED
    NODES_EVALUATED = 0
    col, score = minimax(board, piece, depth, -inf, inf, True, use_pruning)
    return col, int(score), NODES_EVALUATED


def minimax(board, piece, depth, alpha, beta, maximizing_player, use_pruning=True):
    """Search the game tree with minimax and optional alpha-beta pruning."""
    global NODES_EVALUATED
    NODES_EVALUATED += 1

    terminal = get_terminal_status(board)
    valid_moves = get_valid_moves(board)

    # Terminal outcomes should dominate any heuristic estimate.
    if terminal is not None:
        if terminal == piece:
            return None, 1000000000
        if terminal == get_opponent(piece):
            return None, -1000000000
        return None, 0

    if depth == 0:
        return None, score_position(board, piece)

    ordered_moves = order_moves(valid_moves)

    if maximizing_player:
        best_score = -inf
        best_col = ordered_moves[0]

        for col in ordered_moves:
            temp_board = copy_board(board)
            drop_piece(temp_board, col, piece)
            _, child_score = minimax(
                temp_board, piece, depth - 1, alpha, beta, False, use_pruning
            )

            if child_score > best_score:
                best_score = child_score
                best_col = col

            alpha = max(alpha, best_score)
            if use_pruning and alpha >= beta:
                break

        return best_col, best_score

    best_score = inf
    best_col = ordered_moves[0]
    opponent = get_opponent(piece)

    for col in ordered_moves:
        temp_board = copy_board(board)
        drop_piece(temp_board, col, opponent)
        _, child_score = minimax(
            temp_board, piece, depth - 1, alpha, beta, True, use_pruning
        )

        if child_score < best_score:
            best_score = child_score
            best_col = col

        beta = min(beta, best_score)
        if use_pruning and alpha >= beta:
            break

    return best_col, best_score
