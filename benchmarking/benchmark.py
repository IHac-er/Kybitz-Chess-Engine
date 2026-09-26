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
        "category": "quiet_middlegame",
        "fen": "r1bq1rk1/pp2bppp/2n1pn2/3p4/3P4/2N1PN2/PP1B1PPP/R2Q1RK1 w - - 0 9",
    },
    {
        "category": "tactical_middlegame",
        "fen": "3r1r1k/1p3p1p/p2p4/4n1NN/6bQ/1BPq4/P3p1PP/1R5K w - - 0 1",
    },
    {
        "category": "open_middlegame",
        "fen": "r2q1rk1/1b1nbppp/p2p1n2/1p2p3/4P3/1BN2N2/PPP2PPP/R1BQR1K1 w - - 0 12",
    },
    {
        "category": "endgame",
        "fen": "1K1k4/1P6/8/8/8/8/r7/2R5 w - - 0 1",
    },
    {
        "category": "draw_stalemate_adjacent",
        "fen": "7k/8/8/8/8/8/8/K6B w - - 0 1",
    },
]

def run_position(position: dict, label: str) -> dict:
    board = chess.Board(position["fen"])
    searcher = Searcher(
        MaterialEvaluator(),
        log=lambda _: None,
        config=SearchConfig(time_limit=3.0, min_depth=4),
    )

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
        "depth": searcher.completed_depth,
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