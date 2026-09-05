import pytest
import chess

from engine_files.evaluation import evaluate_board, MATE_SCORE


def test_starting_position_has_equal_material():
    board = chess.Board()

    assert evaluate_board(board) == 0


def test_white_has_one_extra_pawn():
    board = chess.Board("8/8/8/8/8/8/P7/k6K w - - 0 1")

    assert evaluate_board(board) == 100


def test_black_has_one_extra_pawn():
    board = chess.Board("8/8/8/8/8/8/p7/K6k b - - 0 1")

    assert evaluate_board(board) == -100


@pytest.mark.parametrize(
    "piece_type, expected_score",
    [
        (chess.PAWN, 100),
        (chess.KNIGHT, 320),
        (chess.BISHOP, 330),
        (chess.ROOK, 500),
        (chess.QUEEN, 900),
    ],
)
def test_white_piece_values(piece_type, expected_score):
    board = chess.Board(None)

    board.set_piece_at(
        chess.E1,
        chess.Piece(chess.KING, chess.WHITE)
    )
    board.set_piece_at(
        chess.E8,
        chess.Piece(chess.KING, chess.BLACK)
    )
    board.set_piece_at(
        chess.A1,
        chess.Piece(piece_type, chess.WHITE)
    )
    board.set_piece_at(
        chess.A2,
        chess.Piece(chess.PAWN, chess.WHITE)
    )
    board.set_piece_at(
        chess.A7,
        chess.Piece(chess.PAWN, chess.BLACK)
    )

    assert evaluate_board(board) == expected_score


@pytest.mark.parametrize(
    "piece_type, expected_score",
    [
        (chess.PAWN, -100),
        (chess.KNIGHT, -320),
        (chess.BISHOP, -330),
        (chess.ROOK, -500),
        (chess.QUEEN, -900),
    ],
)
def test_black_piece_values(piece_type, expected_score):
    board = chess.Board(None)

    board.set_piece_at(
        chess.E1,
        chess.Piece(chess.KING, chess.WHITE)
    )
    board.set_piece_at(
        chess.E8,
        chess.Piece(chess.KING, chess.BLACK)
    )
    board.set_piece_at(
        chess.A8,
        chess.Piece(piece_type, chess.BLACK)
    )
    board.set_piece_at(
        chess.A7,
        chess.Piece(chess.PAWN, chess.BLACK)
    )
    board.set_piece_at(
        chess.A2,
        chess.Piece(chess.PAWN, chess.WHITE)
    )

    assert evaluate_board(board) == expected_score


def test_black_is_checkmated():
    board = chess.Board(
        "1rb5/4r3/3p1npb/3kp1P1/1PQ2P1P/5nR1/4BK2/bN4NR b - - 0 1"
    )

    assert evaluate_board(board) == MATE_SCORE