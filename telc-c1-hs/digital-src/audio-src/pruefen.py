"""Einzelaufnahmen mit dem Text vergleichen und messen: python3 pruefen.py [Kennungsanfang …]   (im Arbeitsordner mit roh/)

Zeigt je Aufnahme: Dauer, Silben/min ohne Pausen über 0,25 s und insgesamt, längste Pause im Satzfluss, Grundrauschen, Lautheit, Schwankung der Lautheit,
Grundton, gefundene Trennstellen (soll/ist) und die Wörter, die der Erkenner anders gehört hat.
"""
import os, re, sys
import numpy as np
from hoer import SR, diff, grundton, lies, lies_mit, lufs, rahmen, segmente, silben, stille

S = segmente(); W = [k for k in S if os.path.exists(f'roh/{k}.mp3') and (not sys.argv[1:] or any(re.match(a + r'(?!\d)', k) for a in sys.argv[1:]))]
for k in W:
    s = S[k]; f = f'roh/{k}.mp3'; x = lies(f); r, _ = rahmen(x); p = np.percentile(r, 95); P = stille(r, p - 38, 0.25); lang = [q for q in P if q[1] - q[0] > 1.1]; n = silben(s['t'])
    netto = len(x) / SR - sum(b - a for a, b in P); soll = len(s.get('teile', [1])) - 1 if ' [long pause] ' in s['t'] else 0
    innen = max([b - a for a, b in P if b - a <= 1.1 and a > 0.3 and b < len(x) / SR - 0.3], default=0); g, _ = grundton(x); g = g[g > 0]
    t = [lufs(x[a:a + 10 * SR])[0] for a in range(0, len(x) - 5 * SR, 10 * SR)] or [lufs(x)[0]]; w = diff(re.sub(r'\[.*?\]', ' ', s['t']), lies_mit(f)[0])
    print(f"{k:7s}{s['stimme'][:20]:21s}{len(x) / SR:6.1f} s {n / netto * 60:4.0f}/{n / (len(x) / SR) * 60:4.0f} Silben/min  Pause {innen:.2f}  Trennung {len(lang)}/{soll}  Grund {np.percentile(r, 3) - p:4.0f} dB "
          f"{lufs(x)[0]:6.1f} LUFS (10 s: {min(t):.1f} … {max(t):.1f})  F0 {np.median(g):3.0f} ", w or 'ok', flush=True)
