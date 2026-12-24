#!/usr/bin/env python3
"""telc A2 쓰기 시험 대비 가이드(schreiben-guide.html)를 만듭니다.

입력  guide-data.json   가이드의 모든 글과 모범 답안
출력  ../schreiben-guide.html (이 앱 폴더)

모범 답안의 단어 수(본문만)는 이 스크립트가 직접 세고, 범위를 벗어나거나 고른 항목이 세 개가 아니면 멈춥니다.
공통 헬퍼와 기본 CSS는 guidelib.py 에 있습니다(sprechen-guide.html과 공유).

사용법 (앱 폴더에서)
  python3 -I digital-src/build-guide.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # python3 -I 로 돌려도 guidelib를 찾도록
from guidelib import NUMS, e, finish, page, section, table, words  # noqa: E402

APP = os.path.dirname(HERE)
OUT = os.path.join(APP, "schreiben-guide.html")
A = "auto"
TICK = '<i aria-label="고른 항목">✓</i>'


def letters(part):
    lo, hi = part["range"]
    cards = []
    for i, a in enumerate(part["answers"]):
        n = words(a["body"])
        if not (lo <= n <= hi):
            sys.exit(f'모범 답안 {i + 1} "{a["title"]}": 본문 {n}단어, 범위 {lo}~{hi}를 벗어났습니다')
        if len(a["points"]) != 4 or sum(p[1] for p in a["points"]) != 3:
            sys.exit(f'모범 답안 {i + 1} "{a["title"]}": 항목은 네 개, 고른 항목은 세 개여야 합니다')
        pts = '<ul class="pk">' + "".join(
            f'<li class="{"on" if on else ""}"><span lang="de">{e(p)}</span>{TICK if on else ""}</li>' for p, on in a["points"]) + "</ul>"
        gruss = "".join(f'<p lang="de">{e(l)}</p>' for l in a["gruss"].split("\n"))
        cards.append(
            f'<article class="lt"><header class="lt-h"><span class="lt-n" aria-hidden="true">{NUMS[i]}</span>'
            f'<div><h3>{e(a["title"])}</h3><p class="lt-p" lang="de">{e(a["task"])}</p></div></header>{pts}'
            f'<div class="lt-b"><p lang="de">{e(a["anrede"])}</p><p lang="de" class="lt-t">{e(a["body"])}</p>'
            f'<div class="lt-g">{gruss}</div></div>'
            f'<p class="lt-c"><b>{n}</b> Wörter <span>본문 기준</span></p></article>')
    return f'<div class="lts">{"".join(cards)}</div>'


def build(d):
    secs = []
    ov = d["overview"]
    secs.append(section(ov["id"], "Überblick", ov["title"],
                        '<dl class="kv">' + "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in ov["rows"]) + "</dl>"))

    sc = d["scoring"]
    inner = (table(sc["head"], sc["rows"], "crit", A) +
             f'<p class="warn"><b>{e(sc["warn_title"])}</b>{e(sc["warn"])}</p>'
             f'<h3 class="sub">{e(sc["sim_title"])}</h3>' + table(sc["sim_head"], sc["sim"], "sim", A) +
             f'<p class="note">{e(sc["note"])}</p>')
    secs.append(section(sc["id"], "Bewertung", sc["title"], inner, e(sc["intro"])))

    sg = d["strategy"]
    secs.append(section(sg["id"], "Zeitplan", sg["title"], table(sg["head"], sg["rows"], "tm", A), e(sg["intro"])))

    t1 = d["teil1"]
    inner = (f'<h3 class="sub">{e(t1["steps_title"])}</h3><ol class="num">' + "".join(
        f'<li><span class="n">{i + 1}</span><span>{e(t)}</span></li>' for i, t in enumerate(t1["steps"])) + "</ol>"
        f'<h3 class="sub">{e(t1["words_title"])}</h3>' + table(t1["words_head"], t1["words"], "wd", A) +
        f'<h3 class="sub">{e(t1["para_title"])}</h3>' + table(t1["para_head"], t1["para"], "pa", (0, 1)) +
        f'<p class="warn"><b>{e(t1["warn_title"])}</b>{e(t1["warn"])}</p>')
    secs.append(section(t1["id"], t1["no"], t1["title"], inner, e(t1["lead"])))

    t2 = d["teil2"]
    inner = (f'<h3 class="sub">{e(t2["struct_title"])}</h3>' + table(t2["struct_head"], t2["struct"], "st", A) +
             f'<p class="note">{e(t2["struct_note"])}</p>'
             f'<h3 class="sub">{e(t2["phrases_title"])}</h3>' + table(t2["phrases_head"], t2["phrases"], "ph3", A) +
             f'<h3 class="sub">{e(t2["answers_title"])}</h3><p class="note">{e(t2["answers_note"])}</p>' + letters(t2))
    secs.append(section(t2["id"], t2["no"], t2["title"], inner, e(t2["lead"])))

    mi = d["mistakes"]
    secs.append(section(mi["id"], "Fehler", mi["title"], table(mi["head"], mi["rows"], "mis", A)))

    ck = d["checklist"]
    secs.append(section(ck["id"], "Checkliste", ck["title"], '<ul class="chk">' + "".join(
        f'<li><span class="bx" aria-hidden="true"></span><span><b>{i + 1}</b>{e(t)}</span></li>' for i, t in enumerate(ck["items"])) + "</ul>"))

    nav = [("uebersicht", "시험 구조"), ("bewertung", "채점"), ("strategie", "50분 나누기"), ("teil1", "Teil 1 신청서"),
           ("teil2", "Teil 2 이메일"), ("fehler", "자주 하는 실수"), ("checkliste", "체크리스트")]
    return page("Schreiben", d, nav, secs, CSS_EXTRA)


CSS_EXTRA = """.tbl.tm td:first-child,.tbl.wd td:first-child,.tbl.pa td:first-child,.tbl.st td:first-child,.tbl.ph3 td:first-child{font-weight:700}
.tbl.crit td:first-child,.tbl.tm td:first-child,.tbl.st td:first-child{white-space:nowrap}
.tbl.tm td:nth-child(2){font-weight:700;color:var(--ochre-ink);white-space:nowrap}
.tbl.st td:first-child{color:var(--ochre-ink)}
.tbl.wd td:nth-child(3){color:var(--ink-3)}
.tbl.sim td:last-child{font-weight:700;color:var(--ochre-ink)}
.tbl.mis td:nth-child(3){color:var(--ink-3);font-size:14px}
.pk{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.pk li{font-size:13px;padding:3px 11px;border:1px dashed var(--line);border-radius:999px;color:var(--ink-3)}
.pk li.on{border:1px solid var(--ochre);color:var(--ink);font-weight:600}
.pk i{font-style:normal;margin-left:5px;color:var(--ochre-ink)}
@media (max-width:640px){.tbl.sim tr{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));column-gap:6px}.tbl.sim td{padding:2px 0}.tbl.sim td:first-child::before{display:block}}
"""


def main():
    d = json.load(open(os.path.join(HERE, "guide-data.json"), encoding="utf-8"))
    html_out = build(d)
    open(OUT, "w", encoding="utf-8").write(html_out)
    finish(OUT, APP)
    ns = ", ".join(str(words(a["body"])) for a in d["teil2"]["answers"])
    print(f"geschrieben: {OUT} ({os.path.getsize(OUT) / 1024:.0f} KB), 모범 답안 {len(d['teil2']['answers'])}편({ns}단어)")


if __name__ == "__main__":
    main()
