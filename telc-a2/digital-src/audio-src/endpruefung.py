"""Fertige MP3-Dateien Stück für Stück mit dem Skript vergleichen: Reihenfolge, Nummern, Wiederholungen, Pausen, Wortlaut.

python3 endpruefung.py 6.1 6.2 6.3      << = Pause oder Lautstärke daneben (Musik klingt in Teil 2 bis 1 s in die Pause aus); abweichende Wörter stehen in der Zeile.
"""
import difflib, os, sys, tempfile
from hoer import SEG, lies, lufs, norm, rahmen, stille, text, wav16

ZAHL = 'eins zwei drei vier fünf sechs sieben acht neun zehn'.split(); t = lambda i: SEG[i]['t']
P = {1: [1.6, 30, 4] + [3, 10] * 5, 2: [30, 4] + [10] * 5, 3: [30, 10, 20, 0]}         # Pause nach jedem Abschnitt (s); in Teil 3 zählen erst Pausen ab 2,5 s (die Stille am Schluss nicht)


def soll(N, k):
    if k == 1:
        L = [('Anfang', t('A-start')), ('Teil 1', t('A-t1')), ('Beispiel', 'Zuerst ein Beispiel. ' + t(f'{N}-H1-00'))]
        for i in range(1, 6): L += [(f'{i}', f'Nummer {ZAHL[i - 1]}. ' + t(f'{N}-H1-{i:02d}')), (f'{i} noch', 'Noch einmal. ' + t(f'{N}-H1-{i:02d}'))]
        return L
    if k == 2: return [('Teil 2', t('A-t2')), ('Beispiel', 'Zuerst ein Beispiel. ' + t(f'{N}-H2-00'))] + [(f'{i}', f'Nummer {ZAHL[i - 1]}. ' + t(f'{N}-H2-{i:02d}')) for i in range(6, 11)]
    D = ' '.join(t(s) for s in sorted(x for x in SEG if x.startswith(f'{N}-H3-')))
    return [('Teil 3', t('A-t3') + ' ' + t(f'{N}-sit') + ' ' + t('A-t3lesen')), ('Gespräch', D), ('nochmal', t('A-nochmal') + ' ' + D), ('Ende', t('A-ende'))]


for a in sys.argv[1:]:
    N, k = map(int, a.split('.')); x = lies(f'fertig/telc A2 Modelltest {N}.{k}.mp3'); r, n = rahmen(x); st = stille(r < 10 ** (-50 / 20), 250 if k == 3 else 140); G = []; p = 0
    if st and st[0][0] < 5: p = st.pop(0)[1]
    for s, e in st + ([] if st and st[-1][1] >= len(r) - 3 else [(len(r), len(r))]):
        if s > p: G.append((p, s, (e - s) / 100)); p = e
    S = soll(N, k); print(f'== {N}.{k}: {len(G)} Abschnitte (soll {len(S)})', '' if len(G) == len(S) else '<<')
    for (a, b, pa), (name, txt), ps in zip(G, S, P[k]):
        A, B = norm(txt), norm(text(wav16(x[max(0, a * n - 2000):b * n + 4000], os.path.join(tempfile.gettempdir(), f'a2-ende-{os.getpid()}.wav')))); l = lufs(x[a * n:b * n])[0]
        d = [(' '.join(A[i:j]), ' '.join(B[u:v])) for op, i, j, u, v in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes() if op != 'equal' and ''.join(A[i:j]) != ''.join(B[u:v])]
        print(f'   {name:9s} {(b - a) / 100:6.1f} s  Pause {pa:5.2f} (soll {ps})  {l:6.1f} LUFS', d or 'ok', '<<' if abs(pa - ps) > (1.0 if k == 2 else 0.6) or abs(l + 16) > 1.3 else '', flush=True)
