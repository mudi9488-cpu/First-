"""Prüfzeitpunkt je Einstellung, auf n Teile verteilt (für parallele bilder.js-Aufrufe): zeiten.py <projekt> <n> [anteil]. Meldet zu kurze Einstellungen."""
import re,sys,json
P=sys.argv[1];n=int(sys.argv[2]);f=float(sys.argv[3]) if len(sys.argv)>3 else .6
s=open(P+'/assets/szene.js').read();v=json.loads(re.match(r'window\.TL=(.*);',open(P+'/assets/timeline.js').read()).group(1));V=v['v']
def at(r):
    if r.endswith('>'):return V[r[:-1]]['e']
    if '#' in r:k,i=r.split('#');return V[k]['s']+V[k]['w'][int(i)][1]
    k,_,w=r.partition('.');q=V[k];return q['s']+(next(x[1] for x in q['w'] if w.lower() in x[0].lower()) if w else 0)
S=re.findall(r"\[('?[^',]*'?), ([-.\d]+), '(\w+)'\]",re.search(r"const SH = \[(.*?)\]\.map",s,re.S).group(1))
T=[(0 if r=='0' else at(r.strip("'"))+float(d),n_) for r,d,n_ in S];E=[t for t,_ in T[1:]]+[v['dur']]
for (t,m),e in zip(T,E):
    if e-t<.35: print('KURZ',m,round(t,2),round(e-t,2),file=sys.stderr)
Z=[f'{t+(e-t)*f:.2f}' for (t,_),e in zip(T,E)];k=-(-len(Z)//n)
for i in range(n):print(','.join(Z[i*k:(i+1)*k]))
