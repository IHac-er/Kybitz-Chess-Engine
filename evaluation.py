import chess 

def evaluate_board(board):
    white_piece_count = chess.popcount(board.occupied_co[chess.WHITE])
    black_piece_count = chess.popcount(board.occupied_co[chess.BLACK])

    return white_piece_count - black_piece_count


# Testing 
def main():
    board = chess.Board() 
    print(evaluate_board(board))

if __name__ == "__main__":
    main() 