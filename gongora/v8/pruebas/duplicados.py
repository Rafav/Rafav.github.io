import pickle,sys
T,A,N,X,M=pickle.load(open('datos.pkl','rb'))
f=lambda t:{tuple(t.split()[i:i+3]) for i in range(len(t.split())-2)}
R=[f(t) for t in T]
for x in X:
    if x[0]=='segA': continue
    q=f(x[3]); b=max(range(len(R)),key=lambda i:len(R[i]&q)); o=len(R[b]&q)/len(q)
    if o>.15: print(x[:3],'≈',A[b],N[b],round(o,2))
