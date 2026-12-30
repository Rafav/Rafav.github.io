from comun import *
seg=[n for n in par if C[n]['sec']=='segura']
print('ADSO Góngora',len(GA),'emparejados',len(par),'seguros',len(seg),'probables',sorted(n for n in par if n not in seg),'satíricos',len(set(seg)&g.SATIRICOS))
cnt=collections.Counter(); ig=0;sim=[]
for n in seg:
    a=g.normalizar(C[n]['versos']);b=g.normalizar(par[n]['versos'])
    ig+=a==b; sm=difflib.SequenceMatcher(None,a.split(),b.split(),autojunk=False); sim.append(sm.ratio())
    for o in sm.get_opcodes():
        if o[0]!='equal': cnt[(' '.join(a.split()[o[1]:o[2]]),' '.join(b.split()[o[3]:o[4]]))]+=1
print('idénticos',ig,'similitud media palabras',np.mean(sim)); print(cnt.most_common(45))
print('sin pareja');[print(x) for x in sin]
for n in (449,439):
    if n in par:
        print(n,par[n]['id']); [print('  ',x,'|',y) for x,y in zip(C[n]['versos'],par[n]['versos']) if g.palabras(x)!=g.palabras(y)]
