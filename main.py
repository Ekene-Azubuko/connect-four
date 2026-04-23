# main.py
from ai import choose_best_move
from board import (
    PLAYER_ONE,
    PLAYER_TWO,
    create_board,
    drop_piece,
    get_terminal_status,
    is_valid_column,
)
from terminal_ui import announce_result, get_human_move, print_board, print_header


AI_DEPTH = 5


def run_game():
    """Run the terminal Connect Four game loop."""
    board = create_board()
    current_piece = PLAYER_ONE

    print_header()

    while True:
        print_board(board)
        status = get_terminal_status(board)

        if status is not None:
            announce_result(status)
            break

        if current_piece == PLAYER_ONE:
            col = get_human_move(board, is_valid_column)
            drop_piece(board, col, PLAYER_ONE)
        else:
            print("AI is thinking...")
            col, score, nodes = choose_best_move(board, PLAYER_TWO, AI_DEPTH)
            drop_piece(board, col, PLAYER_TWO)
            print(
                f"AI chooses column {col} | evaluation = {score} | nodes explored = {nodes}"
            )

        if current_piece == PLAYER_ONE:
            current_piece = PLAYER_TWO
        else:
            current_piece = PLAYER_ONE


def main():
    """Start the terminal game and handle early exit."""
    try:
        run_game()
    except KeyboardInterrupt:
        print("\nGame ended.")


if __name__ == "__main__":
    main()
