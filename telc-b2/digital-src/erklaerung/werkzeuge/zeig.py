"""Vorlage eines telc-B2-Modelltests kompakt zeigen: python3 zeig.py N l1 l2 l3 sb h1 h2 h3 s p"""
import json, os, re, subprocess, sys
APP = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))  # Ordner telc-b2
N=sys.argv[1]; D=json.load(open(f'{APP}/digital-src/data/mt{N}.json',encoding='utf-8')); HT=json.load(open(f'{APP}/digital-src/audio-src/hoertexte-{N}.json',encoding='utf-8')); L,H,S,K=D['lesen'],D['hoeren'],D['schreiben'],D['kommentar']['items']
pt=lambda x:(('## '+x['h']) if x.get('h') else ('**'+x['speaker']+':** ' if x.get('speaker') else '')+(x.get('text') or '')) if isinstance(x,dict) else x
for t in sys.argv[2:]:
    print('#####',t)
    if t=='l1':
        A={i['answer']:i['no'] for i in L['t1']['items']}; print('\n'.join(f"({h['letter']}→{A.get(h['letter'],'—')}) {h['text']}" for h in L['t1']['headlines']))
        for x in L['t1']['texts']: print(f"[{x['no']}] "+'\n    '.join(pt(p) for p in x['paragraphs'])); print('   <K>',K[x['no']])
    if t=='l2':
        x=L['t2']; print(x['title'],'|',x['lead'],'|',x.get('source')); print('\n'.join(pt(p) for p in x['paragraphs']))
        for i in x['items']: print(f"[{i['no']} {i['answer']}] {i['stem']} "+' / '.join(f'{k}) {v}' for k,v in i['options'].items())); print('   <K>',K[i['no']])
    if t=='l3':
        A={}
        for i in L['t3']['items']: A.setdefault(i['answer'],[]).append(i['no'])
        for i in L['t3']['items']: print(f"[{i['no']} {i['answer']}] {i['text']}  <K> {K[i['no']]}")
        for a in L['t3']['infos']: print(f"({a['letter']}→{','.join(A.get(a['letter'],['—']))}) "+' / '.join(v for v in (a.get('header'),a.get('tag'),a['title'],a.get('subtitle')) if v)+' || '+' ;; '.join(a.get('facts') or [])+' '.join(a.get('body') or [])+' || '+(a.get('footer') or ''))
    if t=='sb':
        x=L['sb1']; O={i['no']:i for i in x['items']}; f=lambda s:re.sub(r'\{\{(\d+)\}\}',lambda m:f"[{m[1]}:{O[m[1]]['options'][O[m[1]]['answer']]}]",s); print('\n'.join(f(p) for p in x['paragraphs']))
        for n,i in enumerate(x['items']): print(f"[{i['no']} {i['answer']}] "+' / '.join(f'{k}) {v}' for k,v in i['options'].items()),'|',(x.get('types') or ['']*10)[n],'<K>',K[i['no']])
        x=L['sb2']; O={i['no']:x['words'][i['answer']] for i in x['items']}; print('---',x['title']); print('\n'.join(re.sub(r'\{\{(\d+)\}\}',lambda m:f'[{m[1]}:{O[m[1]]}]',p) for p in x['paragraphs'])); print(' '.join(f'{k}={v}' for k,v in x['words'].items())); print('\n'.join(f"[{i['no']} {i['answer']}] <K> {K[i['no']]}" for i in x['items'])); print(D['kommentar'].get('sb2_distraktoren'))
    if t in('h1','h3'):
        q='t'+t[1]; T=HT['teil'+t[1]]; I={i['no']:i for i in H[q]['items']}
        for x in T:
            print(f"[{x['no']}] "+(x.get('situation') or '')+' '+(x.get('text') or ''))
            if x['no'] in I: i=I[x['no']]; print(f"   ({i['answer']}) {i['text']}  <K> {K[i['no']]}")
    if t=='h2':
        T=HT['teil2']; print(json.dumps({k:v for k,v in HT.items() if k not in('teil1','teil2','teil3')},ensure_ascii=False)[:400]); T=T.get('turns') or T.get('text') if isinstance(T,dict) else T
        print('\n'.join(f"{u.get('who') or u.get('speaker') or u.get('rolle')}: {u['text']}" for u in T)); print('\n'.join(f"[{i['no']} {i['answer']}] {i['text']}  <K> {K[i['no']]}" for i in H['t2']['items']))
    if t=='s':
        for x in S['tasks']:
            a=x['ad']; print(f"— {x['letter']} {x['kind']} | {x['lead']} | "+' / '.join(v for v in (a.get('header'),a.get('tag'),a.get('title'),a.get('subtitle')) if v)+' | '+' ;; '.join(a.get('facts') or [])+' | '+' '.join(a.get('body') or [])+' | '+(a.get('footer') or '')); print('SIT',' '.join(x['situation'])); print('LP',' || '.join(x['points'])); print('M',x['model']['label']); print(x['model']['text']); print('N',x['model']['notes'].replace('\n',' / '))
    if t=='p':
        p=lambda n,*e:subprocess.run(['pdftotext',*e,'-f',str(n),'-l',str(n),f'{APP}/telc B2 Modelltest {N}.pdf','-'],capture_output=True,text=True).stdout
        g=lambda s:re.sub(r'(?<=[a-zäöüß])- (?=[a-zäöüß])','',re.sub(r'\s+',' ',s))
        z=p(18,'-layout'); print('T2',g(z[z.find('mögliche Lösungen')+18:]).replace('kcurdsuA rehcildnüM','')); z=p(19,'-layout'); print('T3',g(z[z.find('etwas planen')+12:]).replace('kcurdsuA rehcildnüM','')); z=p(23); print('S23',g(z[z.find('Teil 1 ·'):z.find('Worauf die Pr')]).replace(' Teil ','\nTeil ').replace(' B: ','\nB: ').replace(' A: ','\nA: '))
