import os
import sys,pickle,numpy as np
from sklearn.metrics import roc_auc_score as auc
import importlib.util
s=importlib.util.spec_from_file_location('g8',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','gongora_v8.py')); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
T,A,N,X,M=pickle.load(open('datos.pkl','rb')); G=A=='Gongora'; nt=len(T)
fA={x[1]:nt+i for i,x in enumerate(X) if x[0]=='segA'}; c=np.array([i for i in np.where(G)[0] if N[i] in fA]); a=np.array([fA[N[i]] for i in c])
xs=~G&(np.array([len(set(t.split())&g.MARCAS) for t in T])>=2); sat=np.array([N[i] in g.SATIRICOS for i in c]); 
U=lambda p,q:auc(np.r_[np.ones(len(p)),np.zeros(len(q))],np.r_[p,q]); rng=np.random.RandomState(1)
for m in ('orig','carr','adso'):
    S=np.mean([np.load(f's_{m}_{k}.npy') for k in range(3)],0); o=S[:nt][~G]; aj=A[~G]; au=sorted(set(aj)); por={z:o[aj==z] for z in au}
    B=[]
    for _ in range(500):
        j=rng.randint(0,len(c),len(c)); oo=np.concatenate([por[au[z]] for z in rng.randint(0,len(au),len(au))]); B.append((U(S[c[j]],oo),U(S[a[j]],oo)))
    B=np.array(B); d=S[a]-S[c]
    print(f'\n{m}: AUC78 texto Carreira {U(S[c],o):.3f} {np.percentile(B[:,0],[2.5,97.5]).round(3)} | texto ADSO {U(S[a],o):.3f} {np.percentile(B[:,1],[2.5,97.5]).round(3)} | dif {np.percentile(B[:,1]-B[:,0],[2.5,97.5]).round(3)}')
    print(f'   puntuación: media Carr {S[c].mean():.2f} ADSO {S[a].mean():.2f} dif {d.mean():.2f}±{d.std()/len(d)**.5:.2f}; ajenos {o.mean():.2f} sd {o.std():.2f}; satíricos n={sat.sum()} Carr {U(S[c][sat],S[:nt][xs]):.3f} ADSO {U(S[a][sat],S[:nt][xs]):.3f}')
    for i,x in enumerate(X):
        if x[1] in(449,439): print('  ',x[0],x[1],round(S[nt+i],2),'percentil Góngora78',round(np.mean((S[c] if x[0]=='probC' else S[a])<=S[nt+i]),2),'ajenos≥',round(np.mean(o>=S[nt+i]),2))
