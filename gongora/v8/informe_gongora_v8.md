---
title: "Estilometría y atribución en los sonetos de Góngora"
date: "Diciembre de 2026"
---

## Resumen

- **Los n-gramas reconocen bien a Góngora en conjunto.** Ante autores que el método no ha visto, su capacidad de distinguir (AUC) es de 0,97 sobre 1, y de 0,94 entre sonetos satíricos.
- **No bastan para resolver un soneto suelto.** Una cuarta parte de las sátiras seguras de Góngora da un resultado que no decide nada.
- **Fourier aplicado a los acentos no reconoce a Góngora** (0,59, casi el azar). Aplicado a los sonidos y a los límites de palabra, sí capta algo (0,77), pero nada que los n-gramas no recojan ya.
- **«Con poca luz y menos disciplina» es muy probablemente de Góngora**, por sus testimonios. La estilometría no se inclina por ningún lado.
- **«Pálido sol en cielo encapotado» queda sin decidir.** Sus rimas y su vocabulario van en contra.
- **«No de la sangre de la diosa bella» es el caso más dudoso** de los sonetos que Carreira da por probables: poco apoyo documental y estilo en contra.

## 1. Qué se pregunta y cómo se mide

La pregunta es si un soneto se parece más a Góngora que a sus contemporáneos. No basta con medir lo lejos que está del «centro» de Góngora: un soneto de Quevedo puede estar igual de cerca. Con esa distancia, el AUC es de 0,50, el del azar.

**Corpus.** 167 sonetos que Antonio Carreira da por seguros y 4.861 sonetos de otros 51 autores, del corpus ADSO. Los 28 que Carreira considera probables no se usan para aprender: solo se evalúan.

**Examen.** El modelo siempre puntúa autores que no ha visto. Así se imita el caso real, en el que el verdadero autor puede ser alguien que no está en el corpus.

**Los términos**

- **AUC.** Si se toman al azar un soneto de Góngora y otro ajeno, es la probabilidad de que el método puntúe más alto el de Góngora. 0,5 equivale a echarlo a cara o cruz; 1, a acertar siempre.
- **Razón de verosimilitud (RV).** Cuántas veces más probable es la puntuación de un soneto si es de Góngora que si no lo es. Un 1 no dice nada; un 10 apoya a Góngora; un 0,1 va en contra. No es la probabilidad de que sea suyo.
- **Entre corchetes** va siempre el intervalo del 95 %: el margen de error.
- **N-grama.** Una secuencia de *n* elementos seguidos. «con poca» es un 2-grama de palabras; «poc» y «oca», 3-gramas de caracteres.
- **Análisis de Fourier.** Descompone una serie en ondas. En un verso, mide si algo se repite cada dos sílabas, cada tres, etc. La *amplitud* dice cuánto se repite; la *fase*, en qué sílaba cae.

## 2. Los n-gramas

| Rasgos | AUC general | Entre satíricos |
|---|--:|--:|
| **Caracteres y palabras, a partes iguales (método elegido)** | **0,97** | **0,94** |
| Palabras sueltas y pares de palabras | 0,97 [0,96–0,98] | 0,94 [0,90–0,97] |
| 2 a 4 caracteres | 0,96 [0,94–0,97] | 0,88 [0,82–0,94] |
| Orden de las palabras, sin léxico | 0,90 [0,88–0,93] | 0,79 [0,71–0,88] |
| Texto con el tema enmascarado | 0,87 [0,83–0,89] | 0,78 [0,70–0,85] |
| Palabras gramaticales | 0,79 [0,74–0,82] | 0,70 [0,60–0,79] |
| Rimas | 0,75 [0,71–0,79] | 0,65 [0,54–0,75] |
| Vocales | 0,66 [0,62–0,71] | 0,53 [0,42–0,65] |
| Acentos | 0,63 [0,58–0,67] | 0,67 [0,59–0,76] |

**Sumar palabras y caracteres compensa.** Se ha repetido la prueba con otros diez poetas en el lugar de Góngora, y la suma iguala o mejora a los caracteres solos en los diez.

**La edición no explica el resultado.** Los sonetos de Góngora proceden de una edición y los ajenos de otra. En los 78 que están en ambas, el AUC es el mismo con los dos textos: 0,91 con caracteres y 0,92 con palabras.

**No depende solo del tema.** Al ocultar todas las palabras plenas, el AUC baja, pero sigue en 0,87.

## 3. Fourier

| Señal analizada | AUC general | Entre satíricos |
|---|--:|--:|
| Acentos, solo amplitud | 0,59 [0,53–0,64] | 0,55 [0,43–0,66] |
| Acentos, con fase | 0,59 [0,52–0,64] | 0,57 [0,44–0,66] |
| Acentos en el soneto entero (verso y estrofa) | 0,50 [0,45–0,55] | 0,54 [0,43–0,65] |
| Sucesión de los catorce versos | 0,68 [0,64–0,72] | 0,55 [0,44–0,67] |
| Letras, a lo largo de todo el soneto | 0,74 [0,69–0,78] | 0,60 [0,47–0,72] |
| **Vocales, sílabas trabadas e inicio de palabra, con fase** | **0,79 [0,74–0,82]** | **0,69 [0,56–0,81]** |
| Todas las señales juntas | 0,83 [0,79–0,86] | 0,69 [0,56–0,80] |

**Los acentos no identifican a Góngora.** La amplitud, además, no guarda en qué sílaba cae el acento: un heroico (2-6-10) y un melódico (3-6-10) dan las mismas cifras. La fase lo corrige, pero en Góngora no mejora nada. En cambio, sí reconoce a otros: Ulloa (0,92) o Cetina (0,88). De once poetas, Góngora es el que peor se distingue por los acentos (0,63).

**Los sonidos y los límites de palabra sí dicen algo.** Una parte es simple frecuencia, no ritmo. Sin ella, el AUC queda en 0,77, y no cambia según la edición. No es un rasgo llamativo, sino la suma de muchas diferencias pequeñas. La más fácil de ver: Góngora usa menos palabras por verso (6,36, frente a 6,55 de media en los demás autores).

**Aun así, Fourier no mejora el método.** Sumado a los caracteres, el AUC no varía (−0,001 [−0,005, +0,004]). El perfil de cada sílaba, sin Fourier, rinde lo mismo (0,78). Y en un soneto suelto casi nunca es concluyente.

**Para qué sirve.** Para describir el ritmo y comparar poetas. También ve la estructura: entre los versos de los cuartetos detecta una repetición cada cuatro, que es la rima ABBA.

## 4. Las dudas

1. **No detectar no es confirmar.** Con una RV de 1/10 o menos, el método señala el 66 % de los sonetos ajenos y el 49 % de los satíricos. La otra mitad de las sátiras ajenas pasa sin aviso.
2. **También se equivoca a favor.** «De humildes padres hija», tenido por apócrifo, obtiene una RV de 5,5 a favor de Góngora.
3. **Las familias de rasgos se contradicen en un mismo soneto.** El caso extremo es «¿Yo en justa injusta expuesto a la sentencia»: 0,25 con caracteres y 4,0 con palabras.
4. **Hay pocas sátiras seguras de Góngora:** 29. Con tan pocas, los márgenes son anchos.
5. **La etiqueta «satírico» es imperfecta.** La asigna un modelo con la misma regla para todos. En una lectura a ciegas de 40 sonetos ajenos, con un solo lector, 9 de los 20 marcados no parecían satíricos.
6. **Los márgenes son algo optimistas:** no incluyen la incertidumbre del propio aprendizaje.
7. **Al evaluar 28 sonetos,** alguno puede salir bajo por azar.

## 5. Los sonetos en duda

RV entre satíricos. Los números son los de la edición de Carreira.

| Rasgos | «Con poca luz» (449) | «Pálido sol» (439) | «¿Yo en justa injusta…?» (443) | «No de la sangre» (470) |
|---|--:|--:|--:|--:|
| **Método elegido** | **0,94 [0,53–1,49]** | **0,65 [0,30–1,03]** | **1,13 [0,67–1,79]** | **0,05 [0,05–0,14]** |
| Caracteres | 1,45 | 2,20 | 0,25 | 0,17 |
| Palabras | 0,60 | 0,25 | 4,04 | 0,06 |
| Palabras gramaticales | 0,98 [0,67–1,92] | 2,56 [1,29–3,96] | 1,00 [0,68–1,92] | 0,33 [0,05–0,66] |
| Tema enmascarado | 0,45 [0,14–0,78] | 3,07 [0,53–6,70] | 6,48 [0,88–20] | 0,12 [0,05–0,36] |
| Pares de palabras raros | 0,63 [0,44–1,05] | 0,46 [0,13–0,75] | 0,46 [0,22–0,66] | 0,48 [0,25–0,67] |
| Fourier de los acentos | 1,09 [0,79–1,84] | 1,09 [0,76–1,97] | 1,04 [0,72–1,82] | 0,91 [0,60–1,44] |

La regla común no clasifica como satíricos el 449 ni el 470. Frente al conjunto de los sonetos, sus RV son 0,76 [0,55–1,10] y 0,06 [0,02–0,10].

Los «pares de palabras raros» miden coincidencias con el resto de la obra de Góngora. Es el rasgo menos fiable: con otra manera de contarlos, «Con poca luz» daba un resultado favorable.

### «Con poca luz y menos disciplina»: muy probablemente de Góngora

La estilometría no decide. Deciden los testimonios:

| Testimonio | Qué aporta |
|---|---|
| Ms. Gor (Fundación March, B106-V1-36), ff. 177r-178v | Lo copia con otros tres poemas de Góngora, entre cartas de octubre de 1615 y enero de 1616 |
| Anónimo *Contra el Antídoto*, hacia 1624 | Usa su primer verso para burlarse de Jáuregui. No nombra a Góngora, pero prueba que circulaba |
| José Pellicer, *Vida* de Góngora, 1630 (BNE, ms. 3918) | Lo transcribe entero como respuesta de Góngora a sus críticos |
| Vicuña (1627) y *Todas las obras* | Lo imprimen con un epígrafe contra los críticos |

Begoña López Bueno (2012) lo da por suyo, lo fecha en 1615 y ve en él una respuesta al *Antídoto* de Jáuregui. Carreira lo fecha en «¿1613?» y lo deja en probable. En el verso 7, la lectura correcta es «gofo», no «golfo»: la confirma Pellicer, y la palabra aparece en otra sátira segura de 1613 (n.º 270).

### «Pálido sol en cielo encapotado»: sin decidir

**A favor.** Carreira lo incluye entre los probables. Comparte motivos con las décimas auténticas contra Galicia de 1609 (n.º 203), y molde con «Grandes, más que elefantes» (n.º 69), aunque ese molde lo usan nueve autores.

**En contra**

- Ninguna de sus 15 parejas de rimas está en la obra segura de Góngora. Eso solo ocurre en 1 de sus 167 sonetos seguros, y en el 20 % de las sátiras ajenas. Es el indicio más fuerte.
- Doce de sus 52 palabras plenas tampoco están. En sus sátiras seguras lo normal son 3 o 4, y el máximo es 8.
- «Es lo que llaman reino de Galicia» recuerda a Lope: «es lo que llaman en el mundo ausencia» (*Rimas*, LXI).

En una clasificación entre 36 autores, el más cercano es Quevedo y el segundo, Góngora. Un imitador copia motivos y molde; las rimas y el vocabulario son más difíciles de copiar. El único testimonio localizado es el ms. 640 del Real Monasterio de la Encarnación de Madrid, f. 237v, de hacia 1640.

### «¿Yo en justa injusta expuesto a la sentencia»: los testimonios resisten

Está en dos colecciones de obras de Góngora: BNE, ms. 2892, con una nota que lo dirige al padre Juan de Pineda «porque no le premió un soneto», y ms. 8645, f. 28. Encaja con la justa sevillana de 1610 por la beatificación de san Ignacio, en la que Góngora participó y Pineda fue jurado. Los rasgos de estilo se contradicen y se anulan. Falta comprobar que los dos códices sean independientes.

### «No de la sangre de la diosa bella»: el más dudoso

Es el único de los cuatro en el que caracteres y palabras coinciden en contra. Carreira lo deja en probable y sin fecha, y el único testimonio del que hay noticia sería el *Cancionero antequerano* (1627-1628), ed. Lara Garrido, 1988, p. 291, no consultado. En la clasificación entre 36 autores, los más cercanos son Villamediana, Francisco de Borja y Quevedo, sin que ninguno destaque. Los poetas antequeranos apenas están representados en el corpus.

**La estilometría, por sí sola, no desmonta un testimonio.** Señala dónde merece la pena volver a los manuscritos. Aquí, en el 470.

## 6. ¿Se puede fechar un soneto por su estilo?

Solo de forma orientativa. Los n-gramas de caracteres fallan 7,8 años de media; decir siempre 1609, la fecha mediana, falla 11,6. Entre los satíricos, la mejora puede ser nula. Los acentos y Fourier no fechan: fallan unos 12 años. El detalle está en `nota_fechado_gongora.md`.

## 7. Manuscritos por explorar

No se ha localizado ningún poema inédito de Góngora. Quedan estas pistas:

| Manuscrito | Qué se sabe | Siguiente paso |
|---|---|---|
| Códice del conde del Águila, perdido | Gallardo copió de él varios poemas. Última signatura: Biblioteca Arzobispal de Sevilla, 33-180-6. Falta al menos desde los años ochenta | Institución Colombina; Gallardo, *Ensayo*, II y IV |
| Códice W (Valdeterrazo 3319) | «Riquísimo en atribuciones», según Todo Góngora. Salió a subasta en Durán en enero de 2024 y no se vendió | Consultar a la casa Durán |
| BNE, M. 132, perdido | Siete sonetos satíricos atribuidos a Góngora | Descripción de Gallardo |
| BNE, ms. 22982 | Cancionero de la catedral de Córdoba, recuperado en 1998 y estudiado por Carreira en *Criticón* 80 | Pedir reproducción |

## 8. Lo que falta por consultar

- Matas Caballero, ed., Góngora, *Sonetos*, Cátedra, 2019.
- Ciplijauskaité, ed., *Sonetos completos*, 1981: aparato de los cuatro sonetos y, en el 449, si lo trae o no el manuscrito Chacón (pp. 523-525).
- Lara Garrido, ed., *Cancionero antequerano*, 1988, p. 291.
- López Bueno (2012) se cita a través del corpus Pólemos, no directamente.
- Los datos sobre manuscritos proceden en su mayoría del catálogo Todo Góngora, no de la consulta de los códices. Se han visto en facsímil el ms. 2892 y el f. 28 del ms. 8645.

## 9. Cómo reproducirlo

El programa es `gongora_v8.py`. Las tablas completas, los controles y los scripts están en `pruebas/`.

```
git clone --depth 1 https://github.com/bncolorado/CorpusSonetosSigloDeOro adso
python3 gongora_v8.py --carreira gongora_obra-poetica.txt --adso adso --eval 449 439 443 470
```

La escansión es de Rantanplan (UNED), que coincide por completo con la revisada a mano en el 94 % de los versos.

## Fuentes

- Góngora, *Poesía*, ed. digital de A. Carreira: https://obtic.huma-num.fr/obvil-web/corpus/gongora/html/gongora_obra-poetica.html
- ADSO, *Corpus de sonetos del Siglo de Oro*, B. Navarro Colorado: https://github.com/bncolorado/CorpusSonetosSigloDeOro
- Rantanplan, proyecto POSTDATA: https://github.com/linhd-postdata/rantanplan
- Corpus Pólemos: https://github.com/gongoradigital/polemos
- Todo Góngora, catálogo de manuscritos: https://arxiu-web.upf.edu/todogongora/_pdf/manus.pdf
- B. López Bueno, «“Con poca luz y menos disciplina”. Góngora contra Jáuregui en 1615 o los antídotos al *Antídoto*», en *«Difícil cosa es no escribir sátiras»*, Academia del Hispanismo, 2012, pp. 205-226
- A. de Paz, *Criticón* 75 (1999), pp. 29-47: https://cvc.cervantes.es/Literatura/criticon/PDF/075/075_031.pdf
- Facsímiles de los mss. 2892 y 8645: https://www.poesi.as/index101.htm
- Códice W, subasta Durán 630, lote 506: https://www.duran-subastas.com/en/subasta-lote/obras-de-luis-de-gongora-manuscrito/630-506
