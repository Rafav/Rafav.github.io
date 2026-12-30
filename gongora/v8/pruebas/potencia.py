import os
import pickle,numpy as np,importlib.util
s=importlib.util.spec_from_file_location('g8',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','gongora_v8.py')); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
from sklearn.metrics import roc_auc_score as auc
T,A,N,X,M=pickle.load(open('datos.pkl','rb')); G=A=='Gongora'; nt=len(T)
S=np.mean([np.load(f's_orig_{k}.npy') for k in range(3)],0); s=S[:nt]
mk=np.array([len(set(t.split())&g.MARCAS) for t in T]); ojo=np.array([n in g.SATIRICOS for n in N])
def rv(sg,sa,x,tope): return float(np.clip(g.densidad(sg,x)/max(g.densidad(sa,x),1e-9),1/tope,tope))
def bloque(nom,mg,mx,tope,evs):
    ig,ix=np.where(G&mg)[0],np.where(~G&mx)[0]
    rg=np.array([rv(s[np.setdiff1d(ig,i)],s[ix],s[i],tope) for i in ig])           # dejando fuera el propio soneto
    rx=np.array([rv(s[ig],s[ix[A[ix]!=A[i]]],s[i],tope) for i in ix])              # dejando fuera al autor
    print(f'\n[{nom}] Góngora {len(ig)}, ajenos {len(ix)} de {len(set(A[ix]))} autores, AUC {auc(np.r_[np.ones(len(ig)),np.zeros(len(ix))],np.r_[s[ig],s[ix]]):.3f}')
    for u in (1/3,1/5,1/10): print(f'   RV≤{u:.2f}: ajenos detectados {np.mean(rx<=u):.0%} · Góngora auténtico rechazado {np.mean(rg<=u):.0%} ({(rg<=u).sum()})')
    print(f'   RV entre 1/3 y 3: Góngora {np.mean((rg>1/3)&(rg<3)):.0%}, ajenos {np.mean((rx>1/3)&(rx<3)):.0%}; mín RV posible en ajenos {rx.min():.3f}')
    for t,n in evs:
        i=nt+[k for k,x in enumerate(X) if x[0]==t and x[1]==n][0]; r=g.razon(s[ig],s[ix],S[i],A[ix],tope,B=300)
        print(f'   {t} {n}: {r[0]:.2f} [{r[1]:.2f}–{r[2]:.2f}]  Góngora auténticos con igual o menor {np.mean(s[ig]<=S[i]):.0%}')
ev=[('probC',449),('probC',439),('probC',443)]
bloque('general',np.ones(nt,bool),np.ones(nt,bool),100,ev+[('probC',470)])
bloque('serios',~ojo,mk<2,100,[('probC',470)])
bloque('satíricos a ojo / ≥2 marcas',ojo,mk>=2,20,ev)
bloque('misma regla ≥2 marcas',mk>=2,mk>=2,20,ev)
bloque('misma regla ≥1 marca',mk>=1,mk>=1,20,ev)
bloque('a ojo / ≥1 marca',ojo,mk>=1,20,ev)
q,_=g.registro(T,A); sat=q>g.UMBRAL_SATIRICO
bloque('regla común (registro)',sat,sat,20,ev)
print('\nmarcas 443:',[set(x[3].split())&g.MARCAS for x in X if x[0]=='probC' and x[1]==443])
print('\nSin pareja: puntuación, RV general, RV satírico')
for i,x in enumerate(X):
    if x[0]=='sinpar': print(f'{x[1]:12s}{S[nt+i]:6.2f} {rv(s[G],s[~G],S[nt+i],100):7.2f} {rv(s[G&ojo],s[~G&(mk>=2)],S[nt+i],20):6.2f}  {x[2]}')
