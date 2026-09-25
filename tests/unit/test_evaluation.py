import pytest
import chess

from engine_files.constants import MATE_SCORE
from engine_files.evaluation import MaterialEvaluator

evaluator = MaterialEvaluator()


def test_starting_position_has_equal_material():
    board = chess.Board()

    assert evaluator.evaluate(board) == 0


def test_white_has_one_extra_pawn():
    board = chess.Board("8/8/8/8/8/8/P7/k6K w - - 0 1")

    assert evaluator.evaluate(board) == 100


def test_black_has_one_extra_pawn():
    board = chess.Board("8/8/8/8/8/8/p7/K6k b - - 0 1")

    assert evaluator.evaluate(board) == -100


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

    assert evaluator.evaluate(board) == expected_score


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

    assert evaluator.evaluate(board) == expected_score


def test_black_is_checkmated():
    board = chess.Board(
        "1rb5/4r3/3p1npb/3kp1P1/1PQ2P1P/5nR1/4BK2/bN4NR b - - 0 1"
    )

    assert evaluator.evaluate(board) == MATE_SCORE

def test_insufficient_material_is_draw():
    board = chess.Board("8/8/8/4k3/8/8/8/4K3 w - - 0 1")

    assert evaluator.evaluate(board) == 0

def test_stalemate_is_draw():
    board = chess.Board("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")

    assert evaluator.evaluate(board) == 0

def test_white_is_checkmated():
    board = chess.Board("rnb1k1nr/pppp1ppp/8/2b1p3/4P3/2N5/PPPP1qPP/R1BQKBNR w KQkq - 0 1")

    assert evaluator.evaluate(board) == -MATE_SCORE

def test_material_score_ignores_game_state():
    board = chess.Board("8/8/8/8/8/8/PPPPPPPP/RNBQKBNR w - - 0 1")

    expected = 8 * 100 + 2 * 320 + 2 * 330 + 2 * 500 + 900

    assert MaterialEvaluator._material_score(board) == expected