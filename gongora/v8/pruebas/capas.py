"""Compara familias de rasgos (n-gramas y Fourier) con el mismo examen: autores no vistos, 3 repartos de 10 pliegues.
Las capas se fijaron antes de ver ningún resultado. Uso: capas.py CAPA [sat]   (sat = entrena solo con sátiras)
Salida: cap_CAPA.npy, puntuación fuera de muestra de los sonetos y media de los modelos para los «probables»."""
import collections, os, pickle, re, sys
import numpy as np, scipy.sparse as sp
from sklearn.feature_extraction.text import CountVectorizer, TfidfTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import gongora_v8 as g
from gongora_ritmo import CLASES

D = pickle.load(open('datos_capas.pkl', 'rb'))
VV, T, A, nt = D['V'], D['T'], D['A'], D['nt']
G = A == 'Gongora'
EDICION = os.environ.get('EDICION')                          # control: solo los sonetos de Góngora que están en Carreira y en ADSO
if EDICION:
    E2 = pickle.load(open('edicion.pkl', 'rb')); usa_g = [i for i in np.where(G)[0] if i in E2]
    if EDICION == 'adso':
        VV = [E2[i][0] if i in E2 else v for i, v in enumerate(VV)]; T = [g.normalizar(v) if i in E2 else T[i] for i, v in enumerate(VV)]
FUN = {g.sin_tildes(w) for s in CLASES.values() for w in s.split()}
W = [[g.normalizar([v]).split() for v in s] for s in VV]


# ───────────── señales por sílaba ─────────────
def nucleos(ws):
    """Núcleos silábicos del verso con sinalefa: [(vocal, empieza palabra, sílaba trabada)]. Aproximado."""
    out, fin_vocal = [], False
    for w in ws:
        x = re.sub(r'qu|gu(?=[ei])', 'k', w).replace('h', '')
        x = 'i' if x == 'y' else re.sub(r'y$', 'i', x)
        prim = True
        for m in re.finditer(r'[aeiou]+', x):
            for k, p in enumerate(re.findall(r'[iu]*[aeo][iu]*|[iu]+', m.group())):
                v = next(c for c in 'aoeiu' if c in p)
                sig = x[m.end():]
                trab = bool(re.match(r'[^aeiou](?:[^aeioulr]|$)', sig))
                if prim and k == 0 and m.start() == 0 and fin_vocal and out:
                    a = out[-1]; out[-1] = (min(a[0], v, key='aoeiu'.index), 1, trab)
                else:
                    out.append((v, int(prim), trab))
                prim = False
        fin_vocal = bool(x) and x[-1] in 'aeiou'
    return out


NU = [[nucleos(w) for w in s] for s in W]


def rejilla():
    """Tensor soneto × 14 versos × 11 sílabas × señal: a, e, i, o, u, inicio de palabra, sílaba trabada."""
    R = np.zeros((len(VV), 14, 11, 7))
    for i, s in enumerate(NU):
        for j, v in enumerate(s[:14]):
            for k, (c, ini, tr) in enumerate(v[:11]):
                R[i, j, k, 'aeiou'.index(c)] = 1; R[i, j, k, 5] = ini; R[i, j, k, 6] = tr
    return R


def acentos():
    E = {}
    for i in range(3):
        E.update(pickle.load(open(f'esc_{i}.pkl', 'rb')))
    if EDICION == 'adso': E.update({i: v[1] for i, v in E2.items()})
    return [E[i] for i in range(len(VV))]


def matriz_acentos():
    M = np.zeros((len(VV), 14, 11))
    for i, s in enumerate(acentos()):
        for j, p in enumerate(s[:14]):
            if len(p) == 11:
                M[i, j] = [int(c) for c in p]
    return M


def ri(Z):
    Z = Z.reshape(len(Z), -1); return np.hstack([Z.real, Z.imag])


# ───────────── capas de Fourier ─────────────
def f_acento_amp():   return np.abs(np.fft.rfft(matriz_acentos(), axis=2)).mean(1)
def f_acento_fase():  return ri(np.fft.rfft(matriz_acentos(), axis=2).mean(1))
def f_acento_2d():    return ri(np.fft.rfft2(matriz_acentos(), axes=(1, 2)))
def f_fonico_fase():  return ri(np.fft.rfft(rejilla(), axis=2).mean(1))


def f_fonico_cruzado():
    """Potencia de cada señal y espectros cruzados con el acento: qué suena donde cae el golpe, dé igual en qué sílaba."""
    F = np.fft.rfft(rejilla(), axis=2); S = np.fft.rfft(matriz_acentos(), axis=2)
    return np.hstack([(np.abs(F) ** 2).mean(1).reshape(len(F), -1), ri((F * S.conj()[..., None]).mean(1))])


def f_letras():
    """El soneto como serie continua de letras: espectro de potencia de 16 letras en 10 bandas de periodo."""
    L, out = 'aeiousnrldtcmpbg', []
    lim = 1 / np.geomspace(2, 90, 11)[::-1]
    for t in T:
        x = t.replace(' ', ''); X = np.array([[c == l for c in x] for l in L], float)
        X -= X.mean(1, keepdims=True)
        P = np.abs(np.fft.rfft(X, 512, axis=1)) ** 2 / len(x); f = np.fft.rfftfreq(512)
        out.append(np.log(np.stack([P[:, (f >= a) & (f <= b)].mean(1) for a, b in zip(lim, lim[1:])], 1) + 1e-3).ravel())
    return np.array(out)


def f_entre_versos():
    """Fourier de la sucesión de versos: letras, palabras, gramaticales, acentos y longitud media de palabra."""
    M = matriz_acentos().sum(2)
    S = np.array([[[sum(map(len, w)), len(w), sum(x in FUN for x in w), M[i, j], np.mean([len(x) for x in w] or [0])]
                   for j, w in enumerate(s[:14])] for i, s in enumerate(W)], float)
    return ri(np.fft.rfft(S, axis=1))


# Controles, decididos después de ver las capas: ¿es ritmo o simple frecuencia?
def x_fonico_frec():  return rejilla().mean((1, 2))                                          # cuánto de cada señal, sin posición
def x_fonico_ritmo(): return ri(np.fft.rfft(rejilla(), axis=2).mean(1)[:, 1:])                # Fourier con fase sin el componente cero
def x_vocales_ritmo(): return ri(np.fft.rfft(rejilla()[..., :5], axis=2).mean(1)[:, 1:])
def x_palabra_ritmo(): return ri(np.fft.rfft(rejilla()[..., 5:6], axis=2).mean(1)[:, 1:])
def x_trabada_ritmo(): return ri(np.fft.rfft(rejilla()[..., 6:], axis=2).mean(1)[:, 1:])
def x_perfil():       return rejilla().mean(1).reshape(len(VV), -1)                           # lo mismo, sin Fourier


def x_cruzado_ritmo():
    F = np.fft.rfft(rejilla(), axis=2)[:, :, 1:]; S = np.fft.rfft(matriz_acentos(), axis=2)[:, :, 1:]
    return ri((F * S.conj()[..., None]).mean(1))


def x_letras_frec():  return np.array([[t.count(l) / len(t.replace(' ', '')) for l in 'aeiousnrldtcmpbg'] for t in T])


def x_letras_ritmo():
    X = f_letras().reshape(len(VV), 16, 10); return (X - X.mean(2, keepdims=True)).reshape(len(VV), -1)


FOU = [f_acento_fase, f_acento_2d, f_fonico_fase, f_fonico_cruzado, f_letras, f_entre_versos]
def f_todo():         return np.hstack([f() for f in [f_acento_amp] + FOU])


# ───────────── capas de n-gramas ─────────────
def cuenta(docs, **k): return CountVectorizer(lowercase=False, **k).fit_transform(docs).tocsr()
def n_car_2_4():      return cuenta(T, analyzer='char_wb', ngram_range=(2, 4))
def n_car_3_5():      return cuenta(T, analyzer='char_wb', ngram_range=(3, 5))
def n_palabras():     return cuenta(T, token_pattern=r'\S+', ngram_range=(1, 2))
def n_gramaticales(): return cuenta([' '.join(x for x in t.split() if x in FUN) for t in T], token_pattern=r'\S+', ngram_range=(1, 1))


def n_enmascarado():
    """Tema enmascarado: cada letra de las palabras plenas pasa a asterisco; quedan las gramaticales y las longitudes."""
    return cuenta([' '.join(x if x in FUN else '*' * len(x) for x in t.split()) for t in T], analyzer='char', ngram_range=(3, 8))


def n_gram_orden():
    """Orden de las palabras: gramaticales tal cual, plenas por su terminación. Hasta 4 seguidas."""
    return cuenta(['  '.join(' '.join(x if x in FUN else '~' + x[-2:] for x in w) for w in s) for s in W],
                  token_pattern=r'\S+', ngram_range=(1, 4))


def n_vocales():      return cuenta([' '.join(''.join(n[0] for n in v) for v in s) for s in NU], analyzer='char_wb', ngram_range=(2, 5))


def n_acentos():
    def tok(s):
        return [f'{k}:{p[k:k + n]}' for p in s if len(p) == 11 for n in (3, 5, 11) for k in range(12 - n)]
    return cuenta(acentos(), analyzer=tok)


def n_rima():
    def tok(s):
        f = [w[-1][-4:] for w in s if w]; r = [x[-3:] for x in f]
        return f + r + ['E' + ''.join(str(r[8:].index(x)) for x in r[8:])]
    return cuenta(W, analyzer=tok)


# ───────────── concordancias raras ─────────────
def c_raras():
    """Pares de palabras plenas cercanas, raros en los demás autores, que están en la obra de Góngora que no es soneto."""
    import gongora_fecha as gf
    gf.MAX_TROZOS = 10 ** 6
    ruta = os.path.join(os.environ['GONGORA_DATOS'], 'gongora_obra-poetica.txt')
    otros = gf.leer_otros(ruta, g.leer_carreira(ruta))
    def pares(t):
        w = [x for x in t.split() if x not in FUN and len(x) > 2]
        return {tuple(sorted((w[i], w[j]))) for i in range(len(w)) for j in range(i + 1, min(len(w), i + 4)) if w[i] != w[j]}
    ref = set().union(*(pares(o[0]) for o in otros))
    P = [pares(t) for t in T]
    quien = collections.defaultdict(set)
    for p, a in zip(P[:nt], A):
        if a != 'Gongora':
            for x in p: quien[x].add(a)
    out = []
    for i, p in enumerate(P):
        a = A[i] if i < nt else 'Gongora'
        r = [x for x in p if len(quien[x] - {a}) <= 1]       # la rareza se mide sin contar al autor del soneto
        out.append(sum(x in ref for x in r) / max(1, len(p)))
    return np.array(out)


# ───────────── examen ─────────────
def examen(X, usa, C=None):
    disperso = sp.issparse(X); S = np.zeros((3, X.shape[0]))
    for rep in range(3):
        p = g.repartir(A, G, g.SEMILLA + rep)
        for k in range(g.PLIEGUES):
            tr = np.where(usa & (p != k))[0]; te = np.r_[np.where(p == k)[0], np.arange(nt, X.shape[0])]
            if disperso:
                Z = X[tr]; c = np.asarray((Z > 0).sum(0)).ravel() >= 5
                t = TfidfTransformer(sublinear_tf=True); a, b = t.fit_transform(Z[:, c]), t.transform(X[te][:, c]); m = g.clasificador()
            else:
                t = StandardScaler().fit(X[tr]); a, b = t.transform(X[tr]), t.transform(X[te])
                m = LogisticRegression(C=.003 if X.shape[1] > 60 else .1, class_weight='balanced', max_iter=2000)
            d = m.fit(a, G[tr]).decision_function(b); q = te < nt
            S[rep, te[q]] = d[q]; S[rep, te[~q]] += d[~q] / g.PLIEGUES
    return S.mean(0)


if __name__ == '__main__':
    capa = sys.argv[1]; solo = len(sys.argv) > 2
    X = globals()[capa]()
    usa = D['sat'] if solo else np.ones(nt, bool)
    if EDICION: usa = ~G | np.isin(np.arange(nt), usa_g)
    s = X if X.ndim == 1 else examen(X, usa)
    np.save(f"cap_{capa}{'_sat' if solo else ''}{'_' + EDICION if EDICION else ''}.npy", s)
    from sklearn.metrics import roc_auc_score
    if EDICION: print(EDICION, capa, len(usa_g), 'sonetos · AUC', round(roc_auc_score(G[usa], s[:nt][usa]), 3), flush=True); sys.exit()
    m = D['sat']; print(f"{capa}{' (solo sátiras)' if solo else ''}: {X.shape} AUC {roc_auc_score(G, s[:nt]):.3f} · satíricos {roc_auc_score(G[m], s[:nt][m]):.3f}", flush=True)
