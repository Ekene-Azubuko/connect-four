ROWS = 6
COLS = 7
EMPTY = 0
PLAYER_ONE = 1
PLAYER_TWO = 2
WINDOW_LENGTH = 4
CENTER_COL = COLS // 2


def create_board():
    return [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]


def copy_board(board):
    return [row[:] for row in board]


def is_valid_column(board, col):
    return 0 <= col < COLS and board[0][col] == EMPTY


def get_valid_moves(board):
    return [col for col in range(COLS) if is_valid_column(board, col)]


def get_next_open_row(board, col):
    for row in range(ROWS - 1, -1, -1):
        if board[row][col] == EMPTY:
            return row
    return None


def drop_piece(board, col, piece):
    row = get_next_open_row(board, col)
    if row is None:
        raise ValueError(f"Column {col} is full.")
    board[row][col] = piece
    return row


def is_full(board):
    return all(board[0][col] != EMPTY for col in range(COLS))


def winning_move(board, piece):
    for row in range(ROWS):
        for col in range(COLS - 3):
            if all(board[row][col + i] == piece for i in range(WINDOW_LENGTH)):
                return True

    for row in range(ROWS - 3):
        for col in range(COLS):
            if all(board[row + i][col] == piece for i in range(WINDOW_LENGTH)):
                return True

    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            if all(board[row + i][col + i] == piece for i in range(WINDOW_LENGTH)):
                return True

    for row in range(3, ROWS):
        for col in range(COLS - 3):
            if all(board[row - i][col + i] == piece for i in range(WINDOW_LENGTH)):
                return True

    return False


def get_terminal_status(board):
    if winning_move(board, PLAYER_ONE):
        return PLAYER_ONE
    if winning_move(board, PLAYER_TWO):
        return PLAYER_TWO
    if is_full(board):
        return 0
    return None
