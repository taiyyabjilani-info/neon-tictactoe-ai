# neon-tictactoe-ai
# ◈ NEON TACTICAL — Adversarial AI Tic-Tac-Toe

**Internship-level Python GUI project** demonstrating adversarial AI, the Minimax algorithm, and modern UI/UX design.

---

## Features

| Feature | Details |
|---|---|
| 🤖 AI Engine | Minimax with Alpha-Beta Pruning |
| 🎮 Difficulty | Easy / Medium / Impossible |
| 🎨 Theme | Futuristic dark neon with glow FX |
| 📊 Score Tracking | Live win/loss/draw scoreboard |
| 🎬 Animations | Symbol draw-in, winning line sweep |
| 📋 Move Log | Timestamped coordinate history |
| 🔁 Controls | New Game, Reset Score, Side Select |

---

## How to Run

```bash
python tictactoe.py
```

> **Requirements**: Python 3.8+ with Tkinter (bundled with standard Python installations)

---

## Difficulty Modes

| Mode | Behaviour |
|---|---|
| **Easy** | 70% random moves, 30% optimal — beatable |
| **Medium** | Wins/blocks immediately, else random — sometimes beatable |
| **Impossible** | Full Minimax recursion — never loses |

---

## Algorithm Details

### Minimax with Alpha-Beta Pruning

```
minimax(board, depth, is_maximizing, α=-∞, β=+∞)
 ├── Terminal: return score
 ├── Maximizing (AI / O):
 │   └── pick move with highest score, prune when β ≤ α
 └── Minimizing (Human / X):
     └── pick move with lowest score, prune when β ≤ α
```

**Scoring**:
- AI wins → `+10 - depth` (prefer faster wins)
- Human wins → `depth - 10` (prefer slower losses)
- Draw → `0`

**Why Alpha-Beta Pruning?**
At depth 9 (full game), pure Minimax evaluates up to 9! = 362,880 nodes. Alpha-beta pruning typically reduces this to ~O(b^(d/2)), making it near-instant.

---

## Project Structure

```
tictactoe.py
├── CONSTANTS & THEME         — All colors, fonts, sizing
├── check_winner()            — Win/draw detection
├── minimax()                 — Recursive AI with α-β
├── ai_move()                 — Difficulty dispatcher
├── BoardCanvas               — Animated Tk Canvas widget
│   ├── cell_rect()           — Coordinate math
│   ├── _draw_X/O/grid()      — Neon glow rendering
│   ├── _draw_win_line()      — Animated sweep
│   └── _start_pulse()        — 30fps animation loop
└── NeonTacToe                — Main application
    ├── _build_ui()           — Layout builder
    ├── _human_move()         — Click handler
    ├── _ai_go()              — Threaded AI dispatch
    └── _end_game()           — Result + animations
```

---

## Skills Demonstrated

- **Adversarial AI** — Two-player zero-sum game solving
- **Recursive algorithms** — Minimax with memoizable structure
- **Python OOP** — Clean class hierarchy
- **Tkinter GUI** — Canvas drawing, events, animation loops
- **Threading** — Non-blocking AI computation
- **UI/UX Design** — Dark neon theme, hover states, transitions

---

*Built by Taiyyab Jilani · B.Tech CSE AI/ML*
