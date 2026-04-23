# heuristic.py

from board import ROWS, COLS, EMPTY, PLAYER_ONE, PLAYER_TWO, WINDOW_LENGTH, CENTER_COL


def get_opponent(piece):
    if piece == PLAYER_ONE:
        return PLAYER_TWO
    return PLAYER_ONE


def evaluate_window(window, piece):
    opponent = get_opponent(piece)
    piece_count = window.count(piece)
    opp_count = window.count(opponent)
    empty_count = window.count(EMPTY)

    if piece_count > 0 and opp_count > 0:
        return 0

    score = 0

    if piece_count == 4:
        score += 100000
    elif piece_count == 3 and empty_count == 1:
        score += 100
    elif piece_count == 2 and empty_count == 2:
        score += 10

    if opp_count == 4:
        score -= 100000
    elif opp_count == 3 and empty_count == 1:
        score -= 120
    elif opp_count == 2 and empty_count == 2:
        score -= 12

    return score


def score_position(board, piece):
    score = 0

    center_array = [board[row][CENTER_COL] for row in range(ROWS)]
    center_count = center_array.count(piece)
    score += center_count * 6

    for row in range(ROWS):
        row_array = board[row]
        for col in range(COLS - 3):
            window = row_array[col : col + WINDOW_LENGTH]
            score += evaluate_window(window, piece)

    for col in range(COLS):
        col_array = [board[row][col] for row in range(ROWS)]
        for row in range(ROWS - 3):
            window = col_array[row : row + WINDOW_LENGTH]
            score += evaluate_window(window, piece)

    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            window = [board[row + i][col + i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)

    for row in range(3, ROWS):
        for col in range(COLS - 3):
            window = [board[row - i][col + i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)

    return score
