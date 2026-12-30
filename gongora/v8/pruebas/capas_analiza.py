"""Resume las capas: AUC con intervalo, lo que añade cada una a los n-gramas de caracteres y RV de los dudosos."""
import json, os, pickle, sys
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score as auc
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import gongora_v8 as g
D = pickle.load(open('datos_capas.pkl', 'rb')); A, nt, ev, sat = D['A'], D['nt'], D['ev'], D['sat']; G = A == 'Gongora'
CAPAS = 'n_car_2_4 n_car_3_5 n_palabras n_gram_orden n_enmascarado n_gramaticales n_vocales n_rima n_acentos c_raras ' \
        'f_acento_amp f_acento_fase f_acento_2d f_fonico_fase f_fonico_cruzado f_letras f_entre_versos f_todo'.split()
S = {c: np.load(f'cap_{c}.npy') for c in CAPAS}
Zs = {c: (s - s[:nt].mean()) / s[:nt].std() for c, s in S.items()}


def combinar(capas):
    """Suma ponderada de capas; los pesos se aprenden sin el pliegue que se puntúa (autores enteros fuera)."""
    X = np.column_stack([Zs[c] for c in capas]); out = np.zeros((3, len(X)))
    for r in range(3):
        p = g.repartir(A, G, 100 + r)
        for k in range(g.PLIEGUES):
            tr = np.where(p != k)[0]; te = np.where(p == k)[0]
            m = LogisticRegression(C=1, class_weight='balanced').fit(X[tr], G[tr])
            out[r, te] = m.decision_function(X[te]); out[r, nt:] += m.decision_function(X[nt:]) / g.PLIEGUES
    return out.mean(0)


rng = np.random.RandomState(7); gi = np.where(G)[0]; au = sorted(set(A[~G])); por = [np.where(A == a)[0] for a in au]
B = [np.r_[rng.choice(gi, len(gi)), np.concatenate([por[i] for i in rng.randint(0, len(au), len(au))])] for _ in range(1000)]
IC = lambda x: tuple(np.round(np.percentile(x, [2.5, 97.5]), 3))
def boot(s): return np.array([auc(G[b], s[b]) for b in B])
def boot_s(s): return np.array([auc(G[b], s[b]) for b in (b[sat[b]] for b in B)])


base = S['n_car_2_4'][:nt]; b0, bs0 = boot(base), boot_s(base); res = {}
print(f"{'capa':18s} AUC general            entre satíricos        lo que añade a los caracteres")
for c in CAPAS:
    s = S[c][:nt]; a, b = boot(s), boot_s(s); r = {'auc': (auc(G, s), *IC(a)), 'auc_sat': (auc(G[sat], s[sat]), *IC(b))}
    if c != 'n_car_2_4':
        f = combinar(['n_car_2_4', c])[:nt]; r['suma'] = (auc(G, f) - auc(G, base), *IC(boot(f) - b0)); r['suma_sat'] = (auc(G[sat], f[sat]) - auc(G[sat], base[sat]), *IC(boot_s(f) - bs0))
    res[c] = r; q = r.get('suma', (0, 0, 0)); qs = r.get('suma_sat', (0, 0, 0))
    print(f"{c:18s} {r['auc'][0]:.3f} [{r['auc'][1]:.2f}-{r['auc'][2]:.2f}]   {r['auc_sat'][0]:.3f} [{r['auc_sat'][1]:.2f}-{r['auc_sat'][2]:.2f}]   {q[0]:+.4f} [{q[1]:+.4f},{q[2]:+.4f}]  sat {qs[0]:+.3f} [{qs[1]:+.3f},{qs[2]:+.3f}]", flush=True)
for nom, cs in {'todos los n-gramas': [c for c in CAPAS if c[0] == 'n'], 'caracteres + 6 de Fourier': ['n_car_2_4'] + [c for c in CAPAS if c[0] == 'f' and c not in ('f_todo', 'f_acento_amp')],
                'solo Fourier (6)': [c for c in CAPAS if c[0] == 'f' and c not in ('f_todo', 'f_acento_amp')], 'todo': [c for c in CAPAS if c != 'f_todo']}.items():
    f = combinar(cs); S[nom] = f; f = f[:nt]; a = boot(f)
    res[nom] = {'auc': (auc(G, f), *IC(a)), 'auc_sat': (auc(G[sat], f[sat]), *IC(boot_s(f))), 'suma': (auc(G, f) - auc(G, base), *IC(a - b0)), 'suma_sat': (auc(G[sat], f[sat]) - auc(G[sat], base[sat]), *IC(boot_s(f) - bs0))}
    r = res[nom]; print(f"{nom:26s} {r['auc'][0]:.3f} {r['auc'][1:]}  sat {r['auc_sat'][0]:.3f} {r['auc_sat'][1:]}  añade {r['suma'][0]:+.4f} {r['suma'][1:]}  sat {r['suma_sat'][0]:+.3f} {r['suma_sat'][1:]}", flush=True)
gs, xs = G & sat, ~G & sat
print('\nRV entre satíricos (tope 20) y general (tope 100)')
for c in ['n_car_2_4', 'n_car_2_4_sat', 'n_gramaticales', 'n_gramaticales_sat', 'n_enmascarado', 'n_enmascarado_sat', 'n_gram_orden', 'n_acentos', 'f_acento_fase', 'f_todo', 'solo Fourier (6)', 'n_rima', 'c_raras', 'todo']:
    s = S[c] if c in S else np.load(f'cap_{c}.npy'); L = []
    if c == 'c_raras': s = s + 1e-3 * np.random.RandomState(0).randn(len(s))
    for n in (449, 439, 443, 470):
        x = s[nt + ev.index(n)]; t = g.razon(s[:nt][gs], s[:nt][xs], x, A[xs], 20, B=500); q = g.razon(s[:nt][G], s[:nt][~G], x, A[~G], 100, B=300)
        res.setdefault(c, {})[n] = {'sat': [float(v) for v in t], 'gen': [float(v) for v in q]}
        L.append(f'{n}: {t[0]:.2f} [{t[1]:.2f}-{t[2]:.2f}] g {q[0]:.2f}')
    print(f'{c:20s}', ' | '.join(L), flush=True)
v = lambda r: float(np.clip(r, 0, 1e9))
json.dump(res, open('capas.json', 'w'), default=float, indent=1)
