import chess 

MATE_SCORE = 100_000
PIECE_VALUES = {
    chess.PAWN: 100, 
    chess.KNIGHT: 320, 
    chess.BISHOP: 330, 
    chess.ROOK: 500, 
    chess.QUEEN: 900,
}

def material_score(board):
    return sum(
        v * (chess.popcount(board.pieces_mask(pt, chess.WHITE))
             - chess.popcount(board.pieces_mask(pt, chess.BLACK)))
        for pt, v in PIECE_VALUES.items()
    )

def evaluate_board(board):
    if not any(board.generate_legal_moves()):
        if not board.is_check():
            return 0 
        return -MATE_SCORE if board.turn == chess.WHITE else MATE_SCORE

    if board.is_insufficient_material():
        return 0 
    
    return material_score(board)