# analysis.py
import random
from statistics import mean

from board import PLAYER_ONE, PLAYER_TWO, create_board, drop_piece, get_terminal_status
from opponents import get_move_from_policy


SEED = 42
random.seed(SEED)

# Analysis 1: Depth vs performance
DEPTH_TESTS = [1, 2, 3, 4, 5]
GAMES_PER_MATCHUP = 30
AI_POLICY = "minimax"
AI_USE_PRUNING = True
AI_PLAYS_AS = PLAYER_ONE
OPPONENTS_FOR_DEPTH_ANALYSIS = ["random", "greedy"]
OPTIMAL_OPPONENT_DEPTH = 5

# Analysis 2: Pruning vs no pruning
PRUNING_TEST_DEPTH = 4
PRUNING_TEST_GAMES = 30
PRUNING_TEST_OPPONENT = "greedy"
PRUNING_TEST_OPPONENT_DEPTH = 4


def switch_player(piece):
    """Swap the active piece to the other player."""
    if piece == PLAYER_ONE:
        return PLAYER_TWO
    return PLAYER_ONE


def play_single_game(
    ai_depth,
    opponent_policy,
    ai_policy="minimax",
    ai_use_pruning=True,
    opponent_depth=5,
    opponent_use_pruning=True,
    ai_piece=PLAYER_ONE,
):
    """Play one analysis game and record the AI's performance stats."""
    board = create_board()
    current_piece = PLAYER_ONE

    ai_move_times = []
    ai_node_counts = []

    while True:
        status = get_terminal_status(board)
        if status is not None:
            return {
                "winner": status,
                "ai_avg_move_time": mean(ai_move_times) if ai_move_times else 0.0,
                "ai_avg_nodes": mean(ai_node_counts) if ai_node_counts else 0.0,
            }

        if current_piece == ai_piece:
            col, score, nodes, elapsed = get_move_from_policy(
                board,
                ai_piece,
                ai_policy,
                depth=ai_depth,
                use_pruning=ai_use_pruning,
                optimal_depth=opponent_depth,
            )
            # Only track timing and node counts for the AI under test.
            ai_move_times.append(elapsed)
            ai_node_counts.append(nodes)
            drop_piece(board, col, ai_piece)
        else:
            opponent_piece = switch_player(ai_piece)
            col, score, nodes, elapsed = get_move_from_policy(
                board,
                opponent_piece,
                opponent_policy,
                depth=opponent_depth,
                use_pruning=opponent_use_pruning,
                optimal_depth=opponent_depth,
            )
            drop_piece(board, col, opponent_piece)

        current_piece = switch_player(current_piece)


def summarize_results(results, ai_piece):
    """Aggregate win rate, timing, and search cost across games."""
    ai_wins = sum(1 for r in results if r["winner"] == ai_piece)
    opponent_piece = switch_player(ai_piece)
    losses = sum(1 for r in results if r["winner"] == opponent_piece)
    draws = sum(1 for r in results if r["winner"] == 0)

    return {
        "games": len(results),
        "ai_wins": ai_wins,
        "losses": losses,
        "draws": draws,
        "avg_ai_move_time": mean(r["ai_avg_move_time"] for r in results),
        "avg_ai_nodes": mean(r["ai_avg_nodes"] for r in results),
    }


def run_depth_vs_performance():
    """Compare minimax depth against outcome quality and cost."""
    print("\n=== DEPTH VS PERFORMANCE ===\n")

    for opponent in OPPONENTS_FOR_DEPTH_ANALYSIS:
        print(f"\nOpponent = {opponent}")

        for depth in DEPTH_TESTS:
            results = []

            for _ in range(GAMES_PER_MATCHUP):
                result = play_single_game(
                    ai_depth=depth,
                    opponent_policy=opponent,
                    ai_policy=AI_POLICY,
                    ai_use_pruning=AI_USE_PRUNING,
                    opponent_depth=OPTIMAL_OPPONENT_DEPTH,
                    opponent_use_pruning=True,
                    ai_piece=AI_PLAYS_AS,
                )
                results.append(result)

            stats = summarize_results(results, AI_PLAYS_AS)

            title = f"Depth={depth} over {stats['games']} games"
            print_block(title, stats)


def run_pruning_vs_no_pruning():
    """Compare plain minimax against alpha-beta pruning."""
    print("\n=== PRUNING VS NO PRUNING ===\n")

    for use_pruning in [False, True]:
        label = "alpha-beta pruning" if use_pruning else "plain minimax"

        results = []

        for _ in range(PRUNING_TEST_GAMES):
            result = play_single_game(
                ai_depth=PRUNING_TEST_DEPTH,
                opponent_policy=PRUNING_TEST_OPPONENT,
                ai_policy="minimax",
                ai_use_pruning=use_pruning,
                opponent_depth=PRUNING_TEST_OPPONENT_DEPTH,
                opponent_use_pruning=True,
                ai_piece=AI_PLAYS_AS,
            )
            results.append(result)

        stats = summarize_results(results, AI_PLAYS_AS)

        title = f"{label} | Depth={PRUNING_TEST_DEPTH} over {stats['games']} games"
        print_block(title, stats)


def print_block(title, stats):
    """Print a formatted summary block for one analysis result."""
    lines = [
        title,
        f"Wins: {stats['ai_wins']}  Draws: {stats['draws']}  Losses: {stats['losses']}",
        f"Avg nodes per AI move: {round(stats['avg_ai_nodes'], 1)}",
        f"Avg time per AI move: {round(stats['avg_ai_move_time'], 4)}s",
    ]
    # Size the frame to the widest output line.
    width = max(len(line) for line in lines)
    top_bottom = "+" + "=" * (width + 2) + "+"
    divider = "+" + "-" * (width + 2) + "+"

    print(top_bottom)
    print(f"| {title.ljust(width)} |")
    print(divider)
    for line in lines[1:]:
        print(f"| {line.ljust(width)} |")
    print(top_bottom)


def main():
    """Run all configured analysis experiments."""
    run_depth_vs_performance()
    run_pruning_vs_no_pruning()


if __name__ == "__main__":
    main()
