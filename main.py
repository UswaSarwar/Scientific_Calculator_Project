"""
Scientific Calculator — Tkinter GUI

Run:  python main.py

"""

import tkinter as tk
from tkinter import font as tkfont
import math

from calc_logic import evaluate, HistoryManager

#  THEME
THEMES = {
    "dark": {
        "bg":           "#0d0f14",
        "panel":        "#13161e",
        "display_bg":   "#090b10",
        "display_fg":   "#e8dcc8",
        "expr_fg":      "#6b7280",
        "btn_sci":      "#1a1d28",
        "btn_sci_fg":   "#7dd3fc",
        "btn_op":       "#1e1a2e",
        "btn_op_fg":    "#c084fc",
        "btn_num":      "#161922",
        "btn_num_fg":   "#d1cdc7",
        "btn_eq":       "#b45309",
        "btn_eq_fg":    "#fef3c7",
        "btn_clear":    "#1e1418",
        "btn_clear_fg": "#f87171",
        "btn_hover":    "#252a38",
        "btn_eq_hover": "#d97706",
        "accent":       "#f59e0b",
        "border":       "#1f2433",
        "hist_bg":      "#0f1118",
        "hist_fg":      "#9ca3af",
        "hist_accent":  "#f59e0b",
        "scrollbar":    "#1f2433",
        "mode_active":  "#f59e0b",
        "mode_inactive":"#374151",
    },
    "light": {
        "bg":           "#f0f2f5",
        "panel":        "#ffffff",
        "display_bg":   "#e8eaf0",
        "display_fg":   "#1a1a2e",
        "expr_fg":      "#6b7280",
        "btn_sci":      "#dbeafe",
        "btn_sci_fg":   "#1d4ed8",
        "btn_op":       "#ede9fe",
        "btn_op_fg":    "#7c3aed",
        "btn_num":      "#f9fafb",
        "btn_num_fg":   "#111827",
        "btn_eq":       "#d97706",
        "btn_eq_fg":    "#ffffff",
        "btn_clear":    "#fee2e2",
        "btn_clear_fg": "#dc2626",
        "btn_hover":    "#e5e7eb",
        "btn_eq_hover": "#b45309",
        "accent":       "#d97706",
        "border":       "#e5e7eb",
        "hist_bg":      "#f9fafb",
        "hist_fg":      "#374151",
        "hist_accent":  "#d97706",
        "scrollbar":    "#d1d5db",
        "mode_active":  "#d97706",
        "mode_inactive":"#9ca3af",
    },
}

#  BUTTON DEFINITIONS


# Each entry: (label, action_key, btn_type, col_span)
# btn_type: "sci" | "op" | "num" | "eq" | "clear"

SCIENTIFIC_BUTTONS = [
    # Row 0 — trig
    ("sin",  "sin(",  "sci", 1), ("cos",  "cos(",  "sci", 1),
    ("tan",  "tan(",  "sci", 1), ("π",    "π",     "sci", 1),
    ("e",    "°e°",  "sci", 1),
    # Row 1 — log / power
    ("log",  "log(",  "sci", 1), ("ln",   "ln(",   "sci", 1),
    ("√",    "√(",    "sci", 1), ("x²",   "²",     "sci", 1),
    ("xʸ",   "^",     "sci", 1),
    # Row 2 — misc
    ("x!",   "!",     "sci", 1), ("(",    "(",     "op",  1),
    (")",    ")",     "op",  1), ("mod",  "mod",   "op",  1),
    ("1/x",  "1/(",   "sci", 1),
]

STANDARD_BUTTONS = [
    # Row 3 — clear row
    ("C",   "CLEAR",  "clear", 1), ("⌫",  "DEL",   "clear", 1),
    ("%",   "%",      "op",    1), ("÷",  "÷",     "op",    1),
    # Row 4
    ("7",   "7",  "num", 1), ("8",  "8",  "num", 1),
    ("9",   "9",  "num", 1), ("×",  "×",  "op",  1),
    # Row 5
    ("4",   "4",  "num", 1), ("5",  "5",  "num", 1),
    ("6",   "6",  "num", 1), ("-",  "-",  "op",  1),
    # Row 6
    ("1",   "1",  "num", 1), ("2",  "2",  "num", 1),
    ("3",   "3",  "num", 1), ("+",  "+",  "op",  1),
    # Row 7
    ("±",   "NEG",  "num", 1), ("0",  "0",  "num", 1),
    (".",   ".",    "num", 1), ("=",  "EQ", "eq",  1),
]

# Keyboard → action mapping
KEY_MAP = {
    "Return": "EQ",    "KP_Enter": "EQ",
    "BackSpace": "DEL", "Delete": "CLEAR", "Escape": "CLEAR",
    "+": "+",  "-": "-",  "*": "×",  "/": "÷",
    "percent": "%", "^": "^", "!": "!",
    "p": "π",  "e": "°e°",
    "s": "sin(", "c": "cos(", "t": "tan(",
    "l": "log(", "n": "ln(", "r": "√(",
    "parenleft": "(", "parenright": ")",
    "period": ".", "comma": ".",
}
for d in "0123456789":
    KEY_MAP[d] = d
    KEY_MAP[f"KP_{d}"] = d

#  CALCULATOR APP
class ScientificCalculator(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Scientific Calculator")
        self.resizable(False, False)
        self.configure(bg="#0d0f14")

        # State
        self._theme_name = "dark"
        self._T = THEMES[self._theme_name]
        self._expression = ""
        self._just_evaluated = False
        self._history = HistoryManager()
        self._show_history = False
        self._sci_visible = True

        # Fonts (fallback chain)
        self._load_fonts()

        # Build UI
        self._build_ui()
        self._bind_keys()

        # Center window after layout
        self.update_idletasks()
        self._center_window()

    # ── Fonts 
    def _load_fonts(self):
        self.f_display   = tkfont.Font(family="Consolas", size=32, weight="bold")
        self.f_expr      = tkfont.Font(family="Consolas", size=13)
        self.f_btn       = tkfont.Font(family="Consolas", size=13, weight="bold")
        self.f_btn_sm    = tkfont.Font(family="Consolas", size=11)
        self.f_hist_hdr  = tkfont.Font(family="Consolas", size=11, weight="bold")
        self.f_hist_item = tkfont.Font(family="Consolas", size=10)
        self.f_title     = tkfont.Font(family="Consolas", size=10)

    # ── Window helpers 
    def _center_window(self):
        w = self.winfo_width()
        h = self.winfo_height()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.geometry(f"+{x}+{y}")

    # ── UI Construction 
    def _build_ui(self):
        T = self._T

        # ── Root container
        self._root_frame = tk.Frame(self, bg=T["bg"], padx=2, pady=2)
        self._root_frame.pack(fill="both", expand=True)

        # ── Title bar
        self._build_titlebar()

        # ── Main body (calc + optional history)
        self._body = tk.Frame(self._root_frame, bg=T["bg"])
        self._body.pack(fill="both", expand=True)

        # ── Calculator panel
        self._calc_panel = tk.Frame(self._body, bg=T["panel"],
                                    highlightbackground=T["border"],
                                    highlightthickness=1)
        self._calc_panel.pack(side="left", fill="both", padx=(4, 0), pady=4)

        self._build_display()
        self._build_sci_toggle()
        self._build_buttons()

        # ── History panel (hidden initially)
        self._build_history_panel()

    def _build_titlebar(self):
        T = self._T
        bar = tk.Frame(self._root_frame, bg=self._T["bg"], height=36)
        bar.pack(fill="x", padx=4, pady=(4, 0))

        lbl = tk.Label(bar, text="◈  SCIENTIFIC CALCULATOR",
                       bg=T["bg"], fg=T["accent"],
                       font=self.f_title)
        lbl.pack(side="left", padx=8)

        # History toggle
        self._hist_btn = tk.Label(bar, text="⏱ History",
                                  bg=T["bg"], fg=T["expr_fg"],
                                  font=self.f_title, cursor="hand2")
        self._hist_btn.pack(side="right", padx=8)
        self._hist_btn.bind("<Button-1>", lambda e: self._toggle_history())

        # Theme toggle
        self._theme_lbl = tk.Label(bar, text="◑ Dark",
                                   bg=T["bg"], fg=T["expr_fg"],
                                   font=self.f_title, cursor="hand2")
        self._theme_lbl.pack(side="right", padx=4)
        self._theme_lbl.bind("<Button-1>", lambda e: self._toggle_theme())

    def _build_display(self):
        T = self._T
        disp = tk.Frame(self._calc_panel, bg=T["display_bg"],
                        padx=16, pady=12)
        disp.pack(fill="x", padx=8, pady=(8, 4))

        # Expression (smaller, above)
        self._expr_var = tk.StringVar(value="")
        expr_lbl = tk.Label(disp, textvariable=self._expr_var,
                            bg=T["display_bg"], fg=T["expr_fg"],
                            font=self.f_expr, anchor="e",
                            width=28, wraplength=360, justify="right")
        expr_lbl.pack(fill="x")
        self._expr_lbl_widget = expr_lbl

        # Main result display
        self._display_var = tk.StringVar(value="0")
        disp_lbl = tk.Label(disp, textvariable=self._display_var,
                            bg=T["display_bg"], fg=T["display_fg"],
                            font=self.f_display, anchor="e",
                            width=14)
        disp_lbl.pack(fill="x")
        self._disp_lbl_widget = disp_lbl

        # Store refs for theme swap
        self._disp_frame = disp
        self._disp_lbl_widget = disp_lbl
        self._expr_lbl_widget = expr_lbl

    def _build_sci_toggle(self):
        T = self._T
        bar = tk.Frame(self._calc_panel, bg=T["panel"])
        bar.pack(fill="x", padx=8, pady=(0, 4))

        self._sci_toggle_btn = tk.Label(
            bar, text="▲ Scientific",
            bg=T["panel"], fg=T["mode_active"],
            font=self.f_title, cursor="hand2")
        self._sci_toggle_btn.pack(side="left", padx=4)
        self._sci_toggle_btn.bind("<Button-1>", lambda e: self._toggle_sci())

        sep = tk.Frame(bar, bg=T["border"], height=1)
        sep.pack(fill="x", side="bottom")

    def _build_buttons(self):
        T = self._T

        # Scientific section
        self._sci_frame = tk.Frame(self._calc_panel, bg=T["panel"])
        self._sci_frame.pack(fill="x", padx=8, pady=(0, 4))
        self._render_button_grid(self._sci_frame, SCIENTIFIC_BUTTONS, cols=5)

        # Separator
        self._sep = tk.Frame(self._calc_panel, bg=T["border"], height=1)
        self._sep.pack(fill="x", padx=8, pady=2)

        # Standard section
        std_frame = tk.Frame(self._calc_panel, bg=T["panel"])
        std_frame.pack(fill="x", padx=8, pady=(0, 8))
        self._render_button_grid(std_frame, STANDARD_BUTTONS, cols=4)

    def _render_button_grid(self, parent, buttons, cols):
        T = self._T
        row = col = 0
        self._btn_refs = getattr(self, "_btn_refs", [])

        for label, action, btype, span in buttons:
            btn = self._make_button(parent, label, action, btype)
            btn.grid(row=row, column=col, columnspan=span,
                     sticky="nsew", padx=2, pady=2, ipadx=4, ipady=10)
            col += span
            if col >= cols:
                col = 0
                row += 1
            self._btn_refs.append(btn)

        for c in range(cols):
            parent.columnconfigure(c, weight=1, minsize=72)

    def _make_button(self, parent, label, action, btype):
        T = self._T

        bg_key   = {"sci": "btn_sci", "op": "btn_op",
                    "num": "btn_num", "eq": "btn_eq",
                    "clear": "btn_clear"}.get(btype, "btn_num")
        fg_key   = bg_key + "_fg"
        hover_bg = T["btn_eq_hover"] if btype == "eq" else T["btn_hover"]

        btn = tk.Label(
            parent, text=label,
            bg=T[bg_key], fg=T[fg_key],
            font=self.f_btn if btype not in ("sci",) else self.f_btn_sm,
            relief="flat", cursor="hand2",
            highlightbackground=T["border"], highlightthickness=1,
        )

        # Hover effects
        normal_bg = T[bg_key]
        btn.bind("<Enter>",  lambda e, b=btn, h=hover_bg: b.config(bg=h))
        btn.bind("<Leave>",  lambda e, b=btn, n=normal_bg: b.config(bg=n))
        # <ButtonPress-1> == <Button-1> in Tkinter — use ONE binding that does
        # both the action AND the press-colour flash to avoid overwriting.
        btn.bind("<ButtonPress-1>",
                 lambda e, a=action, b=btn, ac=T["accent"]: (
                     self._on_action(a), b.config(fg=ac)))
        btn.bind("<ButtonRelease-1>",
                 lambda e, b=btn, fg=T[fg_key]: b.config(fg=fg))

        # Store metadata for theme refresh
        btn._btype = btype
        btn._action = action
        return btn

    # ── History Panel 
    def _build_history_panel(self):
        T = self._T
        self._hist_panel = tk.Frame(self._body, bg=T["hist_bg"],
                                    width=240,
                                    highlightbackground=T["border"],
                                    highlightthickness=1)
        # Not packed yet — toggled later

        hdr = tk.Frame(self._hist_panel, bg=T["hist_bg"])
        hdr.pack(fill="x", padx=8, pady=(8, 4))

        tk.Label(hdr, text="HISTORY", bg=T["hist_bg"],
                 fg=T["hist_accent"], font=self.f_hist_hdr).pack(side="left")

        clr = tk.Label(hdr, text="Clear", bg=T["hist_bg"],
                       fg=T["hist_fg"], font=self.f_hist_item, cursor="hand2")
        clr.pack(side="right")
        clr.bind("<Button-1>", lambda e: self._clear_history())

        sep = tk.Frame(self._hist_panel, bg=T["border"], height=1)
        sep.pack(fill="x", padx=8)

        # Scrollable list
        canvas = tk.Canvas(self._hist_panel, bg=T["hist_bg"],
                           highlightthickness=0, width=230)
        scrollbar = tk.Scrollbar(self._hist_panel, orient="vertical",
                                 command=canvas.yview,
                                 bg=T["scrollbar"])
        self._hist_inner = tk.Frame(canvas, bg=T["hist_bg"])
        self._hist_inner.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self._hist_inner, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, pady=4)
        scrollbar.pack(side="right", fill="y")

        self._hist_canvas = canvas
        self._hist_sep = sep
        self._hist_hdr = hdr

    def _refresh_history_panel(self):
        for w in self._hist_inner.winfo_children():
            w.destroy()
        T = self._T
        entries = self._history.get_all()
        if not entries:
            tk.Label(self._hist_inner, text="No history yet.",
                     bg=T["hist_bg"], fg=T["hist_fg"],
                     font=self.f_hist_item).pack(padx=8, pady=16)
            return
        for entry in entries:
            row = tk.Frame(self._hist_inner, bg=T["hist_bg"])
            row.pack(fill="x", padx=8, pady=3)
            tk.Label(row, text=entry["expr"], bg=T["hist_bg"],
                     fg=T["hist_fg"], font=self.f_hist_item,
                     anchor="w", wraplength=200, justify="left"
                     ).pack(anchor="w")
            tk.Label(row, text=f"= {entry['result']}", bg=T["hist_bg"],
                     fg=T["hist_accent"], font=self.f_hist_hdr,
                     anchor="w").pack(anchor="w")
            tk.Frame(row, bg=T["border"], height=1).pack(fill="x", pady=2)
            # Click to restore
            for w in row.winfo_children():
                w.bind("<Button-1>",
                       lambda e, ex=entry["expr"]: self._restore_expr(ex))

    def _toggle_history(self):
        self._show_history = not self._show_history
        if self._show_history:
            self._hist_panel.pack(side="left", fill="y",
                                  padx=(4, 4), pady=4)
            self._refresh_history_panel()
            self._hist_btn.config(fg=self._T["accent"])
        else:
            self._hist_panel.pack_forget()
            self._hist_btn.config(fg=self._T["expr_fg"])
        self.update_idletasks()

    def _clear_history(self):
        self._history.clear()
        self._refresh_history_panel()

    def _restore_expr(self, expr):
        self._expression = expr
        self._just_evaluated = False
        self._update_display(expr)

    # ── Scientific Section Toggle 
    def _toggle_sci(self):
        self._sci_visible = not self._sci_visible
        if self._sci_visible:
            self._sci_frame.pack(fill="x", padx=8, pady=(0, 4),
                                 before=self._sep)
            self._sci_toggle_btn.config(text="▲ Scientific")
        else:
            self._sci_frame.pack_forget()
            self._sci_toggle_btn.config(text="▼ Scientific")
        self.update_idletasks()

    # ── Theme 
    def _toggle_theme(self):
        self._theme_name = "light" if self._theme_name == "dark" else "dark"
        self._T = THEMES[self._theme_name]
        label = "◑ Light" if self._theme_name == "dark" else "◐ Dark"
        self._theme_lbl.config(text=label)
        self._apply_theme()

    def _apply_theme(self):
        """Re-paint every widget with the new theme colors."""
        T = self._T

        self.configure(bg=T["bg"])
        self._root_frame.configure(bg=T["bg"])
        self._body.configure(bg=T["bg"])
        self._calc_panel.configure(bg=T["panel"],
                                   highlightbackground=T["border"])
        # Title bar children
        for w in self._root_frame.winfo_children():
            if isinstance(w, tk.Frame) and w is not self._body:
                w.configure(bg=T["bg"])
                for c in w.winfo_children():
                    if isinstance(c, tk.Label):
                        c.configure(bg=T["bg"])
        # Display
        self._disp_frame.configure(bg=T["display_bg"])
        self._disp_lbl_widget.configure(bg=T["display_bg"],
                                        fg=T["display_fg"])
        self._expr_lbl_widget.configure(bg=T["display_bg"],
                                        fg=T["expr_fg"])

        # Sci toggle bar
        for w in self._calc_panel.winfo_children():
            if isinstance(w, tk.Frame):
                w.configure(bg=T["panel"])

        # History panel
        self._hist_panel.configure(bg=T["hist_bg"],
                                   highlightbackground=T["border"])
        self._hist_hdr.configure(bg=T["hist_bg"])
        self._hist_canvas.configure(bg=T["hist_bg"])
        self._hist_inner.configure(bg=T["hist_bg"])
        if self._show_history:
            self._refresh_history_panel()

        # All buttons
        for btn in self._btn_refs:
            btype = btn._btype
            bg_key = {"sci": "btn_sci", "op": "btn_op",
                      "num": "btn_num", "eq": "btn_eq",
                      "clear": "btn_clear"}.get(btype, "btn_num")
            fg_key = bg_key + "_fg"
            btn.configure(bg=T[bg_key], fg=T[fg_key],
                          highlightbackground=T["border"])
            hover_bg = T["btn_eq_hover"] if btype == "eq" else T["btn_hover"]
            normal_bg = T[bg_key]
            btn.unbind("<Enter>")
            btn.unbind("<Leave>")
            btn.bind("<Enter>",  lambda e, b=btn, h=hover_bg: b.config(bg=h))
            btn.bind("<Leave>",  lambda e, b=btn, n=normal_bg: b.config(bg=n))
            # Re-bind action + flash together (same fix as _make_button)
            action = btn._action
            btn.bind("<ButtonPress-1>",
                     lambda e, a=action, b=btn, ac=T["accent"]: (
                         self._on_action(a), b.config(fg=ac)))
            btn.bind("<ButtonRelease-1>",
                     lambda e, b=btn, fg=T[fg_key]: b.config(fg=fg))

    # ── Keyboard bindings 
    def _bind_keys(self):
        self.bind("<Key>", self._on_key)

    def _on_key(self, event):
        key = event.keysym
        char = event.char
        if key in KEY_MAP:
            self._on_action(KEY_MAP[key])
        elif char and char.isprintable():
            self._on_action(char)

    # ── Core Logic 
    def _on_action(self, action: str):
        T = self._T

        if action == "CLEAR":
            self._expression = ""
            self._just_evaluated = False
            self._update_display("0")
            self._expr_var.set("")
            return

        if action == "DEL":
            if self._just_evaluated:
                self._expression = ""
                self._just_evaluated = False
                self._update_display("0")
                self._expr_var.set("")
            else:
                self._expression = self._expression[:-1]
                self._update_display(self._expression or "0")
            return

        if action == "EQ":
            self._calculate()
            return

        if action == "NEG":
            self._negate()
            return

        # Auto-clear after evaluation if a digit/function is pressed
        if self._just_evaluated and action not in ("+", "-", "×", "÷",
                                                    "^", "%", "mod", ")"):
            self._expression = ""
            self._just_evaluated = False

        # Handle ² shorthand
        if action == "²":
            self._expression += "^2"
        elif action == "1/(":
            self._expression += "1/("
        else:
            self._expression += action

        self._update_display(self._expression)
        self._expr_var.set("")  # clear sub-expression label while typing

    def _calculate(self):
        expr = self._expression
        if not expr:
            return
        try:
            result = evaluate(expr)
            self._expr_var.set(expr + " =")
            self._update_display(result)
            self._expression = result
            self._just_evaluated = True
            self._history.add(expr, result)
            if self._show_history:
                self._refresh_history_panel()
        except ValueError as err:
            self._expr_var.set(expr)
            self._update_display(f"Error")
            self._flash_error()
            self._expression = ""
            self._just_evaluated = False

    def _negate(self):
        if not self._expression:
            self._expression = "-"
        elif self._expression.startswith("-"):
            self._expression = self._expression[1:]
        else:
            self._expression = "-" + self._expression
        self._update_display(self._expression)

    def _update_display(self, text: str):
        """Shrink font if text is long."""
        text = text or "0"
        length = len(text)
        if length <= 10:
            self._disp_lbl_widget.config(font=self.f_display)
        elif length <= 16:
            f = tkfont.Font(family="Consolas", size=22, weight="bold")
            self._disp_lbl_widget.config(font=f)
        else:
            f = tkfont.Font(family="Consolas", size=15, weight="bold")
            self._disp_lbl_widget.config(font=f)
        self._display_var.set(text)

    def _flash_error(self):
        """Briefly tint the display red to signal an error."""
        orig = self._T["display_bg"]
        self._disp_frame.config(bg="#3b0f0f")
        self._disp_lbl_widget.config(bg="#3b0f0f", fg="#f87171")
        self._expr_lbl_widget.config(bg="#3b0f0f")
        self.after(400, lambda: self._restore_display_color(orig))

    def _restore_display_color(self, orig):
        T = self._T
        self._disp_frame.config(bg=T["display_bg"])
        self._disp_lbl_widget.config(bg=T["display_bg"], fg=T["display_fg"])
        self._expr_lbl_widget.config(bg=T["display_bg"])

#  ENTRY POINT

if __name__ == "__main__":
    app = ScientificCalculator()
    app.mainloop()
