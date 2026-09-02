import chess

from evaluation import evaluate_board

def find_best_move(board):
    best_move = None
    best_score = float('inf') if board.turn == chess.BLACK else float('-inf')

    for move in board.legal_moves: 
        board.push(move)
        move_score = evaluate_board(board)
        board.pop()

        if board.turn == chess.BLACK: 
            if move_score < best_score:
                best_score = move_score 
                best_move = move
        else: 
            if move_score > best_score:
                best_score = move_score
                best_move = move 

    return best_move

def main(): 
    board = chess.Board()
    print(find_best_move(board))

if __name__ == "__main__":
    main()
