"""Escande con Rantanplan los sonetos de datos_capas.pkl. Uso: capas_escandir.py i n (parte i de n)."""
import os, pickle, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from gongora_ritmo import cargar_rantanplan
esc = cargar_rantanplan(os.path.join(os.environ['GONGORA_DATOS'], 'corpus/rantanplan'))
i, n = int(sys.argv[1]), int(sys.argv[2])
V = pickle.load(open('datos_capas.pkl', 'rb'))['V']
out = {}
for j in range(i, len(V), n):
    try:
        out[j] = esc(V[j])
    except Exception:
        out[j] = [''] * 14
pickle.dump(out, open(f'esc_{i}.pkl', 'wb'))
print(i, len(out), sum(len(p) != 11 for x in out.values() for p in x))
