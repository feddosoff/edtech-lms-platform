"""Планы занятий: перенос логики старого сайта 1-в-1 (Code.gs buildPlan_/expandP_, Index.html buildPlan/locPlan/stuFilt).

Объект плана P: {txt, start 'YYYY-MM-DD', dl 'next'|'3'|'5'|'7'|'none', L/W/V — дни недели (вс0 … сб6) уроков,
вебинаров, видео, TM {les|web|vid|dup: {день: 'HH:MM'}}, D {день-дубль: день-источник}}.
Строка плана: [дд.мм] [чч:мм] [вид:] [чч:мм] тема | ДЗ [до дд.мм]; «#шаблон аргументы»; «>», «м>», «+>» — подстроки.
Ключ занятия hsh(iso(дата)+вид+тема) совпадает со старым сайтом — старые галочки переносятся.
"""
import re
from datetime import date, datetime, timedelta

WD = {"вс": 0, "пн": 1, "вт": 2, "ср": 3, "чт": 4, "пт": 5, "сб": 6}
WD_NAME = {v: k for k, v in WD.items()}
ORD = [1, 2, 3, 4, 5, 6, 0]
KIND = {"vid": "ВИДЕОУРОК", "les": "УРОК", "web": "ВЕБИНАР", "test": "ПРОБНИК", "call": "ДОПСОЗВОН", "my": "ЛИЧНОЕ",
        "rec": "ЗАПИСЬ"}
MG = ["янв", "фев", "мар", "апр", "мая", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"]
MONTHS = ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь", "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"]

_M = ("# Занятия\nУроки — был(а) на каждом ×8\nВебинары ×4\nВидеоуроки — посмотрел(а) и сделал(а) упражнения ×4\n"
      "# Домашка\nДЗ сдано вовремя ×12\nРазобрал(а) ошибки после проверки ×12\n"
      "# Контроль\n★ Пробник — написать и разобрать ошибки\nДопсозвон со мной — принести вопросы\n"
      "# Свой вызов\nВыучил(а) формулы по карточкам месяца\n10 задач сверх ДЗ ×10")
_P = ("#номер\nви: №{1} — уроки на платформе | Задачи урока\n№{1}: разбор на занятии | 10 задач №{1} в тренажёре\n"
      "в: Сложные задачи №{1} | 3 задачи с вебинара\n\n#пробник\nп: Пробный вариант №{1} | Работа над ошибками\n\n"
      "#созвон\nз: Разбор {1} один на один")

# Шаблоны по экзаменам (§4.5). Названия тем года совпадают с началом названий занятий плана — так работает автогалочка.
DEF_TPL_BY_EXAM = {
    "oge": {
        "m": _M, "p": _P, "nt": 25, "p2": 20, "np": 10, "year": "2026/27", "pts": "",
        "y": "# Сентябрь\nВходное тестирование\nУроки по входному тесту\n№6 Дроби и степени\n# Октябрь\n"
             "№7 Числа и координатная прямая\n# Ноябрь\n№8 Корни и степени\n★ Пробник №1\n# Декабрь\n№9 Уравнения\n"
             "# Январь\n№12 Расчёты по формулам\n★ Пробник №2\n# Февраль\n№15 Треугольники\n# Март\n№16 Окружность\n"
             "★ Пробник №3\n# Апрель\nПовторение слабых номеров\n★ Пробник №4\n# Май\n★ Пробник каждую неделю\n"
             "★ ОГЭ — получить свою оценку",
    },
    "ege": {
        "m": _M, "p": _P, "nt": 19, "p2": 13, "np": 10, "year": "2026/27", "pts": "",
        "y": "# Сентябрь\nВходное тестирование\nУроки по входному тесту\n№6 Простейшие уравнения\n# Октябрь\n"
             "№4 Вероятность\n# Ноябрь\n№1 Планиметрия\n★ Пробник №1\n# Декабрь\n№8 Производная и первообразная\n"
             "# Январь\nПовторение слабых номеров\n★ Пробник №2\n# Февраль\n★ Пробник №3\n# Март\n★ Пробник №4\n"
             "# Апрель\n★ Пробник каждую неделю\n# Май\n★ ЕГЭ — забрать свои баллы",
    },
}
DEF_TPL = DEF_TPL_BY_EXAM["ege"]       # алиас для старых вызовов


def new_plan(today):
    return {"txt": "", "start": today.isoformat(), "dl": "next", "L": [2, 5], "W": [6], "V": [1],
            "TM": {"les": {"2": "18:00", "5": "18:00"}, "web": {"6": "16:00"}, "vid": {}}}


def hsh(s):
    """Как в старом сайте: h=(h*31+c)|0 по UTF-16-единицам, затем без знака в base36."""
    h = 0
    b = s.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h = (h * 31 + (b[i] | (b[i + 1] << 8))) & 0xFFFFFFFF
    if h == 0:
        return "0"
    out, d = "", "0123456789abcdefghijklmnopqrstuvwxyz"
    while h:
        h, r = divmod(h, 36)
        out = d[r] + out
    return out


def jsday(d):
    """День недели как в JS: вс=0 … сб=6."""
    return (d.weekday() + 1) % 7


def parse_date(s, ref):
    p = [int(x) for x in s.split(".")]
    if len(p) > 2 and p[2]:
        y = 2000 + p[2] if p[2] < 100 else p[2]
        return date(y, p[1], p[0])
    d = date(ref.year, p[1], p[0])
    if d < ref - timedelta(days=60):
        d = date(ref.year + 1, p[1], p[0])
    return d


def parse_days(s):
    """«вт 18:00, пт 18:00» → ([2, 5], {'2': '18:00', '5': '18:00'})"""
    days, tm = [], {}
    for part in re.split(r"[,;]+", s or ""):
        m = re.match(r"\s*(пн|вт|ср|чт|пт|сб|вс)\s*(\d{1,2}:\d{2})?", part.strip(), re.I)
        if m:
            wd = WD[m.group(1).lower()]
            if wd not in days:
                days.append(wd)
            if m.group(2):
                tm[str(wd)] = ("0" + m.group(2))[-5:]
    return days, tm


def parse_dup(s):
    D, tm = {}, {}
    for part in (s or "").split(","):
        m = re.match(r"\s*(пн|вт|ср|чт|пт|сб|вс)\s*(\d{1,2}:\d{2})?\s*=\s*(пн|вт|ср|чт|пт|сб|вс)\s*$", part, re.I)
        if m:
            d = WD[m.group(1).lower()]
            D[str(d)] = WD[m.group(3).lower()]
            if m.group(2):
                tm[str(d)] = ("0" + m.group(2))[-5:]
    return D, tm


def days_text(days, tm):
    return ", ".join(WD_NAME[d] + (" " + tm[str(d)] if tm.get(str(d)) else "") for d in ORD if d in (days or []))


def dup_text(D, tm):
    return ", ".join(f"{WD_NAME[int(k)]}{' ' + tm[k] if tm.get(k) else ''}={WD_NAME[v]}" for k, v in sorted(
        (D or {}).items(), key=lambda kv: ORD.index(int(kv[0]))))


def tpls_of(tp):
    T, cur = {}, None
    for line in str(tp or "").split("\n"):
        s = line.strip()
        if s.startswith("#"):
            name = s[1:].strip().split()
            cur = name[0].lower() if name else None
            if cur:
                T[cur] = []
        elif cur and s:
            T[cur].append(s)
    return T


def expand(text, tp):
    T = tpls_of(tp)
    out = []
    for raw in str(text or "").split("\n"):
        t = raw.strip()
        m = re.match(r"^((?:\d{1,2}\.\d{1,2}(?:\.\d{2,4})?\s+)?(?:\d{1,2}:\d{2}\s+)?)#(\S+)\s*(.*)$", t)
        k = m and m.group(2).lower()
        if k and k in T:
            args = [a for a in m.group(3).split() if a]
            for i, line in enumerate(T[k]):
                line = re.sub(r"\{(\d)\}", lambda mm: args[int(mm.group(1)) - 1] if int(mm.group(1)) - 1 < len(args) else "", line)
                line = re.sub(r"\s{2,}", " ", line).strip()
                out.append((m.group(1) if i == 0 else "") + line)
        else:
            out.append(raw)
    return "\n".join(out)


KIND_RE = re.compile(r"^(видеоурок|видео|ви|вебинар|пробник|допсозвон|созвон|урок|в|п|з|у)\s*[:.]\s*", re.I)


def _kind(word):
    w = word.lower()
    if w.startswith("ви"):
        return "vid"
    return {"в": "web", "п": "test", "з": "call", "д": "call", "с": "call", "у": "les"}.get(w[0], "les")


def build(P, tp):
    """Текст плана → список занятий [{date, kind, time, title, hw, dl, key, more, mat, plus, copy, twin}]."""
    if not P:
        return []
    start = date.fromisoformat(P.get("start") or date.today().isoformat())
    S = {"les": set(P.get("L") or []), "web": set(P.get("W") or []), "vid": set(P.get("V") or [])}
    TM = P.get("TM") or {}
    TM = {k: {str(a): b for a, b in (TM.get(k) or {}).items()} for k in ("les", "web", "vid", "dup")}
    items = []
    for raw in expand(P.get("txt"), tp).split("\n"):
        t = raw.strip()
        if not t or t.startswith("#"):
            continue
        m = re.match(r"^(м\s*>|\+\s*>|>)\s*(.*)$", t, re.I)
        if m:
            if items:
                f = "mat" if m.group(1).lower().startswith("м") else "plus" if m.group(1).startswith("+") else "more"
                items[-1][f] = (items[-1][f] + "\n" if items[-1].get(f) else "") + m.group(2)
            continue
        d = None
        m = re.match(r"^(\d{1,2}\.\d{1,2}(?:\.\d{2,4})?)\s*", t)
        if m:
            try:
                d = parse_date(m.group(1), start)
            except ValueError:
                d = None
            t = t[m.end():]
        time = ""

        def tm(t):
            nonlocal time
            q = re.match(r"^(\d{1,2}):(\d{2})\s*", t)
            if q:
                time = ("0" + q.group(1))[-2:] + ":" + q.group(2)
                return t[q.end():]
            return t
        t = tm(t)
        kind = "les"
        m = KIND_RE.match(t)
        if m:
            kind = _kind(m.group(1))
            t = t[m.end():]
        t = tm(t)
        parts = re.split(r"\s\|\s|\|", t)
        items.append({"date": d, "kind": kind, "time": time, "title": parts[0].strip(),
                      "hw": " | ".join(parts[1:]).strip(), "more": "", "mat": "", "plus": ""})
    used = {i["date"] for i in items if i["date"]}
    cur = {"les": start, "web": start, "vid": start}
    for it in items:
        pool = "web" if it["kind"] == "web" else "vid" if it["kind"] == "vid" else "les"
        if it["date"] is None:
            own = bool(S[pool])
            days = S[pool] if own else (S["les"] or {1})
            ck = pool if own else "les"
            d = cur[ck]
            for _ in range(501):
                if jsday(d) in days and d not in used:
                    break
                d += timedelta(days=1)
            used.add(d)
            cur[ck] = d + timedelta(days=1)
            it["date"] = d
        if not it["time"]:
            wd = str(jsday(it["date"]))
            tt = TM[pool].get(wd)
            if tt is None and pool != "vid":
                tt = TM["les"].get(wd)
                if tt is None:
                    tt = next((TM[pool][k] for k in sorted(TM[pool], key=int) if TM[pool][k]), None)
            it["time"] = tt or ""
    items.sort(key=lambda i: (i["date"], i["time"]))
    mode = P.get("dl") or "next"
    for n, it in enumerate(items):
        it["dl"] = None
        if not it["hw"]:
            continue
        m = re.search(r"\s*(?:сдать\s*)?до\s+(\d{1,2}\.\d{1,2}(?:\.\d{2,4})?)\s*$", it["hw"], re.I)
        if m:
            try:
                it["dl"] = parse_date(m.group(1), start)
                it["hw"] = it["hw"][:m.start()].strip()
                continue
            except ValueError:
                pass
        if mode == "none":
            continue
        if mode == "next":
            nxt = next((j["date"] for j in items[n + 1:] if j["date"] > it["date"]), None)
            it["dl"] = nxt or it["date"] + timedelta(days=7)
        else:
            it["dl"] = it["date"] + timedelta(days=int(mode))
    for it in items:
        it["key"] = hsh(it["date"].isoformat() + it["kind"] + it["title"])
    D = {int(k): int(v) for k, v in (P.get("D") or {}).items()}
    if D:
        extra = []
        for it in items:
            if it["kind"] != "les":
                continue
            wd = jsday(it["date"])
            for dup, src in D.items():
                if src != wd:
                    continue
                off = ((dup - wd) + 7) % 7
                if not off:
                    continue
                c = dict(it, date=it["date"] + timedelta(days=off), time=TM["dup"].get(str(dup)) or it["time"], copy=True)
                c["key"] = hsh(c["date"].isoformat() + c["kind"] + c["title"])
                c["twin"], it["twin"] = it["key"], c["key"]
                extra.append(c)
        items = sorted(items + extra, key=lambda i: (i["date"], str(i["time"])))
    return items


def localize(items, tz):
    """План группы для ученика в другом часовом поясе: время + tz часов (ключи остаются от МСК)."""
    if not tz:
        return items
    out = []
    for it in items:
        it = dict(it)
        if it["time"]:
            h, mi = map(int, it["time"].split(":"))
            dt = datetime.combine(it["date"], datetime.min.time()) + timedelta(hours=h + tz, minutes=mi)
            it["date"], it["time"] = dt.date(), dt.strftime("%H:%M")
        out.append(it)
    return sorted(out, key=lambda i: (i["date"], i["time"]))


def for_student(items, days):
    """days — дни, когда ученик ходит вживую (пусто — на все). Урок в другой день → «в записи» или убирается дубль."""
    if not days:
        return items
    days, by_key, out = set(days), {i["key"]: i for i in items}, []
    for it in items:
        if it["kind"] == "les":
            live = jsday(it["date"]) in days
            tw = by_key.get(it.get("twin"))
            tw_live = bool(tw) and jsday(tw["date"]) in days
            if not live and (tw_live or it.get("copy")):
                continue
            if not live:
                it = dict(it, rec=True)
        out.append(it)
    return out


def week_start(d):
    """Неделя курса — суббота…пятница."""
    return d - timedelta(days=(jsday(d) + 1) % 7)


def week_label(a):
    b = a + timedelta(days=6)
    if a.month == b.month:
        return f"{a.day}–{b.day} {MG[a.month - 1]}"
    return f"{a.day} {MG[a.month - 1]} – {b.day} {MG[b.month - 1]}"


# ---------- чеклисты ----------

def parse_cl(tx):
    """Текст чеклиста → [{'t': раздел, 'items': [{'t', 'n', 'star'}]}]"""
    secs = []
    for line in str(tx or "").split("\n"):
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            secs.append({"t": re.sub(r"^#+\s*", "", line), "items": []})
            continue
        if not secs:
            secs.append({"t": "", "items": []})
        star = bool(re.match(r"^[★*]\s*", line))
        line = re.sub(r"^[★*]\s*", "", line)
        n = 1
        m = re.search(r"\s*[×xхX]\s*(\d{1,2})\s*$", line)
        if m:
            n = max(1, min(40, int(m.group(1))))
            line = line[:m.start()]
        secs[-1]["items"].append({"t": line, "n": n, "star": star})
    return secs


def cl_progress(secs, c):
    total = sum(i["n"] for s in secs for i in s["items"])
    done = sum(1 for si, s in enumerate(secs) for ii, i in enumerate(s["items"]) for j in range(i["n"])
               if c.get(f"{si}-{ii}-{j}"))
    return done, total


def pct(tx, c):
    tot = 0
    for line in str(tx or "").split("\n"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.search(r"\s*[×xхX]\s*(\d{1,2})\s*$", line)
        tot += max(1, min(int(m.group(1)), 40)) if m else 1
    return min(100, round(len(c or {}) / tot * 100)) if tot else 0


MONTH_LEVELS = ["Старт", "Разгон", "Ускорение", "Финишная прямая", "Месяц закрыт!"]
YEAR_LEVELS = ["Старт", "Разгон", "Набираю ход", "Финишная прямая", "Финиш года!"]


def level(done, total):
    p = round(done / total * 100) if total else 0
    li = 4 if p >= 100 else 3 if p >= 75 else 2 if p >= 50 else 1 if p >= 25 else 0
    left = None if li == 4 or not total else max(1, -(-total * [25, 50, 75, 100][li] // 100) - done)
    return p, li, left


def pts_parse(s):
    out = {}
    for part in str(s or "").split(","):
        m = re.match(r"^\s*(\d+)(?:\s*-\s*(\d+))?\s*:\s*(\d+)\s*$", part)
        if m:
            a, b = int(m.group(1)), int(m.group(2) or m.group(1))
            for n in range(a, b + 1):
                out[n] = int(m.group(3))
    return out


def forecast(y, pts, scale=None, exam=None):
    """Прогноз. С exam — по настройкам экзамена (§1.2): ОГЭ даёт оценку, ЕГЭ — тестовый балл.
    Без exam — как раньше: шкала ЕГЭ (переданная или из exams.FALLBACK).
    Возвращает {"v": значение, "primary": первичные|None, "kind": "mark"|"test", "src": …}."""
    from .. import exams
    if exam:
        cfg = exams.get(exam)
        pts = pts or cfg.get("pts")
    else:
        cfg = exams.FALLBACK["ege"]
        if scale and len(scale) > 10:
            cfg = dict(cfg, scale=scale)
    mark = cfg.get("result") == "mark"
    sc = cfg.get("scale") or []

    def conv(p):
        if mark:
            m = None
            for lo, mm in sorted(cfg.get("marks") or []):
                if p >= lo:
                    m = mm
            return m or 0
        return sc[max(0, min(len(sc) - 1, p))] if sc else 0

    P = [int(v) for v in (y.get("p") or []) if str(v).isdigit() and int(v) > 0]
    pp = pts_parse(pts)
    raw = None
    if pp:
        raw = round(sum(w * (1 if y.get("m", {}).get(str(n)) == 2 else 0.5 if y.get("m", {}).get(str(n)) == 1 else 0)
                        for n, w in pp.items()))
    if P:
        last = P[-2:]
        avg = round(sum(last) / len(last))
        return {"v": conv(avg) if mark else avg, "primary": avg if mark else None,
                "kind": "mark" if mark else "test", "src": "по последним пробникам"}
    if raw:
        return {"v": conv(raw), "primary": raw, "kind": "mark" if mark else "test",
                "src": "по номерам, которые решаешь стабильно"}
    return {"v": 0, "primary": None, "kind": "mark" if mark else "test", "src": ""}
