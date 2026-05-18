"""
calc_logic.py  — Pure-logic layer for the Scientific Calculator.

"""
import math, re

CONSTANTS = {"π": math.pi, "e": math.e}


def _replace_trig(expr, old, new):
    """sin(x) → math.sin(math.radians(x)) with correct paren balance."""
    result, i = "", 0
    while i < len(expr):
        if expr[i:].startswith(old):
            start = i + len(old)
            depth, j = 1, start
            while j < len(expr) and depth > 0:
                depth += (1 if expr[j] == '(' else -1 if expr[j] == ')' else 0)
                j += 1
            result += new + expr[start:j-1] + "))"
            i = j
        else:
            result += expr[i]; i += 1
    return result


def _expand_factorials(expr):
    p = re.compile(r'(\d+)!')
    while p.search(expr):
        expr = p.sub(lambda m: f"math.factorial({m.group(1)})", expr)
    return expr


def preprocess(expr):
    # 1. Constants
    expr = expr.replace("π", str(math.pi))
    expr = expr.replace("°e°", str(math.e))

    # 2. Implicit multiplication on raw expression (digits/parens only, no alpha)
    expr = re.sub(r'(\d)\(', r'\1*(', expr)
    expr = re.sub(r'\)(\d)', r')*\1', expr)
    expr = re.sub(r'\)\(', r')*(', expr)

    # 3. Factorials
    expr = _expand_factorials(expr)

    # 4. Trig (balanced-paren wrapping)
    expr = _replace_trig(expr, "sin(", "math.sin(math.radians(")
    expr = _replace_trig(expr, "cos(", "math.cos(math.radians(")
    expr = _replace_trig(expr, "tan(", "math.tan(math.radians(")

    # 5. Other functions / operators (simple string replace, no paren issues)
    for old, new in [
        ("log(",  "math.log10("),
        ("ln(",   "math.log("),
        ("√(",    "math.sqrt("),
        ("^",     "**"),
        ("×",     "*"),
        ("÷",     "/"),
        ("mod",   "%"),
    ]:
        expr = expr.replace(old, new)

    return expr


_SAFE = {"__builtins__": {}, "math": math}


def evaluate(expr):
    if not expr.strip():
        return "0"
    try:
        r = eval(preprocess(expr), _SAFE)
        if isinstance(r, float):
            if math.isnan(r): raise ValueError("Not a number")
            if math.isinf(r): raise ValueError("Result is infinite")
            if r == int(r) and abs(r) < 1e15: return str(int(r))
            return f"{r:.10g}"
        return str(r)
    except ZeroDivisionError:
        raise ValueError("Cannot divide by zero")
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Invalid expression") from exc


class HistoryManager:
    def __init__(self, max_entries=50):
        self._e, self._max = [], max_entries

    def add(self, expr, result):
        self._e.append({"expr": expr, "result": result})
        if len(self._e) > self._max: self._e.pop(0)

    def get_all(self):
        return list(reversed(self._e))

    def clear(self):
        self._e.clear()

    def __len__(self):
        return len(self._e)
