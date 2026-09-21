import chess

MATE_SCORE: int = 100_000

PIECE_VALUES: dict[chess.PieceType, int] = {
    chess.PAWN: 100, 
    chess.KNIGHT: 320, 
    chess.BISHOP: 330, 
    chess.ROOK: 500, 
    chess.QUEEN: 900,
}