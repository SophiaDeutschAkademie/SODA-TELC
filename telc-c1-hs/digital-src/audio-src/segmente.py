"""Aufnahmeliste (segmente.json) um eine Runde ergänzen: python3 segmente.py 9 [10 …]   (python3 segmente.py ansagen für die Ansagen)

Textquelle ist `hoertexte` in ../data/mtN.json oder ../in-arbeit/mtN.json, die Stimmen stehen in besetzung.json.
Eine Aufnahme kann mehrere Teile haben (Feld `teile`), getrennt durch ` [long pause] ` (Beiträge) oder eine Leerzeile (Absätze); schnitt.py trennt sie wieder.

Kennungen: Ns1–Ns8 Meinungen (Teil 1) · Nm Moderation und Ng1, Ng2 Gast (Teil 2, Teile Nt01 …) · Nr Moderation der Ringvorlesung und Nv1–Nv3 Vortrag
(Teil 3, Teile Nr1, Nr2, Na01 …) · ansagen und nummern: Ansagen für alle Runden (Teile a0–a5, n1–n8).
"""
import itertools, json, os, sys
from hoer import HERE, segmente, sichern
from lesen import sprich

PAUSE = ' [long pause] '
ANSAGE = ('m1xJVQ4AuvhAWXoSQdeA', 'Anneke')   # Ansagen wie in allen telc-Reihen
ANSAGEN = {
    'a0': 'Telk Deutsch C eins, Hochschule. Hörverstehen. Dieser Prüfungsteil dauert circa vierzig Minuten.',
    'a1': 'Hörverstehen, Teil eins. Sie hören die Meinungen von acht Personen. Sie hören die Meinungen nur einmal. Entscheiden Sie beim Hören, welche Aussage, a bis j, zu welcher Person, '
          'Sprecherin oder Sprecher eins bis acht, passt. Zwei Aussagen passen nicht. Markieren Sie Ihre Lösungen für die Aufgaben siebenundvierzig bis vierundfünfzig auf dem Antwortbogen. '
          'Lesen Sie jetzt die Aussagen a bis j. Sie haben dazu eine Minute Zeit.',
    'a2': 'Hörverstehen, Teil zwei. Sie hören eine Radiosendung. Sie hören die Sendung nur einmal. Entscheiden Sie beim Hören, welche Aussage, a, b oder c, am besten passt. '
          'Markieren Sie Ihre Lösungen für die Aufgaben fünfundfünfzig bis vierundsechzig auf dem Antwortbogen. Lesen Sie jetzt die Aufgaben fünfundfünfzig bis vierundsechzig. '
          'Sie haben dazu drei Minuten Zeit.',
    'a3': 'Hörverstehen, Teil drei. Sie hören einen Vortrag. Sie hören den Vortrag nur einmal. Sie haben Handzettel mit den Folien der Präsentation erhalten. '
          'Schreiben Sie die fehlenden Informationen stichwortartig in die freien Zeilen fünfundsechzig bis vierundsiebzig in der rechten Spalte. Die Lösung null ist ein Beispiel. '
          'Lesen Sie jetzt die Stichworte. Sie haben dazu eine Minute Zeit.',
    'a4': 'Sie haben jetzt fünf Minuten Zeit, Ihre Antworten zu den Aufgaben fünfundsechzig bis vierundsiebzig auf den Antwortbogen zu übertragen.',
    'a5': 'Das ist das Ende des Prüfungsteils Hörverstehen.'}
NUMMERN = {f'n{i}': f"Sprecher{'in' if i % 2 else ''} {w}." for i, w in enumerate('eins zwei drei vier fünf sechs sieben acht'.split(), 1)}
# nur für die Stimme: Namen, die sonst falsch gelesen werden (jede Ersetzung muss vorkommen)
NAMEN = {}


def quelle(n):
    for p in (f'../in-arbeit/mt{n}.json', f'../data/mt{n}.json'):
        if os.path.exists(os.path.join(HERE, p)): return json.load(open(os.path.join(HERE, p), encoding='utf-8'))['hoertexte']
    raise SystemExit(f'mt{n}.json fehlt')


def stuecke(n):
    """{'t1': [(Teil, Rolle, gesprochener Text)], 't2': …, 't3': …} in der Reihenfolge der Sendung"""
    h = quelle(n); offen = set(NAMEN.get(n, {}))

    def s(t):
        t = sprich(t)
        for a, b in NAMEN.get(n, {}).items():
            if a in t: t = t.replace(a, b); offen.discard(a)
        return t
    A = h['t1']['turns']; assert [x['who'] for x in A] == [f"Sprecher{'in' if i % 2 else ''} {i}" for i in range(1, 9)], n
    B = h['t2']['turns']; C = h['t3']['turns']; mod = B[0]['who']; assert len(C) == 3 and all(x['who'] == mod for x in B[::2]) and all(x['who'] != mod for x in B[1::2]), n
    T = {'t1': [(f'{n}s{i}', f's{i}', s(x['text'])) for i, x in enumerate(A, 1)],
         't2': [(f'{n}t{i:02d}', 'g' if i % 2 == 0 else 'm', s(x['text'])) for i, x in enumerate(B, 1)],
         't3': [(f'{n}r1', 'r', s(C[0]['text']))] + [(f'{n}a{i:02d}', 'v', s(p)) for i, p in enumerate(C[1]['paragraphs'], 1)] + [(f'{n}r2', 'r', s(C[2]['text']))]}
    assert ' '.join(C[1]['paragraphs']) == C[1]['text'] and not offen, (n, offen); return T


def teilen(L, k):
    """Liste in k möglichst gleich lange Abschnitte teilen"""
    n = [len(t) for _, t in L]; schnitte = min(itertools.combinations(range(1, len(L)), k - 1), key=lambda c: max(sum(n[a:b]) for a, b in zip((0,) + c, c + (len(L),))))
    return [L[a:b] for a, b in zip((0,) + schnitte, schnitte + (len(L),))]


def aufnahmen(n):
    """[(Kennung, Rolle, Text, Teile)]"""
    T = stuecke(n); R = [(k, r, t, None) for k, r, t in T['t1']]; m = [(k, t) for k, r, t in T['t2'] if r == 'm']; g = [(k, t) for k, r, t in T['t2'] if r == 'g']
    R.append((f'{n}m', 'm', PAUSE.join(t for _, t in m), [k for k, _ in m]))
    R += [(f'{n}g{i}', 'g', PAUSE.join(t for _, t in x), [k for k, _ in x]) for i, x in enumerate(teilen(g, 2), 1)]
    r = [(k, t) for k, q, t in T['t3'] if q == 'r']; v = [(k, t) for k, q, t in T['t3'] if q == 'v']
    R.append((f'{n}r', 'r', PAUSE.join(t for _, t in r), [k for k, _ in r]))
    return R + [(f'{n}v{i}', 'v', '\n\n'.join(t for _, t in x), [k for k, _ in x]) for i, x in enumerate(teilen(v, 3), 1)]


def main():
    S = segmente(); neu = []; B = json.load(open(os.path.join(HERE, 'besetzung.json'), encoding='utf-8'))
    for a in sys.argv[1:]:
        L = [(k, ANSAGE, PAUSE.join(x.values()), list(x)) for k, x in (('ansagen', ANSAGEN), ('nummern', NUMMERN))] if a == 'ansagen' else [(k, B[a][r], t, x) for k, r, t, x in aufnahmen(int(a))]
        for k, (v, name), t, x in L:
            if k in S and S[k]['t'] == t and S[k]['v'] == v: continue
            S[k] = {'id': k, 'v': v, 'stimme': name, 't': t} | ({'teile': x} if x else {}); neu.append(k)
    sichern(S); print(len(neu), 'neue Aufnahmen:', *neu); print(sum(len(S[k]['t']) for k in neu), 'Zeichen')


if __name__ == '__main__':
    main()
