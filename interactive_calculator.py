#!/usr/bin/env python3
"""
Interactive Terminal Calculator
A beautiful CLI calculator with history, themes, and live evaluation.
No external dependencies required - uses only Python standard library.
"""

import sys
import os
import math
import cmath
import time
import json
from datetime import datetime
from typing import List, Optional, Tuple

# ─── ANSI Color Codes ───────────────────────────────────────────────
class C:
    """Terminal color palette."""
    RST = "\033[0m"
    BLD = "\033[1m"
    DIM = "\033[2m"

    BLK = "\033[30m"
    RED = "\033[31m"
    GRN = "\033[32m"
    YEL = "\033[33m"
    BLU = "\033[34m"
    MAG = "\033[35m"
    CYN = "\033[36m"
    WHT = "\033[37m"

    BG_BLK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GRN = "\033[42m"
    BG_YEL = "\033[43m"
    BG_BLU = "\033[44m"
    BG_MAG = "\033[45m"
    BG_CYN = "\033[46m"
    BG_WHT = "\033[47m"


class Themes:
    """Color themes for the calculator."""
    DRACULA = {
        "name": "Dracula",
        "bg": C.BG_BLK,
        "title": C.MAG + C.BLD,
        "prompt": C.CYN,
        "result": C.GRN + C.BLD,
        "error": C.RED + C.BLD,
        "info": C.YEL,
        "dim": C.DIM + C.WHT,
        "border": C.DIM + C.MAG,
        "history_num": C.CYN,
        "history_expr": C.WHT,
        "history_result": C.GRN,
        "accent": C.MAG,
    }
    OCEAN = {
        "name": "Ocean",
        "bg": C.BG_BLU,
        "title": C.CYN + C.BLD,
        "prompt": C.WHT + C.BLD,
        "result": C.YEL + C.BLD,
        "error": C.RED + C.BLD,
        "info": C.CYN,
        "dim": C.DIM + C.WHT,
        "border": C.BLD + C.CYN,
        "history_num": C.CYN,
        "history_expr": C.WHT,
        "history_result": C.YEL,
        "accent": C.CYN,
    }
    MATRIX = {
        "name": "Matrix",
        "bg": C.BG_BLK,
        "title": C.GRN + C.BLD,
        "prompt": C.GRN,
        "result": C.GRN + C.BLD,
        "error": C.RED,
        "info": C.GRN,
        "dim": C.DIM + C.GRN,
        "border": C.GRN,
        "history_num": C.GRN,
        "history_expr": C.GRN,
        "history_result": C.BLD + C.GRN,
        "accent": C.GRN,
    }
    SUNSET = {
        "name": "Sunset",
        "bg": C.BG_BLK,
        "title": C.YEL + C.BLD,
        "prompt": C.RED + C.BLD,
        "result": C.YEL + C.BLD,
        "error": C.RED + C.BLD,
        "info": C.MAG,
        "dim": C.DIM + C.YEL,
        "border": C.YEL,
        "history_num": C.RED,
        "history_expr": C.WHT,
        "history_result": C.YEL,
        "accent": C.YEL,
    }


# ─── Safe Math Evaluator ────────────────────────────────────────────
class SafeEvaluator:
    """Safely evaluates mathematical expressions."""

    FUNCTIONS = {
        "sqrt": math.sqrt, "cbrt": lambda x: x**(1/3) if x >= 0 else -((-x)**(1/3)),
        "log": math.log, "log10": math.log10, "ln": math.log, "exp": math.exp,
        "factorial": math.factorial, "sin": math.sin, "cos": math.cos, "tan": math.tan,
        "asin": math.asin, "acos": math.acos, "atan": math.atan,
        "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
        "degrees": math.degrees, "radians": math.radians,
        "abs": abs, "round": round, "ceil": math.ceil, "floor": math.floor,
        "gcd": math.gcd, "isqrt": math.isqrt,
    }

    CONSTANTS = {
        "pi": math.pi, "e": math.e, "tau": math.tau,
        "inf": float("inf"), "nan": float("nan"),
    }

    @classmethod
    def evaluate(cls, expression: str):
        """Evaluate a math expression safely."""
        allowed = set("0123456789+-*/().%^,[]_abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZj ")
        if not all(c in allowed for c in expression):
            raise ValueError("Invalid characters in expression")

        expression = expression.replace("^", "**")
        ns = {"__builtins__": {}, **cls.FUNCTIONS, **cls.CONSTANTS}
        try:
            code = compile(expression, "<calc>", "eval")
            for name in code.co_names:
                if name not in ns:
                    raise ValueError(f"Unknown: '{name}'")
            return eval(code, ns)
        except ZeroDivisionError:
            raise ValueError("Cannot divide by zero")
        except Exception as e:
            raise ValueError(str(e))


# ─── Calculator History ─────────────────────────────────────────────
class CalcHistory:
    """Manages calculation history with save/load support."""

    FILE = ".calc_history.json"

    def __init__(self):
        self.entries: List[Tuple[str, str]] = []
        self._load()

    def add(self, expr: str, result):
        """Add an entry to history."""
        result_str = self._format(result)
        self.entries.append((expr, result_str))
        if len(self.entries) > 100:
            self.entries = self.entries[-100:]
        self._save()

    def show(self, n: int = 10, theme=None):
        """Display last n entries."""
        t = theme or Themes.DRACULA
        if not self.entries:
            print(f"{t['dim']}No history yet.{C.RST}")
            return
        recent = self.entries[-n:]
        print(f"{t['info']}{C.BLD}  Recent Calculations ({len(recent)}/{len(self.entries)}){C.RST}")
        print(f"{t['border']}  {'─'*50}{C.RST}")
        for i, (expr, res) in enumerate(recent, 1):
            print(f"  {t['history_num']}{i:>3}.{C.RST}  {t['history_expr']}{expr}{C.RST}")
            print(f"       {t['history_result']}= {res}{C.RST}")

    def clear(self):
        """Clear all history."""
        self.entries.clear()
        if os.path.exists(self.FILE):
            os.remove(self.FILE)

    def _save(self):
        try:
            with open(self.FILE, "w") as f:
                json.dump(self.entries, f)
        except Exception:
            pass

    def _load(self):
        try:
            if os.path.exists(self.FILE):
                with open(self.FILE) as f:
                    self.entries = json.load(f)
        except Exception:
            self.entries = []

    @staticmethod
    def _format(val) -> str:
        if isinstance(val, complex):
            if val.imag == 0:
                return str(val.real)
            return f"{val.real}{val.imag:+}j"
        if isinstance(val, float) and val == int(val):
            return str(int(val))
        return str(val)


# ─── Banner Art ──────────────────────────────────────────────────────
BANNER = r"""
   ╔═══════════════════════════════════════════╗
   ║                                           ║
   ║     ██╗      ██████╗  ██████╗██╗  ██╗    ║
   ║     ██║     ██╔═══██╗██╔════╝██║ ██╔╝    ║
   ║     ██║     ██║   ██║██║     █████╔╝     ║
   ║     ██║     ██║   ██║██║     ██╔═██╗     ║
   ║     ███████╗╚██████╔╝╚██████╗██║  ██╗    ║
   ║     ╚══════╝ ╚═════╝  ╚═════╝╚═╝  ╚═╝    ║
   ║                                           ║
   ║        I N T E R A C T I V E              ║
   ║                                           ║
   ╚═══════════════════════════════════════════╝
"""


# ─── Main Interactive Loop ───────────────────────────────────────────
class InteractiveCalculator:
    """The main interactive calculator with themes and history."""

    ALL_THEMES = [Themes.DRACULA, Themes.OCEAN, Themes.MATRIX, Themes.SUNSET]

    def __init__(self):
        self.theme = Themes.DRACULA
        self.history = CalcHistory()
        self.running = True
        self.session_count = 0

    def start(self):
        """Start the interactive calculator."""
        self._clear()
        self._print_banner()
        print(f"{self.theme['dim']}  Type 'help' for commands, 'quit' to exit{C.RST}")
        print(f"{self.theme['border']}  {'═'*50}{C.RST}")

        while self.running:
            try:
                self._prompt()
            except KeyboardInterrupt:
                print(f"\n{self.theme['info']}Use 'quit' to exit{C.RST}")

    def _clear(self):
        os.system("cls" if os.name == "nt" else "clear")

    def _print_banner(self):
        print(f"{self.theme['bg']}{self.theme['title']}{BANNER}{C.RST}")
        print(f"{self.theme['info']}  Theme: {self.theme['name']}  |  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{C.RST}")

    def _prompt(self):
        """Read and process user input."""
        try:
            user_in = input(f"{self.theme['prompt']}  calc > {C.RST}").strip()
        except EOFError:
            self.running = False
            return

        if not user_in:
            return

        cmd = user_in.lower()

        if cmd in ("quit", "exit", "q"):
            self._quit()
        elif cmd == "help":
            self._help()
        elif cmd == "history":
            self.history.show(theme=self.theme)
        elif cmd == "clear":
            self.history.clear()
            print(f"{self.theme['info']}  History cleared.{C.RST}")
        elif cmd == "cls":
            self._clear()
            self._print_banner()
        elif cmd == "theme":
            self._cycle_theme()
        elif cmd == "themes":
            self._list_themes()
        elif cmd == "banner":
            self._print_banner()
        elif cmd == "count":
            print(f"{self.theme['result']}  Session calculations: {self.session_count}{C.RST}")
        else:
            self._calculate(user_in)

    def _calculate(self, expr: str):
        """Evaluate expression and display result."""
        try:
            result = SafeEvaluator.evaluate(expr)
            formatted = CalcHistory._format(result)
            print(f"{self.theme['result']}  = {formatted}{C.RST}")
            self.history.add(expr, formatted)
            self.session_count += 1
        except ValueError as e:
            print(f"{self.theme['error']}  Error: {e}{C.RST}")
        except Exception as e:
            print(f"{self.theme['error']}  Error: {e}{C.RST}")

    def _quit(self):
        """Exit the calculator."""
        print(f"{self.theme['accent']}  ──────────────────────────────────────{C.RST}")
        print(f"{self.theme['result']}  Total: {self.session_count} calculations this session{C.RST}")
        print(f"{self.theme['info']}  Goodbye! Keep calculating!{C.RST}")
        print(f"{self.theme['accent']}  ──────────────────────────────────────{C.RST}")
        self.running = False

    def _help(self):
        """Display help message."""
        t = self.theme
        print(f"{t['info']}{C.BLD}\n  Available Commands:{C.RST}")
        print(f"{t['border']}  {'─'*50}{C.RST}")
        cmds = [
            ("<expression>", "Evaluate any math expression"),
            ("help", "Show this help message"),
            ("history", "Show recent calculations"),
            ("clear", "Clear calculation history"),
            ("theme", "Cycle to next color theme"),
            ("themes", "List all available themes"),
            ("cls", "Clear the screen"),
            ("banner", "Show the banner again"),
            ("count", "Show session calculation count"),
            ("quit", "Exit the calculator"),
        ]
        for cmd, desc in cmds:
            print(f"  {t['prompt']}{cmd:<14}{C.RST} {t['dim']}{desc}{C.RST}")

        print(f"\n{t['info']}{C.BLD}  Supported Functions:{C.RST}")
        print(f"{t['border']}  {'─'*50}{C.RST}")
        cats = [
            ("Basic", "+  -  *  /  **  %  //"),
            ("Math", "sqrt  cbrt  log  log10  ln  exp  factorial  isqrt"),
            ("Trig", "sin  cos  tan  asin  acos  atan  degrees  radians"),
            ("Hyp", "sinh  cosh  tanh"),
            ("Other", "abs  round  ceil  floor  gcd"),
            ("Const", "pi  e  tau"),
        ]
        for cat, items in cats:
            print(f"  {t['accent']}{cat:<7}{C.RST} {t['dim']}{items}{C.RST}")
        print()

    def _cycle_theme(self):
        """Switch to the next theme."""
        idx = self.ALL_THEMES.index(self.theme)
        self.theme = self.ALL_THEMES[(idx + 1) % len(self.ALL_THEMES)]
        print(f"{self.theme['result']}  Theme changed to: {self.theme['name']}{C.RST}")

    def _list_themes(self):
        """List all themes."""
        print(f"{self.theme['info']}{C.BLD}  Available Themes:{C.RST}")
        for i, th in enumerate(self.ALL_THEMES, 1):
            marker = f"{C.GRN}  <<{C.RST}" if th["name"] == self.theme["name"] else ""
            print(f"  {self.theme['prompt']}{i}. {th['name']}{marker}{C.RST}")


if __name__ == "__main__":
    calc = InteractiveCalculator()
    calc.start()
