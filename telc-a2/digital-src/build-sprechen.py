#!/usr/bin/env python3
"""telc A2 말하기 시험 대비 가이드(sprechen-guide.html)를 만듭니다.

입력  sprechen-data.json   가이드의 모든 글, 질문과 대답, 모범 대화
출력  ../sprechen-guide.html (이 앱 폴더)

빌드할 때 이 스크립트가 직접 검사하고, 어긋나면 멈춥니다.
  Teil 2  주제마다 질문과 대답 4개, 카드의 의문사로 질문이 시작하는지
  Teil 3  제안 카드는 A 4개, B 4개, 정한 것 두 가지가 카드에 있는지, A와 B가 번갈아 말하는지
공통 헬퍼와 기본 CSS는 guidelib.py 에 있습니다(schreiben-guide.html과 공유).

사용법 (앱 폴더에서)
  python3 -I digital-src/build-sprechen.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # python3 -I 로 돌려도 guidelib를 찾도록
from guidelib import NUMS, e, finish, page, section, table, words  # noqa: E402

APP = os.path.dirname(HERE)
OUT = os.path.join(APP, "sprechen-guide.html")
A = "auto"


def samples(part):
    return '<div class="lts">' + "".join(
        f'<article class="lt"><header class="lt-h"><span class="lt-n" aria-hidden="true">{NUMS[i]}</span><div><h3>{e(s["title"])}</h3>'
        f'<p class="lt-p">카드의 단어 일곱 개</p></div></header><div class="lt-b"><p lang="de">{e(s["body"])}</p></div>'
        f'<p class="lt-c"><b>{words(s["body"])}</b> Wörter</p></article>' for i, s in enumerate(part["samples"])) + "</div>"


def themes(part):
    out = []
    for i, t in enumerate(part["themes"]):
        if len(t["qa"]) != 4:
            sys.exit(f'주제 {t["title"]}: 질문과 대답이 4개가 아닙니다')
        rows = []
        for card, q, a in t["qa"]:
            w = card.replace(" …?", "").replace("…?", "")
            if w and not q.startswith(w):
                sys.exit(f'주제 {t["title"]}: 질문 "{q}"이 카드 "{card}"로 시작하지 않습니다')
            rows.append(f'<div class="tq"><b lang="de">{e(card)}</b><p lang="de" class="q">{e(q)}</p><p lang="de" class="an">{e(a)}</p></div>')
        out.append(f'<article class="lt"><header class="lt-h"><span class="lt-n" aria-hidden="true">{NUMS[i]}</span><div><h3 lang="de">{e(t["title"])}</h3>'
                   f'<p class="lt-p">질문과 대답 4개</p></div></header>{"".join(rows)}</article>')
    return f'<div class="lts">{"".join(out)}</div>'


def dialogs(part):
    out = []
    for i, d in enumerate(part["dialogs"]):
        cards = d["a"] + d["b"]
        if len(d["a"]) != 4 or len(d["b"]) != 4 or any(r not in cards for r in d["result"]) or len(d["result"]) != 2:
            sys.exit(f'대화 {d["title"]}: 카드 또는 정한 것이 맞지 않습니다')
        if [ln[0] for ln in d["lines"]] != ["A", "B"] * (len(d["lines"]) // 2):
            sys.exit(f'대화 {d["title"]}: A와 B가 번갈아 말하지 않습니다')
        box = "".join(f'<div><h4>{w}의 카드</h4><ul lang="de">' + "".join(
            f'<li class="{"on" if s in d["result"] else ""}">{e(s)}</li>' for s in d[w.lower()]) + "</ul></div>" for w in "AB")
        lines = "".join(f'<p class="dl"><b aria-label="{ln[0]}">{ln[0]}</b><span lang="de">{e(ln[3:])}</span></p>' for ln in d["lines"])
        out.append(f'<article class="dg"><header class="lt-h"><span class="lt-n" aria-hidden="true">{NUMS[i]}</span>'
                   f'<div><h3 lang="de">{e(d["title"])}</h3><p class="lt-p">정한 것: <span lang="de">{e(" · ".join(d["result"]))}</span></p></div></header>'
                   f'<p class="dg-t"><b>Situation</b><span lang="de">{e(d["aufgabe"])}</span></p><div class="cards2">{box}</div><div class="dg-b">{lines}</div></article>')
    return f'<div class="dgs">{"".join(out)}</div>'


def sub(t):
    return f'<h3 class="sub">{e(t)}</h3>'


def build(d):
    secs = []
    ov = d["overview"]
    secs.append(section(ov["id"], "Überblick", ov["title"],
                        '<dl class="kv">' + "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in ov["rows"]) + "</dl>" +
                        sub(ov["ablauf_title"]) + table(ov["ablauf_head"], ov["ablauf"], "abl", A)))

    sc = d["scoring"]
    secs.append(section(sc["id"], "Bewertung", sc["title"], table(sc["head"], sc["rows"], "crit", A) +
                        f'<p class="warn"><b>{e(sc["warn_title"])}</b>{e(sc["warn"])}</p>', e(sc["intro"])))

    st = d["steps"]
    secs.append(section(st["id"], "Vorbereitung", st["title"], '<ol class="num">' + "".join(
        f'<li><span class="n">{e(n)}</span><span>{e(t)}</span></li>' for n, t in st["rows"]) + "</ol>"))

    t1 = d["teil1"]
    secs.append(section(t1["id"], t1["no"], t1["title"],
                        sub(t1["frame_title"]) + table(t1["frame_head"], t1["frame"], "fr", A) +
                        sub(t1["sample_title"]) + samples(t1) +
                        sub(t1["extra_title"]) + table(t1["extra_head"], t1["extra"], "wu", A) +
                        sub(t1["abc_title"]) + table(t1["abc_head"], t1["abc"], "abc", A) + f'<p class="note">{e(t1["abc_note"])}</p>', e(t1["lead"])))

    t2 = d["teil2"]
    secs.append(section(t2["id"], t2["no"], t2["title"],
                        sub(t2["w_title"]) + table(t2["w_head"], t2["w"], "wq", A) +
                        sub(t2["tipps_title"]) + '<ul class="bul">' + "".join(f"<li>{e(t)}</li>" for t in t2["tipps"]) + "</ul>" +
                        sub(t2["themes_title"]) + f'<p class="note">{e(t2["themes_note"])}</p>' + themes(t2), e(t2["lead"])))

    t3 = d["teil3"]
    secs.append(section(t3["id"], t3["no"], t3["title"],
                        sub(t3["flow_title"]) + table(t3["flow_head"], t3["flow"], "flow3", A) +
                        sub(t3["phr_title"]) + table(t3["phr_head"], t3["phr"], "ph2", A) +
                        sub(t3["dialogs_title"]) + f'<p class="note">{e(t3["dialogs_note"])}</p>' + dialogs(t3), e(t3["lead"])))

    mi = d["mistakes"]
    secs.append(section(mi["id"], "Fehler", mi["title"], table(mi["head"], mi["rows"], "mis", A)))

    rp = d["repair"]
    secs.append(section(rp["id"], "Nachfragen", rp["title"], table(rp["head"], rp["rows"], "rp", A), e(rp["intro"])))

    nav = [("uebersicht", "시험 구조"), ("bewertung", "채점"), ("schritte", "준비 순서"), ("teil1", "Teil 1 자기소개"),
           ("teil2", "Teil 2 묻고 답하기"), ("teil3", "Teil 3 계획하기"), ("fehler", "자주 하는 실수"), ("nachfragen", "되묻기")]
    return page("Sprechen", d, nav, secs, CSS_EXTRA)


CSS_EXTRA = """.tbl.abl td:first-child,.tbl.fr td:first-child,.tbl.wu td:first-child,.tbl.abc td:first-child,.tbl.wq td:first-child,.tbl.flow3 td:first-child,.tbl.ph2 td:first-child,.tbl.rp td:first-child{font-weight:700}
.tbl.abl td:first-child,.tbl.crit td:first-child,.tbl.fr td:first-child,.tbl.wq td:first-child{white-space:nowrap}
.tbl.abl td:nth-child(2){color:var(--ochre-ink);font-weight:700;white-space:nowrap}
.tbl.fr td:nth-child(2){color:var(--ink-3)}
.tbl.fr td:nth-child(3),.tbl.wq td:nth-child(3),.tbl.flow3 td:nth-child(3){font-weight:600}
.tbl.wq td:nth-child(2){white-space:nowrap}
.tbl.flow3 td:first-child,.tbl.abc td:first-child{color:var(--ochre-ink)}
.tbl.mis td:nth-child(3){color:var(--ink-3);font-size:14px}
.tq{padding:10px 0;border-top:1px solid var(--line)}
.tq b{font-size:12.5px;color:var(--ochre-ink)}
.tq p{margin:0;font-size:14.5px;line-height:1.6;word-break:normal}
.tq .q{font-weight:700}
.tq .an::before{content:"– "}
.dgs{display:grid;gap:16px;margin-top:6px}
.dg{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px 16px}
.dg-t{margin-top:12px;font-size:14px;line-height:1.6;color:var(--ink-2)}
.dg-t b{display:inline-block;margin-right:8px;font-size:11.5px;letter-spacing:.12em;color:var(--ochre-ink)}
.cards2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:12px}
.cards2 h4{margin:0 0 6px;font-size:12px;font-weight:700;color:var(--ink-3)}
.cards2 ul{display:flex;flex-wrap:wrap;gap:6px}
.cards2 li{font-size:13px;padding:3px 11px;border:1px solid var(--line);border-radius:999px;background:var(--mist)}
.cards2 li.on{border-color:var(--ochre);font-weight:700}
.dg-b{margin-top:12px;padding:12px 14px;background:var(--mist);border-radius:10px}
.dl{display:grid;grid-template-columns:26px minmax(0,1fr);column-gap:8px;margin:0 0 7px;font-size:14.5px;line-height:1.65;word-break:normal}
.dl:last-child{margin-bottom:0}
.dl b{width:22px;height:22px;margin-top:2px;border-radius:50%;background:var(--navy);color:var(--ivory);font-size:12px;line-height:22px;text-align:center}
@media (max-width:560px){.cards2{grid-template-columns:1fr}}
@media print{.dg{break-inside:avoid}}
"""


def main():
    d = json.load(open(os.path.join(HERE, "sprechen-data.json"), encoding="utf-8"))
    html_out = build(d)
    open(OUT, "w", encoding="utf-8").write(html_out)
    finish(OUT, APP)
    print(f"geschrieben: {OUT} ({os.path.getsize(OUT) / 1024:.0f} KB), 자기소개 {len(d['teil1']['samples'])}편, 주제 {len(d['teil2']['themes'])}개, 대화 {len(d['teil3']['dialogs'])}편")


if __name__ == "__main__":
    main()
