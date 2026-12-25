"""Fertige Aufnahmen laden: python3 holen.py <status.json> …   (im Arbeitsordner)

status.json ist die gespeicherte Antwort von creative_get_flow_run_status. Schreibt roh/<Kennung>.mp3 und trägt Nummer (gen), Kosten und Satzenden (satz)
in segmente.json ein. Satzenden: [letztes Wort, dessen Beginn, dessen Ende, Beginn des nächsten Worts, dessen Ende] in Sekunden.
"""
import json, os, re, subprocess, sys
from hoer import segmente, sichern


def satzenden(W):
    R = []; O = []; offen = False
    for w in W:   # Hinweise in eckigen Klammern ([long pause]) überspringen
        offen = offen or w['text'].startswith('[')
        if not offen: O.append(w)
        if w['text'].endswith(']'): offen = False
    W = O
    for a, b in zip(W, W[1:]):
        if re.search(r'[.!?]["“]?$', a['text']) and (b['text'][0].isupper() or b['text'][0] == '„'): R.append([a['text'], a['start'], a['end'], b['start'], b['end']])
    return R


def main():
    S = segmente(); os.makedirs('roh', exist_ok=True)
    for f in sys.argv[1:]:
        d = json.load(open(f, encoding='utf-8')); M = {m['generation_id']: m for m in d['media']}; L = {g['generation_id']: g for g in d['generation_links']}
        for g in d['generations'] if 'generations' in d else [x for s in d.get('sessions', []) for x in s['generations']]:
            if g['status'] != 'completed' or not g.get('prompt'): continue   # Listenknoten haben einen Eintrag ohne Text
            q = re.sub(r'^(\[[^\]]*\]\s*)+', '', re.sub(r'(…|\.\.\.)$', '', g['prompt'])).rstrip(); ohne = lambda t: re.sub(r'^(\[[^\]]*\]\s*)+', '', t); m = M.get(g['id'], {})
            v = (m.get('voice') or {}).get('voice_id'); c = [k for k, s in S.items() if (ohne(s['t']) == q or (len(q) > 60 and ohne(s['t']).startswith(q))) and v in (None, s['v'])]
            if len(c) != 1: print('nicht zugeordnet:', g['prompt'][:80], v); continue
            k = c[0]; subprocess.run(['curl', '-sS', '-m', '60', '-o', f'roh/{k}.mp3', g.get('content_url') or m.get('url') or L[g['id']]['download_url']], check=True)
            S[k]['gen'] = g['id']; S[k]['satz'] = satzenden(m.get('words') or []); print(k, S[k]['stimme'], g.get('duration_secs'), (g.get('price') or {}).get('credits'))
    sichern(S)


if __name__ == '__main__':
    main()
