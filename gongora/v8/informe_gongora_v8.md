---
title: "Estilometría y atribución en los sonetos de Góngora"
date: "Diciembre de 2026"
---

## Resumen

- **Los n-gramas reconocen bien a Góngora en conjunto.** Ante autores que el método no ha visto, su capacidad de distinguir (AUC) es de 0,97 sobre 1, y de 0,94 entre sonetos satíricos.
- **No bastan para resolver un soneto suelto.** Una cuarta parte de las sátiras seguras de Góngora da un resultado que no decide nada.
- **Fourier aplicado a los acentos no reconoce a Góngora** (0,59, casi el azar). Aplicado a los sonidos y a los límites de palabra, sí capta algo (0,77), pero nada que los n-gramas no recojan ya.
- **En duelos contra un solo poeta todo mejora.** Frente a Quevedo, los n-gramas llegan a 0,98 y los sonidos a 0,79. Añadir Fourier a los n-gramas sigue sin aportar nada apreciable.
- **«Con poca luz y menos disciplina» es muy probablemente de Góngora**, por sus testimonios. La estilometría no se inclina por ningún lado.
- **«Pálido sol en cielo encapotado» queda sin decidir.** Sus rimas y su vocabulario van en contra, y en el duelo con Quevedo queda más cerca de este.
- **«No de la sangre de la diosa bella» es el caso más dudoso** de los sonetos que Carreira da por probables. Tiene más respaldo manuscrito que otros, con cinco testimonios a nombre de Góngora, pero el estilo va claramente en contra. Que sea un poema de juventud tampoco lo explica bien.

## 1. Qué se pregunta y cómo se mide

La pregunta es si un soneto se parece más a Góngora que a sus contemporáneos. No basta con medir lo lejos que está del «centro» de Góngora: un soneto de Quevedo puede estar igual de cerca. Con esa distancia, el AUC es de 0,50, el del azar.

**Corpus.** 167 sonetos que Antonio Carreira da por seguros y 4.861 sonetos de otros 51 autores, del corpus ADSO. Los 28 que Carreira considera probables no se usan para aprender: solo se evalúan.

**Examen.** El modelo siempre puntúa autores que no ha visto. Así se imita el caso real, en el que el verdadero autor puede ser alguien que no está en el corpus.

**Los términos**

- **AUC** (*area under the curve*, área bajo la curva). Mide si el método es bueno. Si se toman al azar un soneto de Góngora y otro ajeno, es la probabilidad de que el método puntúe más alto el de Góngora. 0,5 equivale a echarlo a cara o cruz; 1, a acertar siempre.
- **Razón de verosimilitud (RV).** Mide qué dice el método de un soneto concreto. Cuántas veces más probable es la puntuación de un soneto si es de Góngora que si no lo es. Un 1 no dice nada; un 10 apoya a Góngora; un 0,1 va en contra. No es la probabilidad de que sea suyo.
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

## 4. Duelos: Góngora contra un solo poeta

Las pruebas anteriores enfrentan a Góngora con todos los demás a la vez. Los espectros se calculan soneto a soneto, pero lo que se aprende es a distinguirlo de una mezcla de 51 poetas. «Sonar a Góngora» puede significar algo distinto frente a Quevedo que frente a Herrera. Por eso se ha repetido la prueba con cada uno de los diez poetas que tienen más de cien sonetos.

AUC del duelo:

| Rival | N-gramas | Fourier: sonidos | Fourier: acentos |
|---|--:|--:|--:|
| Lope de Vega | 0,992 | 0,833 | 0,734 |
| Quevedo | 0,985 | 0,794 | 0,718 |
| Herrera | 1,000 | 0,889 | 0,764 |
| Cetina | 0,999 | 0,951 | 0,853 |
| Villamediana | 0,982 | 0,802 | 0,675 |
| Bartolomé L. de Argensola | 0,986 | 0,851 | 0,695 |
| Litala y Castelví | 0,997 | 0,795 | 0,700 |
| Francisco de Borja | 0,994 | 0,825 | 0,901 |
| Soto de Rojas | 0,983 | 0,782 | 0,860 |
| Ulloa y Pereira | 1,000 | 0,846 | 0,915 |

**Los acentos sí separan a Góngora de poetas concretos.** Contra todos a la vez daban 0,59; en los duelos, entre 0,68 y 0,92. Cada poeta se aparta de él por un lado distinto, y en la mezcla esas diferencias se anulan. Parte de la mejora se debe a que en el duelo el modelo ya conoce al rival, y antes no.

**Los n-gramas siguen muy por delante.** Sumarles Fourier no cambia el resultado en nueve de los diez duelos; en el décimo, el de Soto de Rojas, la ganancia es mínima (+0,006 [+0,001, +0,012]).

**La edición tampoco lo explica.** Comprobado con tres rivales y los 78 sonetos que están en ambas ediciones: el AUC apenas varía (en Quevedo, 0,962 y 0,961).

**Un duelo no atribuye.** Obliga a elegir entre dos, aunque el autor sea un tercero. Además, puede confundir autor y género: si un poeta tiene más sátiras que el otro, una sátira ajena se inclinará hacia él.

## 5. Las dudas

1. **No detectar no es confirmar.** Con una RV de 1/10 o menos, el método señala el 66 % de los sonetos ajenos y el 49 % de los satíricos. La otra mitad de las sátiras ajenas pasa sin aviso.
2. **También se equivoca a favor.** «De humildes padres hija», tenido por apócrifo, obtiene una RV de 5,5 a favor de Góngora.
3. **Las familias de rasgos se contradicen en un mismo soneto.** El caso extremo es «¿Yo en justa injusta expuesto a la sentencia»: 0,25 con caracteres y 4,0 con palabras.
4. **Hay pocas sátiras seguras de Góngora:** 29. Con tan pocas, los márgenes son anchos.
5. **La etiqueta «satírico» es imperfecta.** La asigna un modelo con la misma regla para todos. En una lectura a ciegas de 40 sonetos ajenos, con un solo lector, 9 de los 20 marcados no parecían satíricos.
6. **Los márgenes son algo optimistas:** no incluyen la incertidumbre del propio aprendizaje.
7. **Al evaluar 28 sonetos,** alguno puede salir bajo por azar.

## 6. Los sonetos en duda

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

**Los cuatro, en el duelo con Quevedo.** La primera cifra es el porcentaje de sonetos seguros de Góngora que puntúan igual o más bajo; la segunda, el de Quevedo que puntúan igual o más alto. Si la primera es muy baja y la segunda no, el soneto se parece más a Quevedo.

| Rasgos | «Con poca luz» (449) | «Pálido sol» (439) | «¿Yo en justa injusta…?» (443) | «No de la sangre» (470) |
|---|--:|--:|--:|--:|
| Caracteres | 17 / 5 | 5 / 15 | 2 / 24 | 1 / 38 |
| Palabras | 10 / 6 | 1 / 25 | 23 / 1 | 0 / 50 |
| N-gramas | 11 / 4 | 1 / 19 | 10 / 5 | 0 / 42 |
| Sonidos | 15 / 46 | 70 / 3 | 18 / 39 | 10 / 59 |
| Acentos | 46 / 28 | 0 / 99 | 5 / 84 | 81 / 4 |

Sonidos y acentos se contradicen en el 439 y en el 470, así que Fourier no sirve aquí para decidir. Los n-gramas alejan de Góngora el 470 y, en menor medida, el 439.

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

En una clasificación entre 36 autores, el más cercano es Quevedo y el segundo, Góngora. En el duelo entre los dos, solo el 1 % de los sonetos seguros de Góngora puntúa tan bajo, y el 19 % de los de Quevedo puntúa igual o más alto. Frente a los otros nueve rivales no hay un desplazamiento parecido. Un imitador copia motivos y molde; las rimas y el vocabulario son más difíciles de copiar. El único testimonio localizado es el ms. 640 del Real Monasterio de la Encarnación de Madrid, f. 237v, de hacia 1640.

### «¿Yo en justa injusta expuesto a la sentencia»: los testimonios resisten

Está en dos colecciones de obras de Góngora: BNE, ms. 2892, con una nota que lo dirige al padre Juan de Pineda «porque no le premió un soneto», y ms. 8645, f. 28. Encaja con la justa sevillana de 1610 por la beatificación de san Ignacio, en la que Góngora participó y Pineda fue jurado. Los rasgos de estilo se contradicen y se anulan. Falta comprobar que los dos códices sean independientes.

### «No de la sangre de la diosa bella»: el más dudoso

**Los testimonios.** Carreira lo deja en probable y sin fecha. Matas Caballero (*Sonetos*, 2019, n.º 207) señala que cinco manuscritos lo atribuyen a Góngora:

| Sigla | Lugar | Manuscrito |
|---|---|---|
| AP | f. 244v | Fundación March, B87-V3-10: copia de Martín de Angulo y Pulgar, 1639, con una explicación del poema |
| SS | f. 103r | Fundación March, B106-V1-25; perteneció a los duques de Medinaceli |
| E | p. 54 | «Estrada»: Fundación Lázaro Galdiano, M 23-17 |
| R | p. 54 | «Rennert»: Universidad de Pensilvania, Codex 187 |
| CS | f. 28r | «Cuesta Saavedra»: BNE, ms. 3906, que reúne materiales de procedencias dispares |

No son cinco testigos independientes, sino tres grupos como mucho. Según Carreira, SS depende de AP y de la edición de Hozes de 1633, y E y R están emparentados. De CS no consta relación con los demás. Son relaciones generales entre códices: para este soneto habría que cotejar las variantes. Matas Caballero considera fiables estos manuscritos, pero no suficientes para certificar la autoría. El copista de R lo incluye entre los amorosos y confiesa: «No hemos sabido el assumpto de este sonetto». Hugo Rennert lo publicó a partir de ese códice en 1897. El *Cancionero antequerano* no figura entre los testimonios de Matas Caballero.

**El estilo.** Es el único de los cuatro en el que caracteres y palabras coinciden en contra. En nueve de los diez duelos con n-gramas, como mucho el 7 % de los sonetos seguros de Góngora puntúa tan bajo. Frente a Quevedo no lo hace ninguno, y el 42 % de los de Quevedo puntúa igual o más alto. En la clasificación entre 36 autores, los más cercanos son Villamediana, Francisco de Borja y Quevedo, sin que ninguno destaque. Los poetas antequeranos apenas están representados en el corpus.

**¿Un poema de juventud?** Lo propuso McGrady (1977), citado por Matas Caballero: sería obra de un Góngora principiante, que luego no la habría recogido. Se ha comprobado con los 32 sonetos seguros de 1582-1585:

- El método los reconoce algo peor que los de madurez (AUC de 0,95, frente a 0,99 en los de 1609-1612), pero los reconoce. Ninguno puntúa tan bajo como el 470.
- Si se compara el 470 solo con esos sonetos tempranos, la RV sube de 0,06 a 0,17 [0,01–0,31]: menos en contra, pero en contra.
- El módulo de fechas lo sitúa hacia 1614. A ninguno de los 49 sonetos seguros anteriores a 1600 le asigna una fecha tan tardía.

**Queda un resquicio.** Si el método aprende sin ningún soneto de 1582-1585, el 470 deja de ser anómalo entre ellos: 4 de los 32 puntúan igual o más bajo, y la RV es de 0,72 [0,34–1,08]. Un poema anterior a 1582, de una etapa que no conocemos, podría pasar inadvertido. Aun así, la fecha estimada apunta en sentido contrario.

**La estilometría, por sí sola, no desmonta un testimonio.** Señala dónde merece la pena volver a los manuscritos. Aquí, en el 470: la atribución es antigua, y la pregunta es si los tres grupos de manuscritos remontan a una misma colección.

## 7. ¿Se puede fechar un soneto por su estilo?

Solo de forma orientativa. Los n-gramas de caracteres fallan 7,8 años de media; decir siempre 1609, la fecha mediana, falla 11,6. Entre los satíricos, la mejora puede ser nula. Los acentos y Fourier no fechan: fallan unos 12 años. A ninguno de los sonetos seguros anteriores a 1600 le asigna una fecha posterior a 1611. El detalle está en `nota_fechado_gongora.md`.

## 8. Manuscritos por explorar

No se ha localizado ningún poema inédito de Góngora. Quedan estas pistas:

| Manuscrito | Qué se sabe | Siguiente paso |
|---|---|---|
| Códice del conde del Águila, perdido | Gallardo copió de él varios poemas. Última signatura: Biblioteca Arzobispal de Sevilla, 33-180-6. Falta al menos desde los años ochenta | Institución Colombina; Gallardo, *Ensayo*, II y IV |
| Códice W (Valdeterrazo 3319) | «Riquísimo en atribuciones», según Todo Góngora. Salió a subasta en Durán en enero de 2024 y no se vendió | Consultar a la casa Durán |
| BNE, M. 132, perdido | Siete sonetos satíricos atribuidos a Góngora | Descripción de Gallardo |
| BNE, ms. 22982 | Cancionero de la catedral de Córdoba, recuperado en 1998 y estudiado por Carreira en *Criticón* 80 | Pedir reproducción |

## 9. Lo que falta por consultar

- Matas Caballero, ed., Góngora, *Sonetos*, Cátedra, 2019: solo se han visto fragmentos en Google Books. Falta leer entero su comentario al 470.
- McGrady (1977), citado a través de Matas Caballero.
- Ciplijauskaité, ed., *Sonetos completos*, 1981: aparato de los cuatro sonetos y, en el 449, si lo trae o no el manuscrito Chacón (pp. 523-525).
- Lara Garrido, ed., *Cancionero antequerano*, 1988, p. 291. Por lo que cita Perugi (2015), parece comentar un soneto de Tejada y compararlo con el 470, no editar este.
- López Bueno (2012) se cita a través del corpus Pólemos, no directamente.
- Los datos sobre manuscritos proceden en su mayoría del catálogo Todo Góngora, no de la consulta de los códices. Se han visto en facsímil el ms. 2892 y el f. 28 del ms. 8645.

## 10. Cómo reproducirlo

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
- J. Matas Caballero, ed., L. de Góngora, *Sonetos*, Cátedra, 2019
- H. A. Rennert, «Poésies inédites de Góngora», *Revue Hispanique* IV (1897), pp. 139-173: https://archive.org/details/revue-hispanique_1897_4
- M. Perugi, *Limite* 9 (2015), pp. 55-78
- Facsímiles de los mss. 2892 y 8645: https://www.poesi.as/index101.htm
- Códice W, subasta Durán 630, lote 506: https://www.duran-subastas.com/en/subasta-lote/obras-de-luis-de-gongora-manuscrito/630-506
