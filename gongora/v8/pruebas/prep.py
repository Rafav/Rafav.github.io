import sys,pickle
from comun import *
from sklearn.feature_extraction.text import CountVectorizer
seg=[n for n in C if C[n]['sec']=='segura']
reg=[{'autor':'Gongora','versos':C[n]['versos'],'n':n} for n in seg]
reg+=[r for r in adso if r['autor']!='Gongora' and r['n_versos']==14]
rep=g.repetidos(reg); reg=[r for i,r in enumerate(reg) if i not in rep]
T=[g.normalizar(r['versos']) for r in reg]; A=np.array([r['autor'] for r in reg]); N=np.array([r.get('n',0) for r in reg])
# textos extra: (tipo, n/id, incipit, texto)
X=[('segA',n,par[n]['versos'][0],g.normalizar(par[n]['versos'])) for n in par if n in set(N[N>0])]
X+=[('probC',n,C[n]['versos'][0],g.normalizar(C[n]['versos'])) for n in C if C[n]['sec']=='probable']
X+=[('probA',n,par[n]['versos'][0],g.normalizar(par[n]['versos'])) for n in par if C[n]['sec']=='probable']
ids={x[0] for x in sin}
X+=[('sinpar',r['id'],r['versos'][0],g.normalizar(r['versos'])) for r in GA if r['id'] in ids and r['id']!='Gongora_32']
cv=CountVectorizer(analyzer='char_wb',ngram_range=(2,4)); M=cv.fit_transform(T+[x[3] for x in X]).tocsr()
pickle.dump((T,A,N,X,M),open('datos.pkl','wb')); print(len(T),len(X),M.shape)
