import chess 
import pytest 

from engine_files.zobrist import compute_delta, compute_hash

def _assert_delta_matches_scratch(board: chess.Board, move: chess.Move):
    hash_before = compute_hash(board)
    delta = compute_delta(board, move)

    board.push(move)
    hash_after_incremental = hash_before ^ delta
    hash_after_scratch = compute_hash(board)
    board.pop()

    assert hash_after_incremental == hash_after_scratch


def test_quiet_move():
    board = chess.Board()
    move = chess.Move.from_uci("g1f3")

    _assert_delta_matches_scratch(board, move)


def test_capture():
    board = chess.Board("4k3/8/8/3q4/2P5/8/8/4K3 w - - 0 1")
    move = chess.Move.from_uci("c4d5")

    _assert_delta_matches_scratch(board, move)


def test_kingside_castling():
    board = chess.Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
    move = chess.Move.from_uci("e1g1")

    _assert_delta_matches_scratch(board, move)


def test_queenside_castling():
    board = chess.Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
    move = chess.Move.from_uci("e1c1")

    _assert_delta_matches_scratch(board, move)


def test_en_passant():
    board = chess.Board("4k3/3p4/8/4P3/8/8/8/4K3 b - - 0 1")
    board.push(chess.Move.from_uci("d7d5"))
    move = chess.Move.from_uci("e5d6")

    _assert_delta_matches_scratch(board, move)


def test_promotion_to_queen():
    board = chess.Board("4k3/1P6/8/8/8/8/8/4K3 w - - 0 1")
    move = chess.Move.from_uci("b7b8q")

    _assert_delta_matches_scratch(board, move)


def test_promotion_with_capture():
    board = chess.Board("1n2k3/1P6/8/8/8/8/8/4K3 w - - 0 1")
    move = chess.Move.from_uci("b7a8q")

    _assert_delta_matches_scratch(board, move)


def test_move_that_forfeits_castling_rights():
    board = chess.Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
    move = chess.Move.from_uci("e1e2")  # king moves, loses both White rights

    _assert_delta_matches_scratch(board, move)


def test_rook_move_forfeits_one_castling_right():
    board = chess.Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
    move = chess.Move.from_uci("a1a2")  # queenside rook moves, loses only Q

    _assert_delta_matches_scratch(board, move)


def test_double_pawn_push_sets_en_passant_square():
    board = chess.Board("4k3/8/8/8/8/8/4P3/4K3 w - - 0 1")
    move = chess.Move.from_uci("e2e4")

    _assert_delta_matches_scratch(board, move)


@pytest.mark.parametrize(
    "fen",
    [
        chess.STARTING_FEN,
        "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
        "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
        "6k1/5ppp/8/8/8/8/5PPP/4K3 w - - 0 1",
    ],
)
def test_all_legal_moves_from_position(fen):
    board = chess.Board(fen)

    for move in board.legal_moves:
        _assert_delta_matches_scratch(board, move)