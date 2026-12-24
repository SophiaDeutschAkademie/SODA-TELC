"""Einzelaufnahmen mit dem Text vergleichen und messen: python3 pruefen.py [Kennungsanfang …]   (im Arbeitsordner mit roh/)

Zeigt je Aufnahme: Dauer, Stille am Anfang, Silben/min, längste Pause, Grundrauschen, Lautheit und die Wörter, die der Erkenner anders gehört hat.
Eigennamen schreibt der Erkenner oft anders (Schreyer/Schreier); neu aufnehmen nur, wenn wirklich falsch gelesen wurde.
"""
import os, sys
import numpy as np
from hoer import diff, erkenne, lies, lufs, rahmen, segmente, silben

S = segmente()
for k, s in S.items():
    f = f'roh/{k}.mp3'
    if sys.argv[1:] and not any(k.startswith(a) for a in sys.argv[1:]): continue
    if not os.path.exists(f): print(f'{k:12s} fehlt'); continue
    x = lies(f); e, _ = rahmen(x); p = np.percentile(e, 95); laut = np.where(e > p - 38)[0]; a, b = laut[0] / 100, (laut[-1] + 1) / 100; stumm = longest = 0
    for q in e[laut[0]:laut[-1] + 1] < p - 38: stumm = stumm + 1 if q else 0; longest = max(longest, stumm)
    print(f"{k:12s}{s['stimme'][:15]:16s}{len(x) / 44100:5.1f} s  vorn {a:.2f}  {silben(s['t']) / (b - a) * 60:4.0f} Silben/min  Pause bis {longest / 100:.2f} s  "
          f"Grund {np.percentile(e, 3) - p:4.0f} dB  {lufs(x)[0]:5.1f} LUFS ", diff(s['t'], erkenne(f)) or 'ok', flush=True)
