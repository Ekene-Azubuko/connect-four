import os

# Hide the default pygame banner so startup output stays clean.
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame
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
FPS = 60
CELL_SIZE = 90
TOP_MARGIN = 150
BOTTOM_MARGIN = 110
SIDE_PADDING = 18
BOARD_PADDING = 10
WINDOW_WIDTH = COLS * CELL_SIZE + SIDE_PADDING * 2
WINDOW_HEIGHT = TOP_MARGIN + ROWS * CELL_SIZE + BOTTOM_MARGIN
BOARD_TOP = TOP_MARGIN
BOARD_LEFT = SIDE_PADDING
BOARD_WIDTH = COLS * CELL_SIZE
BOARD_HEIGHT = ROWS * CELL_SIZE

BOARD_COLOR = (30, 78, 216)
EMPTY_COLOR = (229, 231, 235)
PLAYER_ONE_COLOR = (239, 68, 68)
PLAYER_TWO_COLOR = (250, 204, 21)
TEXT_COLOR = (17, 24, 39)
SUBTLE_TEXT_COLOR = (75, 85, 99)
BG_COLOR = (249, 250, 251)
PANEL_COLOR = (255, 255, 255)
BORDER_COLOR = (209, 213, 219)
BUTTON_COLOR = (17, 24, 39)
BUTTON_TEXT_COLOR = (249, 250, 251)
BUTTON_HOVER_COLOR = (55, 65, 81)
PREVIEW_COLOR = (147, 197, 253)

TITLE_TEXT = "Connect Four"
SUBTITLE_TEXT = "Human = Red  |  AI = Yellow"
CONTROLS_TEXT = "Click a column to drop a piece."
RESET_TEXT = "New Game"
AI_MOVE_DELAY_MS = 250


class ConnectFourGUI:
    """Render and control the pygame version of the game."""

    def __init__(self):
        """Initialize the window, fonts, and game state."""
        pygame.init()
        pygame.display.set_caption("Connect Four - Human vs Minimax")

        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.title_font = pygame.font.SysFont("arial", 28, bold=True)
        self.status_font = pygame.font.SysFont("arial", 20, bold=True)
        self.body_font = pygame.font.SysFont("arial", 16)
        self.small_font = pygame.font.SysFont("arial", 14)

        self.reset_button_rect = pygame.Rect(
            WINDOW_WIDTH // 2 - 80, WINDOW_HEIGHT - 62, 160, 42
        )

        self.running = True
        self.ai_move_due_at = None
        self.reset_game()

    def reset_game(self):
        """Reset the board and status for a new game."""
        self.board = create_board()
        self.current_piece = PLAYER_ONE
        self.game_over = False
        self.status_text = "Your turn (Red)"
        self.ai_move_due_at = None
        self.last_ai_summary = None

    def schedule_ai_turn(self):
        """Queue the AI move after a short delay."""
        # Delay the move slightly so the turn handoff feels visible.
        self.current_piece = PLAYER_TWO
        self.status_text = "AI is thinking..."
        self.ai_move_due_at = pygame.time.get_ticks() + AI_MOVE_DELAY_MS

    def handle_human_move(self, col):
        """Apply a human move if the selected column is valid."""
        if self.game_over or self.current_piece != PLAYER_ONE:
            return

        if not is_valid_column(self.board, col):
            self.status_text = f"Column {col} is full. Choose another column."
            return

        drop_piece(self.board, col, PLAYER_ONE)
        if self.check_game_end():
            return

        self.schedule_ai_turn()

    def handle_ai_move(self):
        """Apply the AI move when its turn arrives."""
        if self.game_over or self.current_piece != PLAYER_TWO:
            return

        self.ai_move_due_at = None
        col, score, nodes = choose_best_move(self.board, PLAYER_TWO, AI_DEPTH)
        drop_piece(self.board, col, PLAYER_TWO)
        self.last_ai_summary = (col, score, nodes)

        if self.check_game_end():
            return

        self.current_piece = PLAYER_ONE
        self.status_text = f"Your turn (Red) | AI played column {col}"

    def check_game_end(self):
        """Update the UI state when the game reaches a terminal board."""
        status = get_terminal_status(self.board)
        if status is None:
            return False

        self.game_over = True
        self.ai_move_due_at = None

        if status == PLAYER_ONE:
            self.status_text = "You win!"
        elif status == PLAYER_TWO:
            self.status_text = "AI wins!"
        else:
            self.status_text = "It is a draw."

        return True

    def column_from_mouse(self, position):
        """Translate a mouse position into a board column."""
        mouse_x, mouse_y = position
        if not (
            BOARD_LEFT <= mouse_x < BOARD_LEFT + BOARD_WIDTH
            and BOARD_TOP <= mouse_y < BOARD_TOP + BOARD_HEIGHT
        ):
            return None

        return (mouse_x - BOARD_LEFT) // CELL_SIZE

    def handle_click(self, position):
        """Handle clicks on the board area or reset button."""
        if self.reset_button_rect.collidepoint(position):
            self.reset_game()
            return

        col = self.column_from_mouse(position)
        if col is not None:
            self.handle_human_move(col)

    def draw_text(self, text, font, color, position, center=False):
        """Render a text surface onto the window."""
        surface = font.render(text, True, color)
        rect = surface.get_rect()
        if center:
            rect.center = position
        else:
            rect.topleft = position
        self.screen.blit(surface, rect)

    def draw_header(self):
        """Draw the title and status panel."""
        panel_rect = pygame.Rect(12, 12, WINDOW_WIDTH - 24, 108)
        pygame.draw.rect(self.screen, PANEL_COLOR, panel_rect, border_radius=18)
        pygame.draw.rect(
            self.screen, BORDER_COLOR, panel_rect, width=1, border_radius=18
        )

        self.draw_text(TITLE_TEXT, self.title_font, TEXT_COLOR, (28, 24))
        self.draw_text(SUBTITLE_TEXT, self.body_font, SUBTLE_TEXT_COLOR, (30, 58))
        self.draw_text(self.status_text, self.status_font, TEXT_COLOR, (28, 84))

    def draw_board(self):
        """Draw the board grid, pieces, and hover preview."""
        board_rect = pygame.Rect(BOARD_LEFT, BOARD_TOP, BOARD_WIDTH, BOARD_HEIGHT)
        pygame.draw.rect(self.screen, BOARD_COLOR, board_rect, border_radius=18)

        for row in range(ROWS):
            for col in range(COLS):
                cell_rect = pygame.Rect(
                    BOARD_LEFT + col * CELL_SIZE,
                    BOARD_TOP + row * CELL_SIZE,
                    CELL_SIZE,
                    CELL_SIZE,
                )
                circle_center = cell_rect.center
                radius = CELL_SIZE // 2 - BOARD_PADDING

                piece = self.board[row][col]
                color = EMPTY_COLOR
                if piece == PLAYER_ONE:
                    color = PLAYER_ONE_COLOR
                elif piece == PLAYER_TWO:
                    color = PLAYER_TWO_COLOR

                pygame.draw.circle(self.screen, color, circle_center, radius)

        if not self.game_over and self.current_piece == PLAYER_ONE:
            col = self.column_from_mouse(pygame.mouse.get_pos())
            if col is not None and is_valid_column(self.board, col):
                # Show a ghost piece over the hovered playable column.
                preview_center = (
                    BOARD_LEFT + col * CELL_SIZE + CELL_SIZE // 2,
                    BOARD_TOP - 28,
                )
                pygame.draw.circle(
                    self.screen,
                    PREVIEW_COLOR,
                    preview_center,
                    CELL_SIZE // 2 - 20,
                )

        for col in range(COLS):
            number_x = BOARD_LEFT + col * CELL_SIZE + CELL_SIZE // 2
            self.draw_text(
                str(col),
                self.small_font,
                SUBTLE_TEXT_COLOR,
                (number_x, BOARD_TOP - 8),
                center=True,
            )

    def draw_footer(self):
        """Draw the controls hint and reset button."""
        self.draw_text(
            CONTROLS_TEXT,
            self.body_font,
            SUBTLE_TEXT_COLOR,
            (WINDOW_WIDTH // 2, WINDOW_HEIGHT - 92),
            center=True,
        )

        button_color = BUTTON_COLOR
        if self.reset_button_rect.collidepoint(pygame.mouse.get_pos()):
            button_color = BUTTON_HOVER_COLOR

        pygame.draw.rect(
            self.screen, button_color, self.reset_button_rect, border_radius=14
        )
        self.draw_text(
            RESET_TEXT,
            self.body_font,
            BUTTON_TEXT_COLOR,
            self.reset_button_rect.center,
            center=True,
        )

    def draw(self):
        """Render one complete frame of the interface."""
        self.screen.fill(BG_COLOR)
        self.draw_header()
        self.draw_board()
        self.draw_footer()
        pygame.display.flip()

    def run(self):
        """Run the main pygame event loop."""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.reset_game()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)

            if (
                not self.game_over
                and self.current_piece == PLAYER_TWO
                and self.ai_move_due_at is not None
                and pygame.time.get_ticks() >= self.ai_move_due_at
            ):
                self.handle_ai_move()

            self.draw()
            self.clock.tick(FPS)

        pygame.quit()


def main():
    """Start the pygame version of Connect Four."""
    if pygame is None:
        print("pygame is not installed. Run: python -m pip install pygame")
        return 1

    app = ConnectFourGUI()
    app.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
