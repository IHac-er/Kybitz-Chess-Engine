import chess 
from typing import Protocol

MATE_SCORE = 100_000
PIECE_VALUES = {
    chess.PAWN: 100, 
    chess.KNIGHT: 320, 
    chess.BISHOP: 330, 
    chess.ROOK: 500, 
    chess.QUEEN: 900,
}

class Evaluator(Protocol):
    def evaluate(self, board: chess.Board) -> int: 
        ...

class MaterialEvalutor:
    def evaluate(self, board: chess.Board) -> int:
        if not any(board.generate_legal_moves()):
            if not board.is_check():
                return 0 
            
            return -MATE_SCORE if board.turn == chess.WHITE else MATE_SCORE

        if board.is_insufficient_material():
            return 0 
        
        return self._material_score(board)

    @staticmethod
    def _material_score(board: chess.Board) -> int:
        return sum(
            value * (
                chess.popcount(board.pieces_mask(piece_type, chess.WHITE))
                - chess.popcount(board.pieces_mask(piece_type, chess.BLACK))
            )
            for piece_type, value in PIECE_VALUES.items()
        )

# --- Backward compatibility alias --- # 
evaluate_board = MaterialEvalutor().evaluate