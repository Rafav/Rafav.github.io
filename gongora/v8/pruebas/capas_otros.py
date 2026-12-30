"""Réplica: el mismo examen con otro poeta en el lugar de Góngora. ¿Mejora también sumar palabras a caracteres? Uso: capas_otros.py AUTOR"""
import sys
import numpy as np
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.metrics import roc_auc_score as auc
import capas as c, gongora_v8 as g
a = sys.argv[1]; Y = c.A == a; nt = c.nt; p = g.repartir(c.A, Y); r = []; Z = []
for X in (c.n_car_2_4()[:nt], c.n_palabras()[:nt]):
    s = np.zeros(nt)
    for k in range(g.PLIEGUES):
        tr, te = np.where(p != k)[0], np.where(p == k)[0]; W = X[tr]; col = np.asarray((W > 0).sum(0)).ravel() >= 5
        t = TfidfTransformer(sublinear_tf=True); m = g.clasificador().fit(t.fit_transform(W[:, col]), Y[tr]); s[te] = m.decision_function(t.transform(X[te][:, col]))
    r.append(auc(Y, s)); Z.append((s - s[~Y].mean()) / s[~Y].std())
print(f'{a:28s} {Y.sum():4d} sonetos · caracteres {r[0]:.3f} · palabras {r[1]:.3f} · media {auc(Y, Z[0] + Z[1]):.3f}', flush=True)
