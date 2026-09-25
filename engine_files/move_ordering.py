import chess 

from engine_files.constants import PIECE_VALUES

def order_moves(board: chess.Board) -> list[chess.Move]:
    moves = list(board.legal_moves)

    moves.sort(
        key=lambda move: _move_order_score(board, move),
        reverse=True
    )

    return moves

def order_captures(board: chess.Board) -> list[chess.Move]:
    return sorted(
        board.generate_legal_captures(),
        key=lambda move: _capture_score(board, move),
        reverse=True 
    )

def _capture_score(board: chess.Board, move: chess.Move) -> int:
    attacker_value = PIECE_VALUES.get(
        board.piece_type_at(move.from_square),
        0,
    )

    victim = board.piece_type_at(move.to_square)

    if victim is None:
        victim = chess.PAWN

    victim_value = PIECE_VALUES[victim]

    return victim_value - attacker_value

def _move_order_score(board: chess.Board, move: chess.Move) -> int:
    score = 0 

    if board.is_capture(move):
        score += _capture_score(board, move)

    if move.promotion:
        score += 1000 

    if board.gives_check(move):
        score += 500 

    return score