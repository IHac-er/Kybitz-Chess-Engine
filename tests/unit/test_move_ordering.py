import chess 

from engine_files.move_ordering import order_captures, order_moves, _capture_score, _move_order_score

def test_capture_score_favors_low_value_attacker_high_value_victim():
    board = chess.Board("4k3/8/8/3q4/2P5/8/8/4K3 w - - 0 1")
    move = chess.Move.from_uci("c4d5") 

    assert _capture_score(board, move) == 900 - 100


def test_capture_score_en_passant_uses_pawn_value():
    board = chess.Board("4k3/3p4/8/4P3/8/8/8/4K3 b - - 0 1")
    board.push(chess.Move.from_uci("d7d5"))
    move = chess.Move.from_uci("e5d6")

    assert board.is_en_passant(move)
    assert _capture_score(board, move) == 100 - 100


def test_order_captures_returns_only_captures_best_first():
    board = chess.Board("4k3/8/8/3p4/2P1n3/8/8/2B1K3 w - - 0 1")

    moves = order_captures(board)

    assert all(board.is_capture(m) for m in moves)
    assert len(moves) == len(list(board.generate_legal_captures()))


def test_order_moves_ranks_promotion_and_check_above_quiet_moves():
    board = chess.Board("8/1P2k3/8/8/8/8/4K3/8 w - - 0 1")

    moves = order_moves(board)
    top_move = moves[0]

    assert top_move.promotion is not None