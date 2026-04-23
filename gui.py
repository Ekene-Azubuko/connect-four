import tkinter as tk
from tkinter import messagebox

from ai import choose_best_move
from board import (
    COLS,
    ROWS,
    EMPTY,
    PLAYER_ONE,
    PLAYER_TWO,
    create_board,
    drop_piece,
    get_terminal_status,
    is_valid_column,
)


AI_DEPTH = 5
CELL_SIZE = 90
PADDING = 10
BOARD_COLOR = "#1e4ed8"
EMPTY_COLOR = "#e5e7eb"
PLAYER_ONE_COLOR = "#ef4444"
PLAYER_TWO_COLOR = "#facc15"
TEXT_COLOR = "#111827"
BG_COLOR = "#f9fafb"


class ConnectFourGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Connect Four - Human vs Minimax")
        self.root.configure(bg=BG_COLOR)

        self.board = create_board()
        self.current_piece = PLAYER_ONE
        self.game_over = False

        self.status_var = tk.StringVar()
        self.status_var.set("Your turn (Red)")

        self.build_layout()
        self.draw_board()

    def build_layout(self):
        top_frame = tk.Frame(self.root, bg=BG_COLOR)
        top_frame.pack(pady=(10, 5))

        title = tk.Label(
            top_frame,
            text="Connect Four",
            font=("Arial", 20, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR,
        )
        title.pack()

        status_label = tk.Label(
            top_frame,
            textvariable=self.status_var,
            font=("Arial", 12),
            bg=BG_COLOR,
            fg=TEXT_COLOR,
        )
        status_label.pack(pady=(6, 0))

        button_frame = tk.Frame(self.root, bg=BG_COLOR)
        button_frame.pack(pady=(5, 5))

        self.column_buttons = []
        for col in range(COLS):
            button = tk.Button(
                button_frame,
                text=str(col),
                width=4,
                font=("Arial", 12, "bold"),
                command=lambda c=col: self.handle_human_move(c),
            )
            button.grid(row=0, column=col, padx=3)
            self.column_buttons.append(button)

        canvas_width = COLS * CELL_SIZE + PADDING * 2
        canvas_height = ROWS * CELL_SIZE + PADDING * 2

        self.canvas = tk.Canvas(
            self.root,
            width=canvas_width,
            height=canvas_height,
            bg=BG_COLOR,
            highlightthickness=0,
        )
        self.canvas.pack(padx=10, pady=10)

        bottom_frame = tk.Frame(self.root, bg=BG_COLOR)
        bottom_frame.pack(pady=(0, 12))

        reset_button = tk.Button(
            bottom_frame,
            text="New Game",
            font=("Arial", 11, "bold"),
            command=self.reset_game,
        )
        reset_button.pack()

    def draw_board(self):
        self.canvas.delete("all")

        x0 = PADDING
        y0 = PADDING
        x1 = PADDING + COLS * CELL_SIZE
        y1 = PADDING + ROWS * CELL_SIZE

        self.canvas.create_rectangle(
            x0, y0, x1, y1, fill=BOARD_COLOR, outline=BOARD_COLOR
        )

        for row in range(ROWS):
            for col in range(COLS):
                left = PADDING + col * CELL_SIZE + 8
                top = PADDING + row * CELL_SIZE + 8
                right = left + CELL_SIZE - 16
                bottom = top + CELL_SIZE - 16

                piece = self.board[row][col]
                color = EMPTY_COLOR
                if piece == PLAYER_ONE:
                    color = PLAYER_ONE_COLOR
                elif piece == PLAYER_TWO:
                    color = PLAYER_TWO_COLOR

                self.canvas.create_oval(
                    left, top, right, bottom, fill=color, outline=color
                )

    def handle_human_move(self, col):
        if self.game_over or self.current_piece != PLAYER_ONE:
            return

        if not is_valid_column(self.board, col):
            self.status_var.set(f"Column {col} is full. Choose another column.")
            return

        drop_piece(self.board, col, PLAYER_ONE)
        self.draw_board()

        if self.check_game_end():
            return

        self.current_piece = PLAYER_TWO
        self.status_var.set("AI is thinking...")
        self.set_buttons_state(tk.DISABLED)
        self.root.after(120, self.handle_ai_move)

    def handle_ai_move(self):
        if self.game_over:
            return

        col, score, nodes = choose_best_move(self.board, PLAYER_TWO, AI_DEPTH)
        drop_piece(self.board, col, PLAYER_TWO)
        self.draw_board()

        if self.check_game_end():
            return

        self.current_piece = PLAYER_ONE
        self.status_var.set(
            f"Your turn (Red) | AI played column {col} | eval {score} | nodes {nodes}"
        )
        self.set_buttons_state(tk.NORMAL)

    def check_game_end(self):
        status = get_terminal_status(self.board)
        if status is None:
            return False

        self.game_over = True
        self.set_buttons_state(tk.DISABLED)

        if status == PLAYER_ONE:
            self.status_var.set("You win!")
            messagebox.showinfo("Game Over", "You win!")
        elif status == PLAYER_TWO:
            self.status_var.set("AI wins!")
            messagebox.showinfo("Game Over", "AI wins!")
        else:
            self.status_var.set("Draw!")
            messagebox.showinfo("Game Over", "It is a draw.")

        return True

    def set_buttons_state(self, state):
        for col, button in enumerate(self.column_buttons):
            if state == tk.NORMAL and is_valid_column(self.board, col):
                button.config(state=tk.NORMAL)
            else:
                button.config(state=state)

    def reset_game(self):
        self.board = create_board()
        self.current_piece = PLAYER_ONE
        self.game_over = False
        self.status_var.set("Your turn (Red)")
        self.set_buttons_state(tk.NORMAL)
        self.draw_board()


def main():
    root = tk.Tk()
    app = ConnectFourGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
