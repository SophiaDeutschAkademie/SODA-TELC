"""Fertige Aufnahmen laden: python3 holen.py <status.json> …   (im Arbeitsordner)

status.json ist die gespeicherte Antwort von creative_get_flow_run_status. Schreibt roh/<Kennung>.mp3 und trägt die Nummer (gen) und den Preis in segmente.json ein.
Zugeordnet wird über den Textanfang und die Stimme; lange Texte kürzt ElevenLabs in der Antwort.
"""
import json, os, re, subprocess, sys
from hoer import segmente, sichern


def main():
    S = segmente(); os.makedirs('roh', exist_ok=True); fertig = 0; summe = 0.0
    for f in sys.argv[1:]:
        d = json.load(open(f, encoding='utf-8')); M = {m['generation_id']: m for m in d.get('media', [])}; L = {g['generation_id']: g for g in d.get('generation_links', [])}
        for g in d['generations'] if 'generations' in d else [x for s in d.get('sessions', []) for x in s['generations']]:
            if not g.get('prompt'): continue
            if g['status'] != 'completed': print('noch nicht fertig:', g['status'], g['prompt'][:60]); continue
            q = re.sub(r'(…|\.\.\.)$', '', g['prompt']).rstrip(); m = M.get(g['id'], {}); v = (m.get('voice') or {}).get('voice_id')
            c = [k for k, s in S.items() if (s['t'] == q or (len(q) > 60 and s['t'].startswith(q))) and v in (None, s['v'])]
            if len(c) != 1: print('nicht zugeordnet:', g['prompt'][:80], v, c); continue
            k = c[0]; o = f'roh/{k}.mp3'; U = [L.get(g['id'], {}).get('fallback_download_url'), g.get('content_url'), m.get('url'), L.get(g['id'], {}).get('download_url')]
            for u in filter(None, U):
                r = subprocess.run(['curl', '-sS', '-L', '-m', '120', '-w', '%{http_code}', '-o', o, u], capture_output=True, text=True)
                if r.stdout[-3:] == '200' and os.path.getsize(o) > 3000: break
            else: print('nicht geladen:', k, r.stdout, r.stderr[:200]); continue
            S[k]['gen'] = g['id']; S[k]['credits'] = (g.get('price') or {}).get('credits'); summe += S[k]['credits'] or 0; fertig += 1; print(k, S[k]['stimme'], g.get('duration_secs'), S[k]['credits'], flush=True)
    sichern(S); print(fertig, 'Aufnahmen,', summe, 'Credits')


if __name__ == '__main__':
    main()
