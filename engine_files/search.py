import chess
from dataclasses import dataclass 
from collections.abc import Callable

from engine_files.evaluation import Evaluator, MaterialEvaluator
from engine_files.move_ordering import order_moves, order_captures

INF = float("inf")

@dataclass(frozen=True, slots=True)
class SearchConfig: 
    depth: int = 3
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
            if board.turn == chess.WHITE: 
                return self._quiescence(board, alpha, beta)
            return -self._quiescence(board, -beta, -alpha)

        if board.turn == chess.WHITE: 
            max_best = -INF

            for move in order_moves(board):
                board.push(move)

                score = self._alpha_beta(
                    board, 
                    depth - 1, 
                    alpha, 
                    beta
                )

                board.pop() 

                max_best = max(max_best, score)
                alpha = max(alpha, max_best)

                if beta <= alpha: 
                    break 

            return max_best

        else: 
            min_best = INF

            for move in order_moves(board): 
                board.push(move)

                score = self._alpha_beta(
                    board, 
                    depth - 1, 
                    alpha, 
                    beta
                )

                board.pop() 

                min_best = min(min_best, score)
                beta = min(beta, min_best)

                if beta <= alpha: 
                    break

            return min_best

    def _quiescence(
            self, board: chess.Board, alpha: float = -INF, beta: float = INF
        ) -> float:
        self.nodes += 1 

        stand_pat = self._evaluate(board)
        if board.turn == chess.BLACK:
            stand_pat = -stand_pat

        if stand_pat >= beta: 
            return beta 

        if stand_pat > alpha: 
            alpha = stand_pat

        for move in order_captures(board):
            board.push(move)
            score = -self._quiescence(board, -beta, -alpha)
            board.pop()

            if score >= beta: 
                return beta 

            if score > alpha: 
                alpha = score 

        return alpha
    