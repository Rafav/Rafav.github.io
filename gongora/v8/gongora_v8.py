#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gongora_v8.py — Verificación de autoría de sonetos con impostores y calibración.

Qué cambia respecto a la v7
  · La v7 medía lo lejos que está un soneto del centro de Góngora. Un soneto de
    Quevedo está igual de cerca: esa distancia no distingue autores.
  · La v8 pregunta otra cosa: ¿este texto se parece más a Góngora que a unos 50
    contemporáneos? Y calibra la respuesta con sonetos que el modelo no ha visto.
  · La referencia es solo lo que Carreira da por seguro (n.os 1-418).
  · No hay veredicto «compatible / atípico». Hay una razón de verosimilitud (RV)
    con su intervalo: RV = 1 no dice nada; RV = 10 es apoyo moderado a Góngora;
    RV = 0,1 es apoyo moderado en contra.

Datos
  Carreira/OBVIL en texto plano   gongora_obra-poetica.txt
  ADSO (Navarro Colorado)         git clone --depth 1 https://github.com/bncolorado/CorpusSonetosSigloDeOro adso

Uso
  python3 gongora_v8.py --carreira gongora_obra-poetica.txt --adso adso --eval 449 439
  python3 gongora_v8.py --carreira … --adso … --eval probables --json v8.json
  python3 gongora_v8.py --carreira … --adso … --texto dudoso.txt      (un verso por línea)
  python3 gongora_v8.py --carreira … --adso … --v7 ../v7/gongora_v7.py --curado gongora_escansion_curada.csv
                                                                      (además, audita la v7)

Dependencias: numpy, scikit-learn
"""
import argparse, collections, glob, itertools, json, os, re, sys, unicodedata
import xml.etree.ElementTree as ET

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

SEMILLA = 7
PLIEGUES = 10


# ─────────────────────────────── registro satírico ───────────────────────────
# La etiqueta la pone `registro`, con la misma regla para todos los autores y sin entrenar con Góngora.
# Lista a ojo de sonetos satíricos de Góngora (n.os de Carreira): solo sirve para comprobar esa etiqueta.
SATIRICOS = {69, 70, 71, 113, 139, 140, 141, 142, 143, 180, 181, 182, 198, 199, 200, 201, 221, 234, 239, 240,
             254, 268, 270, 271, 288, 322, 337, 362, 374, 391, 392, 393}
# Léxico bajo o burlesco del que parte `registro`.
MARCAS = set('''mula mulas mulo chinches chinche pulga pulgas piojo piojos cuerno cuernos cornudo cornudos puta putas
ramera rameras narices nariz barriga culo culos nalgas pedo pedos orines orina mear cagar caga vieja viejas barbas barbon
muelas sarna bubas gato gatos raton rocin rocines asno asnos borrico burro jumento albarda albardas tocino morcilla nabo
nabos berza berzas ajo ajos cebolla cebollas queso vino taberna tabernero boticario botica medico doctor licenciado
alguacil alguaciles escribano corchete alcahueta duena duenas dinero dineros doblon doblones ducados cuartos maravedis
coche coches lacayo lacayos greguescos calzas bragas calzon calzones camisa sotana bonete frailes fraile monja monjas
sacristan tripas panza bodegon estiercol mierda pringue jeringa ayuda ventosa pelon calva calvo tina tinoso mondongo
cochino puerco puercos lechon marido maridos suegra tia poeta poetas coplas copla soneto sonetos bellaco bellacos
picaro'''.split())
UMBRAL_SATIRICO = -1.85                                      # deja como satírico al 10 % de los sonetos ajenos
# OBVIL pierde el texto que sigue a las cursivas en estos dos sonetos: se toman de ADSO
RESCATE = {464: 'Gongora_82', 468: 'Gongora_73'}


# ─────────────────────────────── texto ───────────────────────────────────────
GRAFIAS = (('propri', 'propi'), ('agora', 'ahora'), ('priesa', 'prisa'), ('mesm', 'mism'),
           ('ansi', 'asi'), ('escur', 'oscur'), ('obscur', 'oscur'), ('invidi', 'envidi'),
           ('cudici', 'codici'))


def sin_tildes(s):
    s = s.lower().replace('ç', 'z')
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def palabras(s):
    return re.sub(r'[^a-z ]', ' ', sin_tildes(s)).split()


def normalizar(versos):
    """Minúsculas, sin tildes ni puntuación, grafías unificadas: ni el editor ni la imprenta cuentan."""
    s = ' '.join(' '.join(palabras(v)) for v in versos)
    for a, b in GRAFIAS:
        s = re.sub(r'\b' + a, b, s)
    return s


def silabas(v):
    t = re.sub(r'\bh', ' ', sin_tildes(v))
    t = re.sub(r'qu|gu(?=[ei])', 'k', t)
    t = re.sub(r'\by\b', 'i', t)
    t = re.sub(r'[^a-z ]', '', t)
    t = re.sub(r'(?<=[aeiou])\s+(?=[aeiou])', '', re.sub(r'\s+', ' ', t))
    n = len(re.findall(r'[aeiou]+', t))
    w = palabras(v)
    crudo = v.strip().rstrip('.,;:!?»)—-').lower()
    return n + bool(w and (w[-1][-1] not in 'aeiouns' or re.search(r'[áéíóú]n?s?$', crudo)))


def rima(v):
    """Rima aproximada para reconocer sonetos: desde la última vocal si es aguda; si no, dos letras."""
    w = palabras(v)
    if not w:
        return ''
    x = w[-1].replace('v', 'b').replace('h', '')
    crudo = v.strip().rstrip('.,;:!?»)—-*').lower()
    if x and (x[-1] not in 'aeiouns' or re.search(r'[áéíóú][ns]?$', crudo) or len(re.findall('[aeiou]+', x)) == 1):
        m = re.search(r'[aeiou][^aeiou]*$', x)
        return m.group() if m else x
    return x[-2:]


def forma_soneto(v):
    """Puntúa si 14 líneas son un soneto (máx. 18): ABBA ABBA, tercetos rimados, once sílabas."""
    r = [rima(x) for x in v[:8]]
    cuartetos = sum(r[0] == r[j] for j in (3, 4, 7)) + sum(r[1] == r[j] for j in (2, 5, 6))
    t = [rima(x) for x in v[8:14]]
    tercetos = sum(any(t[i] == t[j] for j in range(6) if j != i) for i in range(6))
    return 2 * cuartetos + tercetos - sum(abs(silabas(x) - 11) > 2 for x in v[:14])


# ─────────────────────────────── lectura ─────────────────────────────────────
def leer_carreira(ruta):
    """Sonetos de la edición Carreira/OBVIL: {n: {sec, fecha, versos}}; quita notas marginales en prosa."""
    L = open(ruta, encoding='utf-8').read().split('\n')
    indice = next(i for i, l in enumerate(L) if l.strip() == '# Índice')
    ini = next(i for i, l in enumerate(L) if l.strip() == '# Poemas de autoría segura' and i > indice + 100)
    prob = next(i for i, l in enumerate(L) if l.strip() == '# Poemas de autenticidad probable' and i > ini)
    idx, c = {}, None
    for l in L[indice:ini]:
        t = l.strip()
        m = re.match(r'^(\d+) \| (.*) \|', t)
        if m:
            c = (int(m.group(1)), m.group(2).strip())
        elif c and t and not t.isdigit() and t != c[1]:
            idx[c[0]], c = (c[1], t), None
    pos, i = {}, ini
    for n in range(1, 478):
        for j in range(i + 1, min(len(L), i + 9000)):
            if L[j].strip() == str(n):
                antes = [x.strip() for x in L[max(0, j - 6):j] if x.strip()]
                if (antes and antes[-1].startswith('#')) or n == 255:
                    pos[n] = i = j
                    break
    # los poemas «bis» llevan cabecera propia: sin este corte se pegan al anterior (466 y 466bis)
    llenas = [(j, L[j].strip()) for j in range(ini, len(L)) if L[j].strip()]
    bis = [j for (_, p), (j, t), (_, q) in zip(llenas, llenas[1:], llenas[2:] + [(0, '')])
           if p == '#' and re.fullmatch(r'\d+ ?bis|\d+', t, flags=re.I) and (t.lower().endswith('bis') or q.lower() == 'bis')]
    sonetos, orden = {}, sorted(pos)
    for k, n in enumerate(orden):
        a, b = pos[n], pos[orden[k + 1]] if k + 1 < len(orden) else len(L)
        b = min([b] + [j for j in bis if j > a])
        margen = 14 if a > prob else 16
        v = [x.strip() for x in L[a + 1:b]
             if x.strip() and len(x) - len(x.lstrip()) >= margen and not x.strip().startswith('#')
             and not re.fullmatch(r'\d{1,3}\.?|\d{4}|(ant\.|post\.|¿).{0,20}\d{4}.*', x.strip(), flags=re.I)]
        fecha, incipit = idx.get(n, ('?', v[0] if v else ''))
        for j, x in enumerate(v[:12]):                       # salta epígrafes anteriores al íncipit
            if palabras(x)[:3] == palabras(incipit)[:3]:
                v = v[j:]
                break
        if not 14 <= len(v) <= 20:
            continue
        cola = 2 if n == 334 else 0                          # n.º 334: soneto con estrambote
        quitar = len(v) - 14 - cola
        mejor = max(([x for i2, x in enumerate(v) if i2 not in q]
                     for q in itertools.combinations(range(1, len(v)), max(0, quitar))), key=forma_soneto)
        sil = [silabas(x) for x in mejor[:14]]
        if forma_soneto(mejor) >= 11 and np.mean(sil) > 9.8 and min(sil) >= 7:   # descarta versos rotos por la cursiva
            sonetos[n] = {'sec': 'probable' if a > prob else 'segura', 'fecha': fecha, 'versos': mejor[:14]}
    return sonetos


def leer_adso(carpeta):
    out = []
    for f in sorted(glob.glob(os.path.join(carpeta, '*', '*.xml'))):
        autor = os.path.basename(os.path.dirname(f)).split('_')[0]
        ls = [(re.sub(r'\s+', ' ', ''.join(l.itertext())).strip(), l.get('met') or '')
              for l in ET.parse(f).getroot().iter('{http://www.tei-c.org/ns/1.0}l')]
        ls = [x for x in ls if x[0]]
        if len(ls) >= 14:
            out.append({'id': os.path.basename(f)[:-4], 'autor': autor, 'n_versos': len(ls), 'versos': [t for t, _ in ls[:14]],
                        'met': [m.replace('+', '1').replace('-', '0') for _, m in ls[:14]]})
    return out


def trigramas(versos):
    return {' '.join(w[i:i + 3]) for v in versos for w in [palabras(v)] for i in range(len(w) - 2)}


def repetidos(registros, minimo=22):
    """Índices de sonetos casi idénticos a otro anterior (atribuciones múltiples, dobles versiones)."""
    inv, pares = collections.defaultdict(list), collections.Counter()
    for i, r in enumerate(registros):
        for g in trigramas(r['versos']):
            inv[g].append(i)
    for s in inv.values():
        if 1 < len(s) < 12:
            pares.update(itertools.combinations(s, 2))
    return {j: i for (i, j), k in pares.items() if k >= minimo}


# ─────────────────────────────── modelo ──────────────────────────────────────
FAMILIAS = ('caracteres', 'palabras')


def vectorizador(familia='caracteres'):
    """N-gramas de 2 a 4 caracteres, o palabras sueltas y pares de palabras seguidas."""
    if familia == 'palabras':
        return TfidfVectorizer(token_pattern=r'\S+', ngram_range=(1, 2), sublinear_tf=True, min_df=5)
    return TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 4), sublinear_tf=True, min_df=5)


def clasificador():
    return LogisticRegression(C=10, class_weight='balanced', max_iter=400, solver='liblinear')


def repartir(autores, es_g, semilla=SEMILLA):
    """Pliegues: Góngora al azar; los demás por autor entero, para simular un autor desconocido."""
    rng, p = np.random.RandomState(semilla), np.zeros(len(autores), int)
    g = np.where(es_g)[0]
    p[g] = rng.permutation(len(g)) % PLIEGUES
    carga = np.zeros(PLIEGUES)
    tam = collections.Counter(autores[~es_g])
    for a in sorted(tam, key=lambda a: (-tam[a], a)):
        k = int(np.argmin(carga))
        p[(autores == a) & ~es_g] = k
        carga[k] += tam[a]
    return p


def puntuar(textos, es_g, pliegue, nuevos, familia):
    """Puntuación fuera de muestra de cada soneto y media de los modelos para los textos nuevos."""
    s, sn = np.zeros(len(textos)), []
    for k in range(PLIEGUES):
        tr = pliegue != k
        v = vectorizador(familia)
        X = v.fit_transform([t for t, m in zip(textos, tr) if m])
        m = clasificador().fit(X, es_g[tr])
        s[~tr] = m.decision_function(v.transform([t for t, q in zip(textos, tr) if not q]))
        if nuevos:
            sn.append(m.decision_function(v.transform(nuevos)))
    return s, (np.mean(sn, 0) if nuevos else np.array([]))


def registro(textos, autores, nuevos=()):
    """Puntuación satírico-burlesca con un solo criterio para todos. Aprende de los demás autores (dos o más
    palabras de MARCAS frente a ninguna), sin ver esas palabras ni al autor que puntúa. Góngora nunca entrena."""
    n, todos = len(textos), list(textos) + list(nuevos)
    mk = np.array([len(set(t.split()) & MARCAS) for t in todos])
    v = TfidfVectorizer(sublinear_tf=True, min_df=3, token_pattern=r'[a-z]+', stop_words=list(MARCAS))
    Z = v.fit_transform(textos)
    Zn = v.transform(todos[n:]) if nuevos else None
    base = (autores != 'Gongora') & (mk[:n] != 1)

    def ajustar(tr):
        return LogisticRegression(C=10, class_weight='balanced', max_iter=500, solver='liblinear').fit(Z[tr], mk[:n][tr] >= 2)
    q = np.zeros(len(todos))
    for a in sorted(set(autores)):
        te = autores == a
        m = ajustar(base & ~te)
        q[:n][te] = m.decision_function(Z[te])
        if a == 'Gongora' and nuevos:
            q[n:] = m.decision_function(Zn)
    q += 0.9 * np.minimum(mk, 3)
    return q[:n], q[n:]


def densidad(muestra, x):
    h = 1.06 * min(muestra.std(), np.subtract(*np.percentile(muestra, [75, 25])) / 1.34) * len(muestra) ** -0.2
    return np.mean(np.exp(-0.5 * ((x - muestra) / h) ** 2)) / (h * np.sqrt(2 * np.pi))


def razon(sg, sa, x, autores_a, tope, B=1000, semilla=SEMILLA):
    """RV con intervalo del 95 %: remuestrea sonetos de Góngora y autores ajenos enteros.
    `tope` evita cifras que la muestra no puede sostener: con cien sonetos de contraste no hay RV de mil."""
    rng = np.random.RandomState(semilla)
    por_autor = [sa[autores_a == a] for a in sorted(set(autores_a))]

    def f(g, a):
        return float(np.clip(densidad(g, x) / max(densidad(a, x), 1e-9), 1 / tope, tope))
    b = [f(rng.choice(sg, len(sg)), np.concatenate([por_autor[i] for i in rng.randint(0, len(por_autor), len(por_autor))]))
         for _ in range(B)]
    return f(sg, sa), np.percentile(b, 2.5), np.percentile(b, 97.5)


# ─────────────────────────────── auditoría de la v7 ──────────────────────────
def auditar_v7(ruta_v7, curado, C, adso):
    """¿Distingue autores la distancia de Mahalanobis de la v7? Umbrales honestos (dejando uno fuera) y AUC."""
    import contextlib, importlib.util, io
    spec = importlib.util.spec_from_file_location('v7', ruta_v7)
    v7 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v7)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        sub = v7.load_csv(curado)
    F = {t: np.array([v7.extract_features(x)['f'] for x in sub[t]]) for t in 'ABS'}

    def modelo(X):
        return X.mean(0), np.linalg.inv(np.cov(X.T, bias=True) + 1e-4 * np.eye(X.shape[1]))

    def dist(f, m):
        return float(np.sqrt(max(0, (f - m[0]) @ m[1] @ (f - m[0]))))

    out = {}
    print('\n── Auditoría de la v7 ──')
    for ref in ('ABS', 'AB', 'AS'):
        X = np.vstack([F[t] for t in ref])
        dentro = sorted(dist(f, modelo(X)) for f in X)
        p95, p99 = dentro[int(.95 * len(dentro))], dentro[int(.99 * len(dentro))]
        fuera = np.array([dist(X[i], modelo(np.delete(X, i, 0))) for i in range(len(X))])
        out[ref] = {'n': len(X), 'P95': round(p95, 2), 'P99': round(p99, 2),
                    'compatible': round(float(np.mean(fuera <= p95)), 3), 'muy_atipico': round(float(np.mean(fuera > p99)), 3)}
        print(f"REF {'+'.join(ref):6s} n={len(X):3d}: sonetos de la propia referencia, juzgados sin verlos → "
              f"COMPATIBLE {np.mean(fuera <= p95):.0%} · MUY ATÍPICO {np.mean(fuera > p99):.0%}")

    # discriminación: misma distancia, sobre referencia limpia; sin sinalefas (ADSO no las da) ni la dimensión repetida
    usa = [i for i in range(33) if i not in (12, 32)]

    def vector(textos, patrones):
        V = [{'pattern': [int(c) for c in p], 's': len(p), 'sin': 0, 'lit': sum(c.isalpha() for c in t), 'ent': 0,
              'rima': (re.sub(r'[^a-záéíóúüñA-ZÁÉÍÓÚÜÑ\s]', ' ', t).split() or [''])[-1]} for t, p in zip(textos, patrones)]
        return np.array(v7.extract_features({'n': 0, 'inc': '', 'verses': V})['f'])[usa]

    import csv
    cur = collections.OrderedDict()
    for r in csv.DictReader(open(curado, encoding='utf-8-sig'), delimiter=';'):
        cur.setdefault((r['corpus'], r['soneto_n']), []).append((r['texto'], r['patron_binario']))
    claves = {n: trigramas(c['versos']) for n, c in C.items() if c['sec'] == 'segura'}
    G, vistos = [], set()
    for v in cur.values():
        t = trigramas([x for x, _ in v])
        n = max(claves, key=lambda k: len(claves[k] & t))
        if len(claves[n] & t) / max(1, len(t)) > .35 and n not in vistos:
            vistos.add(n)
            G.append(vector([x for x, _ in v], [p for _, p in v]))
    G = np.array(G)
    aj, autores = [], []
    for r in adso:
        if r['autor'] != 'Gongora' and r['n_versos'] == 14 and all(r['met']):
            aj.append(vector(r['versos'], r['met']))
            autores.append(r['autor'])
    aj, autores = np.array(aj), np.array(autores)

    def modelo2(X, lam=.1):
        m, d = X.mean(0), X.std(0) + 1e-9
        Z = (X - m) / d
        return m, d, np.linalg.inv((1 - lam) * np.cov(Z.T, bias=True) + lam * np.eye(Z.shape[1]))

    def dist2(f, q):
        z = (f - q[0]) / q[1]
        return float(np.sqrt(z @ q[2] @ z))
    dg = np.array([dist2(G[i], modelo2(np.delete(G, i, 0))) for i in range(len(G))])
    q = modelo2(G)
    da = np.array([dist2(f, q) for f in aj])
    lim = np.percentile(dg, 95)
    auc = roc_auc_score(np.r_[np.zeros(len(dg)), np.ones(len(da))], np.r_[dg, da])
    out['auc'] = round(float(auc), 3)
    print(f'Referencia limpia (n={len(G)}): AUC frente a {len(da)} sonetos ajenos = {auc:.3f}  (0,5 = cara o cruz)')
    for a in ('Quevedo', 'LopeDeVega', 'JuanDeTassisYPeralta'):
        out[f'dentro_P95_{a}'] = round(float(np.mean(da[autores == a] <= lim)), 3)
        print(f'   {a}: {np.mean(da[autores == a] <= lim):.0%} dentro del rango «gongorino»')
    return out


# ─────────────────────────────── principal ───────────────────────────────────
def main():
    ap = argparse.ArgumentParser(description='Verificación de autoría de sonetos de Góngora con impostores')
    ap.add_argument('--carreira', required=True)
    ap.add_argument('--adso', required=True)
    ap.add_argument('--eval', nargs='*', default=['449', '439'], help='números de Carreira, o «probables»')
    ap.add_argument('--texto', help='fichero con un soneto nuevo, un verso por línea')
    ap.add_argument('--v7', help='ruta a gongora_v7.py para auditarla (requiere --curado)')
    ap.add_argument('--curado', help='gongora_escansion_curada.csv')
    ap.add_argument('--json', default='gongora_v8.json')
    a = ap.parse_args()

    C = leer_carreira(a.carreira)
    adso = leer_adso(a.adso)
    seg = [n for n in C if C[n]['sec'] == 'segura']
    reg = [{'autor': 'Gongora', 'versos': C[n]['versos'], 'n': n} for n in seg]
    reg += [r for r in adso if r['autor'] != 'Gongora' and r['n_versos'] == 14]
    rep = repetidos(reg)
    reg = [r for i, r in enumerate(reg) if i not in rep]
    T = [normalizar(r['versos']) for r in reg]
    A = np.array([r['autor'] for r in reg])
    G = A == 'Gongora'
    for n, i in RESCATE.items():
        C.setdefault(n, {'sec': 'probable', 'fecha': '?', 'versos': next(r['versos'] for r in adso if r['id'] == i)})
    if a.eval == ['probables']:
        ev = sorted(n for n in C if C[n]['sec'] == 'probable')
    else:
        ev = [int(x) for x in a.eval]
    casos = [(f'C{n}', C[n]['versos']) for n in ev]
    if a.texto:
        casos.append(('texto', [l.strip() for l in open(a.texto, encoding='utf-8') if l.strip()][:14]))

    q, qn = registro(T, A, [normalizar(v) for _, v in casos])
    gs, xs = G & (q > UMBRAL_SATIRICO), ~G & (q > UMBRAL_SATIRICO)
    ojo = np.array([r.get('n') in SATIRICOS for r in reg])
    print(f'Góngora seguro: {G.sum()} ({gs.sum()} satíricos) · ajenos: {(~G).sum()} de {len(set(A)) - 1} autores '
          f'({xs.sum()} satíricos) · repetidos excluidos: {len(rep)}')
    print(f'Etiqueta satírica frente a la lista a ojo de Góngora: AUC {roc_auc_score(ojo[G], q[G]):.3f}')

    # tres repartos distintos: la media amortigua el azar de los pliegues
    # y dos familias de rasgos con el mismo peso, cada una en desviaciones típicas de los sonetos ajenos
    P = {}
    for fam in FAMILIAS:
        S = [puntuar(T, G, repartir(A, G, SEMILLA + k), [normalizar(v) for _, v in casos], fam) for k in range(3)]
        x, y = np.mean([x for x, _ in S], 0), np.mean([y for _, y in S], 0)
        P[fam] = (x - x[~G].mean()) / x[~G].std(), (y - x[~G].mean()) / x[~G].std()
    s, sn = np.mean([x for x, _ in P.values()], 0), np.mean([y for _, y in P.values()], 0)
    auc = roc_auc_score(G, s)
    m = gs | xs
    auc_s = roc_auc_score(G[m], s[m])
    print(f'AUC con autores no vistos: {auc:.3f} en general · {auc_s:.3f} entre satíricos')
    for fam, (x, _) in P.items():
        print(f'   solo {fam}: {roc_auc_score(G, x):.3f} · {roc_auc_score(G[m], x[m]):.3f}')
    print()
    print('RV: cuántas veces más probable es esta puntuación si el soneto es de Góngora que si no lo es.')
    print('(tope: 100 en general, 20 entre satíricos; S = satírico según la regla común)')
    res = []
    for i, ((id_, v), x, qx) in enumerate(zip(casos, sn, qn)):
        g = razon(s[G], s[~G], x, A[~G], tope=100)
        t = razon(s[gs], s[xs], x, A[xs], tope=20)
        # RV satírica de cada familia por separado: si se contradicen, el resultado no es firme
        por = {fam: round(float(np.clip(densidad(z[gs], zn[i]) / max(densidad(z[xs], zn[i]), 1e-9), 1 / 20, 20)), 2) for fam, (z, zn) in P.items()}
        res.append({'id': id_, 'incipit': v[0], 'puntuacion': round(float(x), 2),
                    'gongora_igual_o_menor': round(float(np.mean(s[G] <= x)), 3),
                    'ajenos_igual_o_mayor': round(float(np.mean(s[~G] >= x)), 3),
                    'satirico': bool(qx > UMBRAL_SATIRICO),
                    'RV_general': [round(float(q), 2) for q in g], 'RV_satirico': [round(float(q), 2) for q in t], 'RV_satirico_por_familia': por})
        marca = 'S' if qx > UMBRAL_SATIRICO else ' '
        print(f'{id_:6s} general {g[0]:6.2f} [{g[1]:.2f}–{g[2]:.2f}]   satírico {t[0]:5.2f} [{t[1]:.2f}–{t[2]:.2f}] {marca}  car. {por["caracteres"]:5.2f} pal. {por["palabras"]:5.2f}  {v[0]}')
    sal = {'auc': round(float(auc), 3), 'auc_satirico': round(float(auc_s), 3), 'n_gongora': int(G.sum()),
           'n_ajenos': int((~G).sum()), 'resultados': res}
    if a.v7 and a.curado:
        sal['auditoria_v7'] = auditar_v7(a.v7, a.curado, C, adso)
    json.dump(sal, open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'\n→ {a.json}')


if __name__ == '__main__':
    main()
