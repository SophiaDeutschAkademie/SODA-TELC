"""Fertige MP3 Wort für Wort gegen das Skript prüfen (kostenlos, mit fünf freien Erkennern): python3 wortpruefung.py MP3-ORDNER 9.1 9.2 …

1. Parakeet liest die ganze Datei. 2. Abweichungen noch einmal in drei anderen Ausschnitten. 3. Was bleibt, mit Whisper turbo.
4. Was auch Whisper anders hört, mit drei weiteren Erkennern (NeMo CTC, Zipformer, Canary) in drei Ausschnitten.
Hören alle dasselbe Falsche, ist es wirklich falsch gelesen. Schreibweisen (II. / der Zweite, § / Paragraf, 1. / ersten) meldet das Skript mit.
Umgebung: SHERPA, SHERPA_MODELL (wie hoer.py), SHERPA_WHISPER (Ordner sherpa-onnx-whisper-turbo), SHERPA_DREI (Ordner mit den drei Modellen, siehe README)."""
import difflib, glob, json, os, re, subprocess, sys, tempfile
import numpy as np
from hoer import erkenne_viele, gleich, lautschrift, lies, norm, rahmen, segmente, teiltexte, wav16, woerter

S = segmente(); P = os.environ.get('SHERPA', ''); W = os.environ.get('SHERPA_WHISPER', ''); D = os.environ.get('SHERPA_DREI', '')
laut = lambda s: ' '.join(map(lautschrift, norm(s)))


def lauf(prog, f, a, b, tempo, *arg):
    w = tempfile.mktemp('.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(max(0, a)), '-to', str(b), '-i', f, '-af', f'atempo={tempo},adelay=250,apad=pad_dur=0.5', '-ar', '16000', '-ac', '1', w], check=True)
    r = subprocess.run([f'{P}/bin/{prog}', *arg, w], capture_output=True, text=True, env=dict(os.environ, LD_LIBRARY_PATH=P + '/lib')); os.remove(w)
    m = re.findall(r'^\{.*"text".*\}$', r.stdout + '\n' + r.stderr, re.M); return json.loads(m[-1])['text'].strip() if m else '?? ' + r.stderr[-200:]


def whisper(f, a, b, tempo=1.0):
    return lauf('sherpa-onnx-offline', f, a, b, tempo, f'--whisper-encoder={W}/turbo-encoder.int8.onnx', f'--whisper-decoder={W}/turbo-decoder.int8.onnx', f'--tokens={W}/turbo-tokens.txt', '--whisper-language=de', '--whisper-task=transcribe', '--num-threads=2')


def drei(f, a, b):
    c, z, k = (sorted(glob.glob(f'{D}/**/{n}', recursive=True))[0] for n in ('*ctc-en-de*/tokens.txt', '*zipformer-de*/tokens.txt', '*canary*/tokens.txt')); C, Z, K = map(os.path.dirname, (c, z, k))
    return {'ctc': lauf('sherpa-onnx-offline', f, a, b, 1.0, f'--nemo-ctc-model={C}/model.int8.onnx', f'--tokens={c}'),
            'zipformer': lauf('sherpa-onnx', f, a, b, 1.0, f'--tokens={z}', f'--encoder={Z}/encoder.onnx', f'--decoder={Z}/decoder.onnx', f'--joiner={Z}/joiner.onnx'),
            'canary': lauf('sherpa-onnx-offline', f, a, b, 1.0, f'--canary-encoder={K}/encoder.int8.onnx', f'--canary-decoder={K}/decoder.int8.onnx', f'--tokens={k}', '--canary-src-lang=de', '--canary-tgt-lang=de')}


def folge(N, t):
    """Texte des Teils in der Reihenfolge der fertigen Datei"""
    T = {}
    for k, s in S.items():
        if k in ('ansagen', 'nummern') or re.match(rf'{N}[a-z]', k): T.update(dict(teiltexte(s)))
    if t == 1: L = ['a0', 'a1'] + [x for i in range(1, 9) for x in (f'n{i}', f'{N}s{i}')]
    elif t == 2: L = ['a2'] + sorted(k for s in S.values() if re.match(rf'{N}[mg]', s['id']) for k, _ in teiltexte(s))
    else: L = ['a3', f'{N}r1'] + [k for s in S.values() if re.match(rf'{N}v', s['id']) for k in s['teile']] + [f'{N}r2', 'a4', 'a5']
    return [(k, T[k]) for k in L]


def lesen(f):
    x = lies(f); e, _ = rahmen(x); R = []; an = np.where(e > -48)[0] / 100; st = p = an[0]; J = []; M = []
    for q in an[1:]:
        if q - p > 1.3: R.append((st - 0.15, p + 0.2)); st = q
        p = q
    for a, b in R + [(st - 0.15, p + 0.2)]:
        while b - a > 38:   # lange Stücke an der leisesten Stelle teilen
            w = np.convolve(e[int((a + 20) * 100):int((a + 38) * 100)], np.ones(25) / 25, 'same'); z = a + 20 + int(np.argmin(w)) / 100; J.append((a, z)); a = z
        J.append((a, b))
    for a, b in J:
        if M and b - M[-1][0] <= 38 and a - M[-1][1] < 3: M[-1] = (M[-1][0], b)
        else: M.append((a, b))
    V = [wav16(f, f'/tmp/wp{os.getpid()}-{i}.wav', a, b) for i, (a, b) in enumerate(M)]; E = erkenne_viele(V)
    for o in V: os.remove(o)
    return [(w, u + g[0], v + g[0]) for q, g in zip(E, M) for w, u, v in woerter(q)]


def pruefe(ordner, name):
    N, t = map(int, name.split('.')); f = f'{ordner}/telc C1 HS Modelltest {name}.mp3'; Q = [(k, w) for k, x in folge(N, t) for w in norm(x)]; a = [w for _, w in Q]; B = [(w, u, v) for g, u, v in lesen(f) for w in norm(g)]; J = []
    for op, i, j, u, v in difflib.SequenceMatcher(None, a, [x[0] for x in B], autojunk=False).get_opcodes():
        if op == 'equal' or gleich(a[i:j], [x[0] for x in B[u:v]]): continue
        J.append(dict(teil=Q[min(i, len(Q) - 1)][0], soll=' '.join(a[i:j]), ist=' '.join(x[0] for x in B[u:v]), rahmen=laut(' '.join(a[max(0, i - 1):j + 1])), von=B[max(0, u - 1)][1], bis=B[min(len(B) - 1, v)][2]))
    V = [wav16(f, f'/tmp/wq{os.getpid()}-{n}-{m}.wav', d['von'] - p, d['bis'] + q) for n, d in enumerate(J) for m, (p, q) in enumerate(((3.0, 3.0), (6.5, 1.5), (1.2, 6.0)))]; E = erkenne_viele(V) if V else []; rest = []
    for o in V: os.remove(o)
    for n, d in enumerate(J):
        if any(d['rahmen'] in laut(E[3 * n + m]['text']) for m in range(3)): continue
        d['whisper'] = [whisper(f, d['von'] - 4, d['bis'] + 4), whisper(f, d['von'] - 2.5, d['bis'] + 2.5, 0.85)]
        if not any(d['rahmen'] in laut(x) for x in d['whisper']): d['drei'] = [drei(f, d['von'] - p, d['bis'] + p) for p in (3, 1.2, 0.35)]; rest.append(d)
    print(f'{name}: {len(a)} Wörter, {len(J)} Abweichungen, zu lesen: {len(rest)}', flush=True)
    for d in rest:
        print(f"  {d['teil']} {d['von']:.1f}–{d['bis']:.1f} s: „{d['soll']}“ gehört als „{d['ist']}“"); [print('     Whisper  ', x) for x in d['whisper']]; [print(f'     {k:9}', x) for z in d['drei'] for k, x in z.items()]


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    for n in sys.argv[2:]: pruefe(sys.argv[1], n)
