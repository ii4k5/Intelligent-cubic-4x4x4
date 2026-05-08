MAX_DEPTH = 3
SCORE_WIN = 100000
SCORE_LOSS = -100000

def evaluate_H1(board):
    """Heuristic بسيطة: الفوز فقط"""
    if board.check_win(board.board, -1):   # AI
        return SCORE_WIN
    if board.check_win(board.board, 1):    # HUMAN
        return SCORE_LOSS
    return 0


def minimax(board, depth, is_maximizing, alpha, beta, heuristic_func):
    """MiniMax + Alpha-Beta Pruning"""

    # 1. حالات النهاية
    if board.check_win(board.board, -1):   # AI wins
        return SCORE_WIN
    if board.check_win(board.board, 1):    # Human wins
        return SCORE_LOSS
    if depth == 0 or not board.get_available_moves():
        return heuristic_func(board)

    # 2. اللاعب maximizing → AI = -1
    if is_maximizing:
        max_eval = -1_000_000

        for (z, y, x) in board.get_available_moves():
            board.make_move(z, y, x, -1)

            eval_value = minimax(
                board,
                depth - 1,
                False,
                alpha,
                beta,
                heuristic_func
            )

            board.undo_move(z, y, x)

            max_eval = max(max_eval, eval_value)
            alpha = max(alpha, max_eval)

            if beta <= alpha:
                break

        return max_eval

    # 3. اللاعب minimizing → HUMAN = +1
    else:
        min_eval = 1_000_000

        for (z, y, x) in board.get_available_moves():
            board.make_move(z, y, x, 1)

            eval_value = minimax(
                board,
                depth - 1,
                True,
                alpha,
                beta,
                heuristic_func
            )

            board.undo_move(z, y, x)

            min_eval = min(min_eval, eval_value)
            beta = min(beta, min_eval)

            if beta <= alpha:
                break

        return min_eval


def find_best_move(board):
    """أفضل حركة للـ AI"""

    best_score = -1_000_000
    best_move = None

    heuristic = evaluate_H1  # يمكنك تغييره إلى H2 لاحقاً

    for (z, y, x) in board.get_available_moves():
        board.make_move(z, y, x, -1)

        move_score = minimax(board, MAX_DEPTH, False, -1_000_000, 1_000_000, heuristic)

        board.undo_move(z, y, x)

        if move_score > best_score:
            best_score = move_score
            best_move = (z, y, x)

    return best_move
