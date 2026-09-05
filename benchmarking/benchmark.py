import csv 
import io 
import re 
import time
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

import chess 

from engine_files.search import find_best_move

RESULTS_FILE = Path(__file__).parent/ "results.csv"

BENCHMARK_POSITIONS = [
    {
        "name" : "starting_position",
        "fen" : "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        "depths" : [2, 3, 4],
    },
    {
        "name": "tactical_capture_position",
        "fen": "2r1qk2/1B2NPbQ/b1n5/ppppR3/P1PP2P1/6p1/1P4r1/5K1R w - - 3 34",
        "depths": [2, 3, 4],
    },
]

def extract_node_count(output):
    match = re.search(r"Nodes searched:\s*(\d+)", output)

    if match is None:
        raise ValueError("Could not find node count in engine output.")

    return int(match.group(1))

def append_results(result):
    file_exists = RESULTS_FILE.exists() 

    with RESULTS_FILE.open(
        "a",
        newline="",
        encoding="utf-8",
    ) as file: 
        fieldnames = [
            "timestamp",
            "position",
            "fen",
            "side_to_move",
            "depth",
            "best_move",
            "time_seconds",
            "nodes",
            "nodes_per_second",
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerow(result)

def run_benchmark():
    for position in BENCHMARK_POSITIONS:
        fen = position["fen"]

        for depth in position["depths"]:
            board = chess.Board(fen)

            output = io.StringIO()

            start_time = time.perf_counter() 

            with redirect_stdout(output):
                best_move = find_best_move(
                    board, 
                    depth=depth, 
                    log_moves=False, 
                    log_nodes=True,
                )

            elapsed_time = time.perf_counter() - start_time

            nodes = extract_node_count(output.getvalue())
            nodes_per_second = nodes / elapsed_time

            result = {
                "timestamp": datetime.now().astimezone().isoformat(),
                "position": position["name"],
                "fen": position["fen"],
                "side_to_move": "white" if board.turn == chess.WHITE else "black",
                "depth": depth,
                "best_move": best_move.uci(),
                "time_seconds": f"{elapsed_time:.6f}",
                "nodes": nodes,
                "nodes_per_second": f"{nodes_per_second:.2f}",
            }

            append_results(result)

            print(
                f"{position['name']} | "
                f"depth={depth} | "
                f"move={best_move} | "
                f"nodes={nodes} | "
                f"time={elapsed_time:.6f}s | "
                f"NPS={nodes_per_second:.2f}"
            )

if __name__ == "__main__":
    run_benchmark() 
