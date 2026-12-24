#!/usr/bin/env python3
"""telc C1 HS Modelltest PDF의 Hörtexte(25–30쪽)와 말하기 모범 예시(Musterlösungen, 22–24쪽)를 mtN.json에 넣습니다.

python3 -I digital-src/erklaerung/pdf-texte.py . 1 2 3 4 5 6 7 8      (앱 폴더 telc-c1-hs/ 에서)

- mtN.json에 "hoertexte"와 "muster"를 넣거나 새로 씁니다. 다른 칸은 건드리지 않고, 파일의 들여쓰기와 끝 줄바꿈도 그대로 둡니다.
- 두 칸은 해설(build.py)만 씁니다. build-digital.py는 시험 화면에 넣지 않습니다.
- 쪽은 머리글(„Modelltest … Hörtexte“, „… Musterlösungen“)로 찾습니다. pdftotext -layout(poppler)이 필요합니다.
  -raw는 일부 낱말 사이의 띄어쓰기를 잃고, 기본 모드는 KI-Programme 같은 붙임표까지 지우므로 -layout을 씁니다.
- 줄 끝 붙임표는 다음 줄이 소문자로 시작할 때만 지웁니다(und·oder·bzw. 앞은 „- “로 남김). 옆면의 거꾸로 된 글자(etxetröH …)는 지웁니다.
"""
import json
import os
import re
import subprocess
import sys

APP = sys.argv[1]
NUMS = [int(x) for x in sys.argv[2:]]
SIDE = ("etxetröH", "negnusölretsuM", "negnusöL", "ratnemmoK", "kcurdsuA rehcildnüM", "kcurdsuA rehciltfirhcS",
        "nehcarpsetkenkcuB", "nesetkeuB")


def page(pdf, p):
    out = subprocess.run(["pdftotext", "-layout", "-f", str(p), "-l", str(p), pdf, "-"], capture_output=True, text=True, check=True).stdout
    return out.splitlines()


def header(lines):
    for ln in lines[:6]:
        m = re.search(r"Modelltest (?:[IVX]+|\d+) (.+?)\s*$", ln)
        if m:
            return m.group(1).strip()
    return ""


def clean(lines):
    """머리글·쪽 번호·옆면 글자를 지운 (들여쓰기, 글) 줄."""
    out = []
    for ln in lines:
        for s in SIDE:
            ln = ln.replace(s, "")
        if re.search(r"Modelltest (?:[IVX]+|\d+) (Hörtexte|Musterlösungen)\s*$", ln) or re.fullmatch(r"\s*\d{1,2}\s*", ln):
            continue
        if ln.strip() in ("HÖRTEXTE", "Hörtexte", "Musterlösungen", "Lösungen", "Kommentar"):
            continue
        ln = ln.replace("\u2010", "-").replace("\u00ad", "-")         # Trennstrich(‐)와 weiches Trennzeichen → -
        if not ln.strip():
            out.append((None, ""))
            continue
        out.append((len(ln) - len(ln.lstrip()), ln.rstrip().strip()))
    return out


def join(parts):
    """줄을 이어 붙입니다(줄 끝 붙임표 규칙)."""
    s = ""
    for t in parts:
        if not s:
            s = t
        elif re.search(r"[A-Za-zÄÖÜäöüß]-$", s):
            if re.match(r"(und|oder|bzw\.|sowie)\b", t):
                s = s + " " + t
            elif re.match(r"[a-zäöüß]", t):
                s = s[:-1] + t
            else:
                s = s + t
        else:
            s = s + " " + t
    return re.sub(r"\s+", " ", s).strip()


def pages_with(pdf, title):
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
    res = []
    for p in range(18, n + 1):
        ls = page(pdf, p)
        if header(ls) == title:
            res.append(ls)
    return res


def split_teile(rows):
    """Hörtexte를 Teil 1–3으로 나눕니다: 제목 줄 „Hörverstehen, Teil N – …“."""
    teile, cur = {}, None
    for ind, t in rows:
        m = re.match(r"Hörverstehen, Teil (\d) – (.+)$", t or "")
        if m:
            cur = m.group(1)
            teile[cur] = {"title": m.group(2).strip(), "rows": []}
            continue
        if cur and t and not teile[cur]["rows"] and teile[cur]["title"].count("„") > teile[cur]["title"].count("“"):
            teile[cur]["title"] += " " + t.strip()      # 두 줄에 걸친 제목(„… der / Verschlüsselung“)
            continue
        if cur:
            teile[cur]["rows"].append((ind, t))
    return teile


def turns(rows, labels, paras=False):
    """말하는 사람 표시(„Label: …“)로 나눈 발화. paras=True이면 짧은 줄 뒤에서 문단을 나눕니다."""
    full = sorted(len(t) for ind, t in rows if t)
    width = full[int(len(full) * 0.9)] if full else 100
    res, cur, buf = [], None, []

    def flush_par():
        if buf and cur is not None:
            cur["paragraphs"].append(join(buf))
        buf.clear()

    for ind, t in rows:
        if not t:
            continue
        m = re.match(r"(" + "|".join(re.escape(x) for x in labels) + r"):\s*(.*)$", t)
        if m:
            flush_par()
            cur = {"who": m.group(1), "paragraphs": []}
            res.append(cur)
            if m.group(2):
                buf.append(m.group(2))
            continue
        if cur is None:
            continue
        buf.append(t)
        if paras and len(t) < 0.82 * width and re.search(r"[.!?“…:]$", t):
            flush_par()
    flush_par()
    for u in res:
        u["text"] = " ".join(u["paragraphs"])
        if not paras:
            del u["paragraphs"]
    return res


def labels_of(rows, cast):
    """줄 앞의 „X:“ 가운데 두 번 이상 나오거나 출연자 줄(cast)에 이름이 있는 것."""
    cnt = {}
    for ind, t in rows:
        m = re.match(r"([A-ZÄÖÜ][\wÄÖÜäöüß.\-]*(?: [A-ZÄÖÜ][\wÄÖÜäöüß.\-]*){0,2}):\s", t or "")
        if m and len(m.group(1)) <= 30:
            cnt[m.group(1)] = cnt.get(m.group(1), 0) + 1
    keep = []
    for k, v in cnt.items():
        last = k.split()[-1]
        if v >= 2 or (cast and last in cast):
            keep.append(k)
    return sorted(keep, key=len, reverse=True)


def hoertexte(pdf):
    rows = []
    for ls in pages_with(pdf, "Hörtexte"):
        rows += clean(ls)
    T = split_teile(rows)
    out = {}
    # Teil 1: Sprecherin 1 … Sprecher 8
    r1 = T["1"]["rows"]
    lab1 = sorted({m.group(1) for ind, t in r1 if t for m in [re.match(r"(Sprecher(?:in)? \d):", t)] if m}, key=len, reverse=True)
    out["t1"] = {"title": T["1"]["title"], "turns": turns(r1, lab1)}
    for k in ("2", "3"):
        r = T[k]["rows"]
        cast = next((t for ind, t in r if t and "·" in t), "")
        body = [x for x in r if x[1] != cast]
        labs = labels_of(body, cast)
        out["t" + k] = {"title": T[k]["title"], "cast": cast, "turns": turns(body, labs, paras=(k == "3"))}
    return out


def muster(pdf):
    rows = []
    for ls in pages_with(pdf, "Musterlösungen"):
        rows += clean(ls)
    # 말하기 부분만
    start = next(i for i, (ind, t) in enumerate(rows) if t and re.match(r"Mündlicher Ausdruck, Teil 1A", t))
    rows = rows[start:]
    blocks, cur = {}, None
    for ind, t in rows:
        m = re.match(r"Mündlicher Ausdruck, Teil (1A|1B|2) – (.+)$", t or "")
        if m:
            cur = m.group(1)
            blocks[cur] = {"name": m.group(2).strip(), "rows": []}
            continue
        if cur:
            blocks[cur]["rows"].append((ind, t))
    res = {}
    # 1A: 첫 줄은 머리(Teilnehmer/in …), 나머지는 문단(짧은 줄 뒤에서 나눔)
    r = [x for x in blocks["1A"]["rows"] if x[1]]
    head, k = r[0][1], 1
    while not head.endswith(")") and k < len(r):                    # 머리가 두 줄이면 이어 붙입니다
        head = join([head, r[k][1]])
        k += 1
    full = sorted(len(t) for ind, t in r[k:])
    width = full[int(len(full) * 0.9)]
    pars, buf = [], []
    for ind, t in r[k:]:
        # 발표의 짜임 신호(Zunächst zu …, Nun zu …, Mein Fazit …)로 시작하는 줄은 새 문단입니다
        if buf and re.match(r"(Zunächst zu|Nun zu|Mein Fazit|Zum Schluss|Abschließend|Zusammenfassend|Damit komme ich)", t):
            pars.append(join(buf))
            buf = []
        buf.append(t)
        if len(t) < 0.82 * width and re.search(r"[.!?“…:]$", t):
            pars.append(join(buf))
            buf = []
    if buf:
        pars.append(join(buf))
    res["praes"] = {"name": blocks["1A"]["name"], "head": head, "paragraphs": pars}
    for key, b in (("zus", "1B"), ("disk", "2")):
        r = [x for x in blocks[b]["rows"] if x[1]]
        head = ""
        if b == "2" and r and r[0][1].startswith("Zitat"):
            k = 1
            while k < len(r) and not re.match(r"[ABC]\s+[A-ZÄÖÜ„]", r[k][1]):   # 머리가 두 줄이면 이어 붙입니다
                k += 1
            head = join([t for ind, t in r[:k]])
            r = r[k:]
        tu, cur = [], None
        for ind, t in r:
            m = re.match(r"([ABC])\s+([A-ZÄÖÜ„].*)$", t)           # 새 발화: 줄 앞의 A/B/C와 대문자로 시작하는 글
            if m:
                cur = {"who": m.group(1), "parts": [m.group(2)]}
                tu.append(cur)
            elif cur:
                cur["parts"].append(t)
        res[key] = {"name": blocks[b]["name"], "head": head, "turns": [{"who": u["who"], "text": join(u["parts"])} for u in tu]}
    return res


for n in NUMS:
    pdf = os.path.join(APP, f"telc C1 HS Modelltest {n}.pdf")
    path = os.path.join(APP, "digital-src", "data", f"mt{n}.json")
    raw = open(path, encoding="utf-8").read()
    d = json.loads(raw)
    _m = re.match(r"\{\n( +)\"", raw)
    indent, last_nl = (len(_m.group(1)) if _m else 2), raw.endswith("\n")
    d["hoertexte"] = hoertexte(pdf)
    d["muster"] = muster(pdf)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=indent)
        if last_nl:
            fh.write("\n")
    h, m = d["hoertexte"], d["muster"]
    print(f"mt{n}: Hören 1 {len(h['t1']['turns'])} Sprecher · t2 {len(h['t2']['turns'])} Beiträge {sorted({u['who'] for u in h['t2']['turns']})}"
          f" · t3 {len(h['t3']['turns'])} Beiträge {sorted({u['who'] for u in h['t3']['turns']})}, {sum(len(u['paragraphs']) for u in h['t3']['turns'])} Absätze"
          f" | Muster 1A {len(m['praes']['paragraphs'])} Abs. · 1B {len(m['zus']['turns'])} · 2 {len(m['disk']['turns'])}")
