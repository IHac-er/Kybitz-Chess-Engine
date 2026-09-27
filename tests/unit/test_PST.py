import chess

from engine_files.piece_square_tables import tapered_value, game_phase, MAX_PHASE, pst_value, PAWN_MG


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

def test_tapered_value_at_full_phase_is_pure_middlegame():
    assert tapered_value(mg_value=100, eg_value=50, phase=MAX_PHASE) == 100


def test_tapered_value_at_zero_phase_is_pure_endgame():
    assert tapered_value(mg_value=100, eg_value=50, phase=0) == 50


def test_game_phase_starting_position_is_max():
    board = chess.Board()

    assert game_phase(board) == MAX_PHASE


def test_game_phase_bare_kings_is_zero():
    board = chess.Board("4k3/8/8/8/8/8/8/4K3 w - - 0 1")

    assert game_phase(board) == 0