import csv
import time
from datetime import date
from pathlib import Path

import chess

from engine_files import MaterialEvaluator, Searcher, SearchConfig

RESULTS_FILE = Path(__file__).parent / "results.csv"

FIELDNAMES = [
    "date",
    "label",
    "category",
    "fen",
    "depth",
    "best_move",
    "time_seconds",
    "nodes",
    "nodes_per_second",
]

BENCHMARK_POSITIONS = [
    {
        "category": "opening",
        "fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
    },
    {
        "category": "tactical_middlegame",
        "fen": "2r1qk2/1B2NPbQ/b1n5/ppppR3/P1PP2P1/6p1/1P4r1/5K1R w - - 3 34",
    },
]

def run_position(position: dict, label: str) -> dict:
    board = chess.Board(position["fen"])
    searcher = Searcher(MaterialEvaluator(), log=lambda _: None, config=SearchConfig())

    start_time = time.perf_counter()
    best_move = searcher.find_best_move(board)
    elapsed_time = time.perf_counter() - start_time

    nodes = searcher.nodes
    nodes_per_second = nodes / elapsed_time if elapsed_time > 0 else 0

    return {
        "date": date.today().isoformat(),
        "label": label,
        "category": position["category"],
        "fen": position["fen"],
        "depth": SearchConfig().depth,
        "best_move": best_move.uci() if best_move else None,
        "time_seconds": f"{elapsed_time:.6f}",
        "nodes": nodes,
        "nodes_per_second": f"{nodes_per_second:.2f}",
    }


def append_results(results: list[dict]) -> None:
    file_exists = RESULTS_FILE.exists()

    with RESULTS_FILE.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)

        if not file_exists:
            writer.writeheader()

        writer.writerows(results)


def run_benchmark(label: str) -> None:
    results = [run_position(position, label) for position in BENCHMARK_POSITIONS]

    append_results(results)

    for result in results:
        print(
            f"{result['category']} | "
            f"depth={result['depth']} | "
            f"move={result['best_move']} | "
            f"nodes={result['nodes']} | "
            f"time={result['time_seconds']}s | "
            f"NPS={result['nodes_per_second']}"
        )


def main() -> None:
    label = input("Describe this benchmark: ").strip()
    run_benchmark(label)


if __name__ == "__main__":
    main()