import os
import sys,pickle,time
import importlib.util, numpy as np, scipy.sparse as sp
from sklearn.feature_extraction.text import TfidfTransformer
s=importlib.util.spec_from_file_location('g8',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','gongora_v8.py')); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
T,A,N,X,M=pickle.load(open('datos.pkl','rb')); modelo,k0=sys.argv[1],int(sys.argv[2])
G=A=='Gongora'; nt=len(T); p=g.repartir(A,G,g.SEMILLA+k0)
fA={x[1]:nt+i for i,x in enumerate(X) if x[0]=='segA'}   # fila ADSO de cada seguro
en78=np.array([n in fA for n in N])
base=np.arange(nt)
if modelo!='orig': usa=~G|en78
else: usa=np.ones(nt,bool)
fila=base.copy()
if modelo=='adso':
    for i in np.where(en78)[0]: fila[i]=fA[N[i]]
# pliegue de cada extra: los seguros en ADSO, el de su gemelo; el resto, media de los 10
gem={N[i]:p[i] for i in np.where(G)[0]}
S=np.zeros(nt+len(X)); t=time.time()
for k in range(10):
    tr=np.where(usa&(p!=k))[0]; Xt=M[fila[tr]]
    cols=np.where(np.asarray((Xt>0).sum(0)).ravel()>=5)[0]
    tf=TfidfTransformer(sublinear_tf=True); m=g.clasificador().fit(tf.fit_transform(Xt[:,cols]),G[tr])
    d=m.decision_function(tf.transform(M[:,cols]))
    q=np.where(p==k)[0]; S[q]=d[q]
    for i,x in enumerate(X):
        if x[0]=='segA': 
            if gem[x[1]]==k: S[nt+i]=d[nt+i]
        else: S[nt+i]+=d[nt+i]/10
np.save(f's_{modelo}_{k0}.npy',S); print(modelo,k0,round(time.time()-t))
