import chess
import time 

from engine_files.core import Engine
from engine_files.evaluation import MaterialEvaluator
from engine_files.search import Searcher, SearchConfig

def read_board() -> chess.Board: 
    while True: 
        try: 
            return chess.Board(input("Enter the FEN: "))
        except ValueError: 
            print("Invalid FEN")

def run_loop(engine: Engine) -> None: 
    while True: 
        board = read_board() 
        start = time.perf_counter() 
        move = engine.best_move(board)
        print(f"{move}, Time Taken: {time.perf_counter() - start:.2f}s")

def main() -> None:
    searcher = Searcher(MaterialEvaluator(), log=print, config=SearchConfig())
    run_loop(Engine(searcher))

if __name__ == "__main__":
    main()