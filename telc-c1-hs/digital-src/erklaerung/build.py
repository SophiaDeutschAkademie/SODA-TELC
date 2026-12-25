#!/usr/bin/env python3
"""telc Deutsch C1 Hochschule Modelltest N 해설 — 단일 HTML 빌드.

python3 -I build.py <app-folder> <N> <font.ttf> <out.html> [web]
해설 데이터: erkN_lesen.py(LESEN1–3, SB), erkN_hoeren.py(HOEREN1–3, SCHREIBEN, SPRECHEN) — 형식은 FORMAT.md
모든 회차가 함께 쓰는 글: gemeinsam.py
본문·문항·정답·쓰기 과제·모범 답안·말하기 과제: mtN.json
  (hoertexte와 muster는 pdf-texte.py가 시험지 PDF의 Hörtexte와 Musterlösungen에서 옮겨 넣습니다)
web: 저장소용 — 시험 페이지로 돌아가는 버튼과 접속 집계 태그를 넣습니다. 없으면 학생에게 파일로 주는 오프라인판입니다.

빌드 전에 검사합니다(어긋나면 멈춤): 정답, Lesen·Hören 인용이 원문에 그대로 있는지,
Lesen 2는 정답 단락에서 가져온 인용이 있는지, Hören 1은 그 사람이 말한 인용인지,
쓰기 과제·Zitat·모범 답안 문단 수, 말하기 주제와 Zitat 수.
"""
import base64
import html
import importlib
import importlib.util
import io
import itertools
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

APP, N, FONT, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
WEB = len(sys.argv) > 5 and sys.argv[5] == "web"
D = json.load(open(os.path.join(APP, "digital-src", "data", f"mt{N}.json"), encoding="utf-8"))
NR = D["id"]
G = importlib.import_module("gemeinsam")
_l = importlib.import_module(f"erk{N}_lesen")
_h = importlib.import_module(f"erk{N}_hoeren")
LESEN1, LESEN2, LESEN3, SB = _l.LESEN1, _l.LESEN2, _l.LESEN3, _l.SB
HOEREN1, HOEREN2, HOEREN3, SCHREIBEN, SPRECHEN = _h.HOEREN1, _h.HOEREN2, _h.HOEREN3, _h.SCHREIBEN, _h.SPRECHEN
L, H, S, MD, HT, MU = D["lesen"], D["hoeren"], D["schreiben"], D["muendlich"], D["hoertexte"], D["muster"]

spec = importlib.util.spec_from_file_location("sodatheme", os.path.join(APP, "..", "tools", "soda-theme.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)

e = html.escape
RFN = {"r": ("r", "richtig"), "f": ("f", "falsch"), "n": ("–", "nicht im Text")}


def de(s):
    return f'<span lang="de">{e(s)}</span>'


# ---------- 검사 ----------
def same(name, mine, ref):
    got = {i["no"]: i.get("ans") for i in mine}
    want = {i["no"]: i.get("answer") for i in ref}
    if got != want:
        sys.exit(f"{name} 정답 불일치: {got} != {want}")


def need(text, basis, where):
    for b in basis:
        if b[0] not in text:
            sys.exit(f"{where}: 원문에 없는 인용: {b[0][:80]}")


t1, t2, t3, sb = L["t1"], L["t2"], L["t3"], L["sb"]
same("Lesen 1", LESEN1["items"], t1["items"])
same("Lesen 2", LESEN2["items"], t2["items"])
same("Lesen 3", LESEN3["items"], t3["items"])
same("Lesen 24", [LESEN3["headline"]], [t3["headline"]])
same("Sprachbausteine", SB["items"], sb["items"])
same("Hören 1", HOEREN1["items"], H["t1"]["items"])
same("Hören 2", HOEREN2["items"], H["t2"]["items"])
if [i["no"] for i in HOEREN3["items"]] != [i["no"] for i in H["t3"]["items"]]:
    sys.exit("Hören 3: 문항 번호가 시험지와 다릅니다")


def piece_of(pieces, q, where, what):
    """인용이 들어 있는 한 칸(단락, 사람)의 이름."""
    for k, t in pieces.items():
        if q in t:
            return k
    sys.exit(f"{where}: {what} 한 칸 안에 없는 인용: {q[:80]}")


SENT1 = {s["letter"]: s["text"] for s in t1["sentences"]}
ART1 = " ".join([t1["title"], *t1["paragraphs"]])
for it in LESEN1["items"]:
    for b in it["basis"]:
        if b[0] not in ART1 and not any(b[0] in s for s in SENT1.values()):
            sys.exit(f"Lesen {it['no']}: 기사에도 보기 문장에도 없는 인용: {b[0][:80]}")
    if not any("{{" + it["no"] + "}}" in p for p in t1["paragraphs"]):
        sys.exit(f"Lesen {it['no']}: 기사에 빈칸 {{{{{it['no']}}}}}이 없습니다")

SEC2 = {s["letter"]: s["text"] for s in t2["sections"]}
for it in LESEN2["items"]:
    for b in it["basis"]:
        piece_of(SEC2, b[0], f"Lesen {it['no']}", "단락")
    if not any(b[0] in SEC2[it["ans"]] for b in it["basis"]):
        sys.exit(f"Lesen {it['no']}: 정답 단락 {it['ans']}에서 가져온 인용이 없습니다")
if set(LESEN2["sections"]) != set(SEC2):
    sys.exit(f"Lesen 2: sections의 글자가 단락과 다릅니다: {sorted(LESEN2['sections'])}")

ART3 = " ".join(t3["paragraphs"])
for it in LESEN3["items"]:
    need(ART3, it["basis"], f"Lesen {it['no']}")
need(ART3, LESEN3["headline"].get("basis", []), "Lesen 24")
if set(LESEN3["headline"]["ko"]) != set(t3["headline"]["options"]):
    sys.exit("Lesen 24: ko의 글자가 보기와 다릅니다")


# Sprachbausteine: 빈칸이 든 문장을 본문에서 자동으로 잘라 냅니다(서수 29. 과 줄임말 뒤에서는 나누지 않음)
ABBR = ("z. B.", "d. h.", "u. a.", "bzw.", "ca.", "Dr.", "Prof.", "usw.", "etc.", "vgl.", "Nr.", "Mio.", "Mrd.", "Jh.", "v. a.", "s.")


def split_sents(par):
    out, start = [], 0
    for m in re.finditer(r"[.!?…]“?(?=\s+[„(]?[A-ZÄÖÜ0-9{])", par):
        before = par[start:m.end()]
        if re.search(r"(?<![\d.])\b\d{1,2}\.$", before) or any(before.endswith(a) for a in ABBR):
            continue
        out.append(before.strip())
        start = m.end()
    out.append(par[start:].strip())
    return [s for s in out if s]


SB_SENTS = [s for p in sb["paragraphs"] for s in split_sents(p)]
SBQ = {i["no"]: i for i in sb["items"]}
SB_EX = sb["example"]["options"][sb["example"]["answer"]]


def sb_sent(no):
    hits = [s for s in SB_SENTS if "{{" + no + "}}" in s]
    if len(hits) != 1:
        sys.exit(f"Sprachbausteine {no}: 빈칸이 든 문장 {len(hits)}개")
    return hits[0]


SB_KO = {}
for it in SB["items"]:
    if it.get("ko"):
        SB_KO[sb_sent(it["no"])] = it["ko"]
for it in SB["items"]:
    if sb_sent(it["no"]) not in SB_KO:
        sys.exit(f"Sprachbausteine {it['no']}: ko 없음(같은 문장의 다른 문항에도 없음)")
    if it.get("topic") not in G.SB_TOPICS:
        sys.exit(f"Sprachbausteine {it['no']}: topic은 {list(G.SB_TOPICS)} 가운데 하나")


def who_of(turns, b, where):
    """인용이 들어 있는 발화의 말하는 사람. basis의 셋째 칸에 이름을 적으면 그 사람의 발화에서 찾습니다."""
    want = b[2] if len(b) > 2 else None
    for u in turns:
        if b[0] in u["text"] and (want is None or u["who"] == want):
            return u["who"]
    sys.exit(f"{where}: 한 사람의 발화 안에 없는 인용: {b[0][:80]}")


T1 = {u["who"]: u["text"] for u in HT["t1"]["turns"]}
STM = {s["letter"]: s["text"] for s in H["t1"]["statements"]}
for it, q in zip(HOEREN1["items"], H["t1"]["items"]):
    for b in it["basis"]:
        whom = b[2] if len(b) > 2 else q["label"]
        if b[0] not in T1.get(whom, ""):
            sys.exit(f"Hören {it['no']}: {whom}의 말에 없는 인용: {b[0][:80]}")
    if not any(len(b) < 3 or b[2] == q["label"] for b in it["basis"]):
        sys.exit(f"Hören {it['no']}: {q['label']}이 말한 인용이 없습니다")
if set(HOEREN1["statements_ko"]) != set(STM):
    sys.exit("Hören 1: statements_ko의 글자가 보기와 다릅니다")
for it in HOEREN2["items"]:
    for b in it["basis"]:
        who_of(HT["t2"]["turns"], b, f"Hören {it['no']}")
T3P = [{"who": u["who"], "text": p} for u in HT["t3"]["turns"] for p in u["paragraphs"]]
for it in HOEREN3["items"]:
    for b in it["basis"]:
        who_of(T3P, b, f"Hören {it['no']}")

for k, (th, mine) in enumerate(zip(S["themes"], SCHREIBEN["themes"]), 1):
    mp = th["model"]["paragraphs"]
    for key, want in (("task_ko", len(th["paragraphs"])), ("quotes_ko", len(th["quotes"])), ("quotes_use", len(th["quotes"])),
                      ("model_ko", len(mp)), ("lp", len(mp))):
        if len(mine.get(key, [])) != want:
            sys.exit(f"Schreiben Thema {k}: {key} {len(mine.get(key, []))}개, 시험지 {want}개")
if len(SCHREIBEN["themes"]) != len(S["themes"]):
    sys.exit("Schreiben: 주제 수가 시험지와 다릅니다")
TH1 = [(x["who"], k, th) for x in MD["teil1"] for k, th in enumerate(x["themes"], 1)]
if len(SPRECHEN["t1"]["themen"]) != len(TH1):
    sys.exit(f"Sprechen Teil 1: themen {len(SPRECHEN['t1']['themen'])}개, 시험지 {len(TH1)}개")
if len(SPRECHEN["t2"]["zitate"]) != len(MD["teil2"]):
    sys.exit(f"Sprechen Teil 2: zitate {len(SPRECHEN['t2']['zitate'])}개, 시험지 {len(MD['teil2'])}개")


# ---------- 조각 ----------
def quotes(basis, label=None):
    out = []
    for b in basis:
        lab = label(b) if label else ""
        out.append(f'<blockquote><p class="q">{lab}{de(b[0])}</p><p class="tr">{e(b[1])}</p></blockquote>')
    return "".join(out)


def vocab(v):
    if not v:
        return ""
    return '<div class="voc"><h5>어휘</h5><ul>' + "".join(f'<li><b lang="de">{e(a)}</b><span>{e(b)}</span></li>' for a, b in v) + "</ul></div>"


def card(no, ans_html, head, body, cls=""):
    return (f'<article class="card{(" " + cls) if cls else ""}" id="a{no}"><header><span class="no">{no}</span>'
            f'<span class="ans">{ans_html}</span><div class="hd">{head}</div></header>'
            f'<div class="exp">{body}</div></article>')


def tip(t):
    return f'<p class="tip"><b>푸는 요령</b>{e(t)}</p>'


def opts(options, ans, wrong, ko=None):
    return '<ol class="opts">' + "".join(
        f'<li class="{"ok" if k == ans else ""}"><b>{k}</b><span lang="de">{e(v)}</span>'
        + (f'<em class="ko">{e(ko[k])}</em>' if ko and k in ko else "")
        + (f'<em>{e(wrong[k])}</em>' if k in wrong else "") + "</li>" for k, v in options.items()) + "</ol>"


def trap(t, label="함정"):
    return f'<p class="trap"><b>{label}</b>{e(t)}</p>' if t else ""


def why(t):
    return f"<p>{e(t)}</p>"


def section(sid, small, title, intro, tipt):
    return (f'<section id="{sid}"><h2><small>{small}</small>{title}</h2>'
            + (f'<p class="intro">{e(intro)}</p>' if intro else "") + (tip(tipt) if tipt else ""))


def full(summary, inner, cls=""):
    return f'<details class="full{(" " + cls) if cls else ""}"><summary>{summary}</summary><div class="letter">{inner}</div></details>'


def ctx(t):
    return f'<p class="ctx" lang="de">{e(t)}</p>' if t else ""


def used_label(k, used, ex):
    """보기 칸 위의 표시: 예시, 몇 번 문항, 쓰이지 않음."""
    if k in ex:
        return "예시 0", "ex"
    if k in used:
        return " · ".join(f"{n}번" for n in used[k]), ""
    return "쓰이지 않음", "un"


def grid(cells, cls=""):
    return f'<div class="adts{(" " + cls) if cls else ""}">' + "".join(cells) + "</div>"


def gcell(k, use, cls, inner):
    return f'<figure class="adt {cls}"><figcaption><b>{k}</b><span class="use">{use}</span></figcaption>{inner}</figure>'


def uses(items):
    out = {}
    for i in items:
        out.setdefault(i["answer"], []).append(i["no"])
    return out


# ---------- Lesen 1 ----------
def gap_par(par, ex_text, no=None, fill=None):
    """빈칸 {{n}}을 칸 표시로 바꿉니다. fill이 있으면 그 빈칸에 문장을 넣어 표시합니다. {{0}}에는 예시 문장을 넣습니다."""
    def rep(m):
        k = m.group(1)
        if k == "0":
            return f'<span class="gap0">{e(ex_text)}</span>'
        if fill is not None and k in fill:
            return f'<mark>{e(fill[k])}</mark>'
        return f'<span class="gap{" on" if k == no else ""}">{k}</span>'
    return re.sub(r"\{\{(\d+)\}\}", rep, e(par))


ans1 = {i["no"]: SENT1[i["answer"]] for i in t1["items"]}
EX1 = t1["example"]["text"]
art1_html = (f'<p class="ttl" lang="de">{e(t1["title"])}</p>'
             + "".join(f'<p lang="de">{gap_par(x, EX1, fill=ans1)}</p>' for x in t1["paragraphs"]))
sent_grid = grid(gcell(k, *used_label(k, uses(t1["items"]), ()), f'<p lang="de">{e(v)}</p>') for k, v in SENT1.items())
p = [section("l1", "Leseverstehen", f'Teil 1 · 빈칸에 문장 넣기 <span lang="de">„{e(t1["title"])}“</span>', LESEN1.get("intro"), LESEN1["tip"]),
     ctx(t1.get("instruction")),
     f'<p class="note exnote">예시 0 · 첫 번째 빈칸에는 문장 {t1["example"]["letter"]} {de(EX1)}가 들어갑니다. 아래 보기 a–h 가운데 여섯 개가 1–6번에 들어가고 두 개는 남습니다.</p>',
     sent_grid, full("정답 문장을 넣은 기사 전체 보기", art1_html, "ansfull")]
for it in LESEN1["items"]:
    par = next(x for x in t1["paragraphs"] if "{{" + it["no"] + "}}" in x)
    head = f'<p class="pick gp" lang="de">{gap_par(par, EX1, it["no"])}</p>'
    fill = f'<p class="fill"><b>넣는 문장</b>{de(SENT1[it["ans"]])}</p><p class="tr fill-tr">{e(it["stko"])}</p>'
    p.append(card(it["no"], f'<b>{it["ans"]}</b>', head, fill + quotes(it["basis"]) + why(it["why"]) + trap(it.get("trap")) + vocab(it.get("vocab"))))
p.append(f'<p class="note">{e(LESEN1["unused"])}</p>')
SEC_L1 = "".join(p) + "</section>"

# ---------- Lesen 2 ----------
used2 = uses(t2["items"])
ex2 = t2["example"]
sec_grid = grid(gcell(k, *used_label(k, used2, ()), f'<p>{e(LESEN2["sections"][k])}</p>') for k in SEC2)
art2_html = (f'<p class="ttl" lang="de">{e(t2["title"])}</p>'
             + "".join(f'<p lang="de"><b class="sl">{k}</b> {e(v)}</p>' for k, v in SEC2.items()))
p = [section("l2", "Leseverstehen", f'Teil 2 · 단락 찾기 <span lang="de">„{e(t2["title"])}“</span>', LESEN2.get("intro"), LESEN2["tip"]),
     ctx(t2.get("instruction")),
     f'<p class="note exnote">예시 0 · {de(ex2.get("lead", t2["exampleLead"]) + " " + ex2["stem"])} → 단락 {ex2["answer"]}</p>',
     '<h5 class="gh">단락 a–e 요약</h5>', sec_grid, full("기사 전체 보기", art2_html)]
for it, q in zip(LESEN2["items"], t2["items"]):
    head = f'<p class="pick">{de(t2["itemsLead"] + " " + q["stem"])}</p><p class="tr">{e(it["stko"])}</p>'
    lab = lambda b, no=it["no"]: f'<b class="who">단락 {piece_of(SEC2, b[0], no, "단락")}</b>'  # noqa: E731
    p.append(card(it["no"], f'<b>{it["ans"]}</b>', head, quotes(it["basis"], lab) + why(it["why"]) + trap(it.get("trap")) + vocab(it.get("vocab"))))
p.append(f'<p class="note">{e(LESEN2["note"])}</p>' if LESEN2.get("note") else "")
SEC_L2 = "".join(p) + "</section>"

# ---------- Lesen 3 ----------
art3_html = "".join(f'<p lang="de">{e(x)}</p>' for x in t3["paragraphs"])
hl, mhl = t3["headline"], LESEN3["headline"]
p = [section("l3", "Leseverstehen", "Teil 3 · 긴 기사 · <span lang=\"de\">richtig, falsch, –</span>", LESEN3.get("intro"), LESEN3["tip"]),
     ctx(t3.get("instruction")),
     '<p class="note exnote">r(richtig)는 기사와 같은 내용, f(falsch)는 기사와 반대되는 내용, –(steht nicht im Text)는 기사가 말하지 않는 내용입니다.</p>',
     full("기사 전체 보기", art3_html)]
for it, q in zip(LESEN3["items"], t3["items"]):
    head = f'<p class="pick">{de(q["text"])}</p><p class="tr">{e(it["stko"])}</p>'
    a, w = RFN[it["ans"]]
    p.append(card(it["no"], f'<b>{a}</b><i lang="de">{w}</i>', head,
                  quotes(it["basis"]) + why(it["why"]) + trap(it.get("trap")) + vocab(it.get("vocab"))))
head = f'<p class="pick">{de(hl["instruction"])}</p><p class="tr">{e(mhl["stko"])}</p>'
p.append(card(hl["no"], f'<b>{mhl["ans"]}</b>', head,
              quotes(mhl.get("basis", [])) + why(mhl["why"]) + opts(hl["options"], mhl["ans"], mhl.get("wrong", {}), mhl["ko"])))
SEC_L3 = "".join(p) + "</section>"


# ---------- Sprachbausteine ----------
def sb_html(s, no=None, fill_all=False):
    def rep(m):
        k = m.group(1)
        if k == "0":
            return f'<span class="gap0">{e(SB_EX)}</span>'
        w = SBQ[k]["options"][SBQ[k]["answer"]]
        if fill_all:
            return f'<mark><sup>{k}</sup>{e(w)}</mark>'
        if k == no:
            return f'<mark>{e(w)}</mark>'
        return f'<span class="gap">{k}</span>'
    return re.sub(r"\{\{(\d+)\}\}", rep, e(s))


sb_full = "".join(f'<p lang="de">{sb_html(x, fill_all=True)}</p>' for x in sb["paragraphs"])
groups = {}
for it in SB["items"]:
    groups.setdefault(it["topic"], []).append(it["no"])
topics = ('<table class="tbl topics"><tbody>' + "".join(
    f'<tr><th>{e(t)}</th><td>{" · ".join(f"<a href=\"#a{n}\">{n}</a>" for n in groups[t])}</td></tr>' for t in G.SB_TOPICS if t in groups)
    + "</tbody></table>")
p = [section("sb", "Sprachbausteine", f'문법과 어휘 · <span lang="de">„{e(sb["title"])}“</span>', SB.get("intro"), SB["tip"]),
     ctx(sb.get("instruction")),
     f'<p class="note exnote">예시 0 · 첫 번째 빈칸의 답은 {sb["example"]["answer"]} {de(SB_EX)}입니다.</p>',
     '<h5 class="gh">이 글에서 묻는 것</h5>', topics, full("정답을 채운 전체 글 보기", sb_full, "ansfull")]
for it in SB["items"]:
    q = SBQ[it["no"]]
    s = sb_sent(it["no"])
    head = f'<p class="pick gp" lang="de">{sb_html(s, it["no"])}</p><p class="tr">{e(SB_KO[s])}</p>'
    body = f'<p class="ft"><b>묻는 것</b><span>{e(it["topic"])}</span></p>' + why(it["why"]) + opts(q["options"], it["ans"], it.get("wrong", {}))
    p.append(card(it["no"], f'<b>{it["ans"]}</b><i lang="de">{e(q["options"][it["ans"]])}</i>', head, body))
SEC_SB = "".join(p) + "</section>"


# ---------- Hören ----------
def hsec(sid, k, title, data):
    return section(sid, "Hörverstehen", f"Teil {k} · {title}", data.get("intro"), data["tip"])


def turns_html(turns):
    return "".join(f'<p lang="de"><b>{e(u["who"])}:</b> {e(u["text"])}</p>' for u in turns)


def wholab(turns):
    return lambda b: f'<b class="who">{e(who_of(turns, b, "Hören"))}</b>'


h1 = H["t1"]
used_h1 = uses(h1["items"])
stm_grid = grid(gcell(k, *used_label(k, used_h1, ()), f'<p lang="de">{e(v)}</p><p class="tr">{e(HOEREN1["statements_ko"][k])}</p>')
                for k, v in STM.items())
p = [hsec("h1", 1, f'여덟 사람의 의견 <span lang="de">„{e(h1["title"])}“</span> <small class="once">한 번 듣기</small>', HOEREN1),
     ctx(h1.get("instruction")), '<h5 class="gh">의견 a–j</h5>', stm_grid,
     full("대본 전체 보기", turns_html(HT["t1"]["turns"]))]
for it, q in zip(HOEREN1["items"], h1["items"]):
    lab = lambda b, who=q["label"]: f'<b class="who">{e(b[2] if len(b) > 2 else who)}</b>'  # noqa: E731
    head = f'<p class="pick" lang="de">{e(q["label"])}</p><p class="topic">{e(it["summary"])}</p>'
    fill = f'<p class="fill"><b>맞는 의견</b>{de(STM[it["ans"]])}</p><p class="tr fill-tr">{e(HOEREN1["statements_ko"][it["ans"]])}</p>'
    src = f'<details class="src"><summary>{e(q["label"])}의 말 전체 보기</summary><p lang="de">{e(T1[q["label"]])}</p></details>'
    p.append(card(it["no"], f'<b>{it["ans"]}</b>', head, fill + "<h6>들은 내용</h6>" + quotes(it["basis"], lab) + why(it["why"]) + trap(it.get("trap")) + src))
p.append(f'<p class="note">{e(HOEREN1["unused"])}</p>')
SEC_H1 = "".join(p) + "</section>"

p = [hsec("h2", 2, f'{e(HOEREN2["title"])} <small class="once">한 번 듣기</small>', HOEREN2),
     ctx(H["t2"].get("instruction")), f'<p class="note exnote" lang="de">{e(HT["t2"]["cast"])}</p>',
     full("대본 전체 보기", turns_html(HT["t2"]["turns"]))]
for it, q in zip(HOEREN2["items"], H["t2"]["items"]):
    head = f'<p class="pick">{de(q["stem"])}</p><p class="tr">{e(it["stko"])}</p>'
    p.append(card(it["no"], f'<b>{it["ans"]}</b>', head, "<h6>들은 내용</h6>" + quotes(it["basis"], wholab(HT["t2"]["turns"])) + why(it["why"])
                  + opts(q["options"], it["ans"], it.get("wrong", {})) + trap(it.get("trap"))))
SEC_H2 = "".join(p) + "</section>"

h3 = H["t3"]
LINE = {ln["no"]: (sl["title"], ln["text"]) for sl in h3["slides"] for ln in sl["lines"] if ln.get("no")}
SOL = {i["no"]: i["solution"] for i in h3["items"]}
folien = "".join(
    f'<li><b lang="de">{e(sl["title"])}</b>' + "".join(
        f'<span lang="de" class="fl">{("<i>" + ln["no"] + "</i>") if ln.get("no") else ""}{e(ln["text"])}'
        + (f'<em class="sol">{e(SOL.get(ln.get("no"), h3["exampleAnswer"] if ln.get("no") == "0" else ""))}</em>' if ln.get("no") else "") + "</span>"
        for ln in sl["lines"]) + "</li>" for sl in h3["slides"])
t3_html = "".join(f'<p lang="de"><b>{e(u["who"])}:</b> {e(x)}</p>' if k == 0 else f'<p lang="de">{e(x)}</p>'
                  for u in HT["t3"]["turns"] for k, x in enumerate(u["paragraphs"]))
p = [hsec("h3", 3, f'{e(HOEREN3["title"])} <small class="once">한 번 듣기</small>', HOEREN3),
     ctx(h3.get("instruction")), f'<p class="note exnote" lang="de">{e(HT["t3"]["cast"])}</p>',
     f'<h5 class="gh">유인물의 슬라이드 <small>회색 글씨가 모범 답입니다</small></h5><ol class="slides">{folien}</ol>',
     full("대본 전체 보기", t3_html)]
for it in HOEREN3["items"]:
    sl, ln = LINE[it["no"]]
    head = f'<p class="slt" lang="de">{e(sl)}</p><p class="pick">{de(ln)}</p><p class="tr">{e(it["stko"])}</p>'
    fill = (f'<p class="fill"><b>모범 답의 뜻</b><span class="plain">{e(it["ko"])}</span></p>'
            + (f'<p class="acc"><b>채점</b>{e(it["accept"])}</p>' if it.get("accept") else ""))
    p.append(card(it["no"], f'<span lang="de">{e(SOL[it["no"]])}</span>', head,
                  fill + "<h6>들은 내용</h6>" + quotes(it["basis"], wholab(T3P)) + why(it["why"]) + trap(it.get("trap")), "memo"))
SEC_H3 = "".join(p) + "</section>"


# ---------- Schreiben ----------
def _tbl(rows, cls=""):
    return f'<table class="tbl {cls}"><tbody>' + "".join(f'<tr><td lang="de">{e(a)}</td><td>{e(b)}</td></tr>' for a, b in rows) + "</tbody></table>"


def dots(items):
    return '<ul class="dots">' + "".join(f"<li>{e(x)}</li>" for x in items) + "</ul>"


blocks = [f'<section id="w"><h2><small>Schriftlicher Ausdruck</small>쓰기 · 두 주제 가운데 하나</h2><p class="intro">{e(G.SCHREIBEN_INTRO)}</p>',
          ctx(S["instruction"])]
for th, mine in zip(S["themes"], SCHREIBEN["themes"]):
    mo = th["model"]
    task_de = "".join(f"<p>{e(x)}</p>" for x in th["paragraphs"]) + f"<p>{e(th['quoteLead'])}</p>"
    task_de += '<ul class="dots">' + "".join(f"<li>{e(x)}</li>" for x in th["quotes"]) + "</ul>"
    task_ko = "".join(f'<p class="tr">{e(x)}</p>' for x in mine["task_ko"])
    zit = "".join(f'<li><p lang="de" class="zq">{e(q)}</p><p class="tr">{e(k)}</p><p class="use2">{e(u)}</p></li>'
                  for q, k, u in zip(th["quotes"], mine["quotes_ko"], mine["quotes_use"]))
    model = "".join(f'<div class="mrow"><span class="lp">{e(lp)}</span><p lang="de">{e(x)}</p><p class="tr">{e(k)}</p></div>'
                    for x, k, lp in zip(mo["paragraphs"], mine["model_ko"], mine["lp"]))
    blocks.append(f"""<h3 class="task">Thema {th["no"]} · {e(mine["title"])} <small>{S["minWords"]}단어 이상 · {S["minutes"]}분</small></h3>
<p class="lead2">{e(mine["situation"])}</p>
<div class="box"><h5>과제</h5><div lang="de">{task_de}</div><h5>번역</h5>{task_ko}</div>
<h4 class="sub3">두 Zitat를 글에 넣는 방법</h4><ol class="zit">{zit}</ol>
<h4 class="sub3">모범 답안 <small lang="de">„{e(mo["title"])}“</small></h4><div class="model">{model}</div>
<p class="hint"><b>모범 답안의 짜임과 표현</b><span lang="de">{e(mo.get("hint", ""))}</span><span class="tr">{e(mine["hint_ko"])}</span></p>
<h4 class="sub3">쓸 수 있는 표현</h4>{_tbl(mine["redemittel"])}""")
blocks.append(f"""<h3>채점 기준</h3><table class="tbl crit"><tbody>{"".join(f'<tr><th>{e(a)}</th><td><b lang="de">{e(b)}</b><br>{e(c)}</td></tr>' for a, b, c in G.SCHREIBEN_CRITERIA)}</tbody></table>
<p class="note">{e(G.SCHREIBEN_NOTE)}</p>
<h4 class="sub3">이 회차 Kommentar의 조언</h4>{dots(SCHREIBEN["traps"])}
<h4 class="sub3">70분 쓰는 요령</h4>{dots(G.SCHREIBEN_TIPS)}</section>""")
SEC_W = "".join(blocks)


# ---------- Sprechen ----------
GS = G.SPRECHEN
sp1, sp2 = SPRECHEN["t1"], SPRECHEN["t2"]


def h3sp(k, name, meta):
    return f'<h3 class="task">Teil {k} · <span lang="de">{e(name)}</span> <small>{meta}</small></h3>'


def muster_turns(turns):
    return "".join(f'<p lang="de"><b>{e(u["who"])}:</b> {e(u["text"])}</p>' for u in turns)


M = [f'<section id="m"><h2><small>Mündlicher Ausdruck</small>말하기 · {e(GS["head"])}</h2><p class="intro">{e(GS["intro"])}</p>']
M.append('<table class="tbl abl"><tbody>' + "".join(f'<tr><th lang="de">{e(a)}</th><td><b>{e(b)}</b><br><span>{e(c)}</span></td></tr>' for a, b, c in GS["ablauf"])
         + "</tbody></table>")
themen = ""
for (who, k, prompt), th in zip(TH1, sp1["themen"]):
    rows = "".join(f'<tr><td><p lang="de">{e(a)}</p><p class="tr">{e(b)}</p></td></tr>' for a, b in th["ideas"])
    themen += (f'<h4 class="sub3">Teilnehmende/r {who} · Thema {k} · {e(th["title"])}</h4>'
               f'<div class="box"><p lang="de" class="pt">{e(prompt)}</p><p class="tr">{e(th["ko"])}</p></div>'
               f'<table class="tbl idea"><tbody>{rows}</tbody></table>')
mp = MU["praes"]
M.append(h3sp("1A", "Präsentation", "약 3분") + f'<p class="lead2">{e(GS["t1"]["task"])}</p>'
         + '<p class="note">주제마다 과제 문장과 번역, 발표에 쓸 수 있는 예문입니다. 예문을 뼈대로 삼고 자기 경험과 예를 더해 3분을 채웁니다.</p>'
         + themen
         + '<h4 class="sub3">진행 요령</h4>' + dots(sp1.get("points", []) + GS["t1"]["points"])
         + f'<h4 class="sub3">모범 발표 <small lang="de">{e(mp.get("head", ""))}</small></h4><p>{e(sp1["muster"])}</p>'
         + full("모범 발표 전체 보기", "".join(f'<p lang="de">{e(x)}</p>' for x in mp["paragraphs"]))
         + '<h4 class="sub3">쓸 수 있는 표현</h4>' + _tbl(GS["t1"]["redemittel"]))
M.append(h3sp("1B", "Zusammenfassung und Anschlussfragen", "약 2분")
         + '<p class="lead2">파트너의 발표를 듣고 특히 눈에 띈 점을 요약한 뒤, 질문을 하나 이상 합니다. 발표자가 답하고, 그다음 역할을 바꿉니다.</p>'
         + '<h4 class="sub3">진행 요령</h4>' + dots(GS["t1"]["zus_points"])
         + f'<h4 class="sub3">모범 요약과 질문</h4><p>{e(sp1["zus_muster"])}</p>'
         + full("모범 대화 전체 보기", muster_turns(MU["zus"]["turns"]))
         + '<h4 class="sub3">쓸 수 있는 표현</h4>' + _tbl(GS["t1"]["zus_redemittel"]))
steps = '<ol class="folien four">' + "".join(f'<li><b>{e(a)}</b><span lang="de">{e(b)}</span><em>{e(c)}</em></li>' for a, b, c in GS["t2"]["steps"]) + "</ol>"


def argcell(x):
    return "" if x is None else f'<p lang="de">{e(x[0])}</p><p class="tr">{e(x[1])}</p>'


zit2 = ""
for z, mine in zip(MD["teil2"], sp2["zitate"]):
    args = ('<table class="tbl pc"><thead><tr><th>동의하는 쪽</th><th>반대하거나 제한하는 쪽</th></tr></thead><tbody>'
            + "".join(f"<tr><td>{argcell(a)}</td><td>{argcell(b)}</td></tr>" for a, b in itertools.zip_longest(mine["pro"], mine["contra"]))
            + "</tbody></table>")
    zit2 += (f'<h4 class="sub3">Zitat {z["no"]}</h4><div class="box"><p class="frage2" lang="de">{e(z["text"])}</p>'
             f'<p class="au" lang="de">{e(z["author"])}</p><p class="tr">{e(mine["ko"])}</p></div>'
             f'<p class="deut"><b>이렇게 이해할 수 있습니다</b>{e(mine["deutung"])}</p>' + args)
md = MU["disk"]
M.append(h3sp(2, "Diskussion", "약 6분") + f'<p class="lead2">{e(GS["t2"]["task"])}</p>' + steps + zit2
         + '<h4 class="sub3">진행 요령</h4>' + dots(sp2.get("points", []) + GS["t2"]["points"])
         + f'<h4 class="sub3">모범 토론 <small lang="de">{e(md.get("head", ""))}</small></h4><p>{e(sp2["muster"])}</p>'
         + full("모범 토론 전체 보기", muster_turns(md["turns"]))
         + '<h4 class="sub3">쓸 수 있는 표현</h4>' + _tbl(GS["t2"]["redemittel"]))
M.append('<h3>채점 기준</h3><table class="tbl crit wide"><thead><tr><th>기준</th><th>보는 것</th><th>A · B · C · D</th></tr></thead><tbody>'
         + "".join(f'<tr><th lang="de">{e(a)}</th><td>{e(b)}</td><td class="pt4">{e(c)}</td></tr>' for a, b, c in GS["kriterien"]) + "</tbody></table>"
         + f'<p class="note">{e(GS["kriterien_note"])}</p></section>')
SEC_M = "".join(M)


# ---------- 정답표 ----------
def krow(label, href, items, show=lambda a: a):
    cells = "".join(f'<a href="#a{n}"><span>{n}</span><b>{e(show(a))}</b></a>' for n, a in items)
    return f'<div class="krow"><h4><a href="{href}">{label}</a></h4><div class="kc">{cells}</div></div>'


def ks(items):
    return [(i["no"], i["answer"]) for i in items]


h3key = ('<div class="krow"><h4><a href="#h3">Hören Teil 3</a></h4><div class="kc kc3">'
         + "".join(f'<a href="#a{i["no"]}"><span>{i["no"]}</span><b lang="de">{e(i["solution"])}</b></a>' for i in h3["items"]) + "</div></div>")
def teile(s):
    """핸드폰에서 Teil마다 줄을 바꾸도록 span으로 나누고, 문항 번호(13–23과)는 중간에서 줄이 바뀌지 않게 묶는다."""
    s = re.sub(r"\d+–\d+[가-힣]*", r"<span>\g<0></span>", e(s))
    return "<span>" + s.replace(", Teil ", ",</span> <span>Teil ") + "</span>"


pts = ('<table class="tbl pts"><thead><tr><th>영역</th><th>시간</th><th>구성</th><th>점수</th></tr></thead><tbody>'
       + "".join(f'<tr><td lang="de">{e(a)}</td><td data-l="시간">{e(b)}</td><td data-l="구성">{teile(c)}</td><td data-l="점수">{teile(d)}</td></tr>' for a, b, c, d in G.PUNKTE) + "</tbody></table>")
KEY = ('<section id="key"><h2><small>Lösungsschlüssel</small>정답표</h2><p class="intro">번호를 누르면 해설로 이동합니다. Hören Teil 3은 시험지 20쪽의 모범 답(sinngemäß, 뜻이 같으면 정답)입니다.</p>'
       + krow("Lesen Teil 1", "#l1", ks(t1["items"])) + krow("Lesen Teil 2", "#l2", ks(t2["items"]))
       + krow("Lesen Teil 3", "#l3", ks(t3["items"]) + [(hl["no"], hl["answer"])], lambda a: RFN[a][0] if a in RFN else a)
       + krow("Sprachbausteine", "#sb", ks(sb["items"]))
       + krow("Hören Teil 1", "#h1", ks(h1["items"])) + krow("Hören Teil 2", "#h2", ks(H["t2"]["items"])) + h3key
       + pts + f'<p class="note">{e(G.PUNKTE_NOTE)}</p></section>')

body_html = KEY + SEC_L1 + SEC_L2 + SEC_L3 + SEC_SB + SEC_H1 + SEC_H2 + SEC_H3 + SEC_W + SEC_M
chars = set(body_html) | set(f"telc Deutsch C1 Hochschule Modelltest {NR} 해설 SODA Lehrwerk Sophia Deutsch Akademie 정답 가리기 보기 목차 정답표 위로 다크 모드 켜기 끄기 켜짐 꺼짐 누르면 라이트로 바뀌어요 페이지로 돌아가기 근거와 함정 모범 답안 진행 요령 문항")
from fontTools import subset  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
cps = set(range(0x20, 0x7F)) | {ord(c) for c in chars if ord(c) >= 0x20}
f = TTFont(FONT)
o = subset.Options()
o.flavor = "woff"
o.layout_features = ["kern", "liga", "calt", "locl", "tnum", "ccmp", "mark", "mkmk"]
o.notdef_outline = True
ss = subset.Subsetter(o)
ss.populate(unicodes=sorted(cps))
ss.subset(f)
f.flavor = "woff"
buf = io.BytesIO()
f.save(buf)
FONT64 = base64.b64encode(buf.getvalue()).decode()
LOGO64 = base64.b64encode(open(os.path.join(APP, "digital-src", "logo-small.png"), "rb").read()).decode()
# 독일어 글씨체 SODA Deutsch(저장소의 assets/schrift/deutsch.css): 저장소용은 그 파일을 부르고, 오프라인판은 파일 안에 넣습니다
DEUTSCH = ('<link rel="stylesheet" href="../assets/schrift/deutsch.css">' if WEB else
           "<style>" + open(os.path.join(APP, "..", "assets", "schrift", "deutsch.css"), encoding="utf-8").read() + "</style>")
CSS = open(os.path.join(HERE, "style.css"), encoding="utf-8").read().replace("__FONT__", FONT64)
NAV = [("key", "정답표"), ("l1", "Lesen 1"), ("l2", "Lesen 2"), ("l3", "Lesen 3"), ("sb", "Sprachbausteine"),
       ("h1", "Hören 1"), ("h2", "Hören 2"), ("h3", "Hören 3"), ("w", "Schreiben"), ("m", "Sprechen")]
nav = "".join(f'<a href="#{a}">{b}</a>' for a, b in NAV)
if WEB:
    back = (st.TOC_JS.replace("__HREF__", f"index.html#{N}").replace("목차로 돌아가기", f"Modelltest {NR} 페이지로 돌아가기")
            .replace("</svg>목차", f"</svg>Modelltest {NR}"))
    theme_js = st.THEME_JS.replace("__TOC__", back)
    EXTRA_HEAD = st.ANALYTICS_TAG
else:
    theme_js = st.THEME_JS.replace("__TOC__", "")
    EXTRA_HEAD = ""

page = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
{theme_js}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#14181E">
<title>telc C1 Hochschule Modelltest {NR} 해설 | SODA Modelltest</title>
{st.TITLE_JS}
{DEUTSCH}
<style>{CSS}</style>
{EXTRA_HEAD}<style id="soda-dark">{st.BUTTON_CSS}</style>
</head>
<body>
<header class="cover">
<div class="brand"><img src="data:image/png;base64,{LOGO64}" alt=""><b>Sophia Deutsch Akademie</b></div>
<p class="eyebrow">SODA Lehrwerk · telc Deutsch C1 Hochschule</p>
<h1>Modelltest {NR}</h1>
<p class="sub">해설</p>
<p class="lead">Lesen · Sprachbausteine · Hören 74문항의 근거와 함정, Schreiben 모범 답안, Sprechen 진행 요령</p>
</header>
<nav class="nav" aria-label="목차"><div class="navin">{nav}<button type="button" id="hide" aria-pressed="false">정답 가리기</button></div></nav>
<main>{body_html}</main>
<footer class="foot"><span>© Sophia Deutsch Akademie · telc C1 Hochschule Modelltest {NR} 해설</span><a href="#top" onclick="scrollTo(0,0);return false">위로</a></footer>
<script>
(function(){{
  var b=document.getElementById('hide'), d=document.body;
  b.addEventListener('click',function(){{
    var on=!d.classList.contains('hide'); d.classList.toggle('hide',on); b.setAttribute('aria-pressed',on?'true':'false');
    b.textContent=on?'정답 보기':'정답 가리기';
    document.querySelectorAll('.card.open').forEach(function(c){{c.classList.remove('open');}});
  }});
  document.addEventListener('click',function(ev){{
    if(!d.classList.contains('hide')) return;
    var c=ev.target.closest('.card'); if(c && !ev.target.closest('a')) c.classList.add('open');
  }});
}})();
</script>
</body>
</html>
"""
open(OUT, "w", encoding="utf-8").write(page)
print(OUT, os.path.getsize(OUT), "bytes,", len(cps), "glyphs")
if WEB:     # 저장소용: 검색용 태그와 sitemap.xml (tools/seo.py)
    subprocess.run([sys.executable, os.path.join(APP, "..", "tools", "seo.py"), OUT], check=True)
