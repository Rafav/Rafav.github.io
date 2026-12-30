"""Sonetos seguros de Góngora, ajenos y «probables», con sus versos y la etiqueta satírica → datos_capas.pkl"""
import pickle
from comun import *
seg = [n for n in C if C[n]['sec'] == 'segura']
reg = [{'autor': 'Gongora', 'versos': C[n]['versos'], 'n': n} for n in seg]
reg += [r for r in adso if r['autor'] != 'Gongora' and r['n_versos'] == 14]
rep = g.repetidos(reg); reg = [r for i, r in enumerate(reg) if i not in rep]
for n, i in g.RESCATE.items():
    C.setdefault(n, {'sec': 'probable', 'versos': next(r['versos'] for r in adso if r['id'] == i)})
ev = sorted(n for n in C if C[n]['sec'] == 'probable')
V = [r['versos'] for r in reg] + [C[n]['versos'] for n in ev]
T = [g.normalizar(v) for v in V]; nt = len(reg)
A = np.array([r['autor'] for r in reg]); N = np.array([r.get('n', 0) for r in reg])
q, qn = g.registro(T[:nt], A, T[nt:])
pickle.dump({'V': V, 'T': T, 'A': A, 'N': N, 'nt': nt, 'ev': ev, 'sat': q > g.UMBRAL_SATIRICO}, open('datos_capas.pkl', 'wb'))
print(nt, len(ev), (q > g.UMBRAL_SATIRICO)[A == 'Gongora'].sum(), (q > g.UMBRAL_SATIRICO)[A != 'Gongora'].sum())
