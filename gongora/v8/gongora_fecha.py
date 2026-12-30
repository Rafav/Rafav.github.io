#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gongora_fecha.py — Año aproximado de un soneto de Góngora, con su margen.

Cómo funciona
  · Aprende de toda la obra segura de Carreira (n.os 1-418), que está fechada: 167 sonetos y 253 textos
    de otras formas (las Soledades cuentan como tres), partidos en trozos del tamaño de un soneto.
  · Mira n-gramas de caracteres (de 2 a 4), como la v8. Sin tildes ni puntuación, que son del editor.
  · Cada texto se compara con la media de su clase (soneto, arte mayor, arte menor), para no confundir
    la moda de una forma con la fecha.
  · El margen sale de errores reales: los que comete con sonetos de años que no ha visto.

Qué no hace
  · No dice de quién es el soneto. Presupone que es de Góngora.
  · No decide entre años cercanos. Mira el error con --validar antes de citar una fecha.

Uso
  python3 gongora_fecha.py --carreira gongora_obra-poetica.txt --eval 449 439
  python3 gongora_fecha.py --carreira … --eval probables
  python3 gongora_fecha.py --carreira … --texto soneto.txt       (un verso por línea, con ortografía moderna)
  python3 gongora_fecha.py --carreira … --validar                (error de todas las variantes; unos minutos)

Necesita gongora_v8.py en la misma carpeta. Dependencias: numpy, scikit-learn
"""
import argparse, json, re

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

from gongora_v8 import SATIRICOS, leer_carreira, normalizar, palabras, silabas

SEMILLA = 7
TROZO, MAX_TROZOS = 95, 6                    # palabras por trozo y trozos por poema, para que las Soledades no manden
PENALIZACION = np.logspace(-2, 3, 16)
VIDA = (1580, 1627)                          # primer poema fechado por Carreira y muerte del poeta


# ─────────────────────────────── lectura ─────────────────────────────────────
def ano(fecha):
    m = re.search(r'\d{4}', fecha)
    return int(m.group()) if m else None


def leer_otros(ruta, sonetos):
    """Obra segura que no es soneto, en trozos: [(texto, año, clase)]. Clase 1 = arte mayor, 2 = arte menor."""
    L = open(ruta, encoding='utf-8').read().split('\n')
    indice = next(i for i, l in enumerate(L) if l.strip() == '# Índice')
    ini = next(i for i, l in enumerate(L) if l.strip() == '# Poemas de autoría segura' and i > indice + 100)
    fin = next(i for i, l in enumerate(L) if l.strip() == '# Poemas de autenticidad probable' and i > ini)
    idx, c = {}, None
    for l in L[indice:ini]:
        t = l.strip()
        m = re.match(r'^(\d+[a-z]?) \| (.*) \|', t)          # la letra: 264a, 264b y 264c son las Soledades
        if m:
            c = (m.group(1), m.group(2).strip())
        elif c and t and not re.fullmatch(r'\d+[a-z]?', t) and t != c[1]:
            idx[c[0]], c = (c[1], t), None
    pos, i = {}, ini
    for n in idx:
        for j in range(i + 1, fin):
            if L[j].strip() == n:
                antes = [x.strip() for x in L[max(0, j - 6):j] if x.strip()]
                if (antes and antes[-1].startswith('#')) or n == '255':
                    pos[n] = i = j
                    break
    hechos = {str(n) for n in sonetos}
    out, orden = [], [*pos, None]
    for n, sig in zip(orden, orden[1:]):
        if n in hechos or ano(idx[n][0]) is None:
            continue
        v = [x.strip() for x in L[pos[n] + 1:pos[sig] if sig else fin]
             if x.strip() and len(x) - len(x.lstrip()) >= 16 and not x.strip().startswith('#')
             and not re.fullmatch(r'\d{1,3}\.?|\d{4}|(ant\.|post\.|¿).{0,20}\d{4}.*', x.strip(), flags=re.I)]
        for j, x in enumerate(v[:12]):                       # salta epígrafes anteriores al íncipit
            if palabras(x)[:3] == palabras(idx[n][1])[:3]:
                v = v[j:]
                break
        p = normalizar(v).split()
        if len(p) < 25:
            continue
        clase = 1 if np.median([silabas(x) for x in v]) > 9 else 2
        t = np.array_split(p, max(1, round(len(p) / TROZO)))
        if len(t) > MAX_TROZOS:
            t = [t[i2] for i2 in np.linspace(0, len(t) - 1, MAX_TROZOS).round().astype(int)]
        out += [(' '.join(x), ano(idx[n][0]), clase) for x in t]
    return out


# ─────────────────────────────── modelo ──────────────────────────────────────
def regresion(K, y, clase, k):
    """Regresión lineal penalizada del año, en forma dual. Cada clase de verso tiene su media, sin penalizar.
    La penalización se elige dejando fuera años enteros y mirando solo los sonetos (clase 0)."""
    n, sonetos = len(y), clase == 0
    Z = np.eye(3)[clase][:, np.unique(clase)]
    P = Z @ np.linalg.pinv(Z)
    M = np.eye(n) - P
    w, U = np.linalg.eigh(M @ K @ M)
    w, r0 = np.clip(w, 0, None), y - P @ y
    grupos = [np.where(y == a)[0] for a in np.unique(y[sonetos])]
    mejor = (np.inf, None)
    for a in PENALIZACION * w.sum() / n:
        f = w / (w + a)
        r, e = r0 - U @ (f * (U.T @ r0)), np.zeros(n)
        for g in grupos:
            H = (U[g] * f) @ U[g].T + P[np.ix_(g, g)]
            e[g] = np.linalg.solve(np.eye(len(g)) - H, r[g])
        mejor = min(mejor, (np.abs(e[sonetos]).mean(), a))
    b = M @ (U @ ((U.T @ r0) / (w + mejor[1])))
    return (k - K[sonetos].mean(0)) @ b + y[sonetos].mean()


def caracteres(textos, nuevos, minimo):
    v = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 4), sublinear_tf=True, min_df=minimo)
    A = v.fit_transform(textos)
    return (A @ A.T).toarray(), (v.transform(nuevos) @ A.T).toarray()


def fechar(T, Y, otros, nuevos, fuera=None, rasgos=None, rasgos_nuevos=None):
    """Año estimado de los textos nuevos. `fuera`: año que se quita del entrenamiento, en sonetos y en lo demás."""
    q = Y != fuera if fuera else np.ones(len(Y), bool)
    ot = [o for o in otros if o[1] != fuera]
    K, k = caracteres([t for t, x in zip(T, q) if x] + [o[0] for o in ot], nuevos, 3)
    if rasgos is not None:                                   # variante V8: suma los dos rasgos, con el mismo peso
        m = q.sum()
        D, d = parecido(rasgos[q], rasgos_nuevos)
        c = varianza(K[:m, :m])
        K[:m, :m] += c * D
        k[:, :m] += c * d
    return regresion(K, np.r_[Y[q], [o[1] for o in ot]].astype(float), np.r_[np.zeros(q.sum(), int), [o[2] for o in ot]].astype(int), k)


# ─────────────────────────────── variantes descartadas ───────────────────────
def final(v):
    return palabras(v)[-1][-4:]


def dos_rasgos(versos):
    """Letras por verso y terminaciones distintas entre las 14 (4-grama de rima de la v7, sin diéresis ni ñ)."""
    return [np.mean([sum(c.isalpha() for c in v) for v in versos]), len({final(v) for v in versos})]


def parecido(A, B):
    m, d = A.mean(0), A.std(0) + 1e-9
    A, B = (A - m) / d, (B - m) / d
    return A @ A.T / A.shape[1], B @ A.T / A.shape[1]


def varianza(K):
    return np.trace(K - K.mean(0) - K.mean(1)[:, None] + K.mean()) / len(K)


def variantes_soneto(T, R, D, Y, tr, te):
    """V1-V5: solo aprenden de sonetos."""
    def frec(minimo=1, tope=None, binario=False, X=T):
        v = CountVectorizer(token_pattern=r'\S+', min_df=minimo, max_features=tope, binary=binario)
        A = v.fit_transform([X[i] for i in tr]).toarray().astype(float)
        return A, v.transform([X[i] for i in te]).toarray().astype(float)
    n = [len(t.split()) for t in T]
    N = {'V1': parecido(D[tr], D[te])}
    A, B = frec(2, binario=True, X=R)
    N['V2'] = A @ A.T, B @ A.T
    A, B = frec(tope=100)
    N['V3'] = parecido(A / np.array([n[i] for i in tr])[:, None], B / np.array([n[i] for i in te])[:, None])
    N['V4'] = K, k = caracteres([T[i] for i in tr], [T[i] for i in te], 2)
    c = varianza(K)
    N['V5'] = K + c * N['V1'][0], k + c * N['V1'][1]
    return {v: regresion(K, Y[tr].astype(float), np.zeros(len(tr), int), k) for v, (K, k) in N.items()}


NOMBRES = {'V1': 'letras por verso + terminaciones distintas', 'V2': '4-gramas de rima, como vocabulario',
           'V3': 'las 100 palabras más frecuentes', 'V4': 'caracteres, solo sonetos', 'V5': 'V4 + V1',
           'V6': 'caracteres, toda la obra  ← elegida', 'V8': 'V6 + V1'}


def validar(T, R, D, Y, sat, otros):
    """Error medio en años frente a decir siempre la fecha mediana. Remuestrea años enteros para el intervalo."""
    n, todos = len(Y), np.ones(len(Y), bool)
    rng = np.random.RandomState(SEMILLA)
    A = np.unique(Y)
    donde = {a: np.where(Y == a)[0] for a in A}
    muestras = [np.concatenate([donde[a] for a in rng.choice(A, len(A))]) for _ in range(4000)]
    sal = {}
    for prueba in ('año entero fuera', 'un soneto fuera'):
        P = {v: np.zeros(n) for v in ('mediana', *NOMBRES)}
        for te in (donde.values() if prueba[0] == 'a' else [np.array([i]) for i in range(n)]):
            tr = np.setdiff1d(np.arange(n), te)
            P['mediana'][te] = np.median(Y[tr])
            for v, p in variantes_soneto(T, R, D, Y, tr, te).items():
                P[v][te] = p
            for v, x in (('V6', (None, None)), ('V8', (D[tr], D[te]))):
                nuevos = [T[i] for i in te]
                P[v][te] = fechar([T[i] for i in tr], Y[tr], otros, nuevos, Y[te[0]] if prueba[0] == 'a' else None, *x)
        base = np.abs(P['mediana'] - Y)
        print(f'\n── {prueba} ──   error medio en años (mejora frente a la mediana, intervalo del 95 %)')
        for v, p in P.items():
            e, f = np.abs(p - Y), []
            for m in (todos, ~sat, sat):
                b = [(base - e)[i[m[i]]].mean() for i in muestras if m[i].any()]
                f.append((e[m].mean(), (base - e)[m].mean(), *np.percentile(b, [2.5, 97.5])))
            sal[f'{prueba} · {v}'] = [[round(float(x), 2) for x in y] for y in f]
            print(f'{v:8s}' + ' | '.join(f'{r} {x[0]:5.2f}' + ('' if v == 'mediana' else f' ({x[1]:+.1f} [{x[2]:+.1f}, {x[3]:+.1f}])')
                                         for r, x in zip(('todos', 'serios', 'satíricos'), f)) + f'   {NOMBRES.get(v, "")}', flush=True)
    return sal


# ─────────────────────────────── principal ───────────────────────────────────
def main():
    ap = argparse.ArgumentParser(description='Año aproximado de un soneto de Góngora, con su margen')
    ap.add_argument('--carreira', required=True, help='gongora_obra-poetica.txt (edición Carreira/OBVIL)')
    ap.add_argument('--eval', nargs='*', default=[], help='números de Carreira, o «probables»')
    ap.add_argument('--texto', help='fichero con un soneto, un verso por línea')
    ap.add_argument('--validar', action='store_true', help='mide el error de todas las variantes')
    ap.add_argument('--json', default='gongora_fecha.json')
    a = ap.parse_args()

    C = leer_carreira(a.carreira)
    seg = [n for n in C if C[n]['sec'] == 'segura' and ano(C[n]['fecha'])]
    Y = np.array([ano(C[n]['fecha']) for n in seg])
    T = [normalizar(C[n]['versos']) for n in seg]
    sat = np.array([n in SATIRICOS for n in seg])
    otros = leer_otros(a.carreira, C)
    print(f'Aprende de {len(seg)} sonetos seguros ({sat.sum()} satíricos), {Y.min()}-{Y.max()}, y {len(otros)} trozos de otras formas')

    # errores con sonetos cuyo año entero no ha visto: de aquí salen el margen y la fecha de los sonetos seguros
    p = np.zeros(len(Y))
    for x in np.unique(Y):
        q = Y == x
        p[q] = fechar(T, Y, otros, [t for t, z in zip(T, q) if z], x)
    e, base = np.abs(p - Y), np.array([abs(np.median(Y[Y != x]) - x) for x in Y])
    m80, m95 = (np.sort(e)[min(len(e) - 1, int(np.ceil(c * (len(e) + 1))) - 1)] for c in (.80, .95))
    print(f'Error medio con años no vistos: {e.mean():.1f} años (serios {e[~sat].mean():.1f}, satíricos {e[sat].mean():.1f}). '
          f'Diciendo siempre la fecha mediana: {base.mean():.1f} ({base[~sat].mean():.1f}, {base[sat].mean():.1f})')
    print(f'Margen: ±{m80:.0f} años al 80 %, ±{m95:.0f} al 95 %\n')
    sal = {'error_medio': round(float(e.mean()), 2), 'error_mediana_fija': round(float(base.mean()), 2),
           'margen_80': round(float(m80), 1), 'margen_95': round(float(m95), 1), 'resultados': []}

    casos = []
    for n in ([n for n in C if C[n]['sec'] == 'probable'] if a.eval == ['probables'] else [int(x) for x in a.eval]):
        if n in C:
            casos.append((f'C{n}', C[n]['versos'], C[n]['fecha'], p[seg.index(n)] if n in seg else None))
        else:
            print(f'C{n}: no es un soneto, o el lector no lo reconoce')
    if a.texto:
        v = [l.strip() for l in open(a.texto, encoding='utf-8') if l.strip()]
        if len(v) != 14:
            print(f'Aviso: el fichero tiene {len(v)} versos, no 14' + ('; uso los 14 primeros' if len(v) > 14 else ''))
        casos.append(('texto', v[:14], '', None))
    nuevos = [normalizar(v) for _, v, _, x in casos if x is None]
    est = iter(fechar(T, Y, otros, nuevos) if nuevos else [])
    for id_, v, f, x in casos:
        x = float(next(est) if x is None else x)
        i80, i95 = ([round(min(max(x + s * m, VIDA[0]), VIDA[1])) for s in (-1, 1)] for m in (m80, m95))
        sal['resultados'].append({'id': id_, 'incipit': v[0], 'carreira': f, 'ano': round(x), 'i80': i80, 'i95': i95})
        print(f'{id_:6s} hacia {x:.0f}   80 %: {i80[0]}-{i80[1]}   95 %: {i95[0]}-{i95[1]}   Carreira: {f or "—":15s} {v[0]}')
    if casos:
        print('\nLa fecha presupone que el soneto es de Góngora. No prueba que lo sea.')

    if a.validar:
        R = [' '.join(final(v) for v in C[n]['versos']) for n in seg]
        sal['validacion'] = validar(T, R, np.array([dos_rasgos(C[n]['versos']) for n in seg]), Y, sat, otros)
    json.dump(sal, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'\n→ {a.json}')


if __name__ == '__main__':
    main()
