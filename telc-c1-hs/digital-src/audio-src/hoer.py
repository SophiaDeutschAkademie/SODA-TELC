"""Gemeinsame Hilfen: Audio lesen und filtern, Lautheit messen, Text angleichen, Silben zählen, mit dem kostenlosen Erkenner (sherpa-onnx) mitlesen.

Umgebungsvariablen (nur für pruefen.py und endpruefung.py): SHERPA (Programmordner mit bin/ und lib/), SHERPA_MODELL (Ordner von
sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8).
"""
import difflib, fcntl, json, os, re, subprocess, unicodedata
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); SR = 44100
JSON = os.path.join(HERE, 'segmente.json')
EINS = 'null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn'.split()
ZEHN = ' zehn zwanzig dreißig vierzig fünfzig sechzig siebzig achtzig neunzig'.split(' ')


def segmente():
    return {s['id']: s for s in json.load(open(JSON, encoding='utf-8'))} if os.path.exists(JSON) else {}


def sichern(S):
    """eine Zeile je Aufnahme"""
    open(JSON, 'w', encoding='utf-8').write('[\n' + ',\n'.join(json.dumps(s, ensure_ascii=False) for s in S.values()) + '\n]\n')


GETEILT = {'20t22': 'die linke Ferse.'}    # Beitrag, in dem mitten im Text ein Geräusch zu hören ist: {Teil: Ende des ersten Stücks}; die Stücke heißen dann 20t22a und 20t22b


def teiltexte(s):
    """[(Teil, Text)] einer Aufnahme"""
    R = []
    for k, t in zip(s.get('teile', [s['id']]), re.split(r'\s*\[long pause\]\s*|\n\n', s['t']) if 'teile' in s else [s['t']], strict=True):
        if k in GETEILT: i = t.index(GETEILT[k]) + len(GETEILT[k]); R += [(k + 'a', t[:i]), (k + 'b', t[i:].strip())]
        else: R.append((k, t))
    return R


# --- Audio --------------------------------------------------------------------
def lies(f, sr=SR):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def ff(x, af):
    """Samples durch einen ffmpeg-Filter schicken."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def laut(x):
    """integrierte Lautheit ohne Spitzenmessung (schneller als lufs); kurze Stücke werden dafür dreimal aneinandergehängt"""
    x = np.concatenate([x] * 3) if len(x) < 3 * SR else x
    t = subprocess.run(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(re.search(r'I:\s+(-?[\d.]+|-inf)', t[t.rfind('Summary'):]).group(1))


def lufs(x):
    """(integrierte Lautheit, wahre Spitze, LRA)"""
    if len(x) < SR * 0.45: x = np.concatenate([x, x])
    r = subprocess.run(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    t = r[r.rfind('Summary'):]; z = lambda n: float(re.search(n + r':\s+(-?[\d.]+|-inf)', t).group(1)); return z('I'), z('Peak'), z('LRA')


def rahmen(x, ms=10):
    n = SR * ms // 1000; m = len(x) // n; return 20 * np.log10(np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-7), n


def still(s):
    return np.zeros(int(round(s * SR)), np.float32)


def rauschen(x):
    """Grundrauschen in dBFS, wenn die Stimme auf −16 LUFS liegt (leiseste 3 % der Rahmen)"""
    e, _ = rahmen(x); return float(np.percentile(e, 3)) - 16 - lufs(x)[0]


def entrauschen(x, um=16):
    """Gleichmäßiges Grundrauschen um höchstens `um` dB senken (Wiener-Filter; das Rauschen wird in den leisesten Pausen gemessen)"""
    n, h = 2048, 512; w = np.sqrt(0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n)).astype(np.float32); z = np.concatenate([np.zeros(n, np.float32), x, np.zeros(2 * n, np.float32)])
    F = np.lib.stride_tricks.sliding_window_view(z, n)[::h]; aus = np.zeros(len(z), np.float32); X = np.fft.rfft(F * w, axis=1).astype(np.complex64); P = (X.real ** 2 + X.imag ** 2).astype(np.float32); E = P[:, 4:].sum(1); da = E > 1e-9
    N = P[da & (E <= 2 * np.percentile(E[da], 5))].mean(0); N = 1.4 * np.convolve(np.pad(N, 2, mode='edge'), np.ones(5) / 5, 'valid').astype(np.float32) + 1e-12; g0 = 10 ** (-um / 20); v = np.zeros(len(N), np.float32)
    for i in range(len(X)):
        q = P[i] / N; xi = np.maximum(0.94 * v + 0.06 * np.maximum(q - 1, 0), 0.3 * np.maximum(q - 4, 0)); g = np.maximum(xi / (1 + xi), g0); v = g * g * q; aus[i * h:i * h + n] += np.fft.irfft(X[i] * g, n).astype(np.float32) * w / 2
    return aus[n:n + len(x)]


# --- Text ---------------------------------------------------------------------
def wort(n):
    if n < 20: return EINS[n]
    if n < 100: e = n % 10; return (('ein' if e == 1 else EINS[e]) + 'und' if e else '') + ZEHN[n // 10]
    if n < 1000: h, r = divmod(n, 100); return ('' if h == 1 else EINS[h]) + 'hundert' + (wort(r) if r else '')
    if 1100 <= n < 2000: h, r = divmod(n, 100); return wort(h) + 'hundert' + (wort(r) if r else '')
    if n < 1000000: h, r = divmod(n, 1000); return ('' if h == 1 else 'ein' if h % 100 == 1 else wort(h)) + 'tausend' + (wort(r) if r else '')
    return str(n)


def norm(t):
    t = re.sub(r'\[.*?\]', ' ', t).lower().replace('–', ' ').replace('-', ' ').replace('%', ' prozent ').replace('dr.', 'doktor ').replace('ca.', 'circa ')
    t = re.sub(r'(?<=\d)\.(?=\d{3}\b)', '', t); t = re.sub(r'\d+', lambda m: ' ' + wort(int(m.group())) + ' ', t).replace('ß', 'ss')
    return re.sub(r'[^\w ]', ' ', t).split()


def lautschrift(w):
    """Kölner Phonetik: gleicher Schlüssel = klingt (fast) gleich, z. B. Clausen und Klausen"""
    w = ''.join(c for c in unicodedata.normalize('NFD', w.replace('ph', 'f').replace('th', 't').replace('ı', 'i').replace('ł', 'l')) if c.isascii()); R = ''
    for i, c in enumerate(w):
        v, n = w[i - 1] if i else '', w[i + 1] if i + 1 < len(w) else ''
        R += ('0' if c in 'aeiouyj' else '1' if c in 'bp' else ('8' if n in 'csz' and n else '2') if c in 'dt' else '3' if c in 'fvw' else '4' if c in 'gkq' else ('48' if v not in 'ckq' or not v else '8') if c == 'x'
              else '5' if c == 'l' else '6' if c in 'mn' else '7' if c == 'r' else '8' if c in 'sz' else (('4' if n in 'ahkloqrux' and n else '8') if not i else '8' if v in 'sz' or n not in 'ahkoqux' or not n else '4') if c == 'c' else '')
    R = re.sub(r'(.)\1+', r'\1', R); return R[:1] + R[1:].replace('0', '')


def gleich(a, b):
    """Klingen zwei Wortfolgen gleich? Ordnungszahlen schreibt der Erkenner als „18.“, deshalb genügt dort der Stamm."""
    a, b = ''.join(a), ''.join(b); return a == b or (a and b and (lautschrift(a) == lautschrift(b) or (re.fullmatch(re.escape(b) + r'(s?t(e[nrs]?)?)', a) is not None and re.search(r'(zehn|zig|hundert|tausend|eins|zwei|drei|vier|fünf|sechs|acht|neun|elf|zwölf|sieben)$', b) is not None)))


def diff(soll, ist):
    """Stellen, an denen etwas anderes zu hören ist als im Text steht: [(Text, gehört)]"""
    A, B = norm(soll), norm(ist)
    return [(' '.join(A[i:j]), ' '.join(B[k:l])) for op, i, j, k, l in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes() if op != 'equal' and not gleich(A[i:j], B[k:l])]


def silben(t):
    t = re.sub(r'\[.*?\]', ' ', t.lower())
    return sum(max(1, len(re.findall(r'ei|ai|au|eu|äu|ie|aa|ee|oo|[aeiouyäöüáé]', w))) for w in re.findall(r'[a-zäöüßáé]+', t))


def stille(e, grenze, mind):
    """Stellen unter der Grenze, mindestens `mind` Sekunden lang: [(von, bis)] in Sekunden (10-ms-Rahmen)"""
    L = np.concatenate([[0], (e < grenze).astype(int), [0]]); d = np.diff(L); A, B = np.where(d == 1)[0], np.where(d == -1)[0]; return [(a / 100, b / 100) for a, b in zip(A, B) if b - a >= mind * 100]


def grundton(x, sr=SR, lo=60, hi=420):
    """Grundton je 10 ms (0 = stimmlos) und Pegel"""
    q = sr // 11025; x = x[:len(x) // q * q].reshape(-1, q).mean(1); sr //= q; n, h = int(.04 * sr), int(.01 * sr); F = np.lib.stride_tricks.sliding_window_view(x, n)[::h].astype(np.float64)
    en = 10 * np.log10((F ** 2).mean(1) + 1e-10); F = (F - F.mean(1, keepdims=True)) * np.hanning(n); T = np.fft.irfft(np.abs(np.fft.rfft(F, 2 * n)) ** 2, 2 * n)[:, :n]
    w = np.fft.irfft(np.abs(np.fft.rfft(np.hanning(n), 2 * n)) ** 2, 2 * n)[:n]; T = T / (T[:, :1] + 1e-12) / (w / w[0] + 1e-3); a, b = int(sr / hi), int(sr / lo); k = T[:, a:b].argmax(1) + a; p = T[np.arange(len(T)), k]
    for t in (2, 3):   # Oktavfehler: kürzere Periode nehmen, wenn sie fast gleich gut passt
        j = np.round(k / t).astype(int); g = np.where(j >= a, T[np.arange(len(T)), np.clip(j, 0, n - 1)], 0); m = g > 0.87 * p; k = np.where(m, j, k); p = np.where(m, g, p)
    return np.where((p > 0.55) & (en > np.percentile(en, 95) - 30), sr / k, 0), en


# --- Erkenner -----------------------------------------------------------------
def wav16(f, o, von=None, bis=None):
    c = ['ffmpeg', '-v', 'error', '-y'] + (['-ss', f'{max(0, von):.3f}'] if von is not None else []) + (['-to', f'{bis:.3f}'] if bis is not None else [])
    subprocess.run(c + ['-i', f, '-ac', '1', '-ar', '16000', '-af', 'apad=pad_dur=0.3', o], check=True); return o


def erkenne_viele(W, grenze=150):
    """Mehrere WAV-Dateien (16 kHz) mitlesen: [{'text', 'tokens', 'timestamps', …}]. Je Lauf höchstens `grenze` Sekunden (Datei mal längste Datei), sonst reicht der Speicher nicht."""
    B, MO = os.environ['SHERPA'], os.environ['SHERPA_MODELL']; D = [os.path.getsize(w) / 32000 for w in W]; R = []; i = 0
    while i < len(W):
        j = i + 1
        while j < len(W) and max(D[i:j + 1]) * (j + 1 - i) <= grenze: j += 1
        with open('/tmp/erkenner.sperre', 'w') as sperre:   # nur ein Erkenner auf einmal, sonst reicht der Speicher nicht
            fcntl.flock(sperre, fcntl.LOCK_EX); r = subprocess.run([B + '/bin/sherpa-onnx-offline', f'--encoder={MO}/encoder.int8.onnx', f'--decoder={MO}/decoder.int8.onnx', f'--joiner={MO}/joiner.int8.onnx',
                            f'--tokens={MO}/tokens.txt', '--model-type=nemo_transducer', '--num-threads=2'] + W[i:j], capture_output=True, text=True, errors='replace', env=dict(os.environ, LD_LIBRARY_PATH=B + '/lib'))
        L = [json.loads(z) for z in r.stdout.split('\n') if z.startswith('{') and '"text"' in z]
        if len(L) != j - i: raise RuntimeError(f'{len(L)} von {j - i} Dateien gelesen: ' + r.stderr[-300:])
        R += L; i = j
    return R


def lies_mit(f, hoechstens=40):
    """Ganze Aufnahme mitlesen, in Stücken von höchstens `hoechstens` Sekunden (an Pausen geteilt): (Text, [[Wort, Beginn, Ende]]). Das Ergebnis liegt danach neben der Aufnahme."""
    c = f + '.json'
    if os.path.exists(c) and os.path.getmtime(c) >= os.path.getmtime(f): return json.load(open(c, encoding='utf-8'))
    x = lies(f); e, _ = rahmen(x); P = [(a + b) / 2 for a, b in stille(e, np.percentile(e, 95) - 36, 0.3)]; G = [0.0]; ende = len(x) / SR
    while ende - G[-1] > hoechstens: K = [q for q in P if G[-1] + 8 < q <= G[-1] + hoechstens]; G.append(K[-1] if K else G[-1] + hoechstens)
    G.append(ende); V = [f'/tmp/lm{os.getpid()}-{i}.wav' for i in range(len(G) - 1)]; E = erkenne_viele([wav16(f, o, a, b) for o, a, b in zip(V, G, G[1:])])
    for o in V: os.remove(o)
    R = (' '.join(q['text'] for q in E), [[w, round(a + g, 3), round(b + g, 3)] for q, g in zip(E, G) for w, a, b in woerter(q)]); json.dump(R, open(c, 'w', encoding='utf-8'), ensure_ascii=False); return R


def woerter(e):
    """[[Wort, Beginn, Ende]] aus den Zeichenstücken des Erkenners (Sekunden)"""
    R = []
    for t, a, d in zip(e['tokens'], e['timestamps'], e['durations']):
        if t.startswith(' ') or not R: R.append([t.strip(), a, a + d])
        else: R[-1][0] += t; R[-1][2] = a + d
    return [w for w in R if w[0]]


def angleichen(W, G):
    """Wörter des Textes den gehörten Wörtern G [[Wort, Beginn, Ende]] zuordnen: je Textwort (Beginn, Ende) oder None"""
    A, B = [''.join(norm(w)) for w in W], [''.join(norm(g[0])) for g in G]; R = [None] * len(W)
    for op, i, j, k, l in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == 'equal':
            for d in range(j - i): R[i + d] = (G[k + d][1], G[k + d][2])
    return R


def erkenne(quelle, von=None, bis=None):
    return erkenne_viele([wav16(quelle, f'/tmp/hoer-{os.getpid()}.wav', von, bis)])[0]['text']
