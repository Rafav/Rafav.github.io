# Góngora v8: ¿apoya el estilo que un soneto sea de Góngora?

Compara un soneto con los 167 que Antonio Carreira da por seguros y con 4.861 de otros 51 poetas de su tiempo. No da un veredicto: da una **razón de verosimilitud** (RV) con su margen. Además, estima el año del soneto y analiza su ritmo.

Sustituye a la [v7](../v7), que medía la distancia al centro de Góngora. Esa distancia no distingue autores: un soneto de Quevedo puede estar igual de cerca.

## Qué se puede esperar

| | En general | Entre satíricos |
|---|--:|--:|
| Capacidad de distinguir a Góngora (AUC) | 0,97 | 0,94 |

El **AUC** es la probabilidad de que el método puntúe más alto un soneto de Góngora que uno ajeno, tomados ambos al azar: 0,5 es cara o cruz; 1, acertar siempre. Está medido con autores que el modelo no ha visto.

**Reconoce bien a Góngora en conjunto, pero no basta para resolver un soneto suelto.** Una de cada cuatro sátiras seguras de Góngora da un resultado que no decide nada, y la mitad de las sátiras ajenas pasa sin aviso. Los testimonios manuscritos pesan más.

Los resultados y sus límites están en el [informe](informe_gongora_v8.md).

## Instalar

Hace falta Python 3.

```
pip install numpy scikit-learn
mkdir -p datos/corpus
git clone --depth 1 https://github.com/bncolorado/CorpusSonetosSigloDeOro datos/corpus/adso
git clone --depth 1 https://github.com/linhd-postdata/rantanplan datos/corpus/rantanplan
```

Falta un fichero que **no se incluye aquí**: `datos/gongora_obra-poetica.txt`, la edición de Carreira en texto plano. Procede de la [edición digital de OBVIL](https://obtic.huma-num.fr/obvil-web/corpus/gongora/html/gongora_obra-poetica.html), cuya licencia (CC BY-NC-ND) no permite distribuir versiones modificadas. El lector depende de los márgenes y las cabeceras de ese texto: otra conversión puede no servir. Las pruebas con datos lo comprueban.

No subas la carpeta `datos/` al repositorio.

## Usar

### Autoría (3 min)

```
python3 gongora_v8.py --carreira datos/gongora_obra-poetica.txt --adso datos/corpus/adso --eval 449 470
python3 gongora_v8.py --carreira datos/gongora_obra-poetica.txt --adso datos/corpus/adso --texto soneto.txt
```

`--eval` admite números de Carreira, o `probables` para evaluarlos todos. `soneto.txt` lleva un verso por línea.

```
C449   general   0.76 [0.55–1.10]   satírico  0.94 [0.53–1.49]    car.  1.45 pal.  0.60  Con poca luz y menos disciplina,
C470   general   0.06 [0.02–0.10]   satírico  0.05 [0.05–0.14]    car.  0.17 pal.  0.06  No de la sangre de la diosa bella
```

- **La RV** dice cuántas veces más probable es esa puntuación si el soneto es de Góngora que si no lo es. Un 1 no dice nada; un 10 apoya a Góngora; un 0,1 va en contra. No es la probabilidad de que sea suyo.
- **Entre corchetes**, el intervalo del 95 %. Es algo optimista.
- **`general`** compara con todos los sonetos; **`satírico`**, solo con los satíricos. Una `S` marca los que el programa clasifica como tales.
- **`car.` y `pal.`** son las RV satíricas por separado, con caracteres y con palabras. Si se contradicen, el resultado no es firme.

`--eval` está pensado para los sonetos probables (419-477), que no entrenan. Un soneto seguro (1-418) ya forma parte del entrenamiento, y su RV saldría inflada.

### Fecha (1,5 min)

```
python3 gongora_fecha.py --carreira datos/gongora_obra-poetica.txt --eval 449
```

Falla 7,8 años de media; decir siempre 1609 falla 11,6. Da un margen de 13 años a cada lado, que acierta el 80 % de las veces. Presupone que el soneto es de Góngora; no lo prueba. Más en la [nota sobre el fechado](nota_fechado_gongora.md).

### Ritmo (segundos)

```
python3 gongora_ritmo.py --rantanplan datos/corpus/rantanplan --texto soneto.txt
```

Da los acentos de cada verso y su análisis de Fourier. Coincide por completo con la escansión revisada a mano en el 94 % de los versos. Sirve para describir el ritmo, no para atribuir.

Los dos primeros programas guardan también un JSON en la carpeta desde la que se ejecutan; `--json` cambia el nombre.

## Probar

```
python3 -m unittest                                              # sin datos: la lógica (segundos)
GONGORA_DATOS=datos python3 -m unittest                          # y los lectores y la escansión (1 min)
GONGORA_DATOS=datos GONGORA_COMPLETO=1 python3 -m unittest       # y las cifras publicadas (3-4 min)
```

Lo que no se prueba por falta de datos aparece como `skipped`. Las pruebas completas repiten los cálculos y comprueban que salen las cifras del informe; conviene pasarlas antes de publicar un cambio.

## Ficheros

| Fichero | Contenido |
|---|---|
| `gongora_v8.py` | Autoría |
| `gongora_fecha.py` | Año aproximado; necesita `gongora_v8.py` al lado |
| `gongora_ritmo.py` | Escansión y Fourier |
| `gongora_escansion_curada_v8.csv` | 116 sonetos escandidos, verso a verso |
| `informe_gongora_v8.md` (y `.docx`) | Resultados, dudas y sonetos discutidos |
| `nota_fechado_gongora.md` | Hasta dónde se puede fechar por el estilo |
| `test_gongora.py` | Pruebas automáticas |
| `pruebas/` | Experimentos del informe, con sus tablas; `ejecutar.sh` los repite (25 min) |

## Fuentes

- Góngora, *Poesía*, ed. digital de Antonio Carreira, OBVIL.
- [ADSO](https://github.com/bncolorado/CorpusSonetosSigloDeOro), corpus de sonetos del Siglo de Oro, de Borja Navarro Colorado.
- [Rantanplan](https://github.com/linhd-postdata/rantanplan), del proyecto POSTDATA (UNED).
