#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gongora_ritmo.py — Escansión con Rantanplan y Fourier con fase.

Por qué
  · El motor v5.2 acierta 6 de cada 10 versos de los que ADSO trae revisados a mano. Rantanplan, más de 9.
  · La v7 usaba la amplitud del espectro, que no guarda en qué sílaba cae el acento: un heroico (2-6-10) y un
    melódico (3-6-10) daban las mismas cifras. La fase sí lo guarda.

Qué da
  · El patrón de acentos de cada verso.
  · Por soneto, la media de los coeficientes complejos: 11 cifras que dicen cuánto pesa cada ritmo y dónde cae.
    Llevan la misma información que el perfil acentual, ni más ni menos.

Rantanplan es del proyecto POSTDATA (UNED), con licencia Apache 2.0. Pide spaCy 2.2.4, una versión de 2020. Aquí se
usa su código sin tocarlo, con una lista de palabras gramaticales en lugar del etiquetador. Mide el resultado con --validar.

Uso
  git clone --depth 1 https://github.com/linhd-postdata/rantanplan
  python3 gongora_ritmo.py --rantanplan rantanplan --texto soneto.txt                      (un verso por línea)
  python3 gongora_ritmo.py --rantanplan rantanplan --carreira gongora_obra-poetica.txt --csv escansion.csv
  python3 gongora_ritmo.py --rantanplan rantanplan --adso adso --validar

Dependencias: numpy; para --carreira, gongora_v8.py en la misma carpeta (y scikit-learn)
"""
import argparse, csv, glob, os, re, sys, types, unicodedata
import xml.etree.ElementTree as ET

import numpy as np

# Clase de las palabras gramaticales, con las etiquetas que Rantanplan espera de spaCy. El resto se trata como tónico.
CLASES = {
    'ADP__': 'a ante bajo cabe con contra de desde en entre hacia hasta para por sin so sobre tras al del',
    'CCONJ__': 'y e o u ni mas pero sino empero',
    'SCONJ__': 'que si porque pues aunque como cuando mientras donde do adonde conque',
    'DET__PronType=Art|Definite=Def': 'el la los las lo',
    'DET__PronType=Art|Definite=Ind': 'un una unos unas',
    'DET__Poss=Yes': 'mi mis tu tus su sus nuestro nuestra nuestros nuestras vuestro vuestra vuestros vuestras',
    'DET__PronType=Rel': 'cuyo cuya cuyos cuyas',
    'DET__PronType=Dem': 'este esta estos estas ese esa esos esas aquel aquella aquellos aquellas esto eso aquello '
                         'aqueste aquesta aquestos aquestas',
    'PRON__PronType=Obj': 'me te se le les nos os',
    'PRON__PronType=Prs': 'yo tú él ella ellos ellas mí ti sí nosotros vosotros nosotras vosotras vos',
    'PRON__PronType=Rel': 'quien quienes cual cuales',
    'PRON__PronType=Int': 'qué quién quiénes cuál cuáles',
    'ADV__': 'no ya más muy bien mal aquí allí ahí allá acá nunca siempre así hoy aún aun tan casi luego antes después '
             'tarde jamás tanto cuanto cuán cuan'}


# ─────────────────────────────── escansión ───────────────────────────────────
def cargar_rantanplan(carpeta):
    """Devuelve escandir(versos) → ['01000100010', …]. `carpeta`: clon de linhd-postdata/rantanplan."""
    clase = {w: k for k, s in CLASES.items() for w in s.split()}

    class Doc(list):
        pass

    def modulo(nombre, **cosas):                             # sustitutos mínimos de spaCy: solo lo que se importa
        sys.modules[nombre] = types.ModuleType(nombre)
        sys.modules[nombre].__dict__.update(cosas)

    def sin_acento(s):
        return ''.join(c for c in unicodedata.normalize('NFD', s) if c not in '\u0300\u0301')
    modulo('spacy')
    modulo('spacy.tokens', Doc=Doc)
    modulo('spacy.tokenizer', Tokenizer=object)
    modulo('spacy_affixes', AffixesMatcher=object)
    modulo('spacy_affixes.utils', AFFIXES_SUFFIX='suffix', load_affixes=dict, strip_accents=sin_acento)
    sys.path.insert(0, os.path.join(carpeta, 'src'))
    from rantanplan.core import _get_scansion

    class Palabra:
        def __init__(self, t):
            w = t.lower()
            self.text = self.orth_ = t
            self.is_alpha = t.isalpha()
            self._ = types.SimpleNamespace(affixes_length=0)
            if self.is_alpha:
                self.tag_ = clase.get(w) or ('ADV__' if w.endswith('mente') and len(w) > 5 else 'NOUN__')
            else:
                self.tag_ = 'SPACE__' if '\n' in t else 'PUNCT__'
            self.pos_ = self.tag_.split('__')[0]

    def escandir(versos, silabas=11):
        d = Doc()
        for v in versos:
            v = v.replace('ï', 'i').replace('Ï', 'I')        # la diéresis es del editor
            d += [Palabra(t) for t in re.findall(r'[^\W\d_]+|[^\w\s]', v)] + [Palabra('\n')]
        r = _get_scansion(d, rhythmical_lengths=[silabas] * len(versos))
        return [''.join('1' if c == '+' else '0' for c in x['rhythm']['stress']) for x in r]
    return escandir


def posiciones(patron):
    return '-'.join(str(i + 1) for i, c in enumerate(patron) if c == '1')


# ─────────────────────────────── Fourier ─────────────────────────────────────
def fourier(patrones):
    """Media de los coeficientes complejos f0-f5 de los versos de 11 sílabas. No promedies amplitudes: pierdes el dónde."""
    P = np.array([[int(c) for c in p] for p in patrones if len(p) == 11], float)
    return np.fft.fft(P, axis=1).mean(0)[:6]


def rasgos(patrones):
    """Las 11 cifras para un clasificador: parte real de f0-f5 e imaginaria de f1-f5."""
    X = fourier(patrones)
    return np.r_[X.real, X.imag[1:]]


# ─────────────────────────────── validación ──────────────────────────────────
def validar(escandir, adso):
    """Versos cuyo patrón entero coincide con el de los sonetos de ADSO revisados a mano."""
    ok = n = sonetos = 0
    for f in sorted(glob.glob(os.path.join(adso, '*', '*.xml'))):
        crudo = open(f, encoding='utf-8', errors='replace').read()
        if 'have been manually che' not in crudo:
            continue
        ls = [(re.sub(r'\s+', ' ', ''.join(l.itertext())).strip(), l.get('met') or '')
              for l in ET.fromstring(crudo.encode('utf-8')).iter('{http://www.tei-c.org/ns/1.0}l')]
        ls = [(t, m.replace('+', '1').replace('-', '0')) for t, m in ls if t][:14]
        if len(ls) < 14:
            continue
        sonetos += 1
        for (_, m), p in zip(ls, escandir([t for t, _ in ls])):
            if len(m) == 11:
                n, ok = n + 1, ok + (m == p)
    print(f'{sonetos} sonetos revisados a mano, {n} versos: coincide el patrón entero en el {100 * ok / n:.1f} %')


# ─────────────────────────────── principal ───────────────────────────────────
def main():
    ap = argparse.ArgumentParser(description='Escansión con Rantanplan y Fourier con fase')
    ap.add_argument('--rantanplan', required=True, help='carpeta del clon de linhd-postdata/rantanplan')
    ap.add_argument('--texto', help='fichero con un soneto, un verso por línea')
    ap.add_argument('--carreira', help='gongora_obra-poetica.txt: escande los sonetos de la edición')
    ap.add_argument('--csv', default='escansion_rantanplan.csv', help='salida de --carreira')
    ap.add_argument('--adso', help='carpeta del corpus ADSO, para --validar')
    ap.add_argument('--validar', action='store_true')
    a = ap.parse_args()
    escandir = cargar_rantanplan(a.rantanplan)

    if a.texto:
        v = [l.strip() for l in open(a.texto, encoding='utf-8') if l.strip()]
        P = escandir(v)
        for t, p in zip(v, P):
            print(f'{posiciones(p):14s} {t}' + ('' if len(p) == 11 else f'   ← {len(p)} sílabas'))
        X = fourier(P)
        print('\n          ' + ''.join(f'{f"f{k}":>8s}' for k in range(6)))
        print('amplitud  ' + ''.join(f'{x:8.2f}' for x in np.abs(X)))
        print('fase      ' + ''.join(f'{x:7.0f}°' for x in np.degrees(np.angle(X))))
    if a.carreira:
        from gongora_v8 import leer_carreira
        C = leer_carreira(a.carreira)
        with open(a.csv, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f, delimiter=';')
            w.writerow(['carreira_n', 'seccion', 'fecha', 'verso_n', 'texto', 'patron_binario', 'pos_tonicas'])
            for n, c in C.items():
                for i, (t, p) in enumerate(zip(c['versos'], escandir(c['versos'])), 1):
                    w.writerow([n, c['sec'], c['fecha'], i, t, p, posiciones(p)])
        print(f'{len(C)} sonetos → {a.csv}')
    if a.validar:
        validar(escandir, a.adso or sys.exit('--validar necesita --adso'))


if __name__ == '__main__':
    main()
