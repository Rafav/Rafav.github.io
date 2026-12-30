import pickle,numpy as np
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from collections import Counter
T,A,N,X,M=pickle.load(open('datos.pkl','rb')); nt=len(T)
c=Counter(A); ok=np.array([c[a]>=25 for a in A]); M1=M[:nt][ok]; y=A[ok]
def fit(tr): 
    cols=np.where(np.asarray((M1[tr]>0).sum(0)).ravel()>=5)[0]; tf=TfidfTransformer(sublinear_tf=True)
    m=LinearSVC(C=1,class_weight='balanced').fit(tf.fit_transform(M1[tr][:,cols]),y[tr]); return lambda Z:(m.decision_function(tf.transform(Z[:,cols])),m.classes_)
p=np.random.RandomState(7).permutation(len(y))%5; r=np.zeros(len(y),int)
for k in range(5):
    d,cl=fit(np.where(p!=k)[0])(M1[p==k]); o=np.argsort(-d,1); r[p==k]=[list(cl[q]).index(z)+1 for q,z in zip(o,y[p==k])]
print('autores',len(set(y)),'acierto',np.mean(r==1).round(2),'entre los 5 primeros',np.mean(r<=5).round(2))
for a in ('Gongora','LuisMartinDeLaPlaza','PedroEspinosa'): 
    if (y==a).any(): print(a,(y==a).sum(),'acierto',np.mean(r[y==a]==1).round(2),'top5',np.mean(r[y==a]<=5).round(2))
f=fit(np.arange(len(y)))
for i,x in enumerate(X):
    if x[0]=='probC' and x[1] in (443,470,449,439):
        d,cl=f(M[nt+i]); o=np.argsort(-d[0]); print(x[1],[(cl[j],round(d[0][j],2)) for j in o[:6]],'Góngora puesto',list(cl[o]).index('Gongora')+1)
print({a:c[a] for a in ('LuisMartinDeLaPlaza','PedroEspinosa','JuanDeTassisYPeralta')})
