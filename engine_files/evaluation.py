import chess 
from typing import Protocol

from engine_files.constants import MATE_SCORE, PIECE_VALUES
from engine_files.piece_square_tables import (
    BISHOP_EG, BISHOP_MG, KING_EG, KING_MG, KNIGHT_EG, KNIGHT_MG,
    PAWN_EG, PAWN_MG, QUEEN_EG, QUEEN_MG, ROOK_EG, ROOK_MG,
    game_phase, pst_value, tapered_value,
)

_PST_TABLES = {
    chess.PAWN: (PAWN_MG, PAWN_EG),
    chess.KNIGHT: (KNIGHT_MG, KNIGHT_EG),
    chess.BISHOP: (BISHOP_MG, BISHOP_EG),
    chess.ROOK: (ROOK_MG, ROOK_EG),
    chess.QUEEN: (QUEEN_MG, QUEEN_EG),
    chess.KING: (KING_MG, KING_EG),
}

class Evaluator(Protocol):
    def evaluate(self, board: chess.Board) -> int: 
        ...

class MaterialEvaluator:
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
        phase = game_phase(board)
        score = 0 

        for square, piece in board.piece_map().items():
            mg_table, eg_table = _PST_TABLES[piece.piece_type]
            piece_square_bonus = tapered_value(
                pst_value(mg_table, square, piece.color),
                pst_value(eg_table, square, piece.color),
                phase,
            )

            value = PIECE_VALUES.get(piece.piece_type, 0) + piece_square_bonus

            if piece.color == chess.WHITE: 
                score += value
            else: 
                score -= value

        return score
    
        # return sum(
        #     value * (
        #         chess.popcount(board.pieces_mask(piece_type, chess.WHITE))
        #         - chess.popcount(board.pieces_mask(piece_type, chess.BLACK))
        #     )
        #     for piece_type, value in PIECE_VALUES.items()
        # )