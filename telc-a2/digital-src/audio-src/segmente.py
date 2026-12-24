"""Sprechskript: data/mtN.json + Besetzung -> segmente.json (Kennung, Stimme, Lesetext mit Zahlen als Wörtern).

python3 segmente.py 6      ergänzt die Stellen von Modelltest 6; Knoten und Generierungen vorhandener Stellen bleiben erhalten.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATEI = os.path.join(HERE, 'segmente.json')
ANNEKE = 'm1xJVQ4AuvhAWXoSQdeA'        # Ansagen in allen telc-Modelltests

# je Test 14 verschiedene Stimmen; H1 und H2: Beispiel, dann die fünf Aufgaben. Männlich oder weiblich wie in der Liste auf PDF-Seite 22.
STIMMEN = {
 1: dict(H1='zLd785CYtzW2Wndqs0Wx KJGvwDt0zADAAvDmMQEN phYFnUf42IOdIU4OIa1X wHR4cJTJPHxuaVKVowsw soHmiIubT10zZnlm8aIb Ns3AEOIovhjdrxad17pt', H2='p3PXBllUMbQE3CpehWbA A4sNSe9rxi7b8dct5Llg 3EKymYQPdS1Q9fxZBuq8 nNYsW9btUgH3ncgkfzdY iyscHPBBWOqnjHpyGETU l7usswZdmcZbkoGVuEhI', H3={'Catarina': 'QXHnki3JKYlV5gTqZISB', 'Ravi': 'GpMEuRGYD0oLjmn4ptQZ'}),
 2: dict(H1='FYApxSjS8KYRctrV8YqI aTTiK3YzK3dXETpuDE2h XJWHuOvSoCriK1Q4wPAN 5w7OG77X4YR7wSEEwuqX AxqgXe9z4gMqt4gvyRfG 1cKQEMgoKkQYQZ0tk6nc', H2='LDCdGI9VBV7e0FNytPbb BWfLElHIfDtE09FrC6tz wDgTLNrmbt5WPHB96NMA iiABcyfvsoqbxubwCKFM sfvr7YvLiUzfCQofFm6n tR9bEXIX9ixlxSis0fqv', H3={'Insa': 'I592VybgtSQDGgm2P1db', 'Walid': 'A4Yn8VXRxdefW577r0SK'}),
 3: dict(H1='BxuobKJ1M56iBQ4gzwkN 19XBIXVDTRBpMrO8uObd KydzL3M9Qp9DgRpYRFf4 t0Y4hGP9K8xPIGau5ZuH ACMp1hg7ZfMxI58VUD5N rCc3ncX1QOxPUph04Gkc', H2='AnvlJBAqSLDzEevYr9Ap VyTD35PiSzuJT9snRWkx Ew9k3hOjG0x2iTWems98 P2ygBICzuOljdRNfs7RT U5mZveNsvFcf5s6uGfs2 uZCiMraXvGgdBPlDzm6l', H3={'Dörthe': 'X3pPkRqi74RbpbXMpacI', 'Zoran': 'xpx2H2DghGxsTBJ1pQO1'}),
 4: dict(H1='petid4zVzpITlltH2r3L s4tfUoQXKHI6ERH0abfW JYudphO8UYOu2c2dTwFg VwrOyjuYiIhDmERAlgrS crSbS9ABBBabUbnpWzT3 v6XYrOKAHyw9UAOSMAHP', H2='ixLmwctSy5pm2K22a9tV zvyy63RNSf5TkjmNRMDJ QO9jxWK4FT8uzNSih2aP paJLeKT4SGdqKEMFGc6U A3zVAMPSHAGDmSEDcIbz J2pDWBc4LN4AHYCPxbNu', H3={'Anjali': 'krYs4UGlOJ9RA8enVbqQ', 'Ulf': 'HROO9x9bYZ0OmKaT5WNl'}),
 5: dict(H1='cUA1YLMKXNXfvUF2GBGX NE7AIW5DoJ7lUosXV2KR 6qywo1mnr9QS1iNi67no oZ93adalcGPeqhpETMt5 np9FjtlQJCoP4JcE5qD9 A1Er13FF7pTf5zVFXe3J', H2='K75lPKuh15SyVhQC1LrE 4LGl9vcIlBA26XGSPOpo wS0C5L90qPH6eTPrFEbj MMwckqU477oQxnAk1SgA Jpm0FNvrnzdW3k4rnWVH cak9jaHxueWvmIKm71BN', H3={'Elin': 'NgJT2MH21QwkYX8nxGmP', 'Silvio': 'phYFnUf42IOdIU4OIa1X'}),
}
# Ziffern, die im Sprechtext als Wörter stehen müssen
ALS_WORT = {
 1: [('069 und danach die 90 00 92 48', 'null sechs neun, und danach die neunzig, null null, zweiundneunzig, achtundvierzig'), ('140 Euro', 'hundertvierzig Euro'), ('nur 115.', 'nur hundertfünfzehn.'), ('A 9:', 'A neun:'), ('Halle 2 für jeweils 40 Euro', 'Halle zwei für jeweils vierzig Euro'), (' (WG)', '')],
 2: [('0171 / 392 00 64', 'null eins sieben eins, drei neun zwei, null null, vierundsechzig'), ('90 Euro', 'neunzig Euro'), ('für 75.', 'für fünfundsiebzig.'), ('Linie 3', 'Linie drei'), ('24 zu 27', 'vierundzwanzig zu siebenundzwanzig')],
 3: [('25 Euro', 'fünfundzwanzig Euro'), ('kostet es 40.', 'kostet es vierzig.'), ('19 Euro', 'neunzehn Euro')],
 4: [('180 Euro', 'hundertachtzig Euro'), ('für 95.', 'für fünfundneunzig.'), ('36 Grad', 'sechsunddreißig Grad'), ('52-Jährige', 'Zweiundfünfzigjährige')],
 5: [('130 Euro', 'hundertdreißig Euro'), ('für 50,', 'für fünfzig,'), ('180 Euro', 'hundertachtzig Euro'), ('Größe 47', 'Größe siebenundvierzig')],
}


def stellen(n):
    d = json.load(open(os.path.join(HERE, '..', 'data', f'mt{n}.json'), encoding='utf-8')); k = d['skript']; c = STIMMEN[n]; offen = list(ALS_WORT[n]); aus = []

    def lese(t):
        for a, b in list(offen):
            if a in t: t = t.replace(a, b, 1); offen.remove((a, b))
        assert not any(z.isdigit() for z in t), f'Ziffer im Sprechtext: {t}'
        return t
    aus.append(dict(id=f'{n}-sit', v=ANNEKE, t=lese(d['hoeren']['t3']['setting'])))
    for h, teil in (('H1', 't1'), ('H2', 't2')):
        vs = c[h].split(); assert len(vs) == len(k[teil]) == 6
        aus += [dict(id=f'{n}-{h}-{int(no):02d}', v=v, t=lese(t)) for (no, t), v in zip(k[teil].items(), vs)]
    aus += [dict(id=f'{n}-H3-{j:02d}{sp[0]}', v=c['H3'][sp], t=lese(t)) for j, (sp, t) in enumerate(k['t3'])]
    assert not offen, f'nicht gefunden: {offen}'
    assert len(set(c['H1'].split() + c['H2'].split() + list(c['H3'].values()))) == 14, 'Stimme doppelt'
    return aus


if __name__ == '__main__':
    S = json.load(open(DATEI, encoding='utf-8')); alt = {s['id']: s for s in S}; neu = 0
    for n in map(int, sys.argv[1:]):
        for s in stellen(n):
            a = alt.get(s['id'])
            if a and (a['v'], a['t']) == (s['v'], s['t']): continue
            neu += 1
            if a: a.clear(); a.update(s)          # Text oder Stimme geändert: neu erzeugen
            else: S.append(s)
    json.dump(S, open(DATEI, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    f = [s for s in S if not s.get('gen')]; print(len(S), 'Stellen,', neu, 'neu oder geändert | noch zu erzeugen:', len(f), 'mit', sum(len(s['t']) for s in f), 'Zeichen')
