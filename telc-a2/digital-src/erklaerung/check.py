#!/usr/bin/env python3
"""telc A2 해설 데이터 점검 — 의심스러운 곳을 알려 줍니다(멈추지 않음).

python3 -I digital-src/erklaerung/check.py <app-folder> [N …]      N을 생략하면 모든 회차

살펴보는 것
  1. 설명 글(why, trap, wrong, tip …) 속의 „…“ 인용이 그 시험의 본문·대본·문항에 있는지
  2. 반말, ‘~다’ 체, 해요체가 설명 글에 섞였는지(친구에게 쓰는 편지와 대화의 번역은 해요체)
  3. ‘von Beruf’, 낮은 따옴표 ‚, 곧은 따옴표, 다른 급수와 다르게 쓴 말(낱말·선지·까닭)
  4. 조사 을/를, 과/와, 으로/로가 앞말의 받침과 맞는지(한글로 끝나는 말만)
  5. 같은 독일어 표현의 번역이 회차마다 다른지(Redemittel)
"""
import glob, importlib, json, os, re, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
APP = sys.argv[1]
NS = [int(x) for x in sys.argv[2:]] or sorted(int(re.search(r"erk(\d+)_lesen", f).group(1)) for f in glob.glob(os.path.join(HERE, "erk*_lesen.py")))

def flat(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from flat(v)
    elif isinstance(o, (list, tuple)):
        for v in o: yield from flat(v)

norm = lambda s: re.sub(r"\s+", " ", s).strip()
BANMAL = re.compile(r"(?<![니까])다[.!]?$"); YO = re.compile(r"[요죠][.!?]?$")

def saetze(t):
    t = re.sub(r"„[^“]*“", "Q", t); t = re.sub(r"‘[^’]*’", "q", t); t = re.sub(r"\([^)]*\)", "", t)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()]

def batchim(ch): return (ord(ch) - 0xAC00) % 28 if "가" <= ch <= "힣" else None
def josa(t):
    t = re.sub(r"(?<![가-힣])(벽난로|진로|마을|사과|서로|따로|바로|새로|그대로|가을|지을)(?![가-힣])", "", t)
    for m in re.finditer(r"([가-힣])(으로|로|을|를|과|와)(?=[ ,.)])", t):       # 은/는은 동사 꼴(맞는, 있는)과 구별되지 않아 뺍니다
        b = batchim(m.group(1)); j = m.group(2)
        if j in ("으로", "로"): ok = (b not in (0, 8)) == (j == "으로")
        else: ok = (b != 0) == (j in ("을", "과"))
        if not ok: yield t[max(0, m.start()-8):m.end()+4]

total = 0; rede = defaultdict(set)
for N in NS:
    D = json.load(open(os.path.join(APP, "digital-src", "data", f"mt{N}.json"), encoding="utf-8"))
    corpus = norm(" ".join(flat(D)))
    warn = []
    def W(*a): warn.append(" ".join(a))
    def text(wo, t):
        for q in re.findall(r"„([^“]+)“", t):
            for st in re.split(r"\s*…\s*", q):
                st = st.strip(" .,;:!?")
                if len(st) >= 6 and st not in corpus: W(wo, "원문에 없는 „…“:", st)
        for s in saetze(t):
            if BANMAL.search(s): W(wo, "‘~다’ 체:", s[-40:])
            if YO.search(s): W(wo, "해요체:", s[-40:])
    for m in ("hoeren", "lesen", "schreiben"):
        M = importlib.import_module(f"erk{N}_{m}")
        raw = open(os.path.join(HERE, f"erk{N}_{m}.py"), encoding="utf-8").read()
        for w in ("von Beruf", "‚", "낱말", "선지", "까닭", "당신"):
            for x in re.finditer(w, raw):
                if not (w == "당신" and "Ihre Tasche(당신의" in raw[x.start()-12:x.end()+2]): W(m, "쓰지 않는 말:", w, raw[max(0, x.start()-15):x.end()+15].replace("\n", " "))
        for name in [n for n in dir(M) if n.isupper()]:
            P = getattr(M, name)
            for k in ("intro", "tip", "unused", "situation"):
                if P.get(k): text(f"{name} {k}", P[k])
            for t in P.get("traps", []): text(f"{name} traps", t)
            for i in P.get("items", []):
                wo = f"{name} {i['no']}"
                for k in ("stko", "why", "trap"):
                    if i.get(k): text(f"{wo} {k}", i[k])
                w = i.get("wrong") or {}
                for a, t in w.items(): text(f"{wo} wrong {a}", t)
            for de, ko in P.get("redemittel", []): rede[de].add(ko)
            if name == "SPRECHEN":
                for T in P.values():
                    text(f"{name} task", T["task"])
                    for t in T["points"]: text(f"{name} points", t.split(":")[0] + "." if ":" in t else t)
                    for de, ko in T["redemittel"]: rede[de].add(ko)
            for s in flat(P):
                for j in josa(s): W(name, "조사:", j)
    print(f"MT{N}: {len(warn)}"); [print("   ", w) for w in warn]; total += len(warn)
for de, ko in sorted(rede.items()):
    if len(ko) > 1: print("번역 두 가지:", de, sorted(ko))
print("모두", total)
