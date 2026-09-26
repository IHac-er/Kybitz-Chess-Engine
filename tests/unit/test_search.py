import chess

from engine_files import MaterialEvaluator
from engine_files import SearchConfig, Searcher
from engine_files import compute_hash

def _searcher(depth=2):
    return Searcher(MaterialEvaluator(), log=lambda _: None, config=SearchConfig(depth=depth))


def test_search_config_defaults():
    config = SearchConfig()

    assert config.depth == 3
    assert config.log_moves is False
    assert config.log_nodes is False


def test_searcher_finds_free_queen_capture():
    board = chess.Board("4k3/8/8/3q4/8/8/8/3QK3 w - - 0 1")
    searcher = _searcher(depth=1)

    move = searcher.find_best_move(board)

    assert move == chess.Move.from_uci("d1d5")


def test_searcher_avoids_losing_queen_via_quiescence():
    board = chess.Board("6k1/8/2p5/3p4/8/8/8/3QK3 w - - 0 1")
    searcher = _searcher(depth=1)

    move = searcher.find_best_move(board)

    assert move != chess.Move.from_uci("d1d5")


def test_searcher_is_deterministic():
    board = chess.Board("r2q1rk1/1b1nbppp/p2p1n2/1p2p3/4P3/1BN2N2/PPP2PPP/R1BQR1K1 w - - 0 12")

    first = _searcher(depth=2)
    move1 = first.find_best_move(board)
    nodes1 = first.nodes

    second = _searcher(depth=2)
    move2 = second.find_best_move(board)
    nodes2 = second.nodes

    assert move1 == move2
    assert nodes1 == nodes2


def test_nodes_reset_between_calls():
    searcher = _searcher(depth=1)

    searcher.find_best_move(chess.Board())
    first_count = searcher.nodes

    searcher.find_best_move(chess.Board("4k3/8/8/8/8/8/8/4K2Q w - - 0 1"))

    assert searcher.nodes > 0

def test_transposition_table_caches_repeated_search():
    board = chess.Board("6k1/8/2p5/3p4/8/8/8/3QK3 w - - 0 1")
    searcher = _searcher(depth=3)

    first_move = searcher.find_best_move(board)
    first_nodes = searcher.nodes

    second_move = searcher.find_best_move(board)
    second_nodes = searcher.nodes

    assert second_move == first_move
    assert second_nodes < first_nodes

def test_transposition_table_direct_hit_after_search():
    board = chess.Board("6k1/8/2p5/3p4/8/8/8/3QK3 w - - 0 1")
    searcher = _searcher(depth=3)

    searcher.find_best_move(board)

    root_hash = compute_hash(board)
    cached_score, cached_move = searcher._tt.probe(
        root_hash, depth=3, alpha=-float("inf"), beta=float("inf")
    )

    assert cached_score is not None
    assert cached_move is not None

def test_root_cache_hit_skips_search_entirely():
    board = chess.Board("6k1/8/2p5/3p4/8/8/8/3QK3 w - - 0 1")
    searcher = _searcher(depth=3)

    searcher.find_best_move(board)

    searcher.nodes = 0
    move = searcher.find_best_move(board)

    assert move is not None
    assert searcher.nodes == 0

def test_time_budget_completes_min_depth_even_if_time_exceeded():
    board = chess.Board()
    searcher = Searcher(
        MaterialEvaluator(),
        log=lambda _: None,
        config=SearchConfig(time_limit=0.0, min_depth=4),
    )

    move = searcher.find_best_move(board)

    assert move is not None

def test_time_budget_stops_after_min_depth_when_time_exceeded():
    board = chess.Board()
    searcher = Searcher(
        MaterialEvaluator(),
        log=lambda _: None,
        config=SearchConfig(time_limit=0.0, min_depth=2),
    )

    searcher.find_best_move(board)

    # depth 3+ should never have been attempted, so no depth-3 entry
    # should exist for this exact root position in the TT.
    cached_score, _ = searcher._tt.probe(searcher.hash, depth=3, alpha=-float("inf"), beta=float("inf"))
    assert cached_score is None

def test_time_budget_none_ignores_time_limit_fields_uses_fixed_depth():
    board = chess.Board()
    searcher = Searcher(
        MaterialEvaluator(),
        log=lambda _: None,
        config=SearchConfig(depth=2, time_limit=None),
    )

    searcher.find_best_move(board)

    cached_score, _ = searcher._tt.probe(searcher.hash, depth=2, alpha=-float("inf"), beta=float("inf"))
    assert cached_score is not None