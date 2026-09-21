import chess

from engine_files.search import Searcher

class Engine: 
    def __init__(self, searcher: Searcher) -> None: 
        self._searcher = searcher

    def best_move(self, board: chess.Board) -> chess.Move | None: 
        return self._searcher.find_best_move(board)