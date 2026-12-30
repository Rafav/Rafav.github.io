"""Caracteres, palabras y su media: AUC, potencia y RV de los «probables». Y en qué se nota la señal sonora de Góngora."""
import os, pickle, sys
import numpy as np
from sklearn.metrics import roc_auc_score as auc
import capas as c, gongora_v8 as g
D = c.D; A, nt, ev, sat, G = c.A, c.nt, D['ev'], D['sat'], c.G; gs, xs = G & sat, ~G & sat
L = {k: np.load(f'cap_{k}.npy') for k in ('n_car_2_4', 'n_palabras', 'x_fonico_ritmo')}
z = lambda s: (s - s[:nt][~G].mean()) / s[:nt][~G].std()
L['media'] = z(L['n_car_2_4']) + z(L['n_palabras'])
def rv(s, x, m, tope):
    h, d = s[:nt][G & m], s[:nt][~G & m]; return np.clip(g.densidad(h, x) / max(g.densidad(d, x), 1e-9), 1 / tope, tope)
for k, s in L.items():
    print(f'\n{k}: AUC {auc(G, s[:nt]):.3f} · satíricos {auc(G[sat], s[:nt][sat]):.3f}')
    for nom, m, tope in (('general', np.ones(nt, bool), 100), ('satíricos', sat, 20)):
        i = np.where(m)[0]; r = np.array([rv(s, s[j], m, tope) for j in i]); gg = G[i]
        print(f'  {nom:9s} RV≤1/10: ajenos {np.mean(r[~gg] <= .1):.0%}, Góngora {np.mean(r[gg] <= .1):.1%} ({(r[gg] <= .1).sum()}) · RV≥10: Góngora {np.mean(r[gg] >= 10):.0%}, ajenos {np.mean(r[~gg] >= 10):.1%} · entre 1/3 y 3: Góngora {np.mean((r[gg] > 1/3) & (r[gg] < 3)):.0%}, ajenos {np.mean((r[~gg] > 1/3) & (r[~gg] < 3)):.0%}')
for n in ev:
    f = []
    for k in ('n_car_2_4', 'n_palabras', 'media'):
        s = L[k]; x = s[nt + ev.index(n)]
        a = g.razon(s[:nt][G], s[:nt][~G], x, A[~G], 100, B=200); b = g.razon(s[:nt][gs], s[:nt][xs], x, A[xs], 20, B=400)
        f.append(f'{a[0]:6.2f} [{a[1]:.2f}-{a[2]:.2f}] / {b[0]:5.2f} [{b[1]:.2f}-{b[2]:.2f}]')
    print(n, ' | '.join(f), D['V'][nt + ev.index(n)][0][:32])
R = c.rejilla()[:nt].mean(1); w = np.array([np.mean([len(v) for v in s]) for s in c.W[:nt]])
print('\npalabras por verso: Góngora', w[G].mean().round(2), '· media de los demás autores', np.mean([w[A == a].mean() for a in set(A[~G])]).round(2), '· AUC', round(auc(G, -w), 3))
for j, nom in ((5, 'empieza palabra'), (6, 'sílaba trabada'), (0, 'a'), (1, 'e'), (2, 'i'), (3, 'o'), (4, 'u')):
    m = np.array([R[A == a, :, j].mean(0) for a in sorted(set(A[~G]))]); d = R[G, :, j].mean(0) - m.mean(0)
    print(f'{nom:16s} Góngora − media (en puntos, sílabas 1-11):', ' '.join(f'{100*v:+.0f}' for v in d), '| en desviaciones entre autores:', ' '.join(f'{v:+.1f}' for v in d / m.std(0)))
au = [a for a in sorted(set(A)) if (A == a).sum() >= 100]; X = {'fónico': c.x_fonico_ritmo()[:nt], 'acentos': c.f_acento_fase()[:nt]}
from sklearn.model_selection import cross_val_predict, StratifiedKFold; from sklearn.pipeline import make_pipeline; from sklearn.preprocessing import StandardScaler; from sklearn.linear_model import LogisticRegression
print('\nUn autor contra el resto (los demás autores sí se han visto):')
for k, M in X.items():
    o = {a: auc(A == a, cross_val_predict(make_pipeline(StandardScaler(), LogisticRegression(C=.01, class_weight='balanced', max_iter=2000)), M, A == a, cv=StratifiedKFold(5, shuffle=True, random_state=7), method='decision_function')) for a in au}
    print(k, 'media', round(np.mean(list(o.values())), 3), ' '.join(f'{a[:14]} {v:.2f}' for a, v in sorted(o.items(), key=lambda x: -x[1])))
