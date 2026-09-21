import chess
from dataclasses import dataclass 
from collections.abc import Callable

from engine_files.evaluation import Evaluator, MaterialEvaluator
from engine_files.move_ordering import order_moves

INF = float("inf")

@dataclass(frozen=True, slots=True)
class SearchConfig: 
    depth: int = 2 
    log_moves: bool = False 
    log_nodes: bool = False

class Searcher: 
    def __init__(
        self,
        evaluator: Evaluator,
        log: Callable[[str], None],
        config: SearchConfig = SearchConfig(),      
    ) -> None:
        self.config = config 
        self._log = log
        self.nodes: int = 0

        self._evaluate = evaluator.evaluate
        

    def find_best_move(self, board: chess.Board) -> chess.Move | None:
        self.nodes = 0
        best_move: chess.Move | None = None

        is_black_to_move = board.turn == chess.BLACK
        best_score = INF if is_black_to_move else -INF

        for move in order_moves(board): 
            board.push(move)
            move_score = self._alpha_beta(board, self.config.depth - 1)
            board.pop()

            if self.config.log_moves:
                self._log(f"{move} -> {move_score}")

            if is_black_to_move: 
                if move_score < best_score:
                    best_score = move_score 
                    best_move = move
            else: 
                if move_score > best_score:
                    best_score = move_score
                    best_move = move 

        if self.config.log_nodes: 
            self._log(f"Nodes searched: {self.nodes}")

        return best_move

    def _alpha_beta(
            self,
            board: chess.Board, 
            depth: int,
            alpha: float = -INF,
            beta: float = INF, 
        ) -> float:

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


# --- Backward compatibility wrapper for engine.py and benchmarking.py and tests ---# 
def find_best_move(board, depth=2, log_moves=False, log_nodes=False):
    return Searcher(
        evaluator=MaterialEvaluator(),
        log=print,
        config=SearchConfig(
            depth=depth,
            log_moves=log_moves,
            log_nodes=log_nodes,
        ),
    ).find_best_move(board)