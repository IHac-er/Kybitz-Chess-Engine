import chess

from engine_files.evaluation import Evaluator, MaterialEvalutor
from engine_files.move_ordering import order_moves

INF = float("inf")

class Searcher: 
    def __init__(self, depth=2, log_moves=False, log_nodes=False, evaluator: Evaluator | None = None):
        self.depth = depth
        self.log_moves = log_moves
        self.log_nodes = log_nodes
        self.evaluator = (
            evaluator if evaluator is not None else MaterialEvalutor()
        )
        self._evaluate = self.evaluator.evaluate
        self.nodes = 0

    def find_best_move(self, board):
        self.nodes = 0
        best_move = None
        best_score = INF if board.turn == chess.BLACK else -INF

        is_black_to_move = board.turn == chess.BLACK

        for move in order_moves(board): 
            board.push(move)
            move_score = self._alpha_beta(board, self.depth - 1)
            board.pop()

            if self.log_moves:
                print(f"{move} -> {move_score}")

            if is_black_to_move: 
                if move_score < best_score:
                    best_score = move_score 
                    best_move = move
            else: 
                if move_score > best_score:
                    best_score = move_score
                    best_move = move 

        if self.log_nodes: 
            print(f"Nodes searched: {self.nodes}")

        return best_move

    def _alpha_beta(
            self,
            board, 
            depth,
            alpha=-INF,
            beta=INF, 
        ):

        self.nodes += 1 

        if depth == 0 or board.is_game_over(): 
            return self._evaluate(board)

        if board.turn == chess.WHITE: 
            maximum_score_seen = -INF

            for move in order_moves(board):
                board.push(move)

                current_move_score = self._alpha_beta(
                    board, 
                    depth - 1, 
                    alpha, 
                    beta
                )

                board.pop() 

                # if current_move_score > maximum_score_seen:
                #     maximum_score_seen = current_move_score

                #     if maximum_score_seen > alpha: 
                #         alpha = maximum_score_seen

                maximum_score_seen = max(maximum_score_seen, current_move_score)
                alpha = max(alpha, maximum_score_seen)

                if beta <= alpha: 
                    break 

            return maximum_score_seen

        else: 
            minimum_score_seen = INF

            for move in order_moves(board): 
                board.push(move)

                current_move_score = self._alpha_beta(
                    board, 
                    depth - 1, 
                    alpha, 
                    beta
                )

                board.pop() 

                # if current_move_score < minimum_score_seen:
                #     minimum_score_seen = current_move_score

                #     if minimum_score_seen < beta: 
                #         beta = minimum_score_seen
                minimum_score_seen = min(minimum_score_seen, current_move_score)
                beta = min(beta, minimum_score_seen)

                if beta <= alpha: 
                    break

            return minimum_score_seen


# --- Backward compatibility wrapper for engine.py and benchmarking.py ---# 
def find_best_move(board, depth=2, log_moves=False, log_nodes=False):
    return Searcher(depth, log_moves, log_nodes).find_best_move(board)