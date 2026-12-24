"""Einzelaufnahmen prüfen: Wortlaut (kostenloser Erkenner), Sprechtempo, längste Pause.

python3 pruefen.py 6-      prüft alle Dateien roh/6-*.mp3 (Dateiname = Kennung). << = Pause über 1,2 s oder (ab 100 Zeichen) Tempo mehr als 15 % daneben.
Abweichende Wörter ansehen: Namen und Zahlen schreibt der Erkenner oft nur anders. Neu erzeugt wird nur, was wirklich falsch ist.
"""
import difflib, glob, os, statistics, sys, tempfile
import numpy as np
from hoer import SEG, SR, lies, norm, rahmen, stille, text, wav16

W = os.path.join(tempfile.gettempdir(), 'a2-pruefen.wav'); E = []
for f in sorted(glob.glob('roh/' + (sys.argv[1] if len(sys.argv) > 1 else '') + '*.mp3')):
    sid = os.path.basename(f)[:-4]; x = lies(f); r, n = rahmen(x); laut = np.where(r > np.percentile(r, 95) * 10 ** (-38 / 20))[0]
    a, b = laut[0], laut[-1]; p = max([(q - s) / 100 for s, q in stille(r[a:b] < np.percentile(r, 95) * 10 ** (-38 / 20), 20)] or [0])
    A, B = norm(SEG[sid]['t']), norm(text(wav16(f, W)))
    d = [(' '.join(A[i:j]), ' '.join(B[k:l])) for op, i, j, k, l in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes() if op != 'equal' and ''.join(A[i:j]) != ''.join(B[k:l])]
    E.append((sid, SEG[sid]['v'], len(SEG[sid]['t']), len(SEG[sid]['t']) / ((b - a) / 100), p, d))
for sid, v, z, cps, p, d in E:
    m = statistics.median(e[3] for e in E if e[1] == v); ab = (cps / m - 1) * 100
    print(f'{sid:9s} {cps:5.1f} Z/s ({ab:+5.0f} %)  Pause {p:4.2f}', d or 'ok', '<<' if p > 1.2 or (z >= 100 and abs(ab) > 15) else '')
