"""Vortrag in einer fertigen Datei der Runden 1 bis 8 ersetzen: python3 vortrag_ersetzen.py 6 <bisherige 6.3.mp3>   (im Arbeitsordner mit roh/6v1.mp3 …)

Die Dateien N.3 der Runden 1 bis 8 sind nicht mit schnitt.py entstanden. Unter dem Vortrag läuft dort ein sehr leiser Raumklang (eine Schleife von 30 s, etwa
26 dB unter der Stimme), und auf den Stimmen liegt ein kurzer Hall (zwei Echos nach 35 und 60 ms). Beides wird aus der bisherigen Datei übernommen: die Schleife
wird aus ihren Wiederholungen zurückgewonnen, der neue Vortrag bekommt denselben Hall, und Ansage, Lesezeit, Moderation und Schlusssatz bleiben, wie sie sind.
RUNDE: {Nummer: (Zeitpunkt zwischen Moderation und Vortrag, Zeitpunkt zwischen Vortrag und Moderation, Beginn und Ende der Raumklang-Suche)} in Sekunden der bisherigen Datei.
"""
import json, os, re, subprocess, sys
import numpy as np
from hoer import SR, angleichen, ff, laut, lies, lies_mit, lufs, rahmen, segmente, silben, still, stille
from schnitt import BEGRENZER, gleichlaut, trimm

RUNDE = {6: (124.5, 561.2, 93.3, 570.4)}
SATZ, ABSATZ, TEMPO = 0.80, 1.08, 240.0      # Pausen nach Sätzen und Absätzen (s), Silben/min einschließlich Pausen: Maße der bisherigen Aufnahme
SCHLEIFE = 30 * SR


def raumklang(A, von, bis, N=2048, h=441):
    """Die Schleife kommt unter dem Vortrag etwa 16-mal vor. Je Zeitfenster und Frequenz zählt der Wert, in dem sich die Wiederholungen am ehesten einig sind; die Stimme ist jedes Mal eine andere."""
    A = A.astype(np.float64); w = np.sqrt(0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N) / N)); t0, te = int(von * SR), int(bis * SR); aus, nz = np.zeros(SCHLEIFE + N), np.zeros(SCHLEIFE + N)
    for p in range(SCHLEIFE // h):
        F = np.array([np.fft.rfft(A[q:q + N] * w) for q in range(t0 + p * h, te - N, SCHLEIFE)]); D = np.sort(np.abs(F[:, None, :] - F[None, :, :]), axis=0)[1:4].sum(0)
        aus[p * h:p * h + N] += np.fft.irfft(F[D.argmin(0), np.arange(F.shape[1])], N) * w; nz[p * h:p * h + N] += w * w
    a = aus / np.maximum(nz, 1e-6); a[:N] = (aus[:N] + aus[SCHLEIFE:]) / (nz[:N] + nz[SCHLEIFE:]); return a[:SCHLEIFE].astype(np.float32), t0


def dehnen(k, s):
    """Pausen an Satz- und Absatzenden auf SATZ und ABSATZ verlängern (nach einem Doppelpunkt etwas weniger)"""
    f = f'roh/{k}.mp3'; x = ff(lies(f), 'highpass=f=60:p=2'); P = s['t'].split('\n\n'); w = ' '.join(P).split(); z = angleichen(w, lies_mit(f)[1]); e, _ = rahmen(x, 5)
    st = [(u / 2, v / 2) for u, v in stille(e, np.percentile(e, 95) - 34, 0.0)]; st = [q for q in st if q[1] - q[0] >= 0.06]; E = set(np.cumsum([len(p.split()) for p in P[:-1]]) - 1); C = []
    for i in range(len(w) - 1):
        if not re.search(r'[.!?:]$', w[i]): continue
        u = next((z[j][1] for j in range(i, max(-1, i - 4), -1) if z[j]), None); v = next((z[j][0] for j in range(i + 1, min(len(w), i + 5)) if z[j]), None)
        Q = [q for q in st if q[1] > u - 0.35 and q[0] < v + 0.35] if u is not None and v is not None else []
        if not Q: print('   ohne Pause:', ' '.join(w[i - 2:i + 2])); continue
        a, b = max(Q, key=lambda q: q[1] - q[0]); C.append(((a + b) / 2, (ABSATZ if i in E else SATZ * (0.8 if w[i].endswith(':') else 1)) - (b - a)))
    out = []; q = 0; r = SR * 4 // 1000
    for m, plus in sorted(C):
        if plus < 0.03: continue
        i = int(m * SR); y = x[q:i].copy(); y[-r:] *= np.linspace(1, 0, r); out += [y, still(plus)]; x[i:i + r] *= np.linspace(0, 1, r); q = i
    return trimm(np.concatenate(out + [x[q:]]))


def bau(N, alt):
    t1, t2, von, bis = RUNDE[N]; S = {k: s for k, s in segmente().items() if re.match(rf'{N}v\d', k)}; A = lies(alt); eA, _ = rahmen(A); ziel = round(lufs(A)[0], 1)
    X = [dehnen(k, s) for k, s in S.items()]; n = sum(silben(s['t']) for s in S.values()); f = max(1.0, n / (sum(map(len, X)) / SR + (len(X) - 1) * ABSATZ) * 60 / TEMPO)
    v = [y for x in X for y in (gleichlaut(ff(x, f'atempo={1 / f:.5f}'), ziel), still(ABSATZ))][:-1]; v = np.concatenate(v)
    y = np.concatenate([v, np.zeros(2646, np.float32)]); y[1543:1543 + len(v)] += 0.208 * v; y[2646:] += 0.112 * v; y = ff(y, 'highpass=f=78'); y = y * 10 ** ((ziel - lufs(y)[0]) / 20); g = ziel - laut(y)
    for _ in range(6):
        q = ff(y * 10 ** (g / 20), BEGRENZER % 0.70); i = laut(q)
        if abs(i - ziel) < 0.04: break
        g += ziel - i
    y = q; print(f'Vortrag {len(y) / SR:.1f} s, {n / (len(y) / SR) * 60:.0f} Silben/min, Tempofaktor {f:.3f}, {lufs(y)[0]} LUFS')
    L, t0 = raumklang(A, von, bis); raum = lambda a, n: np.take(L, (np.arange(n) + a - t0) % SCHLEIFE).astype(np.float32); luecke = lambda t: next((int(a * SR), int(b * SR)) for a, b in stille(eA, -37.0, 0.4) if a - 0.3 <= t <= b + 0.3)
    a0, a1 = luecke(t1); b0, b1 = luecke(t2); m = a0 + (a1 - a0) // 2; R = raum(m, a1 + len(y) + b1 - b0 - m); R[a1 - m:a1 - m + len(y)] += y      # die neue Stimme beginnt dort, wo die alte begann; danach die bisherige Pause
    x = np.concatenate([A[:m], R]); K = int(0.02 * SR); x[m - K:m] = A[m - K:m] * np.linspace(1, 0, K) + raum(m - K, K) * np.linspace(0, 1, K)
    H = A[b1 - int(0.9 * SR):]; ue = int(0.6 * SR); u = len(x) - int(0.9 * SR); q = np.linspace(0, np.pi / 2, ue); x[u:u + ue] = x[u:u + ue] * np.cos(q) + H[:ue] * np.sin(q); x = np.concatenate([x[:u + ue], H[ue:]])
    os.makedirs('fertig', exist_ok=True); o = f'fertig/telc C1 HS Modelltest {N}.3.mp3'; g = 0.0; vorn = slice(0, int(31 * SR))
    for _ in range(5):                                                                                        # die unveränderte Ansage soll so laut bleiben wie bisher
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '192k', '-ac', '1', o], input=(x * 10 ** (g / 20)).astype(np.float32).tobytes(), check=True)
        z = lies(o); d = lufs(z[vorn])[0] - lufs(A[vorn])[0]
        if abs(d) < 0.06: break
        g -= d
    print(o, '%d:%02d' % divmod(round(len(z) / SR), 60), lufs(z), 'bisher', '%d:%02d' % divmod(round(len(A) / SR), 60), lufs(A))


if __name__ == '__main__': bau(int(sys.argv[1]), sys.argv[2])
