import random 
import chess 

_RNG = random.Random(2024)

ZOBRIST_PIECES = {
    (piece_type, color, square): _RNG.getrandbits(64)
    for piece_type in chess.PIECE_TYPES
    for color in chess.COLORS
    for square in chess.SQUARES
}

ZOBRIST_BLACK_TO_MOVE = _RNG.getrandbits(64)

ZOBRIST_CASTLING = {
    right: _RNG.getrandbits(64)
    for right in (chess.BB_A1, chess.BB_H1, chess.BB_A8, chess.BB_H8)
}

ZOBRIST_EN_PASSANT_FILE = {
    file: _RNG.getrandbits(64)
    for file in range(8)
}

def compute_hash(board: chess.Board) -> int:
    hash_value = 0

    for square, piece in board.piece_map().items():
        hash_value ^= ZOBRIST_PIECES[(piece.piece_type, piece.color, square)]

    if board.turn == chess.BLACK:
        hash_value ^= ZOBRIST_BLACK_TO_MOVE

    for right in ZOBRIST_CASTLING:
        if board.castling_rights & right:
            hash_value ^= ZOBRIST_CASTLING[right]

    if board.ep_square is not None:
        file = chess.square_file(board.ep_square)
        hash_value ^= ZOBRIST_EN_PASSANT_FILE[file]

    return hash_value

def _castling_rook_squares(move: chess.Move, color: bool) -> tuple[int, int]:
    if chess.square_file(move.to_square) == 6:  # kingside (g-file)
        rank = 0 if color == chess.WHITE else 7
        return chess.square(7, rank), chess.square(5, rank)
    rank = 0 if color == chess.WHITE else 7      # queenside (c-file)
    return chess.square(0, rank), chess.square(3, rank)

def compute_delta(board: chess.Board, move: chess.Move) -> int:
    delta = 0
    moving_piece = board.piece_at(move.from_square)
    color = moving_piece.color

    delta ^= ZOBRIST_PIECES[(moving_piece.piece_type, color, move.from_square)]

    if board.is_en_passant(move):
        captured_square = chess.square(
            chess.square_file(move.to_square),
            chess.square_rank(move.from_square),
        )
        delta ^= ZOBRIST_PIECES[(chess.PAWN, not color, captured_square)]
    elif board.is_capture(move):
        captured_piece = board.piece_at(move.to_square)
        delta ^= ZOBRIST_PIECES[(captured_piece.piece_type, captured_piece.color, move.to_square)]

    final_type = move.promotion if move.promotion else moving_piece.piece_type
    delta ^= ZOBRIST_PIECES[(final_type, color, move.to_square)]

    if board.is_castling(move):
        rook_from, rook_to = _castling_rook_squares(move, color)
        delta ^= ZOBRIST_PIECES[(chess.ROOK, color, rook_from)]
        delta ^= ZOBRIST_PIECES[(chess.ROOK, color, rook_to)]

    delta ^= ZOBRIST_BLACK_TO_MOVE

    old_rights = board.castling_rights
    board.push(move)
    new_rights = board.castling_rights
    new_ep_square = board.ep_square
    board.pop()

    for right in ZOBRIST_CASTLING:
        if (old_rights & right) != (new_rights & right):
            delta ^= ZOBRIST_CASTLING[right]

    if board.ep_square is not None:
        delta ^= ZOBRIST_EN_PASSANT_FILE[chess.square_file(board.ep_square)]
    if new_ep_square is not None:
        delta ^= ZOBRIST_EN_PASSANT_FILE[chess.square_file(new_ep_square)]

    return delta
