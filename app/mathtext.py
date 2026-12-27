"""Формулы в заголовках (r30): текст без знаков $ для мест, где KaTeX не работает (<title>, уведомления, option, печать).

to_plain: «$x^2=k$ и $ax^2+c=0$» → «x²=k и ax²+c=0». Небольшой набор команд LaTeX; остальное — как есть, без $.
"""
import re

SUP = str.maketrans("0123456789+-=()niax", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱᵃˣ")
SUB = str.maketrans("0123456789+-=()ax", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₓ")
COMMANDS = {"pm": "±", "mp": "∓", "cdot": "·", "times": "×", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥",
            "neq": "≠", "approx": "≈", "infty": "∞", "pi": "π", "alpha": "α", "beta": "β", "gamma": "γ",
            "varphi": "φ", "lambda": "λ", "mu": "μ", "sigma": "σ", "theta": "θ", "Delta": "Δ"}
MATH = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$", re.S)


def _script(body, table, mark):
    """^{2} → ², ^2 → ²; если символа нет в таблице — ^(…) / _(…)."""
    if body and all(ord(ch) in table for ch in body):
        return body.translate(table)
    return f"{mark}({body})"


def _latex(src):
    s = re.sub(r"\\(?:frac)\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", src)
    s = re.sub(r"\\sqrt\{([^{}]*)\}", r"√(\1)", s)
    s = re.sub(r"\^\{([^{}]*)\}", lambda m: _script(m.group(1), SUP, "^"), s)
    s = re.sub(r"\^(\w)", lambda m: _script(m.group(1), SUP, "^"), s)
    s = re.sub(r"_\{([^{}]*)\}", lambda m: _script(m.group(1), SUB, "_"), s)
    s = re.sub(r"\\([A-Za-z]+) ?", lambda m: COMMANDS.get(m.group(1), m.group(1) + " "), s)
    s = re.sub(r"\\[,;:! ]", " ", s)
    return s.replace("{", "").replace("}", "")


def to_plain(text):
    """Строка с формулами → текст без $ (для заголовков без KaTeX)."""
    return MATH.sub(lambda m: _latex(m.group(1) or m.group(2)), str(text or ""))
