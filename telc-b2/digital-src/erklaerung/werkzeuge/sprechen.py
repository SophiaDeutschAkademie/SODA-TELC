"""Sprechübung: Einträge mk(N) für telc B2 hinter dem letzten Modelltest in SODA-Lehrwerk sprechen/index.html einfügen:
python3 sprechen.py LEHRWERK-ORDNER JSON-ORDNER N …
JSON-Ordner: Ordner mit den gelieferten Dateien telc-B2-Modelltest-VIII.json usw. (muendlicher_ausdruck).
Die Aufgaben werden wörtlich übernommen und gegen die PDF-Seiten 17–19 geprüft. Eigene Texte sind nur what (Du-Form für
den KI-Partner), points (Merkliste) und ko (Kurztitel). Neue Tests zuerst unten in EIG eintragen. 8–12 dienen als Muster."""
import json, os, re, subprocess, sys
APP = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))  # Ordner telc-b2
if len(sys.argv) < 4: sys.exit(__doc__)
LEHR, JS, NEU = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
roem = lambda n: 'X' * (n // 10) + ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX'][n % 10]
Z = f'{LEHR}/sprechen/index.html'
KO = ['읽은 책', '본 영화', '다녀온 여행', '다녀온 음악 공연', '관람한 스포츠 경기', '내 삶에서 중요했던 사람', '살면서 겪은 중요한 경험']
EIG = {
    8: ('für sechs neue Teilnehmerinnen und Teilnehmer eures Deutschkurses, die im nächsten Monat dazukommen und erst vor Kurzem in die Stadt gezogen sind, eine Stadtrallye, bei der sie die Stadt und die anderen aus dem Kurs kennenlernen',
        'Termin und Uhrzeit, Start und Ziel, Stationen (Rathaus, Bibliothek, Arztpraxis, Supermarkt, Park), gemischte Gruppen aus neuen und alten Teilnehmenden, kleine Aufgaben an den Stationen (Foto, Frage, Gespräch), Aufgabenblätter und Stadtplan, Ausweichplan bei schlechtem Wetter, gemeinsamer Abschluss im Café, Kosten, Aufgabenverteilung'),
    9: ('die neue Gestaltung des kahlen und ungemütlichen Aufenthaltsraums eurer Sprachschule; die Schulleitung stellt dafür 500 Euro zur Verfügung, die Kursteilnehmenden gestalten den Raum selbst, und ihr arbeitet einen gemeinsamen Vorschlag aus',
        'Wünsche der anderen Kursteilnehmenden (Umfrage, Liste), Wände streichen, Möbel (gebraucht oder neu), Pflanzen, Bilder und Licht, Ecke mit Büchern und Spielen, Verteilung der 500 Euro, Helfer und Werkzeug, Termin und Erlaubnis der Schule, Regeln für den Raum, kleine Eröffnung, Aufgabenverteilung'),
    10: ('eine kleine Ausstellung mit dem Titel „Mein Blick auf Deutschland“, die in vier Wochen in eurer Sprachschule zu sehen sein soll; gezeigt werden Fotos, die euer Kurs im Laufe des Jahres gemacht hat',
         'Zahl und Auswahl der Fotos, kurze Texte zu den Bildern und Korrektur, Druck, Rahmen und Kosten, Raum oder Flur, Zeitplan für die vier Wochen, Aufhängen, Einverständnis der Menschen auf den Fotos, Einladung und Werbung, Eröffnung mit Getränken, Aufgabenverteilung'),
    11: ('eine kleine Zeitung zum Abschluss eures Kurses, in der jede Teilnehmerin und jeder Teilnehmer etwas veröffentlicht und die in fünf Wochen gedruckt vorliegen soll',
         'Umfang und Seitenzahl, Themen und Textarten (Interview, Rezept, Erlebnis, Tipps für die Stadt), Titel, Abgabetermin, Korrektur der Texte, Fotos und Zeichnungen, Layout, Druckerei, Zahl der Exemplare und Kosten, Verteilung am letzten Kurstag, Zeitplan, Aufgabenverteilung'),
    12: ('einen Karaokeabend, den euer Deutschkurs in vier Wochen zusammen mit zwei anderen Kursen der Sprachschule veranstaltet und bei dem alle singen oder einfach zuhören können',
         'Termin und Uhrzeit, Raum für drei Kurse, Technik (Beamer für die Liedtexte, Mikrofone, Lautsprecher), Auswahl der Lieder und Sprachen, gemeinsame Lieder für alle, die nicht gern allein singen, Moderation, Essen und Getränke, Einladung der anderen Kurse, Ende und Lautstärke wegen der Nachbarn, Kosten, Aufgabenverteilung'),
}
q = lambda s: "'" + s.replace('\\', '\\\\').replace("'", "\\'") + "'"
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
eng = lambda s: re.sub(r'[\s\-‐\u00ad]+', '', s)
def pdf(n, s): return subprocess.run(['pdftotext', '-layout', '-f', str(s), '-l', str(s), f'{APP}/telc B2 Modelltest {n}.pdf', '-'], capture_output=True, text=True).stdout.replace('kcurdsuA rehcildnüM', '')
s = open(Z, encoding='utf-8').read(); a = [m.start() for m in re.finditer(r'telc B2 · Modelltest \d+ \*/', s)][-1]; ende = "\n    })\n  );\n})();"; j = s.index(ende, a)
da = {int(x) for x in re.findall(r'\n    mk\((\d+), \{', s[s.index('telc B2 · Modelltest 3 */'):j])}; aus = []
for n in NEU:
    assert n not in da, f'mk({n}) steht schon da'
    M = json.load(open(f'{JS}/telc-B2-Modelltest-{roem(n)}.json', encoding='utf-8'))['content']['muendlicher_ausdruck']
    T = M['kennenlernen_teil1']['topics']; D = M['teil2_diskussion']; P = norm(M['teil3_planen']['task'] if isinstance(M['teil3_planen']['task'], str) else ' '.join(M['teil3_planen']['task']))
    P17, P18, P19 = (eng(pdf(n, x)) for x in (17, 18, 19))
    for t in T: assert eng(f"{t['topic']} ({t['hints']})") in P17, (n, t)
    for x in [D['title'], D['subtitle'], *D['paragraphs']]: assert eng(x) in P18, (n, x[:80])
    assert eng(P) in P19, (n, P[:80]); assert len(T) == 7
    AUFTRAG = 'Überlegen Sie, was alles geplant werden muss, und machen Sie Ihrer Partnerin bzw. Ihrem Partner Vorschläge. Reagieren Sie auf die Vorschläge Ihrer Partnerin bzw. Ihres Partners. Entwickeln Sie dann gemeinsam einen Plan.'
    assert P.endswith(AUFTRAG), n; P = P[:-len(AUFTRAG)].strip()  # dieser Absatz steht für alle Tests schon in der App
    assert P.count('Sie und Ihre Partnerin bzw. Ihr Partner') == 1; lage = P.replace('Sie und Ihre Partnerin bzw. Ihr Partner', 'Sie')
    intro = f'Wir kommen zu Teil 3: Gemeinsam etwas planen. {lage} Überlegen Sie zusammen mit {{dat}}, was alles geplant werden muss. Machen Sie Vorschläge, reagieren Sie auf die Vorschläge und entwickeln Sie gemeinsam einen Plan. Wer möchte anfangen?'
    w, p = EIG[n]
    z = [f"    /* ====================================================================== telc B2 · Modelltest {n} */", f"    mk({n}, {{", "      items: ["]
    z.append(',\n'.join(f"        {{ id: '{i}', de: {q(t['topic'])}, hint: {q(t['hints'])}, ko: {q(k)} }}" for i, (t, k) in enumerate(zip(T, KO), 1))); z += ['      ],', '      sheet: [']
    z.append(',\n'.join(f"        {{ t: '{a_}', s: {q(norm(b))} }}" for a_, b in [('h', D['title']), ('i', D['subtitle'])] + [('p', x) for x in D['paragraphs']])); z += ['      ],']
    z += [f"      instruction: {q(P)},", f"      intro: {q(intro)},", f"      what: {q(w)},", f"      points: {q(p)}", "    })"]; aus.append('\n'.join(z)); print(n, '|', intro)
s = s[:j] + '\n    }),\n\n' + ',\n\n'.join(aus) + s[j + len('\n    })'):]
open(Z, 'w', encoding='utf-8').write(s); print('eingefügt')
