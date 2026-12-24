"""Gemeinsame Hilfen: Audio lesen und filtern, Lautheit messen, Text angleichen, Silben zählen, mit dem kostenlosen Erkenner (sherpa-onnx) mitlesen.

Umgebungsvariablen (nur für pruefen.py und endpruefung.py): SHERPA (Programmordner mit bin/ und lib/), SHERPA_MODELL (Ordner von
sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8).
"""
import difflib, json, os, re, subprocess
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


# --- Audio --------------------------------------------------------------------
def lies(f, sr=SR):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def ff(x, af):
    """Samples durch einen ffmpeg-Filter schicken."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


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


# --- Text ---------------------------------------------------------------------
def wort(n):
    if n < 20: return EINS[n]
    if n < 100: e = n % 10; return (('ein' if e == 1 else EINS[e]) + 'und' if e else '') + ZEHN[n // 10]
    if n < 1000: h, r = divmod(n, 100); return ('' if h == 1 else EINS[h]) + 'hundert' + (wort(r) if r else '')
    return str(n)


def norm(t):
    t = re.sub(r'\[.*?\]', ' ', t).lower().replace('–', ' ').replace('-', ' ')
    t = re.sub(r'(\d+)\.', lambda m: m.group(1) + ' ', t); t = re.sub(r'\d+', lambda m: ' ' + wort(int(m.group())) + ' ', t).replace('ß', 'ss')
    return re.sub(r'[^\wäöüá ]', ' ', t).split()


def diff(soll, ist):
    A, B = norm(soll), norm(ist)
    return [(' '.join(A[i:j]), ' '.join(B[k:l])) for op, i, j, k, l in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes()
            if op != 'equal' and ''.join(A[i:j]) != ''.join(B[k:l])]


def silben(t):
    t = re.sub(r'\[.*?\]', ' ', t.lower())
    return sum(max(1, len(re.findall(r'ei|ai|au|eu|äu|ie|aa|ee|oo|[aeiouyäöüáé]', w))) for w in re.findall(r'[a-zäöüßáé]+', t))


# --- Erkenner -----------------------------------------------------------------
def erkenne(quelle, von=None, bis=None):
    """Text einer Datei (oder eines Ausschnitts von … bis … Sekunden) mitlesen."""
    B, MO = os.environ['SHERPA'], os.environ['SHERPA_MODELL']; w = f'/tmp/hoer-{os.getpid()}.wav'
    c = ['ffmpeg', '-v', 'error', '-y'] + (['-ss', str(max(0, von))] if von is not None else []) + (['-to', str(bis)] if bis is not None else [])
    subprocess.run(c + ['-i', quelle, '-ac', '1', '-ar', '16000', '-af', 'apad=pad_dur=0.3', w], check=True)
    r = subprocess.run([B + '/bin/sherpa-onnx-offline', f'--encoder={MO}/encoder.int8.onnx', f'--decoder={MO}/decoder.int8.onnx', f'--joiner={MO}/joiner.int8.onnx',
                        f'--tokens={MO}/tokens.txt', '--model-type=nemo_transducer', '--num-threads=2', w], capture_output=True, text=True, errors='replace',
                       env=dict(os.environ, LD_LIBRARY_PATH=B + '/lib'))
    for z in (r.stdout + r.stderr).split('\n'):
        if z.startswith('{') and '"text"' in z: return json.loads(z)['text']
    raise RuntimeError((r.stdout + r.stderr)[-600:])
