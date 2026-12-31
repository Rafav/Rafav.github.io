#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_gongora.py — Pruebas automáticas de la v8.

  python3 -m unittest                                       sin datos: solo la lógica (segundos)
  GONGORA_DATOS=datos python3 -m unittest                   además, los lectores y la escansión (1 min)
  GONGORA_DATOS=datos GONGORA_COMPLETO=1 python3 -m unittest    además, las cifras publicadas (3-4 min)

`datos` contiene gongora_obra-poetica.txt, corpus/adso y corpus/rantanplan, como en pruebas/ejecutar.sh.
Lo que no se puede probar por falta de datos sale como «skipped», no como correcto.
"""
import collections, csv, functools, json, os, re, subprocess, sys, tempfile, unittest
from unittest import mock

import numpy as np

import gongora_fecha as fecha
import gongora_ritmo as ritmo
import gongora_v8 as v8

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.abspath(os.environ['GONGORA_DATOS']) if os.environ.get('GONGORA_DATOS') else ''
CARREIRA, ADSO, RANTANPLAN = (os.path.join(DATOS, *p) for p in
                              (('gongora_obra-poetica.txt',), ('corpus', 'adso'), ('corpus', 'rantanplan')))
COMPLETO = os.environ.get('GONGORA_COMPLETO') == '1'
con_datos = unittest.skipUnless(DATOS, 'falta GONGORA_DATOS')

SONETO = '''Mientras por competir con tu cabello,
oro bruñido al sol relumbra en vano;
mientras con menosprecio en medio el llano
mira tu blanca frente el lilio bello;
mientras a cada labio, por cogello,
siguen más ojos que al clavel temprano,
y mientras triunfa con desdén lozano
del luciente cristal tu gentil cuello,
goza cuello, cabello, labio y frente,
antes que lo que fue en tu edad dorada
oro, lilio, clavel, cristal luciente,
no sólo en plata o víola troncada
se vuelva, mas tú y ello juntamente
en tierra, en humo, en polvo, en sombra, en nada.'''.split('\n')


@functools.lru_cache(None)
def carreira():
    return v8.leer_carreira(CARREIRA)


@functools.lru_cache(None)
def adso():
    return v8.leer_adso(ADSO)


# ─────────────────────────────── sin datos ───────────────────────────────────
class Texto(unittest.TestCase):
    def test_la_edicion_no_cuenta(self):
        """Tildes, mayúsculas, puntuación y grafías antiguas no cambian el texto que ve el modelo."""
        self.assertEqual(v8.normalizar(['¡Agora, el MESMO  cielo escuro!']), v8.normalizar(['ahora el mismo cielo oscuro']))
        self.assertEqual(v8.normalizar(['propria invidia']), 'propia envidia')

    def test_las_grafias_solo_al_principio_de_palabra(self):
        self.assertEqual(v8.normalizar(['cansina']), 'cansina')      # contiene «ansi»

    def test_reconoce_un_soneto(self):
        self.assertEqual(v8.forma_soneto(SONETO), 18)
        self.assertLess(v8.forma_soneto(SONETO[1:] + SONETO[:1]), 11)

    def test_silabas(self):
        self.assertEqual(v8.silabas('mientras por competir con tu cabello'), 11)
        self.assertEqual(v8.silabas('la dulce voz'), 5)              # final agudo: una más


class Autoria(unittest.TestCase):
    def setUp(self):
        self.autores = np.array(['Gongora'] * 25 + [f'a{i % 23}' for i in range(300)])
        self.es_g = self.autores == 'Gongora'

    def test_ningun_autor_a_los_dos_lados(self):
        """Cada autor ajeno va entero a un pliegue; si no, el examen no sería con autores no vistos."""
        for semilla in range(5):
            p = v8.repartir(self.autores, self.es_g, semilla)
            for a in set(self.autores) - {'Gongora'}:
                self.assertEqual(len(set(p[self.autores == a])), 1)
            self.assertEqual(set(p[self.es_g]), set(range(v8.PLIEGUES)))
            self.assertEqual(set(p[~self.es_g]), set(range(v8.PLIEGUES)))

    def test_puntua_lo_que_no_ha_visto(self):
        """El vectorizador de cada pliegue no recibe ninguno de los textos que puntúa."""
        textos = [f'{"sol cristal" if g else "vino queso"} t{i}' for i, g in enumerate(self.es_g)]
        pliegue, vistos, original = v8.repartir(self.autores, self.es_g), [], v8.vectorizador

        def espia(familia):
            v = original(familia)
            ajusta = v.fit_transform
            v.fit_transform = lambda X: (vistos.append(set(X)), ajusta(X))[1]
            return v
        with mock.patch.object(v8, 'vectorizador', espia):
            s, sn = v8.puntuar(textos, self.es_g, pliegue, ['sol cristal', 'vino queso'], 'palabras')
        self.assertEqual(len(vistos), v8.PLIEGUES)
        for k, tr in enumerate(vistos):
            self.assertEqual(tr, {t for t, p in zip(textos, pliegue) if p != k})
        self.assertGreater(s[self.es_g].min(), s[~self.es_g].max())
        self.assertGreater(sn[0], sn[1])

    def test_gongora_no_entrena_la_etiqueta_satirica(self):
        textos = [('mula vino dama' if i % 2 else 'sol cielo dama') for i in range(len(self.autores))]
        filas, original = [], v8.LogisticRegression

        class Espia(original):
            def fit(self, X, y):
                filas.append(X.shape[0])
                return super().fit(X, y)
        with mock.patch.object(v8, 'LogisticRegression', Espia):
            v8.registro(textos, self.autores)
        ajenos = collections.Counter(self.autores[~self.es_g])
        # orden alfabético: «Gongora» va primero, y su modelo aprende de todos los ajenos
        self.assertEqual(filas, [300] + [300 - ajenos[a] for a in sorted(ajenos)])

    def test_repetidos(self):
        otro = [f'verso{i} de{i} otra{i} cosa{i} distinta{i}' for i in range(14)]
        self.assertEqual(v8.repetidos([{'versos': SONETO}, {'versos': otro}, {'versos': SONETO}]), {2: 0})

    def test_razon_de_verosimilitud(self):
        rng = np.random.RandomState(0)
        g, a = rng.normal(2, 1, 200), rng.normal(-2, 1, 400)
        autores = np.array([f'a{i % 20}' for i in range(400)])
        favor, contra, nada = (v8.razon(g, a, x, autores, tope=20, B=100) for x in (2, -2, 0))
        self.assertEqual(favor[0], 20)                               # el tope
        self.assertEqual(contra[0], 1 / 20)
        self.assertTrue(1 / 3 < nada[0] < 3)
        for rv, bajo, alto in (favor, contra, nada):
            self.assertTrue(bajo <= rv <= alto)


class Fecha(unittest.TestCase):
    def test_ano(self):
        self.assertEqual([fecha.ano(x) for x in ('1585', '¿1613?', 'ant. 1610', '¿?')], [1585, 1613, 1610, None])

    def test_deja_fuera_el_ano_entero(self):
        """Al fechar un año, no se aprende de ningún texto de ese año, sea soneto o no."""
        textos = [f'soneto{i}' for i in range(6)]
        anos = np.array([1590, 1590, 1600, 1600, 1610, 1610])
        otros = [('romance1590', 1590, 2), ('romance1600', 1600, 2)]
        with mock.patch.object(fecha, 'caracteres', side_effect=lambda t, n, m: (np.eye(len(t)), np.zeros((len(n), len(t))))) as c, \
                mock.patch.object(fecha, 'regresion') as r:
            fecha.fechar(textos, anos, otros, ['x'], fuera=1600)
        self.assertEqual(c.call_args[0][0], ['soneto0', 'soneto1', 'soneto4', 'soneto5', 'romance1590'])
        self.assertNotIn(1600, r.call_args[0][1])

    def test_regresion_recupera_una_tendencia(self):
        x = np.linspace(-1, 1, 40)[:, None]
        p = fecha.regresion(x @ x.T, 1600 + 20 * x[:, 0], np.zeros(40, int), np.array([[-.5], [.5]]) @ x.T)
        np.testing.assert_allclose(p, [1590, 1610], atol=1)


class Fourier(unittest.TestCase):
    HEROICO, MELODICO = '01000100010', '00100100010'                 # 2-6-10 y 3-6-10

    def test_posiciones(self):
        self.assertEqual(ritmo.posiciones(self.HEROICO), '2-6-10')

    def test_la_fase_guarda_el_lugar_del_acento(self):
        """Desplazar los acentos no cambia la amplitud, pero sí la fase."""
        a, b = ritmo.fourier([self.HEROICO]), ritmo.fourier(['0' + self.HEROICO[:-1]])
        np.testing.assert_allclose(np.abs(a), np.abs(b), atol=1e-9)
        self.assertGreater(np.abs(a - b).max(), .5)

    def test_misma_informacion_que_el_perfil(self):
        """De las 11 cifras se recupera el perfil acentual."""
        P = [self.HEROICO, self.MELODICO]
        r = ritmo.rasgos(P)
        self.assertEqual(len(r), 11)
        perfil = np.fft.irfft(r[:6] + 1j * np.r_[0, r[6:]], 11)
        np.testing.assert_allclose(perfil, np.mean([[int(c) for c in p] for p in P], 0), atol=1e-9)


class Escansion(unittest.TestCase):
    def test_csv_curado(self):
        with open(os.path.join(AQUI, 'gongora_escansion_curada_v8.csv'), encoding='utf-8-sig') as f:
            filas = list(csv.DictReader(f, delimiter=';'))
        por_soneto = collections.defaultdict(list)
        for r in filas:
            por_soneto[r['corpus'], r['soneto_n']].append(int(r['verso_n']))
            self.assertRegex(r['patron_binario'], r'^[01]+$')
            self.assertEqual(len(r['patron_binario']), int(r['sil_metricas']), r['texto'])
        self.assertEqual(len(por_soneto), 116)
        for clave, versos in por_soneto.items():
            self.assertEqual(versos, list(range(1, len(versos) + 1)), clave)
            self.assertIn(len(versos), (14, 16), clave)              # 16: con estrambote


# ─────────────────────────────── con datos ───────────────────────────────────
@con_datos
class Lectores(unittest.TestCase):
    def test_carreira(self):
        C = carreira()
        self.assertEqual(collections.Counter(c['sec'] for c in C.values()), {'segura': 167, 'probable': 26})
        self.assertTrue(all(len(c['versos']) == 14 for c in C.values()))
        # los probables (419-477) no pueden colarse en el entrenamiento
        self.assertTrue(all((n >= 419) == (c['sec'] == 'probable') for n, c in C.items()))
        self.assertLessEqual(v8.SATIRICOS, set(C))

    def test_sonetos_delicados(self):
        C = carreira()
        self.assertIn('gofo', v8.palabras(C[449]['versos'][6]))      # «gofo», no «golfo»
        self.assertEqual(C[449]['fecha'], '¿1613?')
        self.assertEqual(C[466]['versos'][-1], 'volar no vio esta vez al buey barbado.')   # sin el 466 bis
        self.assertEqual(C[470]['versos'][0], 'No de la sangre de la diosa bella')

    def test_adso(self):
        A = adso()
        self.assertEqual(len({r['autor'] for r in A}), 52)           # Góngora y otros 51
        rescate = {r['id']: r for r in A if r['id'] in v8.RESCATE.values()}
        self.assertEqual(set(rescate), set(v8.RESCATE.values()))
        self.assertFalse(set(v8.RESCATE) & set(carreira()))          # si OBVIL los arregla, sobra RESCATE

    def test_otras_formas(self):
        o = fecha.leer_otros(CARREIRA, carreira())
        self.assertEqual(len(o), 655)
        self.assertEqual({c for _, _, c in o}, {1, 2})
        self.assertTrue(all(fecha.VIDA[0] <= a <= fecha.VIDA[1] for _, a, _ in o))


@con_datos
class Rantanplan(unittest.TestCase):
    def test_acierto(self):
        """Coincide con los versos de ADSO revisados a mano en más del 93 %."""
        r = ejecutar('gongora_ritmo.py', '--rantanplan', RANTANPLAN, '--adso', ADSO, '--validar')
        salida, _ = r.communicate()
        self.assertEqual(r.returncode, 0, salida)
        m = re.search(r'(\d+) versos: .* ([\d.]+) %', salida)
        self.assertGreater(int(m.group(1)), 10000)
        self.assertGreater(float(m.group(2)), 93)


# ─────────────────────────────── cifras publicadas ───────────────────────────
def ejecutar(programa, *args):
    return subprocess.Popen([sys.executable, '-B', os.path.join(AQUI, programa), *args], text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


@con_datos
@unittest.skipUnless(COMPLETO, 'falta GONGORA_COMPLETO=1')
class CifrasPublicadas(unittest.TestCase):
    """Las del informe. Si una cambia a propósito, hay que cambiarla también en los documentos."""
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as t:
            a, f = os.path.join(t, 'a.json'), os.path.join(t, 'f.json')
            pr = [ejecutar('gongora_v8.py', '--carreira', CARREIRA, '--adso', ADSO, '--eval', '449', '439', '443', '470', '--json', a),
                  ejecutar('gongora_fecha.py', '--carreira', CARREIRA, '--eval', '449', '439', '470', '--json', f)]
            for p in pr:                                             # a la vez: tarda lo que el más lento
                salida, _ = p.communicate()
                if p.returncode:
                    raise RuntimeError(salida)
            with open(a, encoding='utf-8') as x, open(f, encoding='utf-8') as y:
                cls.autoria, cls.fechas = json.load(x), json.load(y)

    def test_corpus(self):
        self.assertEqual((self.autoria['n_gongora'], self.autoria['n_ajenos']), (167, 4861))

    def test_auc(self):
        self.assertAlmostEqual(self.autoria['auc'], .972, delta=.003)
        self.assertAlmostEqual(self.autoria['auc_satirico'], .942, delta=.005)

    def test_razones(self):
        esperado = {'C449': (.76, .94), 'C439': (.57, .65), 'C443': (.89, 1.13), 'C470': (.06, .05)}
        self.assertEqual({r['id'] for r in self.autoria['resultados']}, set(esperado))
        for r in self.autoria['resultados']:
            for clave, x in zip(('RV_general', 'RV_satirico'), esperado[r['id']]):
                with self.subTest(soneto=r['id'], rv=clave):
                    self.assertAlmostEqual(r[clave][0], x, delta=max(.02, .05 * x))

    def test_fechas(self):
        self.assertAlmostEqual(self.fechas['error_medio'], 7.8, delta=.15)
        self.assertAlmostEqual(self.fechas['margen_80'], 13, delta=.6)
        for r, x in zip(self.fechas['resultados'], (1613, 1600, 1614)):
            with self.subTest(soneto=r['id']):
                self.assertAlmostEqual(r['ano'], x, delta=1)


if __name__ == '__main__':
    unittest.main()
