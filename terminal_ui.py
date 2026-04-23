# terminal_ui.py

from board import COLS, EMPTY, PLAYER_ONE, PLAYER_TWO


SYMBOLS = {
    EMPTY: ".",
    PLAYER_ONE: "X",
    PLAYER_TWO: "O",
}


def print_header():
    print("Connect Four")
    print("Human = X | AI = O")
    print("Enter a column number from 0 to 6. Type q to quit.\n")


def print_board(board):
    print(" ".join(str(col) for col in range(COLS)))
    for row in board:
        print(" ".join(SYMBOLS[cell] for cell in row))
    print()


def get_human_move(board, is_valid_column):
    while True:
        raw = input("Your move: ").strip().lower()

        if raw == "q":
            raise KeyboardInterrupt

        if not raw.isdigit():
            print("Please enter a number from 0 to 6.")
            continue

        col = int(raw)
        if not is_valid_column(board, col):
            print("That column is invalid or full. Try again.")
            continue

        return col


def announce_result(status):
    if status == PLAYER_ONE:
        print("You win!")
    elif status == PLAYER_TWO:
        print("AI wins!")
    else:
        print("It is a draw.")
