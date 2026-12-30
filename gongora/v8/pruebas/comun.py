import os
import sys, importlib.util, collections, difflib, numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','gongora_v8.py')
sp=importlib.util.spec_from_file_location('g8',R); g=importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
D=os.environ['GONGORA_DATOS'].rstrip('/')+'/'
C=g.leer_carreira(D+'gongora_obra-poetica.txt'); adso=g.leer_adso(D+'corpus/adso')
GA=[r for r in adso if r['autor']=='Gongora']
tri={n:g.trigramas(c['versos']) for n,c in C.items()}
par={}; sin=[]
for r in GA:
    t=g.trigramas(r['versos']); n=max(tri,key=lambda k:len(tri[k]&t)); f=len(tri[n]&t)/max(1,len(t))
    if f>.35 and n not in par: par[n]=r
    else: sin.append((r['id'],r['n_versos'],n,round(f,2),r['versos'][0]))
