import chess
import time 

from engine_files.search import find_best_move

def main():
    while True: 
        fen = input("Enter the FEN: ")

        try:
            board = chess.Board(fen)
        except ValueError:
            print("Invalid FEN")
            continue 

        start = time.time()
        move = find_best_move(board)
        print(f"{move}, Time: {time.time() - start:.2f}s")

if __name__ == "__main__":
    main()