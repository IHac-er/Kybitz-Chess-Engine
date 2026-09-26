import chess
from dataclasses import dataclass 
from collections.abc import Callable

from engine_files.evaluation import Evaluator
from engine_files.move_ordering import order_moves, order_captures
from engine_files.transposition_table import TranspositionTable, TTFlag
from engine_files.zobrist import compute_hash, compute_delta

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
        self._tt = TranspositionTable() 
        self.hash: int = 0 

        self._evaluate = evaluator.evaluate

    def find_best_move(self, board: chess.Board) -> chess.Move | None:
        self.nodes = 0
        self.hash = compute_hash(board)

        overall_best_move: chess.Move | None = None

        for current_depth in range(1, self.config.depth + 1):
            depth_best_move = self._search_root(board, current_depth)
            if depth_best_move is not None:
                overall_best_move = depth_best_move

        if self.config.log_nodes:
            self._log(f"Nodes searched: {self.nodes}")

        return overall_best_move

    def _search_root(self, board: chess.Board, depth: int) -> chess.Move | None:
        alpha, beta = -INF, INF

        is_black_to_move = board.turn == chess.BLACK
        best_score = INF if is_black_to_move else -INF
        best_move: chess.Move | None = None

        cached_score, tt_move = self._tt.probe(self.hash, depth, alpha, beta)
        if cached_score is not None and tt_move is not None:
            return tt_move

        moves = order_moves(board)
        if tt_move in moves:
            moves.remove(tt_move)
            moves.insert(0, tt_move)

        for move in moves:
            delta = compute_delta(board, move)
            board.push(move)
            self.hash ^= delta
            move_score = self._alpha_beta(board, depth - 1)
            self.hash ^= delta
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

        self._tt.store(self.hash, depth, best_score, TTFlag.EXACT, best_move)

        return best_move

    # def find_best_move(self, board: chess.Board) -> chess.Move | None:
    #     self.nodes = 0
    #     self.hash = compute_hash(board)
    #     alpha, beta = -INF, INF
    #     original_alpha = alpha 

    #     is_black_to_move = board.turn == chess.BLACK
    #     best_score = INF if is_black_to_move else -INF
    #     best_move: chess.Move | None = None

    #     cached_score, tt_move = self._tt.probe(self.hash, self.config.depth, alpha, beta)
    #     if cached_score is not None and tt_move is not None:
    #         if self.config.log_nodes:
    #             self._log(f"Nodes searched: {self.nodes}")
    #         return tt_move
        
    #     moves = order_moves(board)
    #     if tt_move in moves:
    #         moves.remove(tt_move)
    #         moves.insert(0, tt_move)

    #     for move in moves: 
    #         delta = compute_delta(board, move)
    #         board.push(move)
    #         self.hash ^= delta
    #         move_score = self._alpha_beta(board, self.config.depth - 1)
    #         self.hash ^= delta
    #         board.pop()

    #         if self.config.log_moves:
    #             self._log(f"{move} -> {move_score}")

    #         if is_black_to_move: 
    #             if move_score < best_score:
    #                 best_score = move_score 
    #                 best_move = move
    #         else: 
    #             if move_score > best_score:
    #                 best_score = move_score
    #                 best_move = move 

    #     self._tt.store(self.hash, self.config.depth, best_score, TTFlag.EXACT, best_move)
        
    #     if self.config.log_nodes: 
    #         self._log(f"Nodes searched: {self.nodes}")

    #     return best_move

    def _alpha_beta(
            self,
            board: chess.Board, 
            depth: int,
            alpha: float = -INF,
            beta: float = INF, 
        ) -> float:

        self.nodes += 1 

        original_alpha = alpha 
        original_beta = beta
        cached_score, tt_move = self._tt.probe(self.hash, depth, alpha, beta)
        if cached_score is not None: 
            return cached_score

        if depth == 0 or board.is_game_over(): 
            if board.turn == chess.WHITE: 
                return self._quiescence(board, alpha, beta)
            return -self._quiescence(board, -beta, -alpha)

        if board.turn == chess.WHITE: 
            max_best = -INF
            best_move_found = None

            moves = order_moves(board)
            if tt_move in moves: 
                moves.remove(tt_move)
                moves.insert(0, tt_move)

            for move in moves: 
                delta = compute_delta(board, move)
                board.push(move)
                self.hash ^= delta

                score = self._alpha_beta(
                    board, 
                    depth - 1, 
                    alpha, 
                    beta
                )

                self.hash ^= delta
                board.pop() 

                if score > max_best:
                    max_best = score 
                    best_move_found = move
                alpha = max(alpha, max_best)

                if beta <= alpha: 
                    break 

            if max_best >= beta: 
                flag = TTFlag.LOWERBOUND
            elif max_best <= original_alpha:
                flag = TTFlag.UPPERBOUND
            else: 
                flag = TTFlag.EXACT
            self._tt.store(self.hash, depth, max_best, flag, best_move_found)

            return max_best

        else: 
            min_best = INF
            best_move_found = None 

            moves = order_moves(board)
            if tt_move in moves: 
                moves.remove(tt_move)
                moves.insert(0, tt_move)

            for move in moves: 
                delta = compute_delta(board, move)
                board.push(move)
                self.hash ^= delta

                score = self._alpha_beta(
                    board, 
                    depth - 1, 
                    alpha, 
                    beta
                )

                self.hash ^= delta 
                board.pop() 

                if score < min_best: 
                    min_best = score 
                    best_move_found = move
                beta = min(beta, min_best)

                if beta <= alpha: 
                    break

            if min_best <= alpha: 
                flag = TTFlag.UPPERBOUND
            elif min_best >= original_beta:
                flag = TTFlag.LOWERBOUND
            else: 
                flag = TTFlag.EXACT
            self._tt.store(self.hash, depth, min_best, flag, best_move_found)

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
    