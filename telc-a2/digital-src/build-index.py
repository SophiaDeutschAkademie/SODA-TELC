#!/usr/bin/env python3
"""index.html(표지 · 응시 방식 · 페이퍼 목록 · 디지털 목록 · 시험별 페이지)을 data/mtN.json, PDF, 음원 저장소의 MP3에서 만듭니다.

python3 digital-src/build-index.py        # 이 앱 폴더의 index.html을 다시 씁니다

필요한 것: 이 앱 폴더의 `telc A2 Modelltest N.pdf`, digital-src/data/mtN.json(`index` 블록: 목록용 제목·주제),
음원 길이(audiolib.py: SODA-TELC-AUDIO 저장소의 telc-a2/ 또는 audio.json)

digital-src/in-arbeit/mtN.json이 있는 회차(음원 대기)는 두 목록에 링크 없는 「작업 중」 줄로만 나옵니다.
"""
import argparse
import base64
import glob
import html
import json
import os
import re
import subprocess
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audiolib  # noqa: E402

LEVEL = "A2"
PREFIX = "sodaTelcA2.v1."
PDF_PAGES = {"hoeren": [2, 3, 4], "lesen": [5, 6, 8], "schreiben": [10, 12], "sprechen": [13, 14, 15],
             "antwort": 17, "loesung": 18, "muster": 19, "dialoge": 20, "hoertexte": 21, "kommentar": 23}
PDF_PAGE_COUNT = 24
ARROW = ('<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M5.5 2.5 11 8l-5.5 5.5" fill="none" '
         'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')
ARROW_R = ('<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 8h11M9 3.5 13.5 8 9 12.5" fill="none" '
           'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def e(s):
    return html.escape(str(s), quote=True)


def check_glyphs(font_path, text):
    """Warnt, wenn Zeichen in fonts/pretendard-index.woff fehlen (sie erscheinen dann in der Systemschrift)."""
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        return
    cmap = TTFont(font_path).getBestCmap()
    missing = sorted({c for c in text if ord(c) >= 0x20 and ord(c) not in cmap and not c.isspace()})
    if missing:
        print("Hinweis: Diese Zeichen fehlen in fonts/pretendard-index.woff und erscheinen in der Systemschrift:", "".join(missing))


def mmss(sec):
    s = int(round(sec))
    return f"{s // 60}:{s % 60:02d}"


def list_no(n):
    return f"{n:02d}"


class Test:
    def __init__(self, n, repo):
        self.n = n
        self.d = json.load(open(os.path.join(HERE, "data", f"mt{n}.json"), encoding="utf-8"))
        self.nr = str(self.d["id"])
        self.pdf = quote(f"telc {LEVEL} Modelltest {n}.pdf")
        self.dur = audiolib.durations(n)
        if not os.path.exists(os.path.join(repo, f"telc {LEVEL} Modelltest {n}.pdf")):
            sys.exit(f"PDF fehlt: Modelltest {n}")

    def mp3(self, k):
        return audiolib.src(self.n, k)

    def pg(self, p):
        return f'{self.pdf}#page={p}'

    def short(self):
        return self.d["index"]["short"]


class Wip:
    """작업 중인 Modelltest(음원 대기, digital-src/in-arbeit/mtN.json). 목록에 제목과 주제만 나오고 열리지 않습니다."""
    def __init__(self, n):
        self.n = n
        d = json.load(open(os.path.join(HERE, "in-arbeit", f"mt{n}.json"), encoding="utf-8"))
        self.nr, self.topics = str(d["id"]), d["index"]["short"]


def link(t, p, label=None):
    return f'<a class="p" href="{t.pg(p)}" target="_blank" rel="noopener">{label or "S. " + str(p)}</a>'


def item(tag, title, desc, right):
    return f'<div class="it"><span class="t">{e(tag)}</span><span class="d" lang="de">{e(title)}<span>{e(desc)}</span></span>{right}</div>'


def erklaerung_btn(n):
    """해설 페이지(앱 폴더의 'telc A2 Modelltest N 해설.html')가 있으면 해설 버튼을 만듭니다. 원본은 digital-src/erklaerung/."""
    name = f"telc {LEVEL} Modelltest {n} 해설.html"
    if not os.path.exists(os.path.join(HERE, "..", name)):
        return ""
    return f'<a class="btn ghost" href="{quote(name)}">해설</a>'


def paper_page(t):
    d, ix, L = t.d, t.d["index"], t.d["lesen"]
    n, P = t.n, PDF_PAGES
    out = []
    out.append(f'<section class="page mdt" id="m{n}" aria-labelledby="m{n}-h">')
    out.append('<div class="brand"><img src="__LOGO__" alt=""><b>Sophia Deutsch Akademie</b></div>')
    out.append('<div class="main">')
    out.append(f'<p class="eyebrow">telc Deutsch {LEVEL}</p>')
    out.append(f'<h2 id="m{n}-h" lang="de">Modelltest {e(t.nr)}</h2>')
    out.append(f'<p class="lead">Hören · Lesen · Schreiben · Sprechen — {PDF_PAGE_COUNT} Seiten, Hörtexte 3 Dateien</p>')
    out.append('<div class="actions">'
               f'<a class="btn" href="{t.pdf}" target="_blank" rel="noopener">PDF 열기</a>'
               f'<a class="btn ghost" href="{t.pdf}" download>PDF 다운로드</a>'
               f'<a class="btn ghost" href="#d{n}">디지털로 풀기</a>'
               + erklaerung_btn(n) +
               f'<a class="btn ghost" href="{t.pg(P["loesung"])}" target="_blank" rel="noopener">Lösungsschlüssel</a></div>')
    # Hören
    out.append('<div class="mod"><h3 lang="de">Hören<small>ca. 20 Min.</small></h3>')
    kinds = [("Ansagen am Telefon", "zweimal", "Notizen ergänzen · 1–5"), ("Informationen aus dem Radio", "einmal", "a / b / c · 6–10"),
             ("Gespräch", "zweimal", "Zuordnung a–i · 11–15")]
    for k in range(3):
        kind, times, what = kinds[k]
        right = (link(t, P["hoeren"][k]) +
                 f'<audio controls preload="none" src="{t.mp3(k + 1)}" aria-label="Hören Teil {k + 1}"></audio>'
                 f'<a class="dl" href="{t.mp3(k + 1)}" download>MP3 다운로드</a>')
        title = re.sub(r"^(Telefonansagen|Radio): ", "", ix["hoeren"][f"t{k + 1}"])
        out.append(item(f"Hören {k + 1}", title, f'{kind} · {times} · {what} · {mmss(t.dur[k])}', right))
    out.append('</div>')
    # Lesen und Schreiben
    out.append('<div class="mod"><h3 lang="de">Lesen und Schreiben<small>50 Min.</small></h3>')
    out.append(item("Lesen 1", ix["lesen"]["t1"], "a / b / c · 1–5 · Seite 5", link(t, P["lesen"][0])))
    out.append(item("Lesen 2", ix["lesen"]["t2"], f'{L["t2"]["form"]} · richtig (+) / falsch (–) · 6–10 · Seite 6–7', link(t, P["lesen"][1])))
    out.append(item("Lesen 3", ix["lesen"]["t3"], "Situationen 11–15 · Anzeigen a–h · eine Situation ohne Lösung (x) · Seite 8–9", link(t, P["lesen"][2])))
    out.append(item("Schreiben 1", ix["schreiben"][0], "Fünf Angaben eintragen · 1–5 · Seite 10–11", link(t, P["schreiben"][0])))
    out.append(item("Schreiben 2", ix["schreiben"][1], "3 von 4 Punkten · etwa 40 Wörter · Seite 12", link(t, P["schreiben"][1])))
    out.append('</div>')
    # Sprechen
    sp = ix["sprechen"]
    out.append('<div class="mod"><h3 lang="de">Sprechen<small>ca. 15 Min. · zu zweit</small></h3>')
    out.append(item("Teil 1", "Sich vorstellen", "Name, Alter, Land, Wohnort, Sprachen, Beruf, Hobby · zwei Fragen", link(t, P["sprechen"][0])))
    out.append(item("Teil 2", f'Thema: {sp["t2"]}', "Fragen und antworten · Fragekarten", link(t, P["sprechen"][1])))
    out.append(item("Teil 3", sp["t3"], "Gemeinsam etwas planen · Teilnehmer/in A und B", link(t, P["sprechen"][2], "S. 15–16")))
    out.append('</div>')
    # Materialien
    out.append('<div class="mod"><h3 lang="de">Lösungen und Materialien</h3>')
    out.append(item("Antworten", "Antwortbogen", "zum Ausfüllen · Seite 17", link(t, P["antwort"])))
    out.append(item("Lösungen", "Lösungsschlüssel", "Hören · Lesen · Schreiben Teil 1 · Punkte · Seite 18", link(t, P["loesung"])))
    out.append(item("Schreiben", "Musterlösungen", "Formular und Beispiel-E-Mail · Seite 19", link(t, P["muster"])))
    out.append(item("Sprechen", "Beispiele", "Sprechen Teil 1–3 · Seite 20", link(t, P["dialoge"])))
    out.append(item("Hörtexte", "Transkripte", "Hören Teil 1–3 · Seite 21–22", link(t, P["hoertexte"])))
    out.append(item("Lehrende", "Kommentar", "Belege und Fallen · Seite 23–24", link(t, P["kommentar"])))
    out.append('</div></div>')
    out.append(f'<div class="foot"><a href="#list">← Modelltest</a><span>telc {LEVEL} · Modelltest {e(t.nr)}</span></div></section>')
    return "\n".join(out)


def digital_page(t):
    n = t.n
    out = []
    out.append(f'<section class="page mdt" id="d{n}" aria-labelledby="d{n}-h">')
    out.append('<div class="brand"><img src="__LOGO__" alt=""><b>Sophia Deutsch Akademie</b></div>')
    out.append('<div class="main">')
    out.append(f'<p class="eyebrow">telc Deutsch {LEVEL} · Digital</p>')
    out.append(f'<h2 id="d{n}-h" lang="de">Modelltest {e(t.nr)}</h2>')
    out.append('<p class="lead">모듈을 고르면 디지털 시험 화면이 열립니다. 시작 전에 화면 사용법(튜토리얼)을 볼 수 있고, 제출하면 바로 채점됩니다.</p>')
    out.append('<div class="mod"><h3 lang="de">Am Computer<small>Hören · Lesen und Schreiben</small></h3>')
    rows = [("Hören", "3 Teile · 15 Aufgaben", "ca. 20 Minuten · automatische Wiedergabe · Teil 1 und 3 zweimal, Teil 2 einmal · Kopfhörer empfohlen", "hoeren"),
            ("Lesen und Schreiben", "Lesen 1–3 · 15 Aufgaben, Schreiben 1–2 · Formular und E-Mail", "50 Minuten zusammen, wie in der Prüfung · Markieren · Wörterzähler · Musterlösung zum Vergleich", "lesen")]
    for tag, title, desc, m in rows:
        out.append(f'<div class="it"><span class="t">{tag}</span><span class="d" lang="de">{title}<span>{desc}</span></span>'
                   f'<a class="go" href="digital.html#{n}-{m}">시작</a><span class="stt" data-m="{m}"></span></div>')
    out.append('</div>')
    out.append('<div class="mod"><h3 lang="de">Sprechen<small>vor Ort oder per Videokonferenz · zu zweit</small></h3>')
    out.append('<p class="note">Der mündliche Teil ist auch bei der digitalen Prüfung ein Gespräch mit Prüfenden; die Aufgaben stehen im PDF. · '
               '말하기는 디지털 시험에서도 시험관과 대면(또는 화상)으로 봅니다. 과제는 PDF에 있습니다.</p>')
    out.append(item("Sprechen", "Aufgabenblätter", "Teil 1–3", link(t, PDF_PAGES["sprechen"][0])))
    out.append('</div></div>')
    out.append(f'<div class="foot"><a href="#digital">← Modelltest digital</a><a href="#{n}">페이퍼 자료 (PDF · MP3) →</a></div></section>')
    return "\n".join(out)


def toc(tests, prefix, label, wip=()):
    lis = []
    for t in tests:
        lis.append(f'<li><a class="tocl" href="#{prefix}{t.n}"><span class="no">{list_no(t.n)}</span><span>'
                   f'<span class="nm" lang="de">Modelltest {e(t.nr)}</span><span class="ds" lang="de">{e(t.short())}</span></span>'
                   f'<span class="lk">{ARROW}</span></a></li>')
    for t in wip:
        lis.append(f'<li><div class="tocl soon" aria-disabled="true"><span class="no">{list_no(t.n)}</span><span>'
                   f'<span class="nm" lang="de">Modelltest {e(t.nr)}</span><span class="ds" lang="de">{e(t.topics)}</span></span>'
                   f'<span class="wip">작업 중</span></div></li>')
    return f'<ol class="toc" aria-label="{label}">\n' + "\n".join(lis) + '\n    </ol>'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.dirname(HERE))
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    nums = sorted(int(re.search(r"mt(\d+)\.json$", f).group(1)) for f in glob.glob(os.path.join(HERE, "data", "mt*.json")))
    tests = [Test(n, a.repo) for n in nums]
    wip = [Wip(n) for n in sorted(int(re.search(r"mt(\d+)\.json$", f).group(1)) for f in glob.glob(os.path.join(HERE, "in-arbeit", "mt*.json")))
           if n not in nums]
    ids = ["cover", "mode", "list", "digital"] + [f"m{n}" for n in nums] + [f"d{n}" for n in nums]
    hide = ",".join(f'html:not([data-page="{i}"]) #{i}' for i in ids) + "{display:none}"
    anim = ",".join(f"#{i}" for i in ids) + "{animation:pgIn .35s ease both}"
    reduced = "@media (prefers-reduced-motion:reduce){" + ",".join(f"#{i}" for i in ids) + "{animation:none}}"
    css = open(os.path.join(HERE, "index-style.css"), encoding="utf-8").read()
    css = css.replace("/*HIDE*/", hide).replace("/*ANIM*/", anim).replace("/*REDUCED*/", reduced)
    font = base64.b64encode(open(os.path.join(HERE, "fonts", "pretendard-index.woff"), "rb").read()).decode()
    logo = "data:image/png;base64," + base64.b64encode(open(os.path.join(HERE, "logo-index.png"), "rb").read()).decode()
    lo, hi = nums[0], nums[-1]
    rng = f"{lo}–{hi}"
    rx = "(" + "|".join(str(n) for n in nums) + ")"   # 열 수 있는 회차의 주소(#1, #d1 …). 작업 중인 회차의 주소는 표지로 갑니다
    pre = ('<!DOCTYPE html>\n<html lang="ko">\n<head>\n<meta charset="UTF-8">\n'
           '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
           '<meta name="color-scheme" content="light">\n'
           "<script>(function(){var h=location.hash.replace('#','');var p='cover';if(h==='mode'||h==='list'||h==='digital')p=h;"
           f"else if(/^{rx}$/.test(h))p='m'+h;else if(/^d{rx}$/.test(h))p=h;"
           "document.documentElement.setAttribute('data-page',p);})();</script>\n"
           f'<title>telc {LEVEL} 모의고사 | SODA Modelltest</title>\n'
           '<link rel="stylesheet" href="../assets/schrift/deutsch.css">\n'
           '<link rel="stylesheet" href="../assets/pretendard.css">\n'
           '<style>/* Pretendard (SIL Open Font License 1.1, digital-src/fonts/Pretendard-OFL.txt), Teilmenge mit den hier verwendeten Zeichen */'
           f'@font-face{{font-family:"Pretendard SODA";src:url(data:font/woff;base64,{font}) format("woff");font-weight:45 930;font-style:normal;font-display:swap}}</style>\n'
           f'<style>\n{css}</style>\n</head>\n<body>\n')
    brand = '<div class="brand"><img src="__LOGO__" alt=""><b>Sophia Deutsch Akademie</b></div>'
    body = f'''<header class="page" id="cover">
  <div class="brand"><img src="__LOGO__" alt="Sophia Deutsch Akademie 로고"><b>Sophia Deutsch Akademie</b></div>
  <div class="main">
    <p class="eyebrow">Prüfungsvorbereitung</p>
    <h1 lang="de">telc {LEVEL}</h1>
    <p class="lead">Modelltest {rng} · Papier und digital</p>
    <p class="desc">telc Deutsch {LEVEL} 시험 형식 그대로 종이나 디지털 화면으로 풀어 보는 모의고사입니다.</p>
    <div class="rule" aria-hidden="true"></div>
    <a class="start" href="#mode" id="start" style="text-decoration:none">시작하기 {ARROW_R}</a>
  </div>
  <div class="foot"><span>© 2026 Sophia Deutsch Akademie</span></div>
</header>

<section class="page" id="mode" aria-labelledby="mode-h">
  {brand}
  <div class="main">
    <p class="eyebrow">telc {LEVEL}</p>
    <h2 id="mode-h">응시 방식</h2>
    <p class="lead" style="margin:0 0 28px;font-size:15px">보실 시험 방식을 고르세요.</p>
    <div class="modes">
      <a class="mode" href="#list"><span class="mk" lang="de">Papier</span><b>페이퍼 시험</b><span class="ds">PDF 문제지와 듣기 음원(MP3)을 열거나 내려받아 종이에 풉니다. 정답·듣기 대본·모범 답안이 PDF에 함께 있습니다.</span><span class="go2">PDF · 음원 받기 {ARROW}</span></a>
      <a class="mode" href="#digital"><span class="mk" lang="de">Digital</span><b>디지털 시험</b><span class="ds">Hören · Lesen · Schreiben을 컴퓨터 시험 화면에서 풉니다. 남은 시간 표시, 음원 자동 재생, 단어 수 자동 계산, 제출 후 바로 채점됩니다.</span><span class="go2">컴퓨터에서 풀기 {ARROW}</span></a>
      <a class="mode" href="schreiben-guide.html"><span class="mk" lang="de">Leitfaden</span><b lang="de">Schreiben <span lang="ko">시험 가이드</span></b><span class="ds">시험 방식과 채점, 모범 답안</span><span class="go2">가이드 보기 {ARROW}</span></a>
      <a class="mode" href="sprechen-guide.html"><span class="mk" lang="de">Leitfaden</span><b lang="de">Sprechen <span lang="ko">시험 가이드</span></b><span class="ds">시험 방식과 채점, 모범 대화</span><span class="go2">가이드 보기 {ARROW}</span></a>
    </div>
    <p class="note">telc Deutsch A2는 Start Deutsch 2와 같은 시험입니다. 디지털 화면은 컴퓨터로 보는 telc 시험 방식에 맞춘 연습용이며 공식 화면의 복제는 아닙니다. 듣기는 헤드폰을 권합니다. Sprechen은 두 방식 모두 시험관과 함께 봅니다.</p>
  </div>
  <div class="foot"><a href="#">← 표지</a><span>telc {LEVEL}</span></div>
</section>

<section class="page" id="list" aria-labelledby="list-h">
  {brand}
  <div class="main">
    <p class="eyebrow">telc Deutsch {LEVEL} · Papier</p>
    <h2 id="list-h" lang="de">Modelltest</h2>
    <p class="lead">페이퍼 시험 · 모의고사를 선택하면 PDF 문제지와 듣기 음원을 열거나 내려받을 수 있습니다.</p>
    {toc(tests, "", "Modelltest 목록", wip)}
  </div>
  <div class="foot"><a href="#mode">← 응시 방식</a><span>telc {LEVEL} · Papier</span></div>
</section>

<section class="page" id="digital" aria-labelledby="dg-h">
  {brand}
  <div class="main">
    <p class="eyebrow">telc {LEVEL} · Digital</p>
    <h2 id="dg-h" lang="de">Modelltest digital</h2>
    <p class="lead">디지털 시험 · 모의고사를 고른 뒤 Hören, Lesen und Schreiben 모듈을 컴퓨터에서 풉니다.</p>
    {toc(tests, "d", "디지털 Modelltest 목록", wip)}
  </div>
  <div class="foot"><a href="#mode">← 응시 방식</a><span>telc {LEVEL} · Digital</span></div>
</section>

'''
    pages = "\n".join(paper_page(t) for t in tests) + "\n" + "\n".join(digital_page(t) for t in tests) + "\n"
    script = f'''<script>
(function(){{
  var root=document.documentElement;
  function fmt(s){{s=Math.max(0,Math.ceil(s));var m=Math.floor(s/60),x=s%60;return(m<10?'0':'')+m+':'+(x<10?'0':'')+x;}}
  function get(k){{try{{var v=localStorage.getItem('{PREFIX}'+k);return v?JSON.parse(v):null;}}catch(e){{return null;}}}}
  function status(n){{
    var els=document.querySelectorAll('#d'+n+' .stt');
    for(var i=0;i<els.length;i++){{
      var k='mt'+n+'.'+els[i].getAttribute('data-m'),st=get(k+'.state'),rs=get(k+'.result'),t='';
      if(st&&st.remaining>1)t='진행 중 · 남은 시간 '+fmt(st.remaining)+' (이어서 풀기 가능)';
      else if(rs&&rs.score)t='최근 결과 '+rs.score.correct+'/'+rs.score.total+' · '+String(rs.score.points).replace('.',',')+'/'+rs.score.max+'점 ('+rs.finished+')';
      else if(rs)t='최근 제출 '+rs.finished;
      els[i].textContent=t;
    }}
  }}
  function route(){{var h=location.hash.replace('#','');var p='cover';if(h==='mode'||h==='list'||h==='digital')p=h;else if(/^{rx}$/.test(h))p='m'+h;else if(/^d{rx}$/.test(h))p=h;root.setAttribute('data-page',p);window.scrollTo(0,0);if(p.charAt(0)==='d'&&p!=='digital')status(p.slice(1));}}
  window.addEventListener('hashchange',route);
  route();
}})();
</script>
</body>
</html>
'''
    doc = (pre + body + pages + script).replace("__LOGO__", logo)
    check_glyphs(os.path.join(HERE, "fonts", "pretendard-index.woff"), re.sub(r"data:[^\"')]+", "", doc))
    out = a.out or os.path.join(a.repo, "index.html")
    open(out, "w", encoding="utf-8").write(doc)
    # Lehrwerk 공통 다크 모드 스위치(tools/soda-theme.py)를 넣습니다
    theme = os.path.join(HERE, "..", "..", "tools", "soda-theme.py")
    if os.path.exists(theme):
        subprocess.run([sys.executable, theme, out, "--kind", "index"], check=True)
    print(f"geschrieben: {out} ({len(doc.encode('utf-8')) / 1024:.0f} KB), Modelltests: {', '.join(str(n) for n in nums)}"
          + (f", 작업 중: {', '.join(str(t.n) for t in wip)}" if wip else ""))


if __name__ == "__main__":
    main()
