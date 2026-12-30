#!/bin/bash
# Pruebas de la v8: ediciones, potencia y familias de rasgos (unos 25 min).
# Uso: ejecutar.sh CARPETA_DATOS CARPETA_SALIDA
#   CARPETA_DATOS contiene gongora_obra-poetica.txt, corpus/adso y corpus/rantanplan
set -e
export GONGORA_DATOS=$(realpath "$1") OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
AQUI=$(dirname "$(realpath "$0")"); mkdir -p "$2"; cd "$2"
python3 "$AQUI/prep.py"
for m in orig carr adso; do for k in 0 1 2; do echo "$m $k"; done; done | xargs -P3 -L1 python3 "$AQUI/corre.py"
python3 "$AQUI/cotejo.py" > cotejo.txt & python3 "$AQUI/duplicados.py" > duplicados.txt &
python3 "$AQUI/analiza.py" > ediciones.txt & python3 "$AQUI/potencia.py" > potencia.txt & wait
python3 "$AQUI/candidatos.py" > candidatos.txt

# Familias de rasgos: n-gramas y Fourier
python3 "$AQUI/capas_prep.py"
seq 0 2 | xargs -P3 -I{} python3 "$AQUI/capas_escandir.py" {} 3
python3 "$AQUI/capas_edicion.py"
printf '%s\n' n_car_2_4 n_car_3_5 n_palabras n_gram_orden n_enmascarado n_gramaticales n_vocales n_rima n_acentos c_raras \
  f_acento_amp f_acento_fase f_acento_2d f_fonico_fase f_fonico_cruzado f_letras f_entre_versos f_todo \
  "n_car_2_4 sat" "n_gramaticales sat" "n_enmascarado sat" x_fonico_frec x_fonico_ritmo x_vocales_ritmo x_palabra_ritmo \
  x_trabada_ritmo x_perfil x_cruzado_ritmo x_letras_frec x_letras_ritmo | xargs -P3 -L1 python3 "$AQUI/capas.py" > capas.txt
for e in carr adso; do for c in n_car_2_4 n_palabras f_fonico_fase f_todo; do echo "$e $c"; done; done |
  xargs -P3 -L1 bash -c 'EDICION=$1 python3 "$0/capas.py" $2' "$AQUI" > capas_edicion.txt
python3 "$AQUI/capas_analiza.py" > capas_analisis.txt & python3 "$AQUI/capas_palabras.py" > capas_palabras.txt & wait
printf '%s\n' LopeDeVega Quevedo FernandoDeHerrera GutierreDeCetina JuanDeTassisYPeralta ArgensolaBartolome JosephDeLitalaYCastelvi \
  FcodeBorja PedroSotoDeRojas LuisDeUlloaYPereira | xargs -P3 -L1 python3 "$AQUI/capas_otros.py" > capas_otros.txt

# Duelos: Góngora contra un solo poeta, y control de edición
printf '%s\n' LopeDeVega Quevedo FernandoDeHerrera GutierreDeCetina JuanDeTassisYPeralta ArgensolaBartolome JosephDeLitalaYCastelvi \
  FcodeBorja PedroSotoDeRojas LuisDeUlloaYPereira | xargs -P3 -L1 python3 "$AQUI/capas_duelos.py" > duelos.txt
for a in Quevedo JuanDeTassisYPeralta JosephDeLitalaYCastelvi; do for e in carr adso; do echo "$e $a"; done; done |
  xargs -P3 -L1 bash -c 'EDICION=$1 python3 "$0/capas_duelos.py" $2' "$AQUI" > duelos_edicion.txt

# ¿Es el 470 del Góngora joven?
for r in 0 1 2; do for m in sin_joven sin_maduro solo_joven; do echo $m $r; done; done | xargs -P3 -L1 python3 "$AQUI/capas_joven.py"
python3 "$AQUI/capas_joven.py" resumen > joven.txt
