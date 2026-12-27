"""Автопроверка упражнений: ответ из пунктов «а) 4,5·10^3 Н», ученик вводит число, степень и единицы в отдельные поля.

Формат задания (по строке на пункт, в редакторе упражнения):
    а) 10^7              → ученик вводит только показатель: 10^[ ]
    б) 4,5·10^-3 Н       → [мантисса]·10^[показатель] и [единицы]
    в) 20 м/с            → [число] и [единицы]
    ЕГЭ 21 (то же: «ОГЭ 21», «Ответ 21») → одно поле «Ответ», как в бланке: число или последовательность цифр, без допуска
Число сравнивается с допуском 2 %, показатель — точно (кроме вида «мантисса·10^n», где сравнивается значение).
Если в условии есть «стандартн», мантисса должна быть от 1 до 10.
"""
import math
import re

SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
LAT2CYR = str.maketrans("AaBCcEeHKMmOoPpTXxy", "АаВСсЕеНКМмОоРрТХху")
LABEL = re.compile(r"^\s*([а-яёa-z])\s*\)\s*", re.I)
NUM = r"[-−–]?\d[\d\s]*(?:[.,]\d+)?"
VALUE = re.compile(rf"^\s*(?:(?P<m>{NUM})\s*[·*×x]\s*)?10\s*(?:\^\s*\(?(?P<e>[-−–+]?\d+)\)?|(?P<es>[⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+))"
                   rf"|^\s*(?P<n>{NUM})(?!\s*[·*×]\s*10)")
REL_TOL = 0.02


class SpecError(ValueError):
    pass


def num(s):
    if s is None:
        return None
    s = str(s).strip().replace("−", "-").replace("–", "-").replace(" ", "").replace(" ", "").replace(",", ".")
    try:
        v = float(s)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def unit_norm(u):
    """«м/с», «м2», «м^2», «кг/м3», «H» (латиница) → единый вид для сравнения."""
    u = (u or "").strip().rstrip(".").translate(LAT2CYR)
    u = re.sub(r"\s+", "", u)
    u = u.replace("^", "").replace("*", "·").replace(".", "·")
    u = re.sub(r"(?<=[а-яА-Яa-zA-Z])2", "²", u)
    u = re.sub(r"(?<=[а-яА-Яa-zA-Z])3", "³", u)
    return u


def parse_value(s):
    """'4,5·10⁻³ Н' → ({kind, m, e, n}, 'Н')"""
    s = s.strip()
    m = VALUE.match(s)
    if not m:
        raise SpecError(f"не понял число в «{s}»")
    if m.group("n") is not None:
        part = {"kind": "num", "n": num(m.group("n"))}
    else:
        e = m.group("e") if m.group("e") is not None else m.group("es").translate(SUP)
        e = int(e.replace("−", "-").replace("–", "-"))
        if m.group("m") is None:
            part = {"kind": "pow", "e": e}
        else:
            part = {"kind": "sci", "m": num(m.group("m")), "e": e}
    unit = s[m.end():].strip().rstrip(".;").strip()
    if len(unit) > 15 or re.search(r"[=≈(]", unit):
        raise SpecError(f"после числа лишний текст: «{unit}»")
    return part, unit


def parse_spec(text):
    """Строки задания → список пунктов. Пустой текст → [] (ручная проверка)."""
    parts = []
    for line in (text or "").splitlines():
        if not line.strip():
            continue
        em = re.match(r"\s*(?:ЕГЭ|ОГЭ|Ответ|ege|oge)\s*[:=]?\s*(\S+)\s*$", line, re.I)
        if em:
            parts.append({"kind": "ege", "v": em.group(1).rstrip("."), "label": "", "unit": ""})
            continue
        lm = LABEL.match(line)
        label = lm.group(1).lower() if lm else ""
        part, unit = parse_value(line[lm.end():] if lm else line)
        if part.get("n") is None and part["kind"] == "num":
            raise SpecError(f"не понял число в «{line.strip()}»")
        part.update(label=label, unit=unit)
        parts.append(part)
    if len(parts) > 12:
        raise SpecError("не больше 12 пунктов")
    return parts


def spec_text(parts):
    out = []
    for p in parts:
        if p["kind"] == "ege":
            out.append(f"ЕГЭ {p['v']}")
            continue
        v = {"pow": lambda: f"10^{p['e']}", "sci": lambda: f"{_fmt(p['m'])}·10^{p['e']}", "num": lambda: _fmt(p["n"])}[p["kind"]]()
        out.append((f"{p['label']}) " if p["label"] else "") + v + (f" {p['unit']}" if p["unit"] else ""))
    return "\n".join(out)


def _fmt(x):
    s = f"{x:.10g}"
    return s.replace(".", ",")


# ---------- предложение автопроверки из ответа плана ----------

MANUAL_HINTS = re.compile(r"объясн|почему|каким способом|двумя способами|покажи|запиши решение|нарисуй|найди ошибку", re.I)


def suggest(exercise):
    """Из «Ответ: а) 4,5·10³; б) 3,2·10⁻³» делает задание автопроверки, если ответ чистый; иначе ''."""
    if exercise.get("label") and exercise["label"] not in ("расчёт", "расчет"):
        return ""
    if MANUAL_HINTS.search(exercise.get("text", "")):
        return ""
    ans = exercise.get("answer", "")
    while re.search(r"\([^()]*\)", ans):                          # пояснения в скобках, в т.ч. вложенных
        ans = re.sub(r"\([^()]*\)", "", ans)
    ans = re.split(r"\.\s+(?=[А-ЯЁA-Z])", ans.strip())[0]           # «… км/ч. Проверка: …» — хвост не нужен
    chunks = [c for c in re.split(r";", ans) if c.strip()]
    labeled = all(LABEL.match(c) for c in chunks)
    if len(chunks) > 1 and not labeled:
        return ""
    lines = []
    for c in chunks:
        c = re.split(r"\s[—–-]\s", c)[0].strip().rstrip(".")            # «6·10³ — числа перемножаю…»
        lm = LABEL.match(c)
        body = c[lm.end():] if lm else c
        if "=" in body or "≈" in body or ":" in body:
            return ""
        try:
            part, unit = parse_value(body)
        except SpecError:
            return ""
        if unit and not re.fullmatch(r"[а-яА-ЯёЁa-zA-Z/·²³⁻¹°]+", unit.replace(" ", "")):
            return ""
        lines.append([lm.group(1).lower() if lm else "", part, unit])
    if not lines:
        return ""
    nxt = ""                                                            # «а) 7800; б) 2700; в) 13 600 кг/м³»
    for row in reversed(lines):
        if row[2]:
            nxt = row[2]
        elif nxt:
            row[2] = nxt
    parts = [dict(p, label=l, unit=u) for l, p, u in lines]
    return spec_text(parts)


# ---------- проверка ----------

def _close(a, b):
    if a is None or b is None:
        return False
    if b == 0:
        return abs(a) < 1e-12
    return abs(a - b) <= abs(b) * REL_TOL


def ege_norm(s):
    return re.sub(r"\s+", "", str(s or "")).replace(",", ".").replace("−", "-").replace("–", "-").rstrip(".")


def one_off(a, b, any_order=False):
    """ЕГЭ: одна ошибка в последовательности цифр — 1 балл из 2. Для «порядок любой» — одна лишняя или пропущенная цифра."""
    a, b = ege_norm(a), ege_norm(b)
    if not (a.isdigit() and b.isdigit()):
        return False
    if any_order:
        sa, sb = set(a), set(b)
        return len(sa ^ sb) == 1
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def check_part(p, f, std=False):
    """p — пункт задания, f — что ввёл ученик {'m','e','n','u'} → (верно ли, пояснение)."""
    f = f or {}
    ok_unit = True
    if p.get("unit"):
        ok_unit = unit_norm(f.get("u")) == unit_norm(p["unit"])
    if p["kind"] == "ege":
        a, b = ege_norm(f.get("v")), ege_norm(p["v"])
        if p.get("any") and a.isdigit() and b.isdigit():
            a, b = "".join(sorted(a)), "".join(sorted(b))      # «выберите все верные»: порядок цифр любой
        na, nb = num(a), num(b)
        ok = bool(a) and (a == b or (na is not None and nb is not None and na == nb))
        return ok, "" if ok else "ответ"
    if p["kind"] == "pow":
        try:
            ok = int(str(f.get("e", "")).strip().replace("−", "-")) == p["e"]
        except ValueError:
            ok = False
    elif p["kind"] == "sci":
        m, e = num(f.get("m")), num(f.get("e"))
        ok = m is not None and e is not None and e == int(e) and _close(m * 10 ** e, p["m"] * 10 ** p["e"])
        if ok and std and not (1 <= abs(m) < 10):
            return False, "не стандартный вид"
    else:
        ok = _close(num(f.get("n")), p["n"])
    if ok and not ok_unit:
        return False, "единицы"
    return ok, "" if ok else "число"


def grade(body, fields):
    """→ (баллы, [(пункт, верно, пояснение)])"""
    parts = body.get("auto") or []
    std = bool(re.search(r"стандартн", body.get("text", ""), re.I))
    res = [(p, *check_part(p, (fields or {}).get(str(i)), std)) for i, p in enumerate(parts)]
    n_ok = sum(1 for _, ok, _ in res if ok)
    mx = int(body.get("max") or 0)
    pts = mx if parts and n_ok == len(parts) else (mx * n_ok) // len(parts) if parts else 0
    if len(parts) == 1 and parts[0]["kind"] == "ege" and n_ok == 0 and mx == 2 \
            and one_off((fields or {}).get("0", {}).get("v"), parts[0]["v"], parts[0].get("any")):
        pts = 1                                          # ЕГЭ: одна ошибка в последовательности — 1 балл
    return pts, res


def filled(body, fields):
    for i, p in enumerate(body.get("auto") or []):
        f = (fields or {}).get(str(i)) or {}
        need = {"pow": ["e"], "sci": ["m", "e"], "num": ["n"], "ege": ["v"]}[p["kind"]] + (["u"] if p.get("unit") else [])
        if any(not str(f.get(k, "")).strip() for k in need):
            return False
    return True


def show(p, f=None):
    """Пункт (или ответ ученика по этому пункту) строкой для экрана проверки."""
    if p["kind"] == "ege":
        return str(p["v"] if f is None else (f or {}).get("v", ""))
    if f is None:
        v = {"pow": f"10^{p.get('e')}", "sci": f"{_fmt(p['m'])}·10^{p['e']}" if p['kind'] == 'sci' else '',
             "num": _fmt(p["n"]) if p["kind"] == "num" else ""}[p["kind"]]
        return v + (f" {p['unit']}" if p.get("unit") else "")
    f = f or {}
    v = {"pow": f"10^{f.get('e', '')}", "sci": f"{f.get('m', '')}·10^{f.get('e', '')}", "num": f"{f.get('n', '')}"}[p["kind"]]
    return v + (f" {f.get('u', '')}" if p.get("unit") else "")
