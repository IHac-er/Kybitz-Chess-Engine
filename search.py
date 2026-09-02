import chess

from evaluation import evaluate_board

def find_best_move(board, depth=2):
    best_move = None
    best_score = float('inf') if board.turn == chess.BLACK else float('-inf')

    for move in board.legal_moves: 
        board.push(move)
        move_score = minimax(board, depth - 1)
        board.pop()

        print(f"{move} -> {move_score}")

        if board.turn == chess.BLACK: 
            if move_score < best_score:
                best_score = move_score 
                best_move = move
        else: 
            if move_score > best_score:
                best_score = move_score
                best_move = move 

    return best_move

def minimax(board, depth):
    if board.is_game_over():
        return evaluate_board(board)

    if depth == 0: 
        return evaluate_board(board)

    if board.turn == chess.WHITE: 
        maximum_score_seen = float('-inf')

        for move in board.legal_moves:
            board.push(move)
            current_move_score = minimax(board, depth - 1)
            board.pop() 

            maximum_score_seen = max(maximum_score_seen, current_move_score)

        return maximum_score_seen

    else: 
        minimum_score_seen = float('inf')

        for move in board.legal_moves: 
            board.push(move)
            current_move_score = minimax(board, depth - 1)
            board.pop() 

            minimum_score_seen = min(minimum_score_seen, current_move_score)

        return minimum_score_seen

# Testing    
def main(): 
    board = chess.Board("rnbqkb1r/pppp1ppp/5n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 0 1") 
    print(find_best_move(board))

if __name__ == "__main__":
    main()
