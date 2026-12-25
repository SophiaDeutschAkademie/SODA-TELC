#!/usr/bin/env python3
"""telc A2 Modelltest N 해설 — 단일 HTML 빌드.

python3 -I build.py <app-folder> <N> <font.ttf> <out.html> [web]
해설 데이터: erkN_hoeren.py, erkN_lesen.py, erkN_schreiben.py (형식은 FORMAT.md)
"""
import base64
import html
import importlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

APP, N, FONT, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
WEB = len(sys.argv) > 5 and sys.argv[5] == "web"  # 저장소용: Modelltest 페이지로 돌아가는 버튼 + 접속 집계 태그
D = json.load(open(os.path.join(APP, "digital-src", "data", f"mt{N}.json"), encoding="utf-8"))
NR, LEVEL = D["id"], "A2"
_h, _l, _s = (importlib.import_module(f"erk{N}_{x}") for x in ("hoeren", "lesen", "schreiben"))
HOEREN1, HOEREN2, HOEREN3 = _h.HOEREN1, _h.HOEREN2, _h.HOEREN3
LESEN1, LESEN2, LESEN3 = _l.LESEN1, _l.LESEN2, _l.LESEN3
FORMULAR, EMAIL, SPRECHEN = _s.FORMULAR, _s.EMAIL, _s.SPRECHEN
H, L, S, SK = D["hoeren"], D["lesen"], D["schreiben"], D["skript"]
FELD = {f["no"]: f for f in S["t1"]["form"]["fields"] if f.get("no") and f["no"] != "0"}

spec = importlib.util.spec_from_file_location("sodatheme", os.path.join(APP, "..", "tools", "soda-theme.py"))
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
e = html.escape


def stop(*a):
    sys.exit("해설 오류: " + " ".join(str(x) for x in a))


def de(s):
    return f'<span lang="de">{e(s)}</span>'


# ---------- 검사: 정답, 인용, 말투 ----------
def answers(mine, ref, name):
    got = {i["no"]: i["ans"] for i in mine["items"]}
    if got != ref:
        stop(name, "정답이 다릅니다:", got, "!=", ref)


answers(HOEREN1, {i["no"]: i["answer"] for i in H["t1"]["items"]}, "Hören 1")
answers(HOEREN2, {i["no"]: i["answer"] for i in H["t2"]["items"]}, "Hören 2")
answers(HOEREN3, {i["no"]: i["answer"] for i in H["t3"]["items"]}, "Hören 3")
answers(LESEN1, {i["no"]: i["answer"] for i in L["t1"]["items"]}, "Lesen 1")
answers(LESEN2, {i["no"]: i["answer"] for i in L["t2"]["items"]}, "Lesen 2")
answers(LESEN3, {i["no"]: i["answer"] for i in L["t3"]["items"]}, "Lesen 3")
answers(FORMULAR, {k: (f["options"][f["answer"]] if "options" in f else f["answer"]) for k, f in FELD.items()}, "Schreiben 1")
DIAL = " ".join(b for a, b in SK["t3"])
DOCS = S["t1"]["docs"]
DOCTEXT = " ".join([DOCS["text"], DOCS["card"]["title"], DOCS["card"]["org"], DOCS["card"]["name"], *DOCS["card"]["lines"], *(r[1] for r in DOCS["id"]["rows"])])
ADS = {a["letter"]: a for a in L["t3"]["ads"]}


def zitat(name, it, text):
    for q, ko in it["basis"]:
        if q not in text:
            stop(name, it["no"], "원문에 없는 인용:", q[:80])


for it in HOEREN1["items"]:
    zitat("Hören 1", it, SK["t1"][it["no"]])
for it in HOEREN2["items"]:
    zitat("Hören 2", it, SK["t2"][it["no"]])
for it in HOEREN3["items"]:
    zitat("Hören 3", it, DIAL)
for it in LESEN2["items"]:
    zitat("Lesen 2", it, " ".join(L["t2"]["paragraphs"]))
for it in LESEN3["items"]:
    src = ADS.values() if it["ans"] == "x" else [ADS[it["ans"]]]
    zitat("Lesen 3", it, " | ".join(" | ".join((a["head"], a["tag"], a["body"], a["foot"])) for a in src))
for it in FORMULAR["items"]:
    zitat("Schreiben 1", it, DOCTEXT)
ROWS = {r["floor"]: r["items"] for r in L["t1"]["board"]["rows"]}
for it in LESEN1["items"]:
    for q, ko in it["basis"]:
        p = q.split(" · ")
        if p[0] not in ROWS or any(x not in ROWS[p[0]] for x in p[1:]) or len(p) < 2:
            stop("Lesen 1", it["no"], "안내판에 없는 인용:", q)
for part, name, key in ((HOEREN2, "Hören 2", H["t2"]), (LESEN1, "Lesen 1", L["t1"])):
    for it in part["items"]:
        if set(it["wrong"]) != {"a", "b", "c"} - {it["ans"]}:
            stop(name, it["no"], "오답 설명은 정답이 아닌 두 보기에 하나씩 씁니다")
if [p[0] for p in EMAIL["points"]] != S["t2"]["points"]:
    stop("Schreiben 2: 항목이 문제지와 다릅니다", S["t2"]["points"])
MODEL = S["t2"]["model"]["text"].split("\n\n")
if len(MODEL) != len(EMAIL["model_ko"]):
    stop("Schreiben 2: 예시 답안 문단 수", len(MODEL), len(EMAIL["model_ko"]))


def korean(obj, path=""):
    """말투 검사: 문장은 합니다체·해요체. ‘~다.’ 체, 곧은따옴표, 낮은 작은따옴표를 찾습니다(어휘 뜻풀이는 빼고)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k != "vocab":
                korean(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            korean(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        for m in re.finditer(r"[가-힣]+다(?=[.!?](?:\s|$|’|\)))", obj):
            w = m.group(0)
            if not re.search(r"니다$", w):
                stop("‘~다’ 체 문장:", path, w, "|", obj[:80])
        if re.search(r"[\"'‚]", obj):
            stop("따옴표는 ‘ ’(한국어)와 „ “(독일어)만 씁니다:", path, obj[:80])


for nm, ob in (("H1", HOEREN1), ("H2", HOEREN2), ("H3", HOEREN3), ("L1", LESEN1), ("L2", LESEN2), ("L3", LESEN3), ("S1", FORMULAR), ("S2", EMAIL), ("SP", SPRECHEN)):
    korean(ob, nm)


# ---------- 조각 ----------
def quotes(basis):
    return "".join(f'<blockquote><p class="q">{de(q)}</p><p class="tr">{e(ko)}</p></blockquote>' for q, ko in basis)


def vocab(v):
    if not v:
        return ""
    return '<div class="voc"><h5>어휘</h5><ul>' + "".join(f'<li><b lang="de">{e(a)}</b><span>{e(b)}</span></li>' for a, b in v) + "</ul></div>"


def card(cid, no, ans_html, head, body, long=False):
    return (f'<article class="card" id="{cid}"><header><span class="no">{no}</span><span class="ans{" long" if long else ""}">{ans_html}</span>'
            f'<div class="hd">{head}</div></header><div class="exp">{body}</div></article>')


def tip(t):
    return f'<p class="tip"><b>푸는 요령</b>{e(t)}</p>'


def trap(t, name="함정"):
    return f'<p class="trap"><b>{name}</b>{e(t)}</p>' if t else ""


def opts(q, it):
    return '<ol class="opts">' + "".join(
        f'<li class="{"ok" if k == it["ans"] else ""}"><b>{k}</b><span lang="de">{e(v)}</span>'
        + (f'<em>{e(it["wrong"][k])}</em>' if k in it["wrong"] else "") + "</li>" for k, v in q["options"].items()) + "</ol>"


def script(rows, title="듣기 대본 전체 보기"):
    return f'<details class="full"><summary>{title}</summary><div class="script" lang="de">' + "".join(f"<p><b>{e(a)}</b>{e(b)}</p>" for a, b in rows) + "</div></details>"


def rfbadge(a):
    return f'<b class="rf {a}">{"+" if a == "R" else "–"}</b><i>{"richtig" if a == "R" else "falsch"}</i>'


# ---------- Hören ----------
q1 = {i["no"]: i for i in H["t1"]["items"]}
p = ['<section id="h1"><h2><small>Hören</small>Teil 1 · 전화 안내와 메모 (2회)</h2>', f'<p class="intro">{e(HOEREN1["intro"])}</p>', tip(HOEREN1["tip"]),
     script([("Beispiel", SK["t1"]["0"])] + [(k, SK["t1"][k]) for k in "12345"])]
for it in HOEREN1["items"]:
    q = q1[it["no"]]
    short = re.sub(r"\s*\((?!GmbH).*?\)$", "", it["ans"])
    head = (f'<p class="topic">{de(q["head"])}</p><p class="memo" lang="de">{e(q["pre"])} <mark>{e(short)}</mark> {e(q["post"])}</p><p class="tr">{e(it["ko"])}</p>')
    p.append(card("a" + it["no"], it["no"], f'<b lang="de">{e(short)}</b>', head, quotes(it["basis"]) + f'<p>{e(it["why"])}</p>' + trap(it["trap"]) + vocab(it["vocab"]), True))
SEC_H1 = "".join(p) + "</section>"

q2 = {i["no"]: i for i in H["t2"]["items"]}
p = ['<section id="h2"><h2><small>Hören</small>Teil 2 · 라디오 (1회)</h2>', f'<p class="intro">{e(HOEREN2["intro"])}</p>', tip(HOEREN2["tip"]),
     script([("Beispiel", SK["t2"]["0"])] + [(str(k), SK["t2"][str(k)]) for k in range(6, 11)])]
for it in HOEREN2["items"]:
    q = q2[it["no"]]
    head = f'<p class="pick">{de(q["stem"])}</p><p class="tr">{e(it["stko"])}</p>'
    p.append(card("a" + it["no"], it["no"], f'<b>{it["ans"]}</b>', head, quotes(it["basis"]) + f'<p>{e(it["why"])}</p>' + opts(q, it) + vocab(it["vocab"])))
SEC_H2 = "".join(p) + "</section>"

O = H["t3"]["options"]
names = {i["no"]: i["name"] for i in H["t3"]["items"]}
used = {i["answer"] for i in H["t3"]["items"]} | {H["t3"]["example"]["answer"]}
p = [f'<section id="h3"><h2><small>Hören</small>Teil 3 · {e(HOEREN3["title"])} (2회)</h2>', f'<p class="intro">{e(HOEREN3["intro"])}</p>', tip(HOEREN3["tip"]),
     '<ul class="optl">' + "".join(f'<li><b>{k}</b><span lang="de">{e(v)}</span> {e(HOEREN3["opts_ko"][k])}</li>' for k, v in O.items()) + "</ul>", script(SK["t3"])]
if set(HOEREN3["opts_ko"]) != set(O):
    stop("Hören 3: opts_ko")
for it in HOEREN3["items"]:
    head = f'<p class="pick">{de(names[it["no"]])}</p><p class="topic">→ {it["ans"]} · {de(O[it["ans"]])}</p>'
    p.append(card("a" + it["no"], it["no"], f'<b>{it["ans"]}</b>', head, quotes(it["basis"]) + f'<p>{e(it["why"])}</p>' + trap(it["trap"])))
p.append(f'<p class="note">{e(HOEREN3["unused"])}</p>')
SEC_H3 = "".join(p) + "</section>"

# ---------- Lesen ----------
b = L["t1"]["board"]
q1 = {i["no"]: i for i in L["t1"]["items"]}
p = [f'<section id="l1"><h2><small>Lesen</small>Teil 1 · {e(LESEN1["title"])}</h2>', f'<p class="intro">{e(LESEN1["intro"])}</p>', tip(LESEN1["tip"]),
     f'<details class="full"><summary>{e(b["title"])} · {e(b["sub"])}</summary><table class="tbl board"><tbody>' + "".join(f'<tr lang="de"><td>{e(r["floor"])}</td><td>{e(" · ".join(r["items"]))}</td></tr>' for r in b["rows"]) + "</tbody></table></details>"]
for it in LESEN1["items"]:
    q = q1[it["no"]]
    head = f'<p class="pick">{de(q["stem"])}</p><p class="tr">{e(it["stko"])}</p>'
    p.append(card("b" + it["no"], it["no"], f'<b>{it["ans"]}</b>', head, quotes(it["basis"]) + f'<p>{e(it["why"])}</p>' + opts(q, it)))
SEC_L1 = "".join(p) + "</section>"

q2 = {i["no"]: i for i in L["t2"]["items"]}
p = [f'<section id="l2"><h2><small>Lesen</small>Teil 2 · {e(LESEN2["title"])} <span lang="de">„{e(L["t2"]["title"])}“</span></h2>', f'<p class="intro">{e(LESEN2["intro"])}</p>', tip(LESEN2["tip"])]
for it in LESEN2["items"]:
    head = f'<p class="pick">{de(q2[it["no"]]["text"])}</p><p class="tr">{e(it["stko"])}</p>'
    p.append(card("b" + it["no"], it["no"], rfbadge(it["ans"]), head, quotes(it["basis"]) + f'<p>{e(it["why"])}</p>' + vocab(it["vocab"])))
SEC_L2 = "".join(p) + "</section>"

q3 = {i["no"]: i for i in L["t3"]["items"]}
p = [f'<section id="l3"><h2><small>Lesen</small>Teil 3 · {e(LESEN3["title"])}</h2>', tip(LESEN3["tip"])]
for it in LESEN3["items"]:
    who = "맞는 광고 없음" if it["ans"] == "x" else de(ADS[it["ans"]]["head"] + " – " + ADS[it["ans"]]["tag"])
    head = f'<p class="pick">{de(q3[it["no"]]["text"])}</p><p class="tr">{e(it["stko"])}</p><p class="cond"><b>조건</b>{e(it["cond"])}</p><p class="topic">→ {it["ans"]} · {who}</p>'
    p.append(card("b" + it["no"], it["no"], f'<b>{it["ans"]}</b>', head, quotes(it["basis"]) + f'<p>{e(it["why"])}</p>' + trap(it["trap"])))
p.append(f'<p class="note">{e(LESEN3["unused"])}</p>')
SEC_L3 = "".join(p) + "</section>"

# ---------- Schreiben ----------
p = [f'<section id="w1"><h2><small>Schreiben</small>Teil 1 · 신청서 · {e(FORMULAR["title"])}</h2>', f'<p class="intro">{e(FORMULAR["situation"])}</p>', tip(FORMULAR["tip"]),
     f'<div class="box"><h5>짧은 글</h5><p lang="de">{e(DOCS["text"])}</p><p class="tr">{e(FORMULAR["text_ko"])}</p></div>']
for it in FORMULAR["items"]:
    f = FELD[it["no"]]
    ans = "".join(f'<li class="{"ok" if k == f["answer"] else ""}"><b>{"✓" if k == f["answer"] else ""}</b><span lang="de">{e(v)}</span></li>' for k, v in f["options"].items()) if "options" in f else ""
    head = f'<p class="pick">{de(f["label"])}</p><p class="tr">{e(it["label_ko"])}</p>'
    p.append(card("s" + it["no"], it["no"], f'<b lang="de">{e(it["ans"])}</b>', head, quotes(it["basis"]) + f'<p>{e(it["why"])}</p>' + (f'<ol class="opts">{ans}</ol>' if ans else "") + trap(it["trap"]), True))
p.append(vocab(FORMULAR["vocab"]))
SEC_S1 = "".join(p) + "</section>"


def tbl(rows, head=False):
    c = "th" if head else "td"
    return '<table class="tbl"><tbody>' + "".join(f'<tr><{c} lang="de">{e(a)}</{c}><td{" lang=" + chr(34) + "de" + chr(34) if head else ""}>{e(b)}</td></tr>' for a, b in rows) + "</tbody></table>"


pts = "".join(f'<li><span class="n">{i}</span><div><p lang="de">{e(a)}</p><p class="tr">{e(b)}</p><p class="ex" lang="de">{e(c)}</p></div></li>' for i, (a, b, c) in enumerate(EMAIL["points"], 1))
model = "".join(f'<div class="mrow"><span class="lp"></span><p lang="de">{e(x).replace(chr(10), "<br>")}</p><p class="tr">{e(k).replace(chr(10), "<br>")}</p></div>' for x, k in zip(MODEL, EMAIL["model_ko"]))
SEC_S2 = f"""<section id="w2"><h2><small>Schreiben</small>Teil 2 · {e(EMAIL["title"])}</h2>
<p class="intro">{e(EMAIL["situation"])}</p>
<div class="box mail" lang="de"><h5>Aufgabe</h5><p>{e(S["t2"]["lead"])}</p></div>
<h3>항목 네 개와 쓸 수 있는 문장 <small>이 가운데 세 개를 고릅니다</small></h3><ol class="lps">{pts}</ol>
<h3>자주 하는 실수</h3><ul class="dots">{"".join(f"<li>{e(t)}</li>" for t in EMAIL["traps"])}</ul>
<h3>이메일 구성</h3>{tbl(EMAIL["structure"], True)}
<h3>모범 답안 <small>{S["t2"]["model"]["words"]}단어</small></h3><div class="model">{model}</div>
<h3>쓸 수 있는 표현</h3>{tbl(EMAIL["redemittel"])}
<h3>채점 기준</h3><table class="tbl"><tbody><tr><th>항목마다</th><td>3점 · 1.5점 · 0점. 내용을 다 쓰고 이해할 수 있으면 3점, 일부만 쓰면 1.5점, 쓰지 않았거나 이해할 수 없으면 0점입니다.</td></tr>
<tr><th>형식</th><td>1점 · 0.5점 · 0점. 호칭과 끝인사가 있고 말투가 받는 사람에게 맞는지 봅니다.</td></tr></tbody></table>
<p class="note">모두 10점입니다(항목 3개 × 3점 + 형식 1점). 문법이 조금 틀려도 뜻이 통하면 점수를 받습니다.</p></section>"""


# ---------- Sprechen ----------
def sp_part(k, name, t):
    out = f'<h3>Teil {k} · <span lang="de">{e(name)}</span></h3><p class="lead2">{e(t["task"])}</p>'
    if t.get("a") and t.get("b"):
        out += f'<div class="two"><div class="box"><h5>A의 카드</h5><p>{e(t["a"])}</p></div><div class="box"><h5>B의 카드</h5><p>{e(t["b"])}</p></div></div>'
    return out + '<ul class="dots">' + "".join(f"<li>{e(x)}</li>" for x in t["points"]) + "</ul>" + tbl(t["redemittel"])


SEC_M = ('<section id="m"><h2><small>Sprechen</small>말하기 · 약 15분, 두 사람이 함께</h2>'
         + "".join(sp_part(k, n, SPRECHEN[f"t{k}"]) for k, n in zip((1, 2, 3), ("Sich vorstellen", "Fragen und antworten", "Gemeinsam etwas planen")))
         + '<p class="note">말하기 예시는 PDF 20쪽에 있습니다. 점수는 Teil 1이 3점, Teil 2와 3이 6점씩 모두 15점입니다.</p></section>')


# ---------- 정답표 ----------
def krow(label, href, items):
    return (f'<div class="krow"><h4><a href="{href}">{label}</a></h4><div class="kc">'
            + "".join(f'<a href="#{c}{n}"><span>{n}</span><b lang="de">{e(a)}</b></a>' for c, n, a in items) + "</div></div>")


def ks(part, c, fmt=str):
    return [(c, i["no"], fmt(i["answer"])) for i in part["items"]]


kurz = lambda a: re.sub(r"\s*\((?!GmbH).*?\)$", "", a)  # noqa: E731
KEY = ('<section id="key"><h2><small>Lösungsschlüssel</small>정답표</h2><p class="intro">번호를 누르면 해설로 이동합니다. Lesen Teil 2는 + = richtig, – = falsch입니다.</p>'
       + krow("Hören Teil 1", "#h1", ks(H["t1"], "a", kurz)) + krow("Hören Teil 2", "#h2", ks(H["t2"], "a")) + krow("Hören Teil 3", "#h3", ks(H["t3"], "a"))
       + krow("Lesen Teil 1", "#l1", ks(L["t1"], "b")) + krow("Lesen Teil 2", "#l2", ks(L["t2"], "b", lambda a: "+" if a == "R" else "–")) + krow("Lesen Teil 3", "#l3", ks(L["t3"], "b"))
       + krow("Schreiben Teil 1", "#w1", [("s", i["no"], kurz(i["ans"]) if "GmbH" not in i["ans"] else i["ans"]) for i in FORMULAR["items"]])
       + """<table class="tbl pts"><thead><tr><th>영역</th><th>배점</th><th>최대</th></tr></thead><tbody>
<tr><td>Hören</td><td>문항당 1점</td><td>15점</td></tr>
<tr><td>Lesen</td><td>문항당 1점</td><td>15점</td></tr>
<tr><td>Schreiben</td><td>Teil 1 빈칸마다 1점, Teil 2 10점</td><td>15점</td></tr>
<tr><td>Sprechen</td><td>Teil 1 3점, Teil 2 6점, Teil 3 6점</td><td>15점</td></tr>
</tbody></table><p class="note">모두 60점이고 36점(60%)부터 합격입니다. Hören Teil 1과 Schreiben Teil 1에서는 무슨 단어인지 알아볼 수 있으면 철자 실수를 틀린 것으로 보지 않습니다. 숫자는 정확해야 합니다.</p></section>""")

# ---------- 글꼴과 로고 ----------
body_html = KEY + SEC_H1 + SEC_H2 + SEC_H3 + SEC_L1 + SEC_L2 + SEC_L3 + SEC_S1 + SEC_S2 + SEC_M
LEAD = "Hören · Lesen · Schreiben Teil 1 35문항의 근거와 함정, Schreiben Teil 2 모범 답안, Sprechen 진행 요령"
chars = set(body_html) | set(LEAD) | set(f"telc {LEVEL} Modelltest {NR} 해설 SODA LEHRWERK 소피아 독일어학원 Sophia Deutsch Akademie 정답 가리기 보기 목차 정답표 위로 페이지로 돌아가기 다크 모드 켜기 끄기 켜짐 꺼짐 누르면 라이트로 바뀌어요 카드를 눌러 확인하세요")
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
NAV = [("key", "정답표"), ("h1", "Hören 1"), ("h2", "Hören 2"), ("h3", "Hören 3"), ("l1", "Lesen 1"), ("l2", "Lesen 2"), ("l3", "Lesen 3"),
       ("w1", "Schreiben 1"), ("w2", "Schreiben 2"), ("m", "Sprechen")]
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
<title>telc {LEVEL} Modelltest {NR} 해설 | SODA Modelltest</title>
{st.TITLE_JS}
{DEUTSCH}
<style>{CSS}</style>
{EXTRA_HEAD}<style id="soda-dark">{st.BUTTON_CSS}</style>
</head>
<body>
<header class="cover">
<div class="brand"><img src="data:image/png;base64,{LOGO64}" alt=""><b>Sophia Deutsch Akademie</b></div>
<p class="eyebrow">SODA Lehrwerk · telc Deutsch {LEVEL}</p>
<h1>Modelltest {NR}</h1>
<p class="sub">해설</p>
<p class="lead">{LEAD}</p>
</header>
<nav class="nav" aria-label="목차"><div class="navin">{nav}<button type="button" id="hide" aria-pressed="false">정답 가리기</button></div></nav>
<main>{body_html}</main>
<footer class="foot"><span>© Sophia Deutsch Akademie · telc {LEVEL} Modelltest {NR} 해설</span><a href="#top" onclick="scrollTo(0,0);return false">위로</a></footer>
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
# 이동 주소: 같은 id가 두 번 있거나 링크가 가리키는 자리가 없으면 멈춘다
_ids = re.findall(r'\sid="([^"]+)"', re.sub(r"<script.*?</script>", "", page, flags=re.S))
_dup = sorted({x for x in _ids if _ids.count(x) > 1}); _weg = sorted(set(re.findall(r'href="#([^"]+)"', page)) - set(_ids) - {"top"})
if _dup or _weg: sys.exit(f"이동 주소 오류: 겹친 id {_dup}, 없는 자리 {_weg}")
open(OUT, "w", encoding="utf-8").write(page)
print(OUT, os.path.getsize(OUT), "bytes,", len(cps), "glyphs")
if WEB:     # 저장소용: 검색용 태그와 sitemap.xml (tools/seo.py)
    subprocess.run([sys.executable, os.path.join(APP, "..", "tools", "seo.py"), OUT], check=True)
