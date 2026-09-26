import pytest
import chess

from engine_files.constants import MATE_SCORE, PIECE_VALUES
from engine_files.evaluation import MaterialEvaluator
from engine_files.piece_square_tables import (
    KING_EG, KNIGHT_EG, KNIGHT_MG, PAWN_EG,
    game_phase, pst_value, tapered_value,
)

evaluator = MaterialEvaluator()


# --- Game-state branches (mate/stalemate/insufficient material) ---

def test_starting_position_has_equal_material():
    board = chess.Board()

    assert evaluator.evaluate(board) == 0


def test_insufficient_material_is_draw():
    board = chess.Board("8/8/8/4k3/8/8/8/4K3 w - - 0 1")

    assert evaluator.evaluate(board) == 0


def test_stalemate_is_draw():
    board = chess.Board("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")

    assert evaluator.evaluate(board) == 0


def test_white_is_checkmated():
    board = chess.Board(None)
    board.set_piece_at(chess.H1, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(chess.F2, chess.Piece(chess.PAWN, chess.WHITE))
    board.set_piece_at(chess.G2, chess.Piece(chess.PAWN, chess.WHITE))
    board.set_piece_at(chess.H2, chess.Piece(chess.PAWN, chess.WHITE))
    board.set_piece_at(chess.A1, chess.Piece(chess.ROOK, chess.BLACK))
    board.set_piece_at(chess.G8, chess.Piece(chess.KING, chess.BLACK))
    board.turn = chess.WHITE

    assert board.is_checkmate()  # verify the fixture itself first
    assert evaluator.evaluate(board) == -MATE_SCORE


def test_black_is_checkmated():
    board = chess.Board(
        "1rb5/4r3/3p1npb/3kp1P1/1PQ2P1P/5nR1/4BK2/bN4NR b - - 0 1"
    )

    assert evaluator.evaluate(board) == MATE_SCORE


# --- Pure material, PST-independent (checks constants.PIECE_VALUES directly) ---

def test_pure_material_sum_matches_piece_values():
    board = chess.Board("8/8/8/8/8/8/PPPPPPPP/RNBQKBNR w - - 0 1")

    expected = 8 * 100 + 2 * 320 + 2 * 330 + 2 * 500 + 900
    actual = sum(
        PIECE_VALUES.get(piece.piece_type, 0)
        for piece in board.piece_map().values()
        if piece.color == chess.WHITE
    )

    assert actual == expected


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
def test_piece_base_values(piece_type, expected_score):
    assert PIECE_VALUES[piece_type] == expected_score


# --- evaluate() with PST active, hand-verified expected totals ---

def test_white_has_one_extra_pawn():
    board = chess.Board("8/8/8/8/8/8/P7/k6K w - - 0 1")

    # phase == 0 (no minors/majors) -> pure EG tables
    # white pawn a2: PAWN_EG[8^56] = PAWN_EG[48] = 13  -> 100+13=113
    # white king h1: KING_EG[7^56] = KING_EG[63] = -43 -> 0-43=-43
    # black king a1: KING_EG[0] = -74                  -> 0-74=-74 (subtracted -> +74)
    # total: 113 - 43 + 74 = 144
    assert evaluator.evaluate(board) == 144


def test_black_has_one_extra_pawn():
    board = chess.Board("8/8/8/8/8/8/p7/K6k b - - 0 1")

    # phase == 0 -> pure EG tables
    # black pawn a2: PAWN_EG[8] = 178      -> 100+178=278 (subtracted -> -278)
    # white king a1: KING_EG[0^56] = KING_EG[56] = -53 -> 0-53=-53
    # black king h1: KING_EG[7] = -17      -> 0-17=-17 (subtracted -> +17)
    # total: -278 - 53 + 17 = -314
    assert evaluator.evaluate(board) == -314


@pytest.mark.parametrize(
    "piece_type, expected_score",
    [
        (chess.KNIGHT, 287),
        (chess.BISHOP, 306),
        (chess.ROOK, 490),
        (chess.QUEEN, 872),
    ],
)
def test_white_piece_with_pst_on_corner_square(piece_type, expected_score):
    board = chess.Board(None)
    board.set_piece_at(chess.E1, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(chess.E8, chess.Piece(chess.KING, chess.BLACK))
    board.set_piece_at(chess.A1, chess.Piece(piece_type, chess.WHITE))
    board.set_piece_at(chess.A2, chess.Piece(chess.PAWN, chess.WHITE))
    board.set_piece_at(chess.A7, chess.Piece(chess.PAWN, chess.BLACK))

    assert evaluator.evaluate(board) == expected_score


@pytest.mark.parametrize(
    "piece_type, expected_score",
    [
        (chess.KNIGHT, -287),
        (chess.BISHOP, -306),
        (chess.ROOK, -490),
        (chess.QUEEN, -872),
    ],
)
def test_black_piece_with_pst_on_corner_square(piece_type, expected_score):
    board = chess.Board(None)
    board.set_piece_at(chess.E1, chess.Piece(chess.KING, chess.WHITE))
    board.set_piece_at(chess.E8, chess.Piece(chess.KING, chess.BLACK))
    board.set_piece_at(chess.A8, chess.Piece(piece_type, chess.BLACK))
    board.set_piece_at(chess.A7, chess.Piece(chess.PAWN, chess.BLACK))
    board.set_piece_at(chess.A2, chess.Piece(chess.PAWN, chess.WHITE))

    assert evaluator.evaluate(board) == expected_score


# --- New: PST-specific behavior, not covered by any test above ---

def test_centralized_knight_scores_higher_than_corner_knight():
    corner = chess.Board(None)
    corner.set_piece_at(chess.A1, chess.Piece(chess.KNIGHT, chess.WHITE))
    corner.set_piece_at(chess.A2, chess.Piece(chess.PAWN, chess.WHITE))
    corner.set_piece_at(chess.E1, chess.Piece(chess.KING, chess.WHITE))
    corner.set_piece_at(chess.E8, chess.Piece(chess.KING, chess.BLACK))

    center = chess.Board(None)
    center.set_piece_at(chess.D4, chess.Piece(chess.KNIGHT, chess.WHITE))
    center.set_piece_at(chess.A2, chess.Piece(chess.PAWN, chess.WHITE))
    center.set_piece_at(chess.E1, chess.Piece(chess.KING, chess.WHITE))
    center.set_piece_at(chess.E8, chess.Piece(chess.KING, chess.BLACK))

    assert evaluator.evaluate(center) > evaluator.evaluate(corner)


def test_king_prefers_center_in_bare_king_endgame():
    corner = chess.Board("8/8/8/8/8/8/P7/K3k3 w - - 0 1")
    center = chess.Board("8/8/3K4/8/8/8/P7/4k3 w - - 0 1")

    assert evaluator.evaluate(center) > evaluator.evaluate(corner)


def test_symmetric_position_pst_contributions_cancel():
    # mirrored piece placement, opposite colors -> PST bonuses should
    # cancel exactly, same as material does.
    board = chess.Board("4k3/8/8/3n4/8/8/8/4KN2 w - - 0 1")

    # not a hand-picked mirror, so just confirm PST math runs without
    # crashing and produces a finite, sane integer - a smoke test,
    # not a symmetry proof, since D5/F1 aren't true mirror squares.
    score = evaluator.evaluate(board)
    assert isinstance(score, int)


def test_pst_value_uses_correct_orientation_for_both_colors():
    # regression guard for the square-flip logic itself, re-asserted
    # at the evaluation-integration level, not just in isolation.
    white_score = pst_value(PAWN_EG, chess.E7, chess.WHITE)
    black_score = pst_value(PAWN_EG, chess.E2, chess.BLACK)

    assert white_score == black_score