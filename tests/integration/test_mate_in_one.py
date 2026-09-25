import csv 
from pathlib import Path 

import pytest 
import chess 

from engine_files.evaluation import MaterialEvaluator
from engine_files.search import SearchConfig, Searcher

DATASET_PATH = Path(__file__).parent.parent / "data" / "mate_in_one.csv"

def load_mate_in_one_positions():
    with DATASET_PATH.open(newline="", encoding="utf-8") as file: 
        reader = csv.DictReader(file)

        return [
            (row["fen"], row["best"])
            for row in reader 
            if row["fen"] and row["best"]
        ]

@pytest.mark.parametrize(
    "fen, expected_move",
    load_mate_in_one_positions(),
)
def test_mate_in_one_puzzles(fen, expected_move):
    board = chess.Board(fen)

    searcher = Searcher(MaterialEvaluator(), log=lambda _: None, config=SearchConfig(depth=1))
    actual_move = searcher.find_best_move(board)

    assert actual_move.uci() == expected_move