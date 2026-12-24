"""Gemeinsame Hilfen: Audio lesen, Lautheit messen, Text angleichen, mit dem kostenlosen Erkenner (sherpa-onnx) mitlesen.

Umgebungsvariablen: SHERPA (Programmordner mit bin/ und lib/), SHERPA_MODELL (Ordner von nemo-parakeet-tdt-0.6b-v3-int8).
"""
import json, os, re, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); SR = 44100
SEG = {s['id']: s for s in json.load(open(os.path.join(HERE, 'segmente.json'), encoding='utf-8'))}
EINS = 'null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn'.split()
ZEHN = ' zehn zwanzig dreißig vierzig fünfzig sechzig siebzig achtzig neunzig'.split(' ')


def erkenne(wav):
    """Rohantwort des Erkenners für eine 16-kHz-Mono-WAV."""
    B, MO = os.environ['SHERPA'], os.environ['SHERPA_MODELL']
    r = subprocess.run([B + '/bin/sherpa-onnx-offline', f'--encoder={MO}/encoder.int8.onnx', f'--decoder={MO}/decoder.int8.onnx', f'--joiner={MO}/joiner.int8.onnx', f'--tokens={MO}/tokens.txt',
                        '--model-type=nemo_transducer', '--num-threads=2', wav], capture_output=True, text=True, errors='replace', env=dict(os.environ, LD_LIBRARY_PATH=B + '/lib'))
    m = re.search(r'^\{"lang".*$', r.stdout + r.stderr, re.M); return m.group(0) if m else ''


def text(wav):
    m = re.search(r'"text": ?"(.*?)", ?"', erkenne(wav), re.S); return m.group(1) if m else ''


def wort(n):
    if n < 20: return EINS[n]
    if n < 100: e = n % 10; return (('ein' if e == 1 else EINS[e]) + 'und' if e else '') + ZEHN[n // 10]
    if n < 1000: h, r = divmod(n, 100); return ('' if h == 1 else EINS[h]) + 'hundert' + (wort(r) if r else '')
    return str(n)


def norm(t):
    t = t.lower().replace('€', ' euro ').replace('%', ' prozent ').replace('–', ' ').replace('-', ' ')
    t = re.sub(r'(\d+)\.', lambda m: m.group(1) + ' ', t); t = re.sub(r'\d+', lambda m: ' ' + wort(int(m.group())) + ' ', t).replace('ß', 'ss')
    return re.sub(r'[^\wäöü ]', ' ', t).split()


def lies(f):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).copy()


def filt(x, af):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def wav16(quelle, ziel):
    """Datei oder Samples (44,1 kHz) als 16-kHz-WAV für den Erkenner."""
    e = ['-i', quelle] if isinstance(quelle, str) else ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-']
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + e + ['-ar', '16000', '-ac', '1', ziel], input=None if isinstance(quelle, str) else quelle.astype(np.float32).tobytes(), check=True); return ziel


def lufs(x):
    if len(x) < SR * 0.45: x = np.concatenate([x, x])
    r = subprocess.run(['ffmpeg', '-nostats', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    t = r[r.rfind('Summary'):]; z = lambda n: float(re.search(n + r':\s+(-?[\d.]+|-inf)', t).group(1)); return z('I'), z('Peak')


def rahmen(x, ms=10):
    n = SR * ms // 1000; m = len(x) // n; return np.sqrt((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12), n


def stille(leise, mindestens):
    """Zusammenhängende leise Stellen als (Anfang, Ende) in Rahmen."""
    st, i = [], 0
    while i < len(leise):
        if leise[i]:
            j = i
            while j < len(leise) and leise[j]: j += 1
            if j - i >= mindestens: st.append((i, j))
            i = j
        i += 1
    return st
