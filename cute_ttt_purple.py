import tkinter as tk
from tkinter import messagebox

# ---------------------- Bright Kid-Friendly Theme ----------------------
THEME = {
    "bg": "#A8D7E4",         # warm cream background
    "panel": "#FFFFFF",      # panels / board background
    "accent1": "#C92E55",    # strawberry pink
    "accent2": "#3C9F64",    # mint green
    "accent3": "#F3E273",    # sunny yellow
    "muted": "#9DBED9",      # soft blue
    "text": "#263238",       # near-black for strong contrast
    "cell_border": "#3F3D39",# soft border
    "cell_active": "#BEAB85",
}


# ---------------------- Responsive Game Cell ----------------------
class GameCell(tk.Button):
    def __init__(self, master, idx, on_click, theme=THEME, **kwargs):
        super().__init__(
            master,
            text="",
            font=("Comic Sans MS", 24, "bold"),
            fg=theme["text"],
            bg=theme["panel"],
            activebackground=theme["cell_active"],
            bd=0,
            relief="flat",
            highlightthickness=2,
            highlightbackground=theme["cell_border"],
            command=lambda i=idx: on_click(i),
            cursor="hand2",
        )
        # Apply any overrides passed in (bg, highlightthickness, bd, relief, etc.)
        if kwargs:
            self.config(**kwargs)

        self.idx = idx


    def set_symbol(self, sym, theme=THEME):
        if sym == "X":
            self.config(
            text="X",
            fg=theme["accent1"],
            disabledforeground=theme["accent1"],
            font=("Comic Sans MS", 30, "bold")  # bigger and bold
        )
        elif sym == "O":
            self.config(
            text="O",
            fg=theme["accent2"],
            disabledforeground=theme["accent2"],
            font=("Comic Sans MS", 30, "bold")  # bigger and bold
        )
        else:
            self.config(text="", font=("Comic Sans MS", 24, "bold"))


# ---------------------- Views ----------------------

class HomeView(tk.Frame):
    def __init__(self, root, on_play_ai, on_play_pvp, on_rules):
        super().__init__(root, bg=THEME["bg"])
        self.root = root

        top = tk.Frame(self, bg=THEME["bg"])
        top.pack(fill="both", expand=False, pady=(24,8))

        title = tk.Label(top, text="Tic-Tac-Toe", bg=THEME["bg"], fg=THEME["text"],
                         font=("Comic Sans MS", 34, "bold"))
        title.pack()

        subtitle = tk.Label(top, text="Playful · Bright · For Kids",
                            bg=THEME["bg"], fg=THEME["muted"], font=("Segoe UI", 12))
        subtitle.pack(pady=(6,14))

        card = tk.Frame(self, bg=THEME["panel"], bd=0, relief="ridge", highlightthickness=0)
        card.pack(padx=20, pady=10, fill="both", expand=False)

        card_inner = tk.Frame(card, bg=THEME["panel"], padx=20, pady=20)
        card_inner.pack()

        btn_ai = tk.Button(card_inner, text="Play Solo (vs AI)", font=("Comic Sans MS", 14, "bold"),
                           bg=THEME["accent3"], fg=THEME["text"], bd=0, relief="raised",
                           activebackground="#FFE7B0", padx=12, pady=8, command=on_play_ai, cursor="hand2")
        btn_ai.pack(fill="x", pady=6)

        btn_pvp = tk.Button(card_inner, text="Play with a Friend", font=("Comic Sans MS", 14, "bold"),
                            bg=THEME["accent2"], fg=THEME["text"], bd=0, relief="raised",
                            activebackground="#BFF8D9", padx=12, pady=8, command=on_play_pvp, cursor="hand2")
        btn_pvp.pack(fill="x", pady=6)

        btn_rules = tk.Button(card_inner, text="Game Rules", font=("Comic Sans MS", 14, "bold"),
                              bg=THEME["accent1"], fg=THEME["text"], bd=0, relief="raised",
                              activebackground="#FFC7D7", padx=12, pady=8, command=on_rules, cursor="hand2")
        btn_rules.pack(fill="x", pady=6)

        # spacer
        tk.Label(self, bg=THEME["bg"]).pack(expand=True, fill="both")

class RulesView(tk.Frame):
    def __init__(self, root, on_back):
        super().__init__(root, bg=THEME["bg"])
        top = tk.Frame(self, bg=THEME["bg"])
        top.pack(fill="x", pady=8)
        back_btn = tk.Button(top, text="← Back", command=on_back, bg=THEME["panel"],
                             fg=THEME["text"], bd=0, padx=10, pady=6, cursor="hand2")
        back_btn.pack(anchor="w", padx=8)

        title = tk.Label(self, text="Game Rules", bg=THEME["bg"], fg=THEME["text"],
                         font=("Comic Sans MS", 22, "bold"))
        title.pack(pady=(6,12))

        rules_card = tk.Frame(self, bg=THEME["panel"], padx=16, pady=12)
        rules_card.pack(padx=20, pady=6, fill="both", expand=True)

        rules = [
            ("WIN", "Get 3 marks in a row — horizontally, vertically, or diagonally."),
            ("DEFEAT", "If your opponent gets 3 in a row first, you lose."),
            ("DRAW", "If the board fills with no 3 in a row, it's a draw."),
        ]
        for h, d in rules:
            tk.Label(rules_card, text=h, bg=THEME["panel"], fg=THEME["text"],
                     font=("Comic Sans MS", 14, "bold")).pack(anchor="w", pady=(8,0))
            tk.Label(rules_card, text=d, bg=THEME["panel"], fg=THEME["muted"],
                     font=("Segoe UI", 11), wraplength=420, justify="left").pack(anchor="w")

class GameView(tk.Frame):
    def __init__(self, root, on_home, on_rules):
        super().__init__(root, bg=THEME["bg"])
        self.on_home = on_home
        self.on_rules = on_rules

        self.mode = "AI"
        self.current_symbol = "X"
        self.board = [""] * 9
        self.cells = [None] * 9
        self.score = {"X":0, "O":0}
        self.solo_symbol = "X"

        # Top controls
        top = tk.Frame(self, bg=THEME["bg"])
        top.pack(fill="x", pady=6)

        home_btn = tk.Button(top, text="⌂", command=self._go_home, bg=THEME["panel"],
                             fg=THEME["text"], bd=0, padx=8, pady=6, cursor="hand2")
        home_btn.pack(side="left", padx=8)

        mode_label = tk.Label(top, text="Easy Mode", bg=THEME["bg"], fg=THEME["text"],
                              font=("Comic Sans MS", 14, "bold"))
        mode_label.pack(side="left", padx=8)

        # Score area
        score_frame = tk.Frame(top, bg=THEME["bg"])
        score_frame.pack(side="right", padx=8)
        self.you_var = tk.StringVar(value="0")
        self.op_var = tk.StringVar(value="0")
        you_label = tk.Label(score_frame, text="You", bg=THEME["bg"], fg=THEME["muted"], font=("Segoe UI", 10))
        you_label.grid(row=0, column=0, sticky="e")
        self.you_score = tk.Label(score_frame, textvariable=self.you_var, bg=THEME["bg"], fg=THEME["accent1"], font=("Comic Sans MS", 14, "bold"))
        self.you_score.grid(row=1, column=0, sticky="e", padx=(0,8))
        bot_label = tk.Label(score_frame, text="Bot", bg=THEME["bg"], fg=THEME["muted"], font=("Segoe UI", 10))
        bot_label.grid(row=0, column=1, sticky="e")
        self.bot_score = tk.Label(score_frame, textvariable=self.op_var, bg=THEME["bg"], fg=THEME["accent2"], font=("Comic Sans MS", 14, "bold"))
        self.bot_score.grid(row=1, column=1, sticky="e")

        # Board frame (center)
        self.board_container = tk.Frame(self, bg=THEME["bg"])
        self.board_container.pack(expand=True, fill="both", padx=18, pady=8)

        board_panel = tk.Frame(self.board_container, bg=THEME["panel"], bd=0)
        board_panel.pack(expand=True, fill="both", padx=16, pady=16)

        # configure grid on board_panel for 3x3
        
        for r in range(3):
            board_panel.rowconfigure(r, weight=1, uniform="row")
        for c in range(3):
            board_panel.columnconfigure(c, weight=1, uniform="col")

        idx = 0
        for r in range(3):
            for c in range(3):
                cell = GameCell(board_panel, idx, self._on_cell,
                bg="white",                # cell background
                highlightbackground="#000", # black border
                highlightthickness=3,       # thick border
                bd=2,                       # internal border
                relief="solid")             # solid border style
                cell.grid(row=r, column=c, sticky="nsew", padx=0, pady=0)

                self.cells[idx] = cell
                idx += 1

        

        # Controls
        ctrl = tk.Frame(self, bg=THEME["bg"])
        ctrl.pack(fill="x", pady=10)
        reset_btn = tk.Button(ctrl, text="↺ Reset Game", command=self.reset_board, bg=THEME["accent3"],
                              fg=THEME["text"], bd=0, padx=10, pady=8, cursor="hand2")
        reset_btn.pack(side="left", padx=12)
        rules_btn = tk.Button(ctrl, text="Game Rules", command=self.on_rules, bg=THEME["accent1"],
                              fg=THEME["text"], bd=0, padx=10, pady=8, cursor="hand2")
        rules_btn.pack(side="right", padx=12)

        # status
        self.status = tk.Label(self, text="Your turn (X)", bg=THEME["bg"], fg=THEME["text"], font=("Comic Sans MS", 14))
        self.status.pack(pady=(0,12))

        # responsiveness: change font sizes on resize
        self.bind("<Configure>", self._on_resize)

    # ---------------------- Layout helpers ----------------------
    def _on_resize(self, event):
        # choose font size based on board_panel inner size
        try:
            panel = self.board_container.winfo_children()[0]  # board_panel
            w = panel.winfo_width()
            h = panel.winfo_height()
            if w <= 0 or h <= 0:
                return
            # cell size roughly
            cell_size = min((w - 48) / 3, (h - 48) / 3)
            font_size = max(14, int(cell_size * 0.45))
            small_font = max(10, int(font_size * 0.45))
            for btn in self.cells:
                btn.config(font=("Comic Sans MS", font_size, "bold"))
            self.status.config(font=("Comic Sans MS", max(12, int(font_size*0.45)), "bold"))
            self.you_score.config(font=("Comic Sans MS", small_font, "bold"))
            self.bot_score.config(font=("Comic Sans MS", small_font, "bold"))
        except Exception:
            pass

    # ---------------------- Game logic ----------------------
    def _on_cell(self, idx):
        if self.board[idx] != "":
            return
        if self.mode == "AI":
            if self.current_symbol != self.solo_symbol:
                return
            self._place(idx, self.solo_symbol)
            if self._post_move_check(self.solo_symbol):
                return
            self.current_symbol = "O"
            self.status.config(text="AI's turn (O)")
            self.after(250, self._ai_move)
        else:
            sym = self.current_symbol
            self._place(idx, sym)
            if self._post_move_check(sym):
                return
            self.current_symbol = "O" if sym == "X" else "X"
            self.status.config(text=f"Player {self.current_symbol}'s turn")

    def _place(self, idx, symbol):
        self.board[idx] = symbol
        self.cells[idx].set_symbol(symbol)
        self.cells[idx].config(state="disabled")

    def _post_move_check(self, sym):
        if self._check_win(sym):
            who = "You" if (self.mode == "AI" and sym == self.solo_symbol) else f"Player {sym}"
            self._end_game(f"{who} wins!", sym)
            return True
        if "" not in self.board:
            self._end_game("It's a draw!")
            return True
        return False

    def _ai_move(self):
        score, move = self._minimax(self.board[:], True)
        free = [i for i, v in enumerate(self.board) if v == ""]
        if move is None and free:
            move = free[0]
        if move is not None:
            self._place(move, "O")
        if self._post_move_check("O"):
            return
        self.current_symbol = "X"
        self.status.config(text="Your turn (X)")

    def _check_win(self, symbol):
        b = self.board
        wins = [(0,1,2),(3,4,5),(6,7,8),
                (0,3,6),(1,4,7),(2,5,8),
                (0,4,8),(2,4,6)]
        return any(b[i] == b[j] == b[k] == symbol for i,j,k in wins)

    def _get_winner(self, b):
        wins = [(0,1,2),(3,4,5),(6,7,8),
                (0,3,6),(1,4,7),(2,5,8),
                (0,4,8),(2,4,6)]
        for i,j,k in wins:
            if b[i] and b[i] == b[j] == b[k]:
                return b[i]
        return None

    def _minimax(self, board, is_maximizing):
        winner = self._get_winner(board)
        if winner == "O": return 1, None
        if winner == "X": return -1, None
        if "" not in board: return 0, None

        best_score = float("-inf") if is_maximizing else float("inf")
        best_move = None
        for i in range(9):
            if board[i] == "":
                board[i] = "O" if is_maximizing else "X"
                score, _ = self._minimax(board, not is_maximizing)
                board[i] = ""
                if is_maximizing and score > best_score:
                    best_score, best_move = score, i
                elif not is_maximizing and score < best_score:
                    best_score, best_move = score, i
        return best_score, best_move

    def _end_game(self, message, winner=None):
        if winner in ("X","O"):
            self.score[winner] += 1
            self.you_var.set(str(self.score["X"]))
            self.op_var.set(str(self.score["O"]))
        self.status.config(text=message)
        messagebox.showinfo("Game Over", message)
        for c in self.cells:
            c.config(state="disabled")

    def reset_board(self):
        self.board = [""] * 9
        self.current_symbol = "X"
        for c in self.cells:
            c.config(state="normal")
            c.set_symbol(None)
        self.status.config(text="Your turn (X)")

    def start_ai(self):
        self.mode = "AI"
        self.score = {"X":0, "O":0}
        self.you_var.set("0"); self.op_var.set("0")
        self.reset_board()

    def start_pvp(self):
        self.mode = "PVP"
        self.score = {"X":0, "O":0}
        self.you_var.set("0"); self.op_var.set("0")
        self.reset_board()

    def _go_home(self):
        self.on_home()

# ---------------------- App ----------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tic-Tac-Toe — Bright Play")
        self.geometry("420x700")
        self.configure(bg=THEME["bg"])
        self.minsize(360, 520)
        self.resizable(True, True)

        self.view = None
        self.home = HomeView(self, self.play_ai, self.play_pvp, self.show_rules)
        self.rules = RulesView(self, self.show_home)
        self.game = GameView(self, self.show_home, self.show_rules)
        self.show_home()

    def swap(self, frame):
        if self.view is not None:
            self.view.pack_forget()
        self.view = frame
        self.view.pack(expand=True, fill="both")

    def show_home(self):
        self.swap(self.home)

    def show_rules(self):
        self.swap(self.rules)

    def play_ai(self):
        self.game.start_ai()
        self.swap(self.game)

    def play_pvp(self):
        self.game.start_pvp()
        self.swap(self.game)

if __name__ == "__main__":
    App().mainloop()
