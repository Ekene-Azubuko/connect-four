import random
import time

from board import (
    PLAYER_ONE,
    PLAYER_TWO,
    copy_board,
    drop_piece,
    get_terminal_status,
    get_valid_moves,
)


def get_opponent(piece):
    if piece == PLAYER_ONE:
        return PLAYER_TWO
    return PLAYER_ONE


def board_to_state(board):
    return tuple(cell for row in board for cell in row)


def ensure_state_in_q_table(q_table, state, valid_moves):
    if state not in q_table:
        q_table[state] = {}

    for move in valid_moves:
        if move not in q_table[state]:
            q_table[state][move] = 0.0


def choose_action_epsilon_greedy(q_table, board, epsilon):
    valid_moves = get_valid_moves(board)
    state = board_to_state(board)
    ensure_state_in_q_table(q_table, state, valid_moves)

    if random.random() < epsilon:
        return random.choice(valid_moves)

    q_values = q_table[state]
    max_q = max(q_values[move] for move in valid_moves)
    best_moves = [move for move in valid_moves if q_values[move] == max_q]
    return random.choice(best_moves)


def choose_action_greedy(q_table, board):
    valid_moves = get_valid_moves(board)
    state = board_to_state(board)
    ensure_state_in_q_table(q_table, state, valid_moves)

    q_values = q_table[state]
    max_q = max(q_values[move] for move in valid_moves)
    best_moves = [move for move in valid_moves if q_values[move] == max_q]
    return random.choice(best_moves)


def update_q_value(
    q_table, state, action, reward, next_state, next_valid_moves, alpha, gamma, done
):
    if state not in q_table:
        q_table[state] = {}
    if action not in q_table[state]:
        q_table[state][action] = 0.0

    current_q = q_table[state][action]

    if done:
        target = reward
    else:
        ensure_state_in_q_table(q_table, next_state, next_valid_moves)
        future_q = max(q_table[next_state][move] for move in next_valid_moves)
        target = reward + gamma * future_q

    q_table[state][action] = current_q + alpha * (target - current_q)


def choose_q_learning_move(q_table, board, piece):
    start = time.perf_counter()
    col = choose_action_greedy(q_table, board)
    elapsed = time.perf_counter() - start
    return col, None, 0, elapsed


def train_q_agent(
    q_table,
    create_board_fn,
    opponent_policy_fn,
    episodes=10000,
    q_piece=PLAYER_ONE,
    alpha=0.1,
    gamma=0.95,
    epsilon=0.2,
    epsilon_decay=0.9995,
    epsilon_min=0.01,
):
    """
    Trains the Q agent by letting it move, then letting the opponent respond,
    then updating Q based on the resulting state.
    """

    for episode in range(episodes):
        board = create_board_fn()
        done = False

        while not done:
            status = get_terminal_status(board)
            if status is not None:
                break

            # Q agent turn
            state = board_to_state(board)
            action = choose_action_epsilon_greedy(q_table, board, epsilon)

            q_board = copy_board(board)
            drop_piece(q_board, action, q_piece)

            status_after_q = get_terminal_status(q_board)

            # Immediate terminal after Q move
            if status_after_q == q_piece:
                next_state = board_to_state(q_board)
                update_q_value(
                    q_table,
                    state,
                    action,
                    reward=1.0,
                    next_state=next_state,
                    next_valid_moves=[],
                    alpha=alpha,
                    gamma=gamma,
                    done=True,
                )
                done = True
                break

            if status_after_q == 0:
                next_state = board_to_state(q_board)
                update_q_value(
                    q_table,
                    state,
                    action,
                    reward=0.0,
                    next_state=next_state,
                    next_valid_moves=[],
                    alpha=alpha,
                    gamma=gamma,
                    done=True,
                )
                done = True
                break

            # Opponent turn
            opponent_piece = get_opponent(q_piece)
            opp_col = opponent_policy_fn(q_board, opponent_piece)
            drop_piece(q_board, opp_col, opponent_piece)

            status_after_opp = get_terminal_status(q_board)

            if status_after_opp == opponent_piece:
                next_state = board_to_state(q_board)
                update_q_value(
                    q_table,
                    state,
                    action,
                    reward=-1.0,
                    next_state=next_state,
                    next_valid_moves=[],
                    alpha=alpha,
                    gamma=gamma,
                    done=True,
                )
                done = True
                break

            if status_after_opp == 0:
                next_state = board_to_state(q_board)
                update_q_value(
                    q_table,
                    state,
                    action,
                    reward=0.0,
                    next_state=next_state,
                    next_valid_moves=[],
                    alpha=alpha,
                    gamma=gamma,
                    done=True,
                )
                done = True
                break

            next_state = board_to_state(q_board)
            next_valid_moves = get_valid_moves(q_board)

            update_q_value(
                q_table,
                state,
                action,
                reward=0.0,
                next_state=next_state,
                next_valid_moves=next_valid_moves,
                alpha=alpha,
                gamma=gamma,
                done=False,
            )

            board = q_board

        epsilon = max(epsilon_min, epsilon * epsilon_decay)

    return q_table


# Unused persistence helpers kept commented for future reference.
# def save_q_table(q_table, filepath):
#     import pickle
#
#     with open(filepath, "wb") as f:
#         pickle.dump(q_table, f)
#
#
# def load_q_table(filepath):
#     import pickle
#
#     with open(filepath, "rb") as f:
#         return pickle.load(f)
