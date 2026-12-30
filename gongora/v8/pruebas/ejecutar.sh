#!/bin/bash
# Prueba de ediciones y de potencia de la v8 (unos 3 min).
# Uso: ejecutar.sh CARPETA_DATOS CARPETA_SALIDA
#   CARPETA_DATOS contiene gongora_obra-poetica.txt y corpus/adso
set -e
export GONGORA_DATOS=$(realpath "$1") OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
AQUI=$(dirname "$(realpath "$0")"); mkdir -p "$2"; cd "$2"
python3 "$AQUI/prep.py"
for m in orig carr adso; do for k in 0 1 2; do echo "$m $k"; done; done | xargs -P3 -L1 python3 "$AQUI/corre.py"
python3 "$AQUI/cotejo.py" > cotejo.txt & python3 "$AQUI/duplicados.py" > duplicados.txt &
python3 "$AQUI/analiza.py" > ediciones.txt & python3 "$AQUI/potencia.py" > potencia.txt & wait
python3 "$AQUI/candidatos.py" > candidatos.txt
