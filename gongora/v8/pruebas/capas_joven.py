"""¿Puede ser el 470 del Góngora joven (1582-1585)? Uso: capas_joven.py MODO REPARTO, y al final capas_joven.py resumen
MODO: sin_joven (Góngora entrena sin los de 1582-1585), sin_maduro (control: sin los de 1609-1612), solo_joven (solo con los de 1582-1585)"""
import os, pickle, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '..'))
import gongora_v8 as g
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import roc_auc_score as auc
D = pickle.load(open('datos_capas.pkl', 'rb')); T, A, N, nt, ev = D['T'], D['A'], D['N'], D['nt'], list(D['ev']); G = A == 'Gongora'
C = g.leer_carreira(os.path.join(os.environ['GONGORA_DATOS'], 'gongora_obra-poetica.txt'))
F = np.array([int(C[n]['fecha']) if n else 0 for n in N])
JOVEN, MADURO = (F >= 1582) & (F <= 1585), (F >= 1609) & (F <= 1612)

if sys.argv[1] != 'resumen':
    modo, r = sys.argv[1], int(sys.argv[2])
    fuera = {'sin_joven': JOVEN, 'sin_maduro': MADURO, 'solo_joven': G & ~JOVEN}[modo]      # nunca entrenan
    p = g.repartir(A, G, g.SEMILLA + r); Z = []
    if modo == 'solo_joven': p[JOVEN] = np.random.RandomState(r).permutation(JOVEN.sum()) % g.PLIEGUES
    for fam in g.FAMILIAS:
        s, n = np.zeros(len(T)), np.zeros(len(T))
        for k in range(g.PLIEGUES):
            tr = np.where((p != k) & ~fuera)[0]; te = np.r_[np.where((p == k) | fuera)[0], np.arange(nt, len(T))]
            v = g.vectorizador(fam); m = g.clasificador().fit(v.fit_transform([T[i] for i in tr]), G[tr])
            s[te] += m.decision_function(v.transform([T[i] for i in te])); n[te] += 1
        s /= n; Z.append((s - s[:nt][~G].mean()) / s[:nt][~G].std())
    np.save(f'joven_{modo}_{r}.npy', (Z[0] + Z[1]) / 2); sys.exit()

S = {'todo': sum((v - v[:nt][~G].mean()) / v[:nt][~G].std() for v in (np.load('cap_n_car_2_4.npy'), np.load('cap_n_palabras.npy'))) / 2}
for modo in ('sin_joven', 'sin_maduro', 'solo_joven'): S[modo] = np.mean([np.load(f'joven_{modo}_{r}.npy') for r in range(3)], 0)
rng = np.random.RandomState(7)
def ic(gr, s):
    a, b = s[:nt][gr], s[:nt][~G]; au = sorted(set(A[~G])); por = [b[A[~G] == x] for x in au]; y = lambda u, w: auc(np.r_[np.ones(len(u)), np.zeros(len(w))], np.r_[u, w])
    q = [y(rng.choice(a, len(a)), np.concatenate([por[i] for i in rng.randint(0, len(au), len(au))])) for _ in range(500)]
    return f'{y(a, b):.3f} [{np.percentile(q, 2.5):.2f}-{np.percentile(q, 97.5):.2f}]'
print('jóvenes', JOVEN.sum(), 'maduros', MADURO.sum(), 'resto', (G & ~JOVEN & ~MADURO).sum())
for m, s in S.items():
    print(f'\n== {m}')
    for nom, gr in (('1582-1585', JOVEN), ('1609-1612', MADURO), ('resto', G & ~JOVEN & ~MADURO)):
        x = s[:nt][gr]; L = []
        for n in (470, 449, 439, 443):
            v = s[nt + ev.index(n)]; t = g.razon(x, s[:nt][~G], v, A[~G], 100, B=400); L.append(f'{n}: iguales o menos {np.sum(x <= v)}/{len(x)}, RV {t[0]:.2f} [{t[1]:.2f}-{t[2]:.2f}]')
        rv = [g.razon(np.delete(x, i), s[:nt][~G], x[i], A[~G], 100, B=1)[0] for i in range(len(x))]
        print(f'{nom}: AUC {ic(gr, s)} · mediana {np.median(x):.2f} · mínimo {x.min():.2f} · RV<=1/10: {np.mean(np.array(rv) <= .1):.0%} | ' + ' | '.join(L))
    print('puntuación:', {n: round(float(s[nt + ev.index(n)]), 2) for n in (470, 449, 439, 443)}, '· ajenos que llegan al 470:', f'{np.mean(s[:nt][~G] >= s[nt + ev.index(470)]):.1%}')
i = np.where(JOVEN)[0]; s = S['todo'][:nt]; print('\njóvenes más bajos (método general):', [(int(N[j]), int(F[j]), round(float(s[j]), 2)) for j in i[np.argsort(s[i])][:6]])
gi = np.where(G)[0]; print('correlación puntuación-año:', round(float(np.corrcoef(np.argsort(np.argsort(s[gi])), np.argsort(np.argsort(F[gi])))[0, 1]), 2))
