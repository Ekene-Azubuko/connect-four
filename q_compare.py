import random
from statistics import mean

from ai import choose_best_move
from board import PLAYER_ONE, PLAYER_TWO, create_board, drop_piece, get_terminal_status
from heuristic import score_position
from q_learning import train_q_agent, choose_q_learning_move


SEED = 42
random.seed(SEED)

# Training settings
TRAIN_EPISODES = 20000
FINE_TUNE_EPISODES = 5000
Q_ALPHA = 0.1
Q_GAMMA = 0.95
Q_EPSILON = 0.2
Q_EPSILON_DECAY = 0.9995
Q_EPSILON_MIN = 0.01

# Comparison settings
EVAL_GAMES = 30
MINIMAX_DEPTH = 4
MINIMAX_USE_PRUNING = True


def random_policy(board, piece):
    """Pick any legal move at random."""
    from board import get_valid_moves

    return random.choice(get_valid_moves(board))


def greedy_policy(board, piece):
    """Pick the move with the best immediate heuristic score."""
    from board import get_valid_moves, copy_board

    valid_moves = get_valid_moves(board)
    best_col = valid_moves[0]
    best_score = float("-inf")

    for col in valid_moves:
        temp_board = copy_board(board)
        drop_piece(temp_board, col, piece)
        score = score_position(temp_board, piece)
        if score > best_score:
            best_score = score
            best_col = col

    return best_col


def minimax_policy_wrapped(q_table, board, piece):
    """Call minimax with timing information for comparisons."""
    import time

    start = time.perf_counter()
    col, score, nodes = choose_best_move(
        board,
        piece,
        MINIMAX_DEPTH,
        use_pruning=MINIMAX_USE_PRUNING,
    )
    elapsed = time.perf_counter() - start
    return col, score, nodes, elapsed


def q_policy_wrapped(q_table, board, piece):
    """Call the Q-learning policy with the shared matchup interface."""
    return choose_q_learning_move(q_table, board, piece)


def play_game(q_table, player_one_policy, player_two_policy):
    """Play one evaluation game between two policies."""
    board = create_board()
    current_piece = PLAYER_ONE

    p1_times = []
    p2_times = []

    while True:
        status = get_terminal_status(board)
        if status is not None:
            return {
                "winner": status,
                "p1_avg_time": mean(p1_times) if p1_times else 0.0,
                "p2_avg_time": mean(p2_times) if p2_times else 0.0,
            }

        if current_piece == PLAYER_ONE:
            col, _, _, elapsed = player_one_policy(q_table, board, PLAYER_ONE)
            p1_times.append(elapsed)
            drop_piece(board, col, PLAYER_ONE)
        else:
            col, _, _, elapsed = player_two_policy(q_table, board, PLAYER_TWO)
            p2_times.append(elapsed)
            drop_piece(board, col, PLAYER_TWO)

        current_piece = PLAYER_TWO if current_piece == PLAYER_ONE else PLAYER_ONE


def summarize_results(results):
    """Aggregate win counts and average move times."""
    p1_wins = sum(1 for r in results if r["winner"] == PLAYER_ONE)
    p2_wins = sum(1 for r in results if r["winner"] == PLAYER_TWO)
    draws = sum(1 for r in results if r["winner"] == 0)

    return {
        "p1_wins": p1_wins,
        "p2_wins": p2_wins,
        "draws": draws,
        "p1_avg_time": mean(r["p1_avg_time"] for r in results),
        "p2_avg_time": mean(r["p2_avg_time"] for r in results),
    }


def print_block(title, stats, p1_label, p2_label):
    """Print a summary block for one policy matchup."""
    print("=" * 60)
    print(title)
    print(
        f"{p1_label} Wins: {stats['p1_wins']}  Draws: {stats['draws']}  {p2_label} Wins: {stats['p2_wins']}"
    )
    print(f"{p1_label} Avg move time: {stats['p1_avg_time']:.4f}s")
    print(f"{p2_label} Avg move time: {stats['p2_avg_time']:.4f}s")
    print("=" * 60)


def run_matchup(q_table, title, p1_policy, p2_policy, p1_label, p2_label, games):
    """Run a full set of games for one matchup configuration."""
    results = []
    for _ in range(games):
        results.append(play_game(q_table, p1_policy, p2_policy))

    stats = summarize_results(results)
    print_block(title, stats, p1_label, p2_label)


def train_q_agent_pipeline():
    """Train and fine-tune the Q-learning agent."""
    q_table = {}

    print("\nTraining Q-learning agent against random opponent...")
    train_q_agent(
        q_table=q_table,
        create_board_fn=create_board,
        opponent_policy_fn=random_policy,
        episodes=TRAIN_EPISODES,
        q_piece=PLAYER_ONE,
        alpha=Q_ALPHA,
        gamma=Q_GAMMA,
        epsilon=Q_EPSILON,
        epsilon_decay=Q_EPSILON_DECAY,
        epsilon_min=Q_EPSILON_MIN,
    )

    print("\nFine-tuning Q-learning agent against greedy opponent...")
    train_q_agent(
        q_table=q_table,
        create_board_fn=create_board,
        opponent_policy_fn=greedy_policy,
        episodes=FINE_TUNE_EPISODES,
        q_piece=PLAYER_ONE,
        alpha=Q_ALPHA,
        gamma=Q_GAMMA,
        epsilon=0.1,
        epsilon_decay=0.9995,
        epsilon_min=0.01,
    )

    return q_table


def main():
    """Train the Q agent and compare it against minimax."""
    q_table = train_q_agent_pipeline()

    print("\n=== MINIMAX VS Q-LEARNING ===\n")

    run_matchup(
        q_table=q_table,
        title=f"Minimax(depth={MINIMAX_DEPTH}) vs Q-learning over {EVAL_GAMES} games",
        p1_policy=minimax_policy_wrapped,
        p2_policy=q_policy_wrapped,
        p1_label="Minimax",
        p2_label="Q-learning",
        games=EVAL_GAMES,
    )

    run_matchup(
        q_table=q_table,
        title=f"Q-learning vs Minimax(depth={MINIMAX_DEPTH}) over {EVAL_GAMES} games",
        p1_policy=q_policy_wrapped,
        p2_policy=minimax_policy_wrapped,
        p1_label="Q-learning",
        p2_label="Minimax",
        games=EVAL_GAMES,
    )


if __name__ == "__main__":
    main()
