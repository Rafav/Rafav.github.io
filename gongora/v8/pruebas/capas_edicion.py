"""Versión ADSO de los sonetos seguros de Góngora que están en las dos ediciones → edicion.pkl"""
import pickle
from comun import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gongora_ritmo import cargar_rantanplan
D = pickle.load(open('datos_capas.pkl', 'rb')); esc = cargar_rantanplan(os.path.join(os.environ['GONGORA_DATOS'], 'corpus/rantanplan'))
fila = {n: i for i, n in enumerate(D['N']) if n}
E = {fila[n]: (r['versos'], esc(r['versos'])) for n, r in par.items() if n in fila}
pickle.dump(E, open('edicion.pkl', 'wb')); print(len(E))
