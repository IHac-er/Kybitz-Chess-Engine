<div align="center">
  <img src="logo.png" alt="KyBitz Chess Engine Logo" width="250">

  <h1>KyBitz</h1>
  <p><i>A homebrew UCI-style chess engine, built from scratch in Python.</i></p>

  ![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
  ![License](https://img.shields.io/badge/License-GPL--3.0-blue?style=for-the-badge)
  ![Status](https://img.shields.io/badge/Status-Active%20Development-success?style=for-the-badge)
  ![Tests](https://img.shields.io/badge/Tests-Passing-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)

</div>

---

## Overview

KyBitz is a chess engine written entirely in Python, built from first principles rather than assembled from existing engine code. It implements the same category of techniques found in engines like Stockfish — alpha-beta search, transposition tables, iterative deepening, tapered evaluation — scaled to a solo, from-scratch learning project rather than a decades-old codebase with a team behind it.

The goal isn't to beat Stockfish. It's to understand, by building, *why* engines search and evaluate the way they do — and to do it with the same engineering discipline a serious engine deserves: every feature benchmarked before and after, every core algorithm (Zobrist hashing, in particular) verified against a brute-force reference, and a clean git history with one feature per branch.

Board representation, legal move generation, and rules enforcement are delegated to [`python-chess`](https://github.com/niklasf/python-chess). Everything else — search, evaluation, move ordering, hashing, caching — is original.

## Features

- **Alpha-beta search** with iterative deepening (depth 1, 2, 3... reusing each shallower pass to improve move ordering at the next depth)
- **Time-budgeted search** with a guaranteed minimum depth floor, so the engine never returns an under-cooked move under time pressure
- **Quiescence search** at leaf nodes — a captures-only extension to avoid misjudging tactical exchanges (the horizon effect)
- **Zobrist hashing**, incrementally updated on every push/pop, verified against from-scratch recomputation across quiet moves, captures, both castling sides, en passant, and promotions
- **Transposition table** with alpha-beta bound flags (`EXACT` / `LOWERBOUND` / `UPPERBOUND`), root-level caching, and an early-exit shortcut on exact root hits
- **Tapered evaluation** using PeSTO piece-square tables, blended between middlegame and endgame values based on remaining material
- **Move ordering**: MVV-LVA-style capture scoring, promotion and check bonuses, TT-move-first ordering
- Full test suite (unit + a 5,000+ mate-in-one regression suite) and a dedicated benchmark harness tracking node counts and NPS across six categorized positions

## Installation

```bash
git clone https://github.com/IHac-er/Kybitz-Chess-Engine.git
cd Kybitz-Chess-Engine
pip install -r requirements.txt
```

## Usage

```bash
python -m engine_files.engine
```

Launches an interactive CLI: paste a FEN, get the engine's best move and the time it took. The session keeps one `Searcher` alive throughout, so the transposition table accumulates value move over move.

## Testing & Benchmarking

```bash
pytest
```

Unit tests cover every module in isolation (evaluation, move ordering, search behavior, Zobrist/delta equivalence). `tests/integration/test_mate_in_one.py` runs the full engine against ~5,000 real mate-in-one puzzles as the primary correctness regression — used after every search or evaluation change.

`benchmark.py` is a separate, lightweight harness (not part of the pytest suite) that runs six hand-picked positions — opening, quiet middlegame, tactical middlegame, open middlegame, endgame, and a draw-adjacent position — recording depth reached, nodes searched, and nodes-per-second to `results.csv`. Every major feature in this engine (quiescence, TT, iterative deepening, PST) was validated here before being kept, not just assumed to help.

## Performance Goals

| Target | Status |
|---|---|
| Search depth ≥ 10 plies on any position | In progress |
| Average time per move < 5s | In progress |
| Catch ~90–95% of tactics | In progress |

## Roadmap

- [ ] Incremental evaluation (currently recomputed from scratch every node — the single biggest planned speedup)
- [ ] Killer moves + history heuristic for move ordering
- [ ] Null-move pruning
- [ ] Late move reductions (LMR)
- [ ] Remaining evaluation terms: bishop pair, king safety, pawn structure, mobility
- [ ] Draw detection: 75-move rule, fivefold/threefold repetition, claimable-draw handling

<details>
<summary><b>Known limitations</b></summary>

- Time budget is only checked *between* completed depths, not mid-depth — a single expensive depth can overshoot the configured budget.
- Transposition table eviction is currently a crude FIFO, not depth-preferred.
- No draw-by-repetition detection yet — in one test game, with a winning material edge and a fully deterministic search, the engine repeated the same move indefinitely once the position cycled, since nothing distinguished "repeating" from "making progress."
- Evaluation is material + tapered PST only — no king safety, pawn structure, or mobility scoring yet, which is believed to be directly related to the repetition issue above.

</details>

## Contributing

This is a solo learning project, but not a closed one. If you'd like to help push the engine's search or evaluation forward — killer moves, null-move pruning, pawn structure scoring, or anything on the roadmap above — open an issue or a PR. Bug reports and benchmark results on positions where the engine misbehaves are just as welcome as code.

## License

Distributed under the [GPL-3.0 License](https://github.com/IHac-er/Kybitz-Chess-Engine/blob/main/LICENSE).

## Author

**Tharun R** ([@IHac-er](https://github.com/IHac-er))

If this project is interesting to you, a ⭐ genuinely helps.

---

> **A note on reuse:** contributions that improve the engine's search or evaluation, or usage of KyBitz as a component in your own application (calling into it, wrapping it, building on top of it), are welcome and appreciated. Copying the source wholesale to ship as a separate, unmodified "new" engine is not what this license is meant to enable — contribute back, or build *with* it, rather than *around* it.