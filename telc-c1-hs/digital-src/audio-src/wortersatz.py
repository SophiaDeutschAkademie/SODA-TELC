"""Ein falsch gelesenes Wort ohne Neuaufnahme richtigstellen: python3 wortersatz.py 15.1 alt.mp3 neu.mp3

Die richtigen Laute stammen aus demselben Text derselben Stimme (gleiche Aufnahme, also gleicher Klang und gleiche Lautstärke).
Die Schnitte liegen im Verschluss vor d, g oder im Rauschen von f, die Länge der Datei bleibt gleich (Ausgleich in der nächsten Pause).
Zeiten in Sekunden der fertigen Datei. Wird die Datei mit schnitt.py neu gebaut, muss dieses Skript danach noch einmal laufen."""
import re, subprocess, sys
import numpy as np

SR = 44100
ERSATZ = {
    '15.1': dict(ist='dann auf', soll='darauf', schnitt=(498.836, 499.140), spender=(531.968, 532.222), blende=(0.004, 0.030), pegel=1.0, pause=505.70, grenze=0.77),    # „Man sieht darauf vierzig Herren“ ← „was darauf stehen könnte“
    '20.1': dict(ist='beirrt', soll='geirrt', schnitt=(242.853, 242.867), spender=(244.1565, 244.1795), blende=(0.003, 0.0015), pegel=0.65, pause=243.39, grenze=0.785),  # „in der Tür geirrt“ ← „Das gebundene Exemplar“ (nur der Anlaut)
}
BEGRENZER = 'aresample=176400,alimiter=limit=%.3f:level=false:attack=3:release=60,aresample=44100'; VERZUG = 132   # 3 ms, die der Begrenzer später ausgibt


def lies(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32)


def fuegen(x, za, zb, sa, sb, xa, xb, g):
    """x bis za, dann Spender sa–sb, dann x ab zb. Die Kreuzblenden xa und xb liegen mittig auf den Schnitten."""
    i = lambda t: int(round(t * SR)); n, m = i(xa), i(xb); st = x[i(sa) - n // 2:i(sb) + m - m // 2].astype(np.float64) * g
    A = x[:i(za) + n - n // 2].astype(np.float64); B = x[i(zb) - m // 2:].astype(np.float64); r, s = (0.5 - 0.5 * np.cos(np.pi * np.linspace(0, 1, k)) for k in (n, m))
    return np.concatenate([A[:-n], A[-n:] * (1 - r) + st[:n] * r, st[n:-m], st[-m:] * (1 - s) + B[:m] * s, B[m:]]).astype(np.float32)


def pause(y, t, d):
    """d Abtastwerte in der Pause bei t ergänzen (d > 0) oder herausnehmen (d < 0)"""
    i = int(t * SR)
    if d >= 0: return np.concatenate([y[:i], y[i - d:i][::-1], y[i:]])
    n = 64; r = np.linspace(0, 1, n, dtype=np.float32); return np.concatenate([y[:i - n], y[i - n:i] * (1 - r) + y[i - d - n:i - d] * r, y[i - d:]])


if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[1] not in ERSATZ: sys.exit(__doc__)
    name, alt, neu = sys.argv[1:]; E = ERSATZ[name]; N, t = name.split('.'); x = lies(alt); (za, zb), (sa, sb) = E['schnitt'], E['spender']
    i, k, m = int(round(za * SR)), int(round(sa * SR)), int(round((sb - sa) * SR))
    if np.corrcoef(x[i:i + m], x[k:k + m])[0, 1] > 0.9: sys.exit(f'{name}: „{E["soll"]}“ steht schon in der Datei.')
    y = fuegen(x, za, zb, sa, sb, *E['blende'], E['pegel']); y = pause(y, E['pause'], len(x) - len(y)); assert len(y) == len(x)
    y = np.concatenate([y[VERZUG:], np.zeros(VERZUG, np.float32)]) / 0.95   # LAME senkt bei 128 kbps um den Faktor 0,95
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', BEGRENZER % E['grenze'], '-c:a', 'libmp3lame', '-b:a', '128k', '-ac', '1',
                    '-metadata', f'title=telc C1 HS Modelltest {N} – Hörverstehen Teil {t}', '-metadata', 'artist=Sophia Deutsch Akademie', '-metadata', 'album=telc C1 Hochschule Modelltest',
                    '-metadata', f'track={t}/3', '-id3v2_version', '3', neu], input=y.astype(np.float32).tobytes(), check=True)
    s = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', neu, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = s[s.rindex('Summary'):]
    print(name, f'„{E["ist"]}“ → „{E["soll"]}“ | Länge gleich: {len(lies(neu)) == len(x)} | LUFS {re.search(r"I: +(-?[0-9.]+)", s)[1]} | Spitze {re.search(r"Peak: +(-?[0-9.]+)", s)[1]} dBTP')
