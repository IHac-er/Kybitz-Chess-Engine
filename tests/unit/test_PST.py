import chess

from engine_files.piece_square_tables import PAWN_MG, pst_value


def test_white_pawn_near_promotion_scores_high():
    assert pst_value(PAWN_MG, chess.E7, chess.WHITE) == 68


def test_black_pawn_near_promotion_scores_high():
    assert pst_value(PAWN_MG, chess.E2, chess.BLACK) == 68


def test_white_and_black_mirrored_squares_score_identically():
    white_score = pst_value(PAWN_MG, chess.E7, chess.WHITE)
    black_score = pst_value(PAWN_MG, chess.E2, chess.BLACK)

    assert white_score == black_score


def test_white_pawn_on_starting_square_scores_low_or_negative():
    score = pst_value(PAWN_MG, chess.E2, chess.WHITE)

    assert score < 68