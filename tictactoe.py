"""
╔══════════════════════════════════════════════════════════════╗
║          NEON TACTICAL — Tic-Tac-Toe AI Engine              ║
║          Adversarial AI · Minimax · Futuristic UI           ║
╚══════════════════════════════════════════════════════════════╝
Author  : Taiyyab Jilani
Purpose : Internship-level Python GUI project demonstrating
          adversarial AI, Minimax algorithm, and modern UI/UX
"""

import tkinter as tk
from tkinter import font as tkfont
import math
import time
import random
import threading

# ─────────────────────────────────────────────
#  CONSTANTS & THEME
# ─────────────────────────────────────────────
BG_DARK     = "#050A14"
BG_PANEL    = "#0A1628"
BG_CARD     = "#0D1F3C"
NEON_CYAN   = "#00F5FF"
NEON_PINK   = "#FF2079"
NEON_GREEN  = "#00FF88"
NEON_YELLOW = "#FFE600"
NEON_PURPLE = "#BF5FFF"
TEXT_MAIN   = "#E8F4FD"
TEXT_DIM    = "#4A7FA5"
GRID_LINE   = "#1A3A5C"

X_COLOR     = NEON_CYAN
O_COLOR     = NEON_PINK
WIN_COLOR   = NEON_GREEN

BOARD_SIZE  = 3
CELL_SIZE   = 160
PADDING     = 20
BOARD_PX    = BOARD_SIZE * CELL_SIZE + (BOARD_SIZE + 1) * PADDING

# ─────────────────────────────────────────────
#  UTILITY: Minimax & Game Logic
# ─────────────────────────────────────────────

def check_winner(board):
    """Return 'X', 'O', 'draw', or None."""
    lines = [
        [0,1,2],[3,4,5],[6,7,8],   # rows
        [0,3,6],[1,4,7],[2,5,8],   # cols
        [0,4,8],[2,4,6]            # diagonals
    ]
    for line in lines:
        a,b,c = line
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], line
    if all(cell for cell in board):
        return 'draw', None
    return None, None

def get_available(board):
    return [i for i, v in enumerate(board) if v is None]

def minimax(board, depth, is_maximizing, alpha=-math.inf, beta=math.inf):
    """Alpha-beta pruned Minimax returning (score, move)."""
    winner, _ = check_winner(board)
    if winner == 'O':   return (10 - depth, None)
    if winner == 'X':   return (depth - 10, None)
    if winner == 'draw': return (0, None)

    best_move = None
    if is_maximizing:
        best_score = -math.inf
        for i in get_available(board):
            board[i] = 'O'
            score, _ = minimax(board, depth + 1, False, alpha, beta)
            board[i] = None
            if score > best_score:
                best_score, best_move = score, i
            alpha = max(alpha, best_score)
            if beta <= alpha:
                break
        return best_score, best_move
    else:
        best_score = math.inf
        for i in get_available(board):
            board[i] = 'X'
            score, _ = minimax(board, depth + 1, True, alpha, beta)
            board[i] = None
            if score < best_score:
                best_score, best_move = score, i
            beta = min(beta, best_score)
            if beta <= alpha:
                break
        return best_score, best_move

def ai_move(board, difficulty):
    """Return AI's chosen index based on difficulty."""
    available = get_available(board)
    if not available:
        return None

    if difficulty == 'Easy':
        # ~70% random, ~30% optimal
        if random.random() < 0.7:
            return random.choice(available)
        _, move = minimax(board[:], 0, True)
        return move

    elif difficulty == 'Medium':
        # Check immediate win/block, else random
        # Try to win
        for i in available:
            board[i] = 'O'
            w, _ = check_winner(board)
            board[i] = None
            if w == 'O':
                return i
        # Block human
        for i in available:
            board[i] = 'X'
            w, _ = check_winner(board)
            board[i] = None
            if w == 'X':
                return i
        return random.choice(available)

    else:  # Impossible
        _, move = minimax(board[:], 0, True)
        return move


# ─────────────────────────────────────────────
#  ANIMATED NEON CANVAS WIDGET
# ─────────────────────────────────────────────

class BoardCanvas(tk.Canvas):
    def __init__(self, parent, on_cell_click, **kwargs):
        super().__init__(parent, **kwargs)
        self.on_cell_click = on_cell_click
        self.board         = [None]*9
        self.win_line      = None
        self.game_over     = False
        self.anim_step     = 0
        self.symbol_anim   = {}   # cell_idx -> progress 0..1
        self.win_anim      = 0.0
        self.pulse_phase   = 0.0
        self.hover_cell    = None
        self._pulse_id     = None

        self.bind("<Motion>",         self._on_hover)
        self.bind("<Leave>",          self._on_leave)
        self.bind("<Button-1>",       self._on_click)
        self._start_pulse()

    # ── coordinate helpers ──────────────────
    def cell_rect(self, idx):
        row, col = divmod(idx, BOARD_SIZE)
        x1 = PADDING + col * (CELL_SIZE + PADDING)
        y1 = PADDING + row * (CELL_SIZE + PADDING)
        return x1, y1, x1 + CELL_SIZE, y1 + CELL_SIZE

    def xy_to_cell(self, x, y):
        for i in range(9):
            x1,y1,x2,y2 = self.cell_rect(i)
            if x1 < x < x2 and y1 < y < y2:
                return i
        return None

    # ── events ──────────────────────────────
    def _on_hover(self, e):
        c = self.xy_to_cell(e.x, e.y)
        if c != self.hover_cell:
            self.hover_cell = c
            self.redraw()

    def _on_leave(self, e):
        self.hover_cell = None
        self.redraw()

    def _on_click(self, e):
        c = self.xy_to_cell(e.x, e.y)
        if c is not None and not self.game_over and self.board[c] is None:
            self.on_cell_click(c)

    # ── pulse animation loop ─────────────────
    def _start_pulse(self):
        def tick():
            self.pulse_phase = (self.pulse_phase + 0.04) % (2 * math.pi)
            # advance symbol animations
            changed = False
            for idx in list(self.symbol_anim):
                self.symbol_anim[idx] = min(1.0, self.symbol_anim[idx] + 0.07)
                changed = True
            # advance win line animation
            if self.win_line and self.win_anim < 1.0:
                self.win_anim = min(1.0, self.win_anim + 0.04)
                changed = True
            self.redraw()
            self._pulse_id = self.after(30, tick)
        tick()

    # ── drawing ─────────────────────────────
    def redraw(self):
        self.delete("all")
        self._draw_grid()
        for i in range(9):
            self._draw_cell(i)
        if self.win_line and self.win_anim > 0:
            self._draw_win_line()

    def _glow_color(self, base_hex, intensity=0.5):
        """Return base color (glow is faked via layered drawing)."""
        return base_hex

    def _draw_grid(self):
        pulse = 0.5 + 0.5 * math.sin(self.pulse_phase)
        for row in range(BOARD_SIZE + 1):
            y = PADDING + row * (CELL_SIZE + PADDING) - PADDING // 2
            self.create_line(PADDING//2, y, BOARD_PX - PADDING//2, y,
                             fill=GRID_LINE, width=1)
        for col in range(BOARD_SIZE + 1):
            x = PADDING + col * (CELL_SIZE + PADDING) - PADDING // 2
            self.create_line(x, PADDING//2, x, BOARD_PX - PADDING//2,
                             fill=GRID_LINE, width=1)

    def _draw_cell(self, idx):
        x1,y1,x2,y2 = self.cell_rect(idx)
        is_hover = (idx == self.hover_cell and
                    self.board[idx] is None and
                    not self.game_over)

        # cell background
        fill = "#0D1F3C" if not is_hover else "#122540"
        for shrink, alpha_color in [(0, "#0D1F3C"), (2, fill)]:
            self.create_rectangle(x1+shrink, y1+shrink,
                                  x2-shrink, y2-shrink,
                                  fill=alpha_color, outline="")

        # border glow
        if is_hover:
            for i in range(3, 0, -1):
                self.create_rectangle(x1-i, y1-i, x2+i, y2+i,
                                      fill="", outline=NEON_CYAN,
                                      width=1)
        else:
            self.create_rectangle(x1, y1, x2, y2,
                                  fill="", outline="#1A3A5C", width=1)

        val = self.board[idx]
        prog = self.symbol_anim.get(idx, 1.0 if val else 0.0)

        if val == 'X':
            self._draw_X(x1, y1, x2, y2, prog)
        elif val == 'O':
            self._draw_O(x1, y1, x2, y2, prog)
        elif is_hover:
            # ghost preview
            self._draw_ghost(x1, y1, x2, y2)

    def _draw_X(self, x1, y1, x2, y2, prog):
        margin = 30
        cx, cy = (x1+x2)//2, (y1+y2)//2
        half = (CELL_SIZE//2 - margin) * prog

        for width, color in [(8, "#003060"), (4, "#005090"), (2, X_COLOR)]:
            self.create_line(cx - half, cy - half,
                             cx + half, cy + half,
                             fill=color, width=width,
                             capstyle=tk.ROUND)
            self.create_line(cx + half, cy - half,
                             cx - half, cy + half,
                             fill=color, width=width,
                             capstyle=tk.ROUND)

    def _draw_O(self, x1, y1, x2, y2, prog):
        margin = 28
        pad = margin
        ox1, oy1 = x1 + pad, y1 + pad
        ox2, oy2 = x2 - pad, y2 - pad

        # glow layers
        for ext, color, w in [(6,"#300020",8),(3,"#600040",5),(0,O_COLOR,3)]:
            extent = 359 * prog
            self.create_arc(ox1-ext, oy1-ext, ox2+ext, oy2+ext,
                            start=0, extent=extent,
                            style=tk.ARC, outline=color, width=w)

    def _draw_ghost(self, x1, y1, x2, y2):
        cx, cy = (x1+x2)//2, (y1+y2)//2
        half = CELL_SIZE//2 - 40
        self.create_line(cx-half, cy-half, cx+half, cy+half,
                         fill="#1A3A5C", width=2, dash=(4,4))
        self.create_line(cx+half, cy-half, cx-half, cy+half,
                         fill="#1A3A5C", width=2, dash=(4,4))

    def _draw_win_line(self):
        a, b, c = self.win_line
        x1a,y1a,x2a,y2a = self.cell_rect(a)
        x1c,y1c,x2c,y2c = self.cell_rect(c)
        sx = (x1a+x2a)//2
        sy = (y1a+y2a)//2
        ex = (x1c+x2c)//2
        ey = (y1c+y2c)//2

        # interpolate end point by win_anim progress
        dx, dy = ex - sx, ey - sy
        ex2 = int(sx + dx * self.win_anim)
        ey2 = int(sy + dy * self.win_anim)

        for width, color in [(10,"#002a00"),(6,"#00aa44"),(3, WIN_COLOR)]:
            self.create_line(sx, sy, ex2, ey2,
                             fill=color, width=width,
                             capstyle=tk.ROUND)

    # ── public API ───────────────────────────
    def place_symbol(self, idx, symbol):
        self.board[idx] = symbol
        self.symbol_anim[idx] = 0.0

    def show_win(self, line):
        self.win_line = line
        self.win_anim = 0.0
        self.game_over = True

    def show_draw(self):
        self.game_over = True

    def reset(self):
        self.board      = [None]*9
        self.win_line   = None
        self.win_anim   = 0.0
        self.game_over  = False
        self.symbol_anim= {}
        self.hover_cell = None
        self.redraw()


# ─────────────────────────────────────────────
#  MAIN APPLICATION
# ─────────────────────────────────────────────

class NeonTacToe:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("NEON TACTICAL — Adversarial AI Tic-Tac-Toe")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(False, False)

        # game state
        self.board       = [None]*9
        self.human       = 'X'
        self.ai          = 'O'
        self.difficulty  = tk.StringVar(value='Impossible')
        self.scores      = {'X': 0, 'O': 0, 'draw': 0}
        self.human_turn  = True
        self.game_active = False
        self.ai_thinking = False

        self._build_fonts()
        self._build_ui()
        self._start_new_game()

        # center on screen
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"+{(sw-w)//2}+{(sh-h)//2}")

    # ── fonts ────────────────────────────────
    def _build_fonts(self):
        self.f_title   = tkfont.Font(family="Courier New", size=22, weight="bold")
        self.f_sub     = tkfont.Font(family="Courier New", size=11)
        self.f_label   = tkfont.Font(family="Courier New", size=10, weight="bold")
        self.f_score   = tkfont.Font(family="Courier New", size=26, weight="bold")
        self.f_small   = tkfont.Font(family="Courier New", size=9)
        self.f_status  = tkfont.Font(family="Courier New", size=13, weight="bold")
        self.f_btn     = tkfont.Font(family="Courier New", size=10, weight="bold")

    # ── UI layout ────────────────────────────
    def _build_ui(self):
        # ── outer frame
        outer = tk.Frame(self.root, bg=BG_DARK, padx=24, pady=20)
        outer.pack()

        # ── TITLE BAR
        title_bar = tk.Frame(outer, bg=BG_DARK)
        title_bar.pack(fill=tk.X, pady=(0, 14))

        tk.Label(title_bar, text="◈ NEON TACTICAL",
                 font=self.f_title, fg=NEON_CYAN, bg=BG_DARK).pack(side=tk.LEFT)
        tk.Label(title_bar, text="adversarial AI engine v1.0",
                 font=self.f_small, fg=TEXT_DIM, bg=BG_DARK).pack(side=tk.LEFT, padx=(10,0), pady=(8,0))

        # ── MAIN ROW: left panel + board + right panel
        main_row = tk.Frame(outer, bg=BG_DARK)
        main_row.pack()

        self._build_left_panel(main_row)
        self._build_board_area(main_row)
        self._build_right_panel(main_row)

        # ── BOTTOM BAR
        bottom = tk.Frame(outer, bg=BG_DARK)
        bottom.pack(fill=tk.X, pady=(14, 0))
        tk.Label(bottom,
                 text="[ MINIMAX α-β PRUNING  ·  O(b^d) COMPLEXITY  ·  OPTIMAL PLAY GUARANTEED ]",
                 font=self.f_small, fg=TEXT_DIM, bg=BG_DARK).pack()

    def _build_left_panel(self, parent):
        panel = tk.Frame(parent, bg=BG_PANEL, width=190,
                         highlightbackground=GRID_LINE, highlightthickness=1)
        panel.pack(side=tk.LEFT, padx=(0,16), fill=tk.Y)
        panel.pack_propagate(False)

        def section(text):
            tk.Label(panel, text=text, font=self.f_label,
                     fg=NEON_YELLOW, bg=BG_PANEL).pack(pady=(14,4), padx=12, anchor='w')
            tk.Frame(panel, bg=NEON_YELLOW, height=1).pack(fill=tk.X, padx=12)

        # DIFFICULTY
        section("DIFFICULTY")
        for lvl, color in [("Easy", NEON_GREEN), ("Medium", NEON_YELLOW), ("Impossible", NEON_PINK)]:
            self._radio_btn(panel, lvl, color)

        # PLAYER
        section("YOU PLAY AS")
        self.side_var = tk.StringVar(value='X')
        for sym, col in [("X (goes first)", NEON_CYAN), ("O (goes second)", NEON_PINK)]:
            rb = tk.Radiobutton(panel, text=sym, variable=self.side_var,
                                value=sym[0], font=self.f_small,
                                fg=col, bg=BG_PANEL,
                                activeforeground=col, activebackground=BG_PANEL,
                                selectcolor=BG_DARK,
                                command=self._start_new_game)
            rb.pack(anchor='w', padx=20, pady=2)

        # CONTROLS
        section("CONTROLS")
        btn_data = [
            ("⟳  NEW GAME",    NEON_CYAN,   self._start_new_game),
            ("◎  RESET SCORE", NEON_PURPLE,  self._reset_scores),
        ]
        for text, color, cmd in btn_data:
            self._neon_button(panel, text, color, cmd)

        # AI INFO
        section("AI STATUS")
        self.ai_status_lbl = tk.Label(panel, text="● STANDBY",
                                      font=self.f_small, fg=NEON_GREEN, bg=BG_PANEL)
        self.ai_status_lbl.pack(anchor='w', padx=14, pady=4)

        self.ai_depth_lbl = tk.Label(panel, text="depth : 0",
                                     font=self.f_small, fg=TEXT_DIM, bg=BG_PANEL)
        self.ai_depth_lbl.pack(anchor='w', padx=14)

        self.ai_nodes_lbl = tk.Label(panel, text="nodes : 0",
                                     font=self.f_small, fg=TEXT_DIM, bg=BG_PANEL)
        self.ai_nodes_lbl.pack(anchor='w', padx=14)

        tk.Frame(panel, bg=BG_PANEL).pack(expand=True)  # spacer

    def _build_board_area(self, parent):
        col = tk.Frame(parent, bg=BG_DARK)
        col.pack(side=tk.LEFT)

        # status bar
        self.status_var = tk.StringVar(value="")
        self.status_lbl = tk.Label(col, textvariable=self.status_var,
                                   font=self.f_status, fg=NEON_CYAN, bg=BG_DARK,
                                   width=32, anchor='center')
        self.status_lbl.pack(pady=(0, 10))

        # board canvas
        self.canvas = BoardCanvas(
            col,
            on_cell_click=self._human_move,
            width=BOARD_PX, height=BOARD_PX,
            bg=BG_DARK, highlightthickness=0
        )
        self.canvas.pack()

        # turn indicator row
        ind_row = tk.Frame(col, bg=BG_DARK)
        ind_row.pack(pady=(10,0), fill=tk.X)

        self.x_indicator = tk.Frame(ind_row, bg=BG_DARK)
        self.x_indicator.pack(side=tk.LEFT, expand=True)
        tk.Label(self.x_indicator, text="[ X ]", font=self.f_label,
                 fg=NEON_CYAN, bg=BG_DARK).pack()
        self.x_dot = tk.Label(self.x_indicator, text="▲",
                              font=self.f_small, fg=NEON_CYAN, bg=BG_DARK)
        self.x_dot.pack()

        tk.Label(ind_row, text="VS", font=self.f_label,
                 fg=TEXT_DIM, bg=BG_DARK).pack(side=tk.LEFT, expand=True)

        self.o_indicator = tk.Frame(ind_row, bg=BG_DARK)
        self.o_indicator.pack(side=tk.LEFT, expand=True)
        tk.Label(self.o_indicator, text="[ O ]", font=self.f_label,
                 fg=NEON_PINK, bg=BG_DARK).pack()
        self.o_dot = tk.Label(self.o_indicator, text="▲",
                              font=self.f_small, fg=NEON_PINK, bg=BG_DARK)
        self.o_dot.pack()

    def _build_right_panel(self, parent):
        panel = tk.Frame(parent, bg=BG_PANEL, width=190,
                         highlightbackground=GRID_LINE, highlightthickness=1)
        panel.pack(side=tk.LEFT, padx=(16,0), fill=tk.Y)
        panel.pack_propagate(False)

        def section(text):
            tk.Label(panel, text=text, font=self.f_label,
                     fg=NEON_YELLOW, bg=BG_PANEL).pack(pady=(14,4), padx=12, anchor='w')
            tk.Frame(panel, bg=NEON_YELLOW, height=1).pack(fill=tk.X, padx=12)

        # SCOREBOARD
        section("SCOREBOARD")

        score_items = [
            ("YOU  (X)", 'X', NEON_CYAN),
            ("AI   (O)", 'O', NEON_PINK),
            ("DRAWS   ", 'draw', NEON_YELLOW),
        ]
        self.score_labels = {}
        for label, key, color in score_items:
            row = tk.Frame(panel, bg=BG_PANEL)
            row.pack(fill=tk.X, padx=14, pady=3)
            tk.Label(row, text=label, font=self.f_small,
                     fg=color, bg=BG_PANEL, width=10, anchor='w').pack(side=tk.LEFT)
            lbl = tk.Label(row, text="0", font=self.f_score,
                           fg=color, bg=BG_PANEL, width=3, anchor='e')
            lbl.pack(side=tk.RIGHT)
            self.score_labels[key] = lbl

        # MOVE LOG
        section("MOVE LOG")
        log_frame = tk.Frame(panel, bg=BG_DARK, height=130,
                             highlightbackground=GRID_LINE, highlightthickness=1)
        log_frame.pack(fill=tk.X, padx=12, pady=6)
        log_frame.pack_propagate(False)

        self.log_text = tk.Text(log_frame, bg=BG_DARK, fg=TEXT_DIM,
                                font=self.f_small, state=tk.DISABLED,
                                wrap=tk.WORD, bd=0, relief=tk.FLAT,
                                insertbackground=NEON_CYAN)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # ALGORITHM INFO
        section("ALGORITHM")
        algo_text = (
            "Minimax with\n"
            "α-β Pruning\n\n"
            "Impossible mode\n"
            "evaluates every\n"
            "reachable game\n"
            "state optimally.\n\n"
            "Guaranteed: AI\n"
            "never loses."
        )
        tk.Label(panel, text=algo_text, font=self.f_small,
                 fg=TEXT_DIM, bg=BG_PANEL, justify=tk.LEFT).pack(padx=14, pady=4, anchor='w')

        tk.Frame(panel, bg=BG_PANEL).pack(expand=True)

    # ── helper widgets ───────────────────────
    def _radio_btn(self, parent, value, color):
        rb = tk.Radiobutton(parent, text=value, variable=self.difficulty,
                            value=value, font=self.f_small,
                            fg=color, bg=BG_PANEL,
                            activeforeground=color, activebackground=BG_PANEL,
                            selectcolor=BG_DARK,
                            command=self._start_new_game)
        rb.pack(anchor='w', padx=20, pady=2)

    def _neon_button(self, parent, text, color, command):
        btn = tk.Button(parent, text=text, font=self.f_btn,
                        fg=color, bg=BG_CARD,
                        activeforeground=BG_DARK, activebackground=color,
                        relief=tk.FLAT, bd=0, cursor='hand2',
                        padx=10, pady=6, command=command)
        btn.pack(fill=tk.X, padx=12, pady=3)
        btn.bind("<Enter>", lambda e, b=btn, c=color: b.config(bg=c, fg=BG_DARK))
        btn.bind("<Leave>", lambda e, b=btn, c=color: b.config(bg=BG_CARD, fg=c))

    # ── game flow ────────────────────────────
    def _start_new_game(self):
        self.board       = [None]*9
        self.game_active = True
        self.ai_thinking = False

        self.human = self.side_var.get()
        self.ai    = 'O' if self.human == 'X' else 'X'

        self.canvas.reset()
        self._log_clear()
        self._log(f"── New Game ──")
        self._log(f"You: {self.human}  |  AI: {self.ai}")
        self._log(f"Mode: {self.difficulty.get()}")

        # X always goes first
        if self.human == 'X':
            self.human_turn = True
            self._set_status("YOUR TURN  ▸  Place X", NEON_CYAN)
        else:
            self.human_turn = False
            self._set_status("AI THINKING...", NEON_PINK)
            self.root.after(600, self._ai_go)

        self._update_turn_indicators()

    def _human_move(self, idx):
        if not self.game_active or not self.human_turn or self.ai_thinking:
            return
        self._place(idx, self.human)
        result, line = check_winner(self.board)
        if result:
            self._end_game(result, line)
        else:
            self.human_turn = False
            self._set_status("AI THINKING...", NEON_PINK)
            self._update_turn_indicators()
            self._set_ai_status("COMPUTING", NEON_YELLOW)
            self.root.after(300, self._ai_go)

    def _ai_go(self):
        if not self.game_active:
            return
        self.ai_thinking = True

        def think():
            t0    = time.time()
            diff  = self.difficulty.get()
            b     = self.board[:]
            move  = ai_move(b, diff)
            elapsed = time.time() - t0
            delay = max(0, int((0.5 - elapsed) * 1000))
            self.root.after(delay, lambda: self._ai_place(move))

        threading.Thread(target=think, daemon=True).start()

    def _ai_place(self, idx):
        self.ai_thinking = False
        if not self.game_active or idx is None:
            return
        self._place(idx, self.ai)
        self._set_ai_status("STANDBY", NEON_GREEN)
        result, line = check_winner(self.board)
        if result:
            self._end_game(result, line)
        else:
            self.human_turn = True
            self._set_status("YOUR TURN  ▸  Place " + self.human, NEON_CYAN)
            self._update_turn_indicators()

    def _place(self, idx, symbol):
        self.board[idx] = symbol
        self.canvas.place_symbol(idx, symbol)
        row, col = divmod(idx, 3)
        self._log(f"{'YOU' if symbol==self.human else 'AI ':3s}  →  [{row+1},{col+1}]")

    def _end_game(self, result, line):
        self.game_active = False
        self.canvas.game_over = True
        if result == self.human:
            self.scores['X'] += 1
            msg, color = "YOU WIN!  ◈  WELL PLAYED", NEON_GREEN
            self._log("◈ RESULT: YOU WIN!")
        elif result == self.ai:
            self.scores['O'] += 1
            msg, color = "AI WINS  ▸  OPTIMAL PLAY", NEON_PINK
            self._log("◈ RESULT: AI WINS")
        else:
            self.scores['draw'] += 1
            msg, color = "DRAW  ◈  PERFECT GAME", NEON_YELLOW
            self._log("◈ RESULT: DRAW")

        if line:
            self.canvas.show_win(line)
        else:
            self.canvas.show_draw()

        self._set_status(msg, color)
        self._update_scores()
        self._update_turn_indicators(done=True)
        self._set_ai_status("STANDBY", NEON_GREEN)

    # ── UI helpers ───────────────────────────
    def _set_status(self, text, color=NEON_CYAN):
        self.status_var.set(text)
        self.status_lbl.config(fg=color)

    def _set_ai_status(self, text, color):
        prefix = {"COMPUTING": "◉", "STANDBY": "●"}.get(text, "●")
        self.ai_status_lbl.config(text=f"{prefix} {text}", fg=color)

    def _update_scores(self):
        for key, lbl in self.score_labels.items():
            lbl.config(text=str(self.scores[key]))

    def _update_turn_indicators(self, done=False):
        if done:
            self.x_dot.config(text="")
            self.o_dot.config(text="")
            return
        if self.human_turn:
            self.x_dot.config(text="▲" if self.human=='X' else "")
            self.o_dot.config(text="▲" if self.human=='O' else "")
        else:
            self.x_dot.config(text="" if self.human=='X' else "▲")
            self.o_dot.config(text="" if self.human=='O' else "▲")

    def _reset_scores(self):
        self.scores = {'X':0,'O':0,'draw':0}
        self._update_scores()
        self._log("── Scores Reset ──")

    def _log(self, text):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, text + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def _log_clear(self):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete('1.0', tk.END)
        self.log_text.config(state=tk.DISABLED)

    # ── run ──────────────────────────────────
    def run(self):
        self.root.mainloop()


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    app = NeonTacToe()
    app.run()
