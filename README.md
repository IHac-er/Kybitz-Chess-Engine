<div align="center">
  <img src="logo.png" alt="KyBitz Chess Engine Logo" width="100">

  <h3>KyBitz Chess Engine</h3>

  A free UCI chess engine (under development)
  <br> <br>
  [Report bug][issue-link]
  ·
  [Open a discussion][discussions-link]
  <br>
  ![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)
  [![License: GPL v3](https://shields.io)](https://gnu.org)
  ![Status](https://img.shields.io/badge/Status-Active-success)
</div>

---

# Overview

This project is a **homebrew Chess Engine** built entirely in **Python**.

It uses classical chess AI techniques including **Minimax**, **Alpha-Beta Pruning**, **Move Ordering**, and a handcrafted evaluation function to determine the strongest move from any legal position.

The goal of this project was to understand how modern chess engines search and evaluate positions rather than relying on machine learning.

---

# Features

- Minimax Search
- Alpha-Beta Pruning
- Move Ordering
- Material Evaluation
- Piece-Square Tables
- Legal move generation using `python-chess`

---

# Installation

Clone the repository.

```bash
git clone https://github.com/IHac-er/Kybitz-Chess-Engine.git
```

Enter the project.

```bash
cd Kybitz-Chess-Engine
```

---

# Running the Engine

Simply execute

```bash
python -m engine_files.engine
```

The CLI will launch.

---

# Technologies Used

- Python
- python-chess

---

# License

This project is licensed under the GNU License.

---

# Author

**Tharun R**

If you found this project interesting, consider giving it a ⭐.