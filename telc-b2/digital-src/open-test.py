#!/usr/bin/env python3
"""음원이 준비된 Modelltest를 엽니다.

python3 digital-src/open-test.py 10        # 앱 폴더(telc-b2/)에서, 음원 길이가 audio.json에 있어야 합니다

하는 일: PDF를 앱 폴더로, mtN.json을 data/로, hoertexte-N.json을 audio-src/로 옮기고(git mv), index.html에서
두 목록의 「작업 중」 줄을 링크로 바꾸고, #mN · #dN 페이지를 7회와 같은 형식으로 넣고, 번호 범위와 표지를 고칩니다.
이미 연 회차는 페이지를 새로 씁니다(길이가 바뀌었을 때). 그다음 순서는 in-arbeit/README.md에 있습니다.
"""
import os
import re
import subprocess
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import audiolib  # noqa: E402

# 회차: Lesen 2 제목 · 글 종류, Lesen 3 주제, Sprachbausteine 1 · 2, Hören 2, Schreiben A · B, Sprechen 2 · 3
SEITEN = {
    8: dict(l2="Warum uns manche Lieder nicht mehr loslassen", l2a="Fragen und Antworten", l3="Feste, Feiern und Erinnerungen", s1="Brief an Frau Nguyen: Balkonkraftwerk",
            s2="Wie ein Wort in den Duden kommt", h2="Theresa Kallweit: Ultimate Frisbee", a="Klavier zur Miete „Klavierhaus Tastenreich“", b="Yoga-Wochenende „Auszeit im Klosterhof“",
            m2="Einheitlich in die Schule?", m3="Stadtrallye für neue Kursteilnehmende"),
    9: dict(l2="Haben Sie schon gehört?", l2a="Buchbesprechung", l3="Familie, Natur und Wissenschaft", s1="Brief an Frau Savelsberg: Dank für eine Spende",
            s2="Wie das Wetter zu seinen Namen kommt", h2="Clemens Radermacher: Frachtschiffreise", a="Höhlentour „Unterwelt Eifel“", b="Matratzenhändler „Traumwolke“",
            m2="Mittagessen für alle gratis?", m3="Aufenthaltsraum der Sprachschule"),
    10: dict(l2="Dreißig kalte Morgen", l2a="Selbstversuch", l3="Wohnen, Kunst und Theater", s1="E-Mail an Herrn Allgaier: Befragung im Hotel",
             s2="Wo die Autos draußen bleiben", h2="Amelie Dangel: Bürgermeisterin", a="Probewohnen „Stadt Altenrode“", b="Online-Sprachschule „Lingua Direkt“",
             m2="Zigarettenpause nur noch zu Hause?", m3="Fotoausstellung des Kurses"),
    11: dict(l2="Vier Sekunden Stille", l2a="Vortragsbericht", l3="Winter und Nebenverdienst", s1="Brief an Herrn Leistner: Zebrastreifen",
             s2="Süßes für den Ernst des Lebens", h2="Götz Reinwald: Erbenermittler", a="Kinosaal mieten „Filmtheater Rosalinde“", b="Blumenversand „Blütenkurier“",
             m2="Erst die Prüfung, dann der Hund?", m3="Kurszeitung zum Abschluss"),
    12: dict(l2="Was uns gähnen lässt", l2a="Faktencheck", l3="Am Wasser und mit Büchern", s1="Rundschreiben an alle Beschäftigten: Umbau der Kantine",
             s2="Bitte stehen bleiben!", h2="Maike Feddersen: Seenotretterin", a="Kleiderverleih „Festgarderobe“", b="Flughafen-Parkservice „Parkservice Möwe“",
             m2="Einmal im Monat ohne Auto?", m3="Karaokeabend mit drei Kursen"),
}


def lauf(*c):
    subprocess.run(c, check=True, cwd=APP)


def bewegen(n):
    for a, b in ((f"digital-src/in-arbeit/telc B2 Modelltest {n}.pdf", f"telc B2 Modelltest {n}.pdf"), (f"digital-src/in-arbeit/mt{n}.json", f"digital-src/data/mt{n}.json"),
                 (f"digital-src/in-arbeit/hoertexte-{n}.json", f"digital-src/audio-src/hoertexte-{n}.json")):
        if os.path.exists(os.path.join(APP, a)):
            lauf("git", "mv", a, b)
        elif not os.path.exists(os.path.join(APP, b)):
            sys.exit(f"fehlt: {a}")


def ersetze(s, alt, neu):
    if s.count(alt) != 1:
        sys.exit(f"{s.count(alt)}x statt 1x: {alt[:90]}")
    return s.replace(alt, neu)


def text(s, t, neu, unten=None):
    """in der Zeile mit der Beschriftung t den Titel (und die Angabe darunter) austauschen"""
    m = re.search(r'(<span class="t">' + re.escape(t) + r'</span><span class="d" lang="de">)(.*?)<span>(.*?)</span></span>', s)
    if not m:
        sys.exit(f"Zeile fehlt: {t}")
    return s[:m.start()] + m.group(1) + neu + "<span>" + (unten(m.group(3)) if unten else m.group(3)) + "</span></span>" + s[m.end():]


def seiten(h, n):
    """#mN und #dN nach dem Muster von Modelltest 7 (ohne Erklärungsseite und ohne Sprechen-Übung)"""
    x = SEITEN[n]; dur = audiolib.durations(n, APP); zeit = [f"{int(round(d)) // 60}:{int(round(d)) % 60:02d}" for d in dur]
    m = h[h.index('<section class="page mdt" id="m7"'):]; m = m[:m.index("</section>") + 10]; d = h[h.index('<section class="page mdt" id="d7"'):]; d = d[:d.index("</section>") + 10]
    m = re.sub(r'<a class="btn ghost" href="[^"]*%ED%95%B4%EC%84%A4\.html">해설</a>', "", m)
    m, d = (re.sub(r'<div class="it sp-live">.*?</div>\n', "", s) for s in (m, d))
    m = re.sub(r'<p class="psp">.*?</p>\n<p>말하기는 .*?</p>\n', "", m, flags=re.S); m = ersetze(m, 'data-sp="telc-b2-7"', 'data-sp=""')
    for k in (1, 2, 3):
        m = m.replace(f'"telc%20B2%20Modelltest%207.{k}.mp3"', f'"{audiolib.src(n, k)}"')
    m = m.replace("Modelltest%207.pdf", f"Modelltest%20{n}.pdf"); d = d.replace("Modelltest%207.pdf", f"Modelltest%20{n}.pdf").replace("digital.html#7-", f"digital.html#{n}-")
    m = m.replace('"m7', f'"m{n}').replace('"#7"', f'"#{n}"').replace('"#d7"', f'"#d{n}"').replace('data-mt="7"', f'data-mt="{n}"').replace("Modelltest 7", f"Modelltest {n}")
    d = d.replace('"d7', f'"d{n}').replace('"#7"', f'"#{n}"').replace("Modelltest 7", f"Modelltest {n}")
    m = text(m, "Lesen 2", f"„{x['l2']}“", lambda u: ersetze(u, "Interview", x["l2a"])); m = text(m, "Lesen 3", x["l3"]); m = text(m, "Sprache 1", x["s1"]); m = text(m, "Sprache 2", x["s2"])
    m = text(m, "Hören 1", "Nachrichtensendung", lambda u: re.sub(r"\d+:\d\d$", zeit[0], u)); m = text(m, "Hören 2", f"Interview mit {x['h2']}", lambda u: re.sub(r"\d+:\d\d$", zeit[1], u))
    m = text(m, "Hören 3", "Fünf kurze Texte", lambda u: re.sub(r"\d+:\d\d$", zeit[2], u)); m = text(m, "Aufgabe A", f"Bitte um Informationen: {x['a']}"); m = text(m, "Aufgabe B", f"Beschwerde: {x['b']}")
    m = text(m, "Teil 2", x["m2"]); m = text(m, "Teil 3", "Gemeinsam etwas planen", lambda u: x["m3"] + " · " + u.split(" · ", 1)[1])
    for s in (m, d):
        rest = [w for w in ("%207", "#7", "#d7", "m7", "d7-", "Modelltest 7", "telc-b2-7", "해설.html") if w in re.sub(r"base64,[A-Za-z0-9+/=]+", "", s)]
        if rest:
            sys.exit(f"Reste von Modelltest 7: {rest}")
    return m, d


def bereich(k):
    return "[1-%d]" % k if k < 10 else "(" + "|".join(map(str, range(1, k + 1))) + ")"


def main():
    p = os.path.join(APP, "index.html"); h = open(p, encoding="utf-8").read(); neu = sorted(map(int, sys.argv[1:]))
    pfeil = re.search(r'<a class="tocl" href="#7">.*?(<span class="lk">.*?</span>)</a>', h, re.S).group(1)
    for n in neu:   # erst prüfen, dann verschieben
        if n not in SEITEN:
            sys.exit(f"SEITEN[{n}] fehlt")
        audiolib.durations(n, APP)
    for n in neu:
        bewegen(n)
        for liste, ziel in (("list", f"#{n}"), ("digital", f"#d{n}")):
            a = h.index(f'id="{liste}"'); b = h.index("</section>", a); s = h[a:b]
            z = re.search(r'<div class="tocl soon" aria-disabled="true">(<span class="no">%02d</span>.*?)<span class="wip">작업 중</span></div>' % n, s)
            if z:
                s = s.replace(z.group(0), f'<a class="tocl" href="{ziel}">{z.group(1)}{pfeil}</a>')
            elif f'<a class="tocl" href="{ziel}">' not in s:
                sys.exit(f"Listenzeile {n} fehlt ({liste})")
            h = h[:a] + s + h[b:]
        m, d = seiten(h, n)
        for art, s in (("m", m), ("d", d)):
            kopf = f'<section class="page mdt" id="{art}{n}"'
            if kopf in h:
                a = h.index(kopf); h = h[:a] + s + h[h.index("</section>", a) + 10:]
            else:
                a = h.index(f'<section class="page mdt" id="{art}{n - 1}"'); a = h.index("</section>", a) + 10; h = h[:a] + "\n" + s + h[a:]
    offen = max(int(x) for x in re.findall(r'<section class="page mdt" id="m(\d+)"', h)); alle = [f"{a}{k}" for a in "md" for k in range(1, offen + 1)]
    h, c = re.subn(r"/\^(d?)(?:\[1-\d\]|\((?:\d+\|)+\d+\))\$/", lambda x: f"/^{x.group(1)}{bereich(offen)}$/", h)
    if c != 4:
        sys.exit(f"Nummernbereich: {c} statt 4 Stellen")
    kopf = ["cover", "mode", "list", "digital"] + alle
    h, c = re.subn(r'html:not\(\[data-page="cover"\]\) #cover(?:,html:not\(\[data-page="\w+"\]\) #\w+)+', lambda _: ",".join(f'html:not([data-page="{k}"]) #{k}' for k in kopf), h)
    h, e = re.subn(r"#cover,#mode,#list,#digital(?:,#[md]\d+)+", lambda _: ",".join("#" + k for k in kopf), h)
    h, f = re.subn(r'(<p class="lead">Modelltest 1–)\d+( · Papier und digital</p>)', rf"\g<1>{offen}\2", h)
    if (c, e, f) != (1, 2, 1):
        sys.exit(f"Stellen im Kopf: {(c, e, f)}")
    open(p, "w", encoding="utf-8").write(h); print("geöffnet:", *neu, "· offen sind jetzt 1 –", offen)


if __name__ == "__main__":
    main()
