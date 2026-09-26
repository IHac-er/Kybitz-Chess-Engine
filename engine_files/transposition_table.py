from dataclasses import dataclass 
from enum import Enum, auto 

import chess 

class TTFlag(Enum):
    EXACT = auto() 
    LOWERBOUND = auto() 
    UPPERBOUND = auto() 

@dataclass
class TTEntry: 
    depth: int
    score: float 
    flag: TTFlag
    best_move: chess.Move | None 

class TranspositionTable: 
    def __init__(self, max_size: int = 1_000_000):
        self._table: dict[int, TTEntry] = {} 
        self._max_size = max_size

    def probe(self, hash_value: int, depth: int, alpha: float, beta: float):
        entry = self._table.get(hash_value)

        if entry is None or entry.depth < depth:
            return None, entry.best_move if entry else None

        if entry.flag == TTFlag.EXACT:
            return entry.score, entry.best_move

        if entry.flag == TTFlag.LOWERBOUND and entry.score >= beta:
            return entry.score, entry.best_move

        if entry.flag == TTFlag.UPPERBOUND and entry.score <= alpha:
            return entry.score, entry.best_move

        return None, entry.best_move

    def store(self, hash_value: int, depth: int, score: float, flag: TTFlag, best_move):
        if len(self._table) >= self._max_size and hash_value not in self._table:
            self._table.pop(next(iter(self._table)))

        self._table[hash_value] = TTEntry(depth, score, flag, best_move)