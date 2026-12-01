#!/usr/bin/env python3
"""telc C1 Hochschule 해설 데이터 점검 — 의심스러운 곳을 알려 줍니다(멈추지 않음).

python3 -I check.py <app-folder> <N> [<N> …]      N을 생략하면 erkN_lesen.py가 있는 모든 회차

살펴보는 것
  1. 해설 글(why, wrong, trap, unused, tip, intro, summary …) 속의 „…“ 인용이 그 시험의 본문·대본·문항·모범 답안에 있는지
  2. 반말, ‘~다’ 체, 해요체가 설명 글에 섞였는지, 인용 해석(basis)에 반말이 있는지 / ‘von Beruf’, 낮은 따옴표 ‚, 곧은 따옴표
  3. 빠진 키, 빈 글, 문항 수, wrong 보기, vocab 수
  4. Lesen 1·Hören 1의 unused가 실제로 쓰이지 않는 보기를 모두 말하는지
  5. tip이 ‘문항 순서와 … 순서가 같다’고 하는데 실제 인용 위치가 어긋나는지
"""
import glob
import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
APP = sys.argv[1]
NS = [int(x) for x in sys.argv[2:]] or sorted(int(re.search(r"erk(\d+)_lesen", f).group(1)) for f in glob.glob(os.path.join(HERE, "erk*_lesen.py")))


def flat(o):
    """dict·list 안의 모든 문자열."""
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from flat(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            yield from flat(v)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


BAD_END = re.compile(r"(?<![니까])다[.!]?$")          # ~한다. ~이다. (합니다/입니다는 통과)
YO_END = re.compile(r"[요죠][.!?]?$")
POLITE_END = re.compile(r"(요|죠|니다|니까|시오|세요)[.!?]?$")   # 해석 문장은 합니다체나 해요체


def sentences(t):
    t = re.sub(r"„[^“]*“", "Q", t)                    # 독일어 인용은 뺍니다
    t = re.sub(r"‘[^’]*’", "q", t)                    # 뜻풀이 따옴표 안은 뺍니다
    t = re.sub(r"\([^)]*\)", "", t)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()]


def tone(W, where, text):
    for s in sentences(text or ""):
        if BAD_END.search(s):
            W(f"{where}: ‘~다’ 체? … {s[-40:]}")
        if YO_END.search(s):
            W(f"{where}: 해요체? … {s[-40:]}")


def formal(W, where, text):
    """번역(stko, ko, statements_ko)은 합니다체."""
    for s in sentences(text or ""):
        if re.search(r"[가-힣][.!?]?$", s) and (BAD_END.search(s) or YO_END.search(s)):
            W(f"{where}: 합니다체가 아님 … {s[-40:]}")


total = 0
for N in NS:
    warn = []
    W = warn.append
    D = json.load(open(os.path.join(APP, "digital-src", "data", f"mt{N}.json"), encoding="utf-8"))
    for m in (f"erk{N}_lesen", f"erk{N}_hoeren"):
        sys.modules.pop(m, None)
    le = importlib.import_module(f"erk{N}_lesen")
    ho = importlib.import_module(f"erk{N}_hoeren")
    corpus = norm(" ".join(flat({k: D[k] for k in ("lesen", "hoeren", "hoertexte", "schreiben", "muendlich", "muster")})))

    def gq(where, t):
        for q in re.findall(r"„([^“]+)“", t or ""):
            for piece in re.split(r"\s*…\s*", q):
                piece = piece.strip(" .,;:!?")
                if len(piece) >= 8 and norm(piece) not in corpus:
                    W(f"{where}: 원문에 없는 „…“: {piece[:70]}")

    L, H = D["lesen"], D["hoeren"]
    STEMS = {i["no"]: i["stem"] for t in (L["t2"], H["t2"]) for i in t["items"]}
    parts = [("L1", le.LESEN1), ("L2", le.LESEN2), ("L3", le.LESEN3), ("SB", le.SB),
             ("H1", ho.HOEREN1), ("H2", ho.HOEREN2), ("H3", ho.HOEREN3)]
    want = {"L1": len(L["t1"]["items"]), "L2": len(L["t2"]["items"]), "L3": len(L["t3"]["items"]), "SB": len(L["sb"]["items"]),
            "H1": len(H["t1"]["items"]), "H2": len(H["t2"]["items"]), "H3": len(H["t3"]["items"])}
    nvoc = {"L1": 2, "L2": 2, "L3": 2}
    OPTS = {i["no"]: i["options"] for t in (L["sb"], H["t2"]) for i in t["items"]}
    for name, part in parts:
        its = part["items"]
        if len(its) != want[name]:
            W(f"{name}: 문항 {len(its)}개 (기대 {want[name]})")
        for k in ("intro", "tip"):
            if not part.get(k):
                W(f"{name}: {k} 없음")
            gq(f"{name} {k}", part.get(k))
            tone(W, f"{name} {k}", part.get(k))
        for k in ("unused", "note"):
            if part.get(k):
                gq(f"{name} {k}", part.get(k))
                tone(W, f"{name} {k}", part.get(k))
        if name in ("L1", "H1") and not part.get("unused"):
            W(f"{name}: unused 없음")
        if name in ("H2", "H3") and not part.get("title"):
            W(f"{name}: title 없음")
        for it in its:
            where = f"{name} {it['no']}"
            need = {"SB": ("why", "ko"), "H1": ("basis", "why", "summary"), "H3": ("basis", "why", "stko", "ko")}.get(name, ("basis", "why", "stko"))
            for k in need:
                if k not in it or (not it[k] and not (name == "SB" and k == "ko")):
                    W(f"{where}: {k} 없음")
            if name in ("SB", "H2"):
                w = it.get("wrong", {})
                if sorted(w) != sorted(set(OPTS[it["no"]]) - {it["ans"]}):
                    W(f"{where}: wrong 보기 {sorted(w)} (정답 {it['ans']})")
            if name == "H2":
                stem = STEMS.get(it["no"], "")
                if "…" in stem and "…" not in it["stko"]:
                    W(f"{where}: 줄기에 …가 있는데 번역에 …가 없음")
            if name in nvoc and len(it.get("vocab", [])) != nvoc[name]:
                W(f"{where}: vocab {len(it.get('vocab', []))}개 (기대 {nvoc[name]})")
            if name in ("L1", "L3", "H1") and "trap" not in it:
                W(f"{where}: trap 키 없음(없으면 \"\")")
            texts = [("why", it.get("why", "")), ("trap", it.get("trap", "") or ""), ("summary", it.get("summary", "")),
                     ("accept", it.get("accept", "") or "")] + [(f"wrong {a}", b) for a, b in it.get("wrong", {}).items()]
            for k, t in texts:
                gq(f"{where} {k}", t)
                tone(W, f"{where} {k}", t)
            for k in ("stko", "ko"):
                if isinstance(it.get(k), str):
                    formal(W, f"{where} {k}", it[k])
            for b in it.get("basis", []):
                for s in sentences(b[1] if len(b) > 1 else ""):
                    if re.search(r"[가-힣][.!?]?$", s) and not POLITE_END.search(s):
                        W(f"{where} basis 해석: 반말? (친구끼리의 대화도 해요체) … {s[-40:]}")
    hl = le.LESEN3.get("headline", {})
    if sorted(hl.get("wrong", {})) != sorted(set(L["t3"]["headline"]["options"]) - {hl.get("ans")}):
        W(f"L3 24: wrong 보기 {sorted(hl.get('wrong', {}))}")
    for k in ("why", "stko"):
        if not hl.get(k):
            W(f"L3 24: {k} 없음")
    tone(W, "L3 24 why", hl.get("why"))
    gq("L3 24 why", hl.get("why"))
    for a, b in hl.get("wrong", {}).items():
        tone(W, f"L3 24 wrong {a}", b)
    for a, b in hl.get("ko", {}).items():
        formal(W, f"L3 24 ko {a}", b)
    for k, v in le.LESEN2.get("sections", {}).items():
        tone(W, f"L2 sections {k}", v)
    for k, v in ho.HOEREN1.get("statements_ko", {}).items():
        formal(W, f"H1 statements_ko {k}", v)
    # 4. unused
    for name, part, pool in (("L1", le.LESEN1, {s["letter"] for s in L["t1"]["sentences"]}),
                             ("H1", ho.HOEREN1, {s["letter"] for s in H["t1"]["statements"]})):
        t = L["t1"] if name == "L1" else H["t1"]
        used = {i["answer"] for i in t["items"]}
        for k in sorted(pool - used):
            if not re.search(rf"(?<![a-zA-Zäöü]){k}(?![a-zA-Zäöü])", part.get("unused", "")):
                W(f"{name} unused: 쓰이지 않는 {k}에 대한 말이 없음")
    # 5. 문항 순서
    HT = D["hoertexte"]
    src = {"L3": " ".join(L["t3"]["paragraphs"]),
           "H2": " ".join(u["text"] for u in HT["t2"]["turns"]),
           "H3": " ".join(p for u in HT["t3"]["turns"] for p in u["paragraphs"])}
    for name, part in parts:
        if name not in src:
            continue
        pos = []
        for it in part["items"]:
            ps = [x for x in (src[name].find(b[0]) for b in it["basis"]) if x >= 0] or [-1]
            pos.append((it["no"], min(ps), max(ps)))
        bad = [f"{b[0]}번이 {a[0]}번보다 먼저" for a, b in zip(pos, pos[1:]) if 0 <= b[2] < a[1]]
        if bad and re.search(r"순서(가|와)[^.]*같습니다|순서대로 나옵니다", part.get("tip", "")) and "대체로" not in part.get("tip", ""):
            W(f"{name} tip: 순서가 같다고 했지만 원문에서는 {', '.join(bad)} 나옵니다")
        elif bad:
            print(f"   (참고) MT{N} {name}: 원문에서 {', '.join(bad)}")
    # 쓰기·말하기
    S, SP = ho.SCHREIBEN, ho.SPRECHEN
    if not S.get("traps"):
        W("Schreiben: traps 없음")
    for x in S.get("traps", []):
        tone(W, "Schreiben traps", x)
        gq("Schreiben traps", x)
    for k, t in enumerate(S["themes"], 1):
        for key in ("title", "situation", "task_ko", "quotes_ko", "quotes_use", "hint_ko", "model_ko", "lp", "redemittel"):
            if not t.get(key):
                W(f"Schreiben {k}: {key} 없음")
        tone(W, f"Schreiben {k} situation", t.get("situation"))
        for x in t.get("quotes_use", []):
            tone(W, f"Schreiben {k} quotes_use", x)
            gq(f"Schreiben {k} quotes_use", x)
        for x in t.get("task_ko", []) + t.get("quotes_ko", []) + [t.get("hint_ko", "")]:
            formal(W, f"Schreiben {k} 번역", x)
    t1, t2 = SP.get("t1", {}), SP.get("t2", {})
    for th in t1.get("themen", []):
        if len(th.get("ideas", [])) < 3 or not th.get("ko") or not th.get("title"):
            W(f"Sprechen 1 {th.get('title')}: title, ko, ideas 3개 이상이 필요함")
        formal(W, f"Sprechen 1 {th.get('title')} ko", th.get("ko"))
    for key in ("muster", "zus_muster"):
        if not t1.get(key):
            W(f"Sprechen 1: {key} 없음")
    for z in t2.get("zitate", []):
        for key in ("ko", "deutung", "pro", "contra"):
            if not z.get(key):
                W(f"Sprechen 2: Zitat {key} 없음")
        tone(W, "Sprechen 2 deutung", z.get("deutung"))
        formal(W, "Sprechen 2 ko", z.get("ko"))
    if not t2.get("muster"):
        W("Sprechen 2: muster 없음")
    for x in [t1.get("muster", ""), t1.get("zus_muster", ""), t2.get("muster", "")] + t1.get("points", []) + t2.get("points", []):
        tone(W, "Sprechen", x)
        gq("Sprechen", x)
    # 공통
    blob = " ".join(flat([p for _, p in parts] + [S, SP]))
    if "von Beruf" in blob:
        W("‘von Beruf’ 표현이 있음")
    # 한국어 글에서만 봅니다(독일어 원문 인용 „…“ 안의 ‚…‘는 원문 그대로이므로 괜찮음)
    ko_texts = [re.sub(r"„[^“]*“", "", t) for t in flat([p for _, p in parts] + [S, SP]) if re.search(r"[가-힣]", t)]
    if any("‚" in t for t in ko_texts):
        W("한국어 글에 낮은 따옴표 ‚ 가 있음 (‘ ’로)")
    if re.search(r"[가-힣]'|'[가-힣]", blob):
        W("곧은 따옴표 ' 가 한국어에 붙어 있음 (‘ ’로)")
    if re.search(r'[가-힣]"|"[가-힣]', blob):
        W('곧은 따옴표 " 가 한국어에 붙어 있음')
    print(f"== Modelltest {N}: {len(warn)}건")
    for w in warn:
        print("  ·", w)
    total += len(warn)
print(f"합계 {total}건")
