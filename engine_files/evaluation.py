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
    wp = len(board.pieces(chess.PAWN, chess.WHITE))
    bp = len(board.pieces(chess.PAWN, chess.BLACK))
    wn = len(board.pieces(chess.KNIGHT, chess.WHITE))
    bn = len(board.pieces(chess.KNIGHT, chess.BLACK))
    wb = len(board.pieces(chess.BISHOP, chess.WHITE))
    bb = len(board.pieces(chess.BISHOP, chess.BLACK))
    wr = len(board.pieces(chess.ROOK, chess.WHITE))
    br = len(board.pieces(chess.ROOK, chess.BLACK))
    wq = len(board.pieces(chess.QUEEN, chess.WHITE))
    bq = len(board.pieces(chess.QUEEN, chess.BLACK))

    score = (
        PIECE_VALUES[chess.PAWN]*(wp-bp) + 
        PIECE_VALUES[chess.KNIGHT]*(wn-bn) + 
        PIECE_VALUES[chess.BISHOP]*(wb-bb) + 
        PIECE_VALUES[chess.ROOK]*(wr-br) + 
        PIECE_VALUES[chess.QUEEN]*(wq-bq)
    )

    return score 

def evaluate_board(board):
    if board.is_checkmate():
        if board.turn == chess.WHITE: 
            return -MATE_SCORE
        else: 
            return MATE_SCORE

    if board.is_stalemate():
        return 0 

    if board.is_insufficient_material():
        return 0 
    
    return material_score(board)