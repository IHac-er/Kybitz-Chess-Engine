import chess

from engine_files.evaluation import MaterialEvaluator
from engine_files.search import SearchConfig, Searcher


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
    board = chess.Board()
    searcher = _searcher(depth=1)

    searcher.find_best_move(board)
    first_count = searcher.nodes

    searcher.find_best_move(board)

    assert searcher.nodes == first_count