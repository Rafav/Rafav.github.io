"""Duelos: Góngora contra un solo poeta, con n-gramas y con Fourier.
«duelo»: modelo entrenado solo con los dos poetas (10 pliegues por sonetos, 3 repartos; el rival está visto).
«general»: el modelo de capas.py, entrenado contra todos, que no ha visto al rival (lee cap_*.npy).
Uso: capas_duelos.py AUTOR   (con EDICION=carr o adso: control con los sonetos de Góngora que están en las dos ediciones)"""
import sys
AUTOR = sys.argv.pop(1)
import numpy as np, scipy.sparse as sp
import capas as c, gongora_v8 as g
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score as auc
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

A, nt, ev = c.A, c.nt, list(c.D['ev'])
i = np.where((A[:nt] == 'Gongora') | (A[:nt] == AUTOR))[0]
if c.EDICION: i = i[(A[i] == AUTOR) | np.isin(i, c.usa_g)]
y = A[i] == 'Gongora'
rng = np.random.RandomState(7)
muestras = [np.r_[rng.choice(np.where(y)[0], y.sum()), rng.choice(np.where(~y)[0], (~y).sum())] for _ in range(1000)]


def ic(f): return '[{:.3f}, {:.3f}]'.format(*np.percentile([f(j) for j in muestras], [2.5, 97.5]))
def area(s): return f'{auc(y, s):.3f} {ic(lambda j: auc(y[j], s[j]))}'
def mejora(a, b): return f'{auc(y, a) - auc(y, b):+.3f} {ic(lambda j: auc(y[j], a[j]) - auc(y[j], b[j]))}'


def puntuar(X):
    """Puntuación fuera de muestra de los dos poetas y media de los modelos para los «probables»."""
    s, d = np.zeros(len(i)), np.zeros(X.shape[0] - nt); Xi, Xe = X[i], X[nt:]
    for r in range(3):
        for tr, te in StratifiedKFold(10, shuffle=True, random_state=r).split(i, y):
            if sp.issparse(X):
                col = np.asarray((Xi[tr] > 0).sum(0)).ravel() >= 5
                t = TfidfTransformer(sublinear_tf=True); a = t.fit_transform(Xi[tr][:, col]); f = lambda Z: t.transform(Z[:, col]); m = g.clasificador()
            else:
                t = StandardScaler().fit(Xi[tr]); a = t.transform(Xi[tr]); f = t.transform
                m = LogisticRegression(C=.01, class_weight='balanced', max_iter=3000)
            m.fit(a, y[tr]); s[te] += m.decision_function(f(Xi[te])) / 3; d += m.decision_function(f(Xe)) / 30
    k, e = s[~y].mean(), s[~y].std()                                     # en desviaciones típicas del rival
    return (s - k) / e, (d - k) / e


if c.EDICION:
    a, b, f = (puntuar(X)[0] for X in (c.n_car_2_4(), c.n_palabras(), c.x_fonico_ritmo()))
    print(f'{AUTOR} | {y.sum()} de Góngora, texto {c.EDICION} | caracteres {auc(y, a):.3f} | palabras {auc(y, b):.3f} | n-gramas {area((a + b) / 2)} | sonidos {area(f)}', flush=True)
    sys.exit()

P, Q = {}, {}
for nombre, capa in (('caracteres', 'n_car_2_4'), ('palabras', 'n_palabras'), ('sonidos', 'x_fonico_ritmo'), ('acentos', 'f_acento_fase')):
    P[nombre] = puntuar(getattr(c, capa)())
    v = np.load(f'cap_{capa}.npy')[:nt]; o = A[:nt] != 'Gongora'; Q[nombre] = ((v - v[o].mean()) / v[o].std())[i]
for nombre, partes in (('n-gramas', ('caracteres', 'palabras')), ('Fourier', ('sonidos', 'acentos'))):
    P[nombre] = tuple(sum(P[p][k] for p in partes) / 2 for k in (0, 1)); Q[nombre] = sum(Q[p] for p in partes) / 2
P['n-gramas+Fourier'] = tuple((2 * P['n-gramas'][k] + P['Fourier'][k]) / 3 for k in (0, 1)); Q['n-gramas+Fourier'] = (2 * Q['n-gramas'] + Q['Fourier']) / 3
for n in P:
    s, d = P[n]
    print(f'{AUTOR} {(~y).sum()} | {n} | duelo {area(s)} | general {auc(y, Q[n]):.3f} | duelo-general {mejora(s, Q[n])} | ' +
          ' '.join(f'{z}: {np.mean(s[y] <= d[ev.index(z)]):.0%}/{np.mean(s[~y] >= d[ev.index(z)]):.0%}' for z in (449, 439, 443, 470)))
print(f"{AUTOR} | sumar Fourier a los n-gramas: {mejora(P['n-gramas+Fourier'][0], P['n-gramas'][0])}", flush=True)
