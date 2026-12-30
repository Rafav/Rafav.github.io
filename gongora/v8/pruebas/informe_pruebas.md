---
title: "¿Puede la estilometría desmontar un testimonio?"
subtitle: "Anexo técnico: pruebas, controles y tablas completas"
date: "Diciembre de 2026"
---

**Respuesta breve:** por sí sola, no. Detecta dos de cada tres sonetos ajenos, pero solo la mitad de los satíricos. Las conclusiones están en `../informe_gongora_v8.md`; aquí, las pruebas que las sostienen.

**Términos.** El **AUC** (*area under the curve*, área bajo la curva) es la probabilidad de que el método puntúe más alto un soneto de Góngora que uno ajeno, tomados ambos al azar: 0,5 es cara o cruz; 1, acertar siempre. La **razón de verosimilitud (RV)** dice cuántas veces más probable es una puntuación si el soneto es de Góngora: 1 no dice nada, 10 apoya, 0,1 va en contra. Entre corchetes, el intervalo del 95 %.

## 1. El examen

167 sonetos seguros de Góngora (29 satíricos) frente a 4.861 de otros 51 autores (486 satíricos). Diez pliegues, con autores enteros fuera, repetidos con tres repartos. Los 28 «probables» de Carreira no entrenan.

## 2. La edición no explica el resultado

Góngora procede de la edición de Carreira y los demás autores, de ADSO. Hay 78 sonetos seguros en ambas:

| Rasgos, entrenando y evaluando con esos 78 | Texto de Carreira | Texto de ADSO |
|---|--:|--:|
| Caracteres | 0,908 | 0,907 |
| Palabras | 0,919 | 0,916 |
| Fourier de sonidos y límites de palabra | 0,782 | 0,784 |
| Todo Fourier | 0,806 | 0,805 |

## 3. Todas las familias de rasgos

Las 18 familias se fijaron antes de ver ningún resultado. La última columna es lo que cambia el AUC al sumar cada una a los caracteres.

| Familia | AUC general | Entre satíricos | Sumada a los caracteres |
|---|--:|--:|--:|
| Caracteres, 2 a 4 | 0,960 [0,94–0,97] | 0,880 [0,82–0,94] | — |
| Caracteres, 3 a 5 | 0,963 [0,95–0,98] | 0,886 [0,83–0,94] | +0,001 [−0,003, +0,005] |
| **Palabras, 1 y 2** | **0,969 [0,96–0,98]** | **0,942 [0,90–0,97]** | **+0,011 [+0,004, +0,019]** |
| Orden de palabras | 0,904 [0,88–0,93] | 0,792 [0,71–0,88] | +0,002 [−0,002, +0,005] |
| Tema enmascarado | 0,866 [0,83–0,89] | 0,777 [0,70–0,85] | +0,002 [−0,003, +0,006] |
| Pares de palabras raros | 0,828 [0,79–0,88] | 0,674 [0,56–0,80] | +0,001 [−0,004, +0,007] |
| Palabras gramaticales | 0,787 [0,74–0,82] | 0,701 [0,60–0,79] | −0,001 [−0,003, +0,001] |
| Rima | 0,751 [0,71–0,79] | 0,645 [0,54–0,75] | −0,002 [−0,003, 0,000] |
| Vocales | 0,664 [0,62–0,71] | 0,531 [0,42–0,65] | −0,001 [−0,003, +0,001] |
| Acentos | 0,630 [0,58–0,67] | 0,673 [0,59–0,76] | +0,003 [−0,001, +0,008] |
| Fourier: acentos, amplitud | 0,589 [0,53–0,64] | 0,553 [0,43–0,66] | +0,001 [−0,003, +0,005] |
| Fourier: acentos, con fase | 0,588 [0,52–0,64] | 0,567 [0,44–0,66] | 0,000 [−0,003, +0,004] |
| Fourier: acentos, en dos dimensiones | 0,504 [0,45–0,55] | 0,544 [0,43–0,65] | −0,001 [−0,003, +0,001] |
| Fourier: sonidos y límites de palabra | 0,785 [0,74–0,82] | 0,692 [0,56–0,81] | −0,001 [−0,003, +0,001] |
| Fourier: sonidos en relación con el acento | 0,773 [0,73–0,81] | 0,644 [0,53–0,76] | −0,001 [−0,003, 0,000] |
| Fourier: letras de todo el soneto | 0,738 [0,69–0,78] | 0,596 [0,47–0,72] | −0,001 [−0,003, 0,000] |
| Fourier: sucesión de versos | 0,681 [0,64–0,72] | 0,550 [0,44–0,67] | −0,002 [−0,003, 0,000] |
| Fourier: todas las señales | 0,827 [0,79–0,86] | 0,687 [0,56–0,80] | 0,000 [−0,003, +0,003] |

Solo las palabras aportan una mejora clara. Entre satíricos suben el AUC 0,06 [0,01–0,12].

## 4. ¿Fourier mide ritmo o simple frecuencia?

Estos controles se añadieron después de ver la tabla anterior.

| Señal | AUC general | Entre satíricos |
|---|--:|--:|
| Frecuencia de cada sonido, sin posición | 0,697 | 0,607 |
| **Fourier con fase, sin la frecuencia** | **0,769** | **0,702** |
| — solo vocales | 0,665 | 0,581 |
| — solo inicio de palabra | 0,699 | 0,604 |
| — solo sílabas trabadas | 0,664 | 0,692 |
| Los mismos datos por sílaba, sin Fourier | 0,783 | 0,682 |
| Letras: frecuencia | 0,747 | 0,629 |
| Letras: ritmo, sin la frecuencia | 0,644 | 0,498 |

En los sonidos y los límites de palabra hay ritmo, además de frecuencia. En las letras, casi todo es frecuencia. El perfil por sílaba rinde lo mismo que Fourier porque contiene la misma información.

Las sílabas y las sinalefas de estas señales se calculan de forma aproximada, a partir de la ortografía.

## 5. Réplica con otros poetas

Mismo examen, con otro poeta en el lugar de Góngora:

| Poeta | Sonetos | Caracteres | Palabras | Suma |
|---|--:|--:|--:|--:|
| Lope de Vega | 1.327 | 0,906 | 0,914 | 0,924 |
| Quevedo | 510 | 0,887 | 0,896 | 0,906 |
| Herrera | 307 | 0,998 | 0,997 | 0,998 |
| Cetina | 246 | 0,975 | 0,977 | 0,981 |
| Villamediana | 202 | 0,916 | 0,931 | 0,933 |
| Bartolomé L. de Argensola | 156 | 0,943 | 0,924 | 0,944 |
| Litala y Castelví | 151 | 0,968 | 0,978 | 0,981 |
| Francisco de Borja | 140 | 0,911 | 0,915 | 0,927 |
| Soto de Rojas | 125 | 0,928 | 0,926 | 0,938 |
| Ulloa y Pereira | 102 | 0,980 | 0,980 | 0,985 |

La suma iguala o mejora a los caracteres en los diez. Es el método elegido: media de ambas puntuaciones, sin pesos.

## 6. Duelos: Góngora contra un solo poeta

El modelo aprende solo de Góngora (167 sonetos) y de un rival. Diez pliegues por sonetos y tres repartos. Entre paréntesis, el AUC del modelo general frente a ese mismo rival, sin haberlo visto.

| Rival | Caracteres | Palabras | N-gramas (suma) | Sonidos | Acentos | Sumar Fourier a los n-gramas |
|---|--:|--:|--:|--:|--:|--:|
| Lope de Vega | 0,986 (0,954) | 0,988 (0,964) | 0,992 (0,968) | 0,833 (0,761) | 0,734 (0,582) | +0,002 [0,000, +0,004] |
| Quevedo | 0,974 (0,945) | 0,981 (0,976) | 0,985 (0,972) | 0,794 (0,747) | 0,718 (0,632) | +0,001 [−0,002, +0,004] |
| Herrera | 1,000 (0,971) | 1,000 (0,985) | 1,000 (0,984) | 0,889 (0,787) | 0,764 (0,484) | 0,000 [0,000, 0,000] |
| Cetina | 0,997 (0,985) | 0,997 (0,992) | 0,999 (0,992) | 0,951 (0,854) | 0,853 (0,346) | 0,000 [−0,001, +0,002] |
| Villamediana | 0,979 (0,917) | 0,967 (0,921) | 0,982 (0,926) | 0,802 (0,756) | 0,675 (0,544) | −0,003 [−0,009, +0,003] |
| Bartolomé L. de Argensola | 0,986 (0,973) | 0,973 (0,975) | 0,986 (0,982) | 0,851 (0,787) | 0,695 (0,654) | −0,001 [−0,006, +0,003] |
| Litala y Castelví | 0,996 (0,929) | 0,991 (0,944) | 0,997 (0,948) | 0,795 (0,708) | 0,700 (0,653) | −0,001 [−0,004, +0,002] |
| Francisco de Borja | 0,994 (0,974) | 0,977 (0,977) | 0,994 (0,983) | 0,825 (0,748) | 0,901 (0,864) | +0,002 [−0,001, +0,005] |
| Soto de Rojas | 0,981 (0,970) | 0,973 (0,971) | 0,983 (0,976) | 0,782 (0,758) | 0,860 (0,665) | +0,006 [+0,001, +0,012] |
| Ulloa y Pereira | 0,999 (0,984) | 0,995 (0,990) | 1,000 (0,992) | 0,846 (0,779) | 0,915 (0,778) | 0,000 [−0,002, +0,001] |

- **N-gramas:** el duelo mejora al modelo general en ocho de los diez rivales, entre 0,007 y 0,056. Con Argensola y Soto de Rojas la diferencia no es clara.
- **Acentos:** es donde más cambia. El modelo general se equivoca con Cetina (0,35, peor que el azar) porque aprende de la mezcla; el duelo sube a 0,85.
- **Fourier sumado a los n-gramas** (un tercio del peso): solo mejora con Soto de Rojas, y muy poco. Con diez comparaciones, una así puede darse por azar.
- **Los dos exámenes no son iguales.** En el duelo el rival es conocido; en el general, no. El duelo responde a «¿Góngora o este otro?», no a «¿es de Góngora?».

**Control de edición.** Con los 78 sonetos de Góngora que están en ambas ediciones:

| Rival | N-gramas, texto de Carreira | N-gramas, texto de ADSO | Sonidos, Carreira | Sonidos, ADSO |
|---|--:|--:|--:|--:|
| Quevedo | 0,962 | 0,961 | 0,814 | 0,820 |
| Villamediana | 0,969 | 0,967 | 0,811 | 0,809 |
| Litala y Castelví | 0,985 | 0,986 | 0,817 | 0,820 |

**Los cuatro sonetos en duda, con n-gramas.** Porcentaje de sonetos seguros de Góngora que puntúan igual o más bajo / porcentaje de sonetos del rival que puntúan igual o más alto:

| Rival | 449 | 439 | 443 | 470 |
|---|--:|--:|--:|--:|
| Lope de Vega | 4 / 5 | 11 / 2 | 11 / 2 | 1 / 18 |
| Quevedo | 11 / 4 | 1 / 19 | 10 / 5 | 0 / 42 |
| Herrera | 26 / 0 | 26 / 0 | 41 / 0 | 7 / 0 |
| Cetina | 14 / 0 | 32 / 0 | 9 / 0 | 27 / 0 |
| Villamediana | 4 / 10 | 18 / 3 | 4 / 9 | 3 / 11 |
| Bartolomé L. de Argensola | 36 / 0 | 47 / 0 | 0 / 12 | 3 / 9 |
| Litala y Castelví | 40 / 0 | 11 / 1 | 43 / 0 | 4 / 1 |
| Francisco de Borja | 30 / 0 | 23 / 0 | 4 / 6 | 1 / 26 |
| Soto de Rojas | 51 / 1 | 53 / 0 | 19 / 3 | 2 / 7 |
| Ulloa y Pereira | 9 / 0 | 28 / 0 | 14 / 0 | 0 / 9 |

**Los cuatro, frente a Quevedo, según los rasgos:**

| Rasgos | 449 | 439 | 443 | 470 |
|---|--:|--:|--:|--:|
| Caracteres | 17 / 5 | 5 / 15 | 2 / 24 | 1 / 38 |
| Palabras | 10 / 6 | 1 / 25 | 23 / 1 | 0 / 50 |
| N-gramas | 11 / 4 | 1 / 19 | 10 / 5 | 0 / 42 |
| Sonidos | 15 / 46 | 70 / 3 | 18 / 39 | 10 / 59 |
| Acentos | 46 / 28 | 0 / 99 | 5 / 84 | 81 / 4 |

El 470 queda en la parte baja de Góngora frente a todos salvo Cetina. El 439 solo se aleja de Góngora con claridad frente a Quevedo. Los sonidos y los acentos dan respuestas opuestas en ambos. Ninguna cifra atribuye el soneto al rival: el autor puede ser un tercero, y la proporción de sátiras de cada poeta puede influir.

## 7. ¿Es el 470 del Góngora joven?

McGrady (1977) propuso que «No de la sangre de la diosa bella» fuera obra de un Góngora principiante. Antes de ver los resultados se fijó qué era «joven»: los 32 sonetos seguros de 1582-1585. Como control, los 29 de 1609-1612.

| Modelo | AUC, sonetos de 1582-1585 | AUC, sonetos de 1609-1612 | Jóvenes que puntúan como el 470 o menos | RV del 470 frente a los jóvenes |
|---|--:|--:|--:|--:|
| General | 0,949 [0,92–0,97] | 0,991 [0,98–1,00] | 0 de 32 | 0,17 [0,01–0,31] |
| Sin sonetos de 1582-1585 al aprender | 0,888 [0,84–0,93] | 0,994 [0,99–1,00] | 4 de 32 | 0,72 [0,34–1,08] |
| Control: sin sonetos de 1609-1612 al aprender | 0,957 [0,93–0,98] | 0,983 [0,97–0,99] | 0 de 32 | 0,15 [0,01–0,26] |
| Solo con los de 1582-1585 | 0,977 [0,96–0,99] | 0,714 [0,61–0,80] | 0 de 32 | 0,01 [0,01–0,02] |

- **El Góngora joven tiene un estilo propio.** Es la etapa que peor se reconoce, y la que más se resiente si falta en el aprendizaje. Quitar los de madurez apenas cambia nada.
- **El 470 no se parece a ese estilo.** El modelo que solo conoce al Góngora joven tampoco lo reconoce. El 54 % de los sonetos ajenos puntúa ahí igual o más alto.
- **Límite.** La segunda fila muestra lo que ocurriría con una etapa desconocida, por ejemplo anterior a 1582: el método no podría descartarla.

**La fecha.** `gongora_fecha.py` sitúa el 470 hacia 1614 (1601-1627 al 80 %). Fechando cada soneto seguro sin ver los de su año:

| Años reales | Sonetos | Fecha estimada, mediana | Entre | Fechados en 1614 o después |
|---|--:|--:|---|--:|
| 1582-1585 | 32 | 1593,5 | 1581-1610 | 0 |
| 1586-1599 | 17 | 1599 | 1591-1611 | 0 |
| 1600-1608 | 33 | 1604 | 1584-1616 | 4 |
| 1609-1615 | 44 | 1610 | 1592-1619 | 12 |
| 1616-1624 | 41 | 1613 | 1601-1625 | 18 |

La fecha presupone que el soneto es de Góngora: sirve para valorar la hipótesis de juventud, no la autoría.

## 8. Potencia: cuánto detecta

| | Todos | Satíricos |
|---|--:|--:|
| AUC | 0,972 | 0,942 |
| Ajenos con RV de 1/10 o menos | 66 % | 49 % |
| Góngora auténtico con RV de 1/10 o menos | 1 de 167 | 0 de 29 |
| Góngora con RV de 10 o más | 65 % | 21 % |
| Ajenos con RV de 10 o más | 1,2 % | 0,4 % |
| Góngora sin decidir (RV entre 1/3 y 3) | 16 % | 24 % |

**Dos casos de control**

- «De humildes padres hija», tenido por apócrifo: RV general de 5,5 a favor de Góngora. El método se equivoca.
- «Un valentón de espátula y gregüesco», que ADSO da a Góngora y a Cervantes: RV general de 0,18 [0,10–0,27], en contra de Góngora.

## 9. Los 28 sonetos probables

| N.º | Primer verso | RV general | RV entre satíricos | Caracteres / palabras |
|--:|---|--:|--:|--:|
| 420 | Cisne gentil (después que crespo el vado | 11,4 [7,83–18,5] | 8,68 [3,42–20] | 3,18 / 17,3 |
| 421 | Generoso don Juan, sobre quien llueve | 6,05 [4,58–8,76] | 7,23 [4,39–14,2] | 8,54 / 0,94 |
| 422 | —¿Qué es, hombre o mujer, lo que han colgado? | 2,65 [2,03–3,67] | 3,82 [2,29–6,98] | 2,66 / 2,91 |
| 424 | Huésped, sacro señor, no: peregrino | 30 [21–54] | 10,0 [1,80–20] | 8,19 / 12,6 |
| 425 | Señora doña Luisa de Cardona | 7,66 [5,66–11,8] | 7,88 [4,20–16,3] | 4,62 / 4,22 |
| 427 | Señor, aquel Dragón de inglés veneno | 50 [24–100] | 20 [2,10–20] | 20 / 16,2 |
| 428 | Por tu vida, Lopillo, que me borres | 13,2 [9,06–22] | 8,94 [3,47–20] | 4,72 / 9,13 |
| 433 | Yace debajo de esta piedra fría | 0,49 [0,33–0,72] | 0,54 [0,23–0,86] | 1,25 / 0,32 |
| 435 | En una fortaleza preso queda | 5,48 [4,19–7,79] | 6,89 [4,19–14,1] | 3,10 / 8,34 |
| 436 | Senteme a las riberas de un bufete | 0,51 [0,35–0,75] | 0,57 [0,25–0,90] | 1,43 / 0,31 |
| 438 | Érase en Cuenca lo que nunca fuera | 1,38 [1,04–1,95] | 1,89 [1,18–3,03] | 2,30 / 1,07 |
| 439 | Pálido sol en cielo encapotado | 0,57 [0,40–0,83] | 0,65 [0,30–1,03] | 2,20 / 0,25 |
| 440 | Vimo, señora Lopa, su epopeia | 0,51 [0,35–0,75] | 0,57 [0,25–0,91] | 0,87 / 0,49 |
| 441 | Lugar te da sublime el vulgo ciego | 16,9 [11,5–28] | 9,32 [3,56–20] | 4,77 / 11,7 |
| 442 | Anacreonte español, no hay quien os tope | 35 [23–73] | 10,9 [0,85–20] | 9,07 / 15,4 |
| 443 | ¿Yo en justa injusta expuesto a la sentencia | 0,89 [0,64–1,27] | 1,13 [0,67–1,79] | 0,25 / 4,04 |
| 448 | No más moralidades de corrientes | 11,3 [7,78–18,4] | 8,66 [3,44–20] | 4,80 / 7,07 |
| 449 | Con poca luz y menos disciplina | 0,76 [0,55–1,10] | 0,94 [0,53–1,49] | 1,45 / 0,60 |
| 456 | Antes que alguna caja luterana | 2,94 [2,28–4,09] | 4,24 [2,55–8,23] | 2,17 / 4,19 |
| 458 | No sois, aunque en edad de cuatro sietes | 25 [17,4–44] | 9,80 [2,52–20] | 13,4 / 7,16 |
| 460 | Cierto poeta, en forma peregrina | 1,37 [1,03–1,94] | 1,88 [1,17–3,01] | 1,42 / 1,70 |
| 462 | Doce sermones estampó Florencia | 14,3 [9,73–24] | 9,07 [3,47–20] | 5,90 / 6,95 |
| 463 | Patos de la aguachirle castellana | 32 [22–59] | 10,2 [1,35–20] | 7,69 / 14,1 |
| 464 | «Aquí del Conde Claros», dijo, y luego | 11,9 [8,23–19,6] | 8,76 [3,33–20] | 15,1 / 2,24 |
| 466 | Quedando con tal peso en la cabeza | 0,35 [0,23–0,52] | 0,36 [0,11–0,60] | 0,60 / 0,39 |
| 468 | Es el Orfeo del señor don Juan | 2,74 [2,11–3,81] | 3,96 [2,39–7,38] | 3,13 / 2,55 |
| 470 | No de la sangre de la diosa bella | 0,06 [0,02–0,10] | 0,05 [0,05–0,14] | 0,17 / 0,06 |
| 471 | Donde con labio alterno el Eritreo | 61 [26–100] | 20 [6,00–20] | 20 / 17,5 |

La última columna es la RV entre satíricos de cada familia por separado. Cuando las dos se contradicen, como en el 421, el 439 o el 443, el resultado no es firme. Los topes son 100 y 20: con esta muestra no se pueden sostener cifras mayores.

**Si se aprende solo de sátiras,** las diferencias se reducen: con caracteres, el 449 da 1,62 [1,04–3,39]; el 439, 0,98 [0,70–1,61]; el 443, 0,66 [0,36–0,96], y el 470, 0,95 [0,68–1,55]. Es un modelo mucho más débil (AUC de 0,70), porque solo tiene 29 ejemplos.

## 10. ¿Otro autor?

Clasificación entre 36 autores con al menos 25 sonetos, con n-gramas de caracteres. Acierta el 67 % de las veces; con Góngora, el 74 %.

| Soneto | Más cercanos | Puesto de Góngora |
|---|---|--:|
| 443 | Bocángel, Hurtado de Mendoza, L. L. de Argensola y Villamediana, casi empatados | 10 |
| 470 | Villamediana, Francisco de Borja, Quevedo | 8 |
| 449 | Góngora, Villamediana, Quevedo | 1 |
| 439 | Quevedo, Góngora | 2 |

Ningún candidato destaca. Quedan fuera los antequeranos: Martín de la Plaza (18 sonetos) y Espinosa (20) no llegan al mínimo, y Tejada no está en ADSO.

## 11. La etiqueta «satírico»

La asigna un modelo que aprende de los demás autores, con un léxico burlesco como punto de partida y sin ver a Góngora. Coincide con una lista de sátiras de Góngora hecha a mano con un AUC de 0,94. En una lectura a ciegas de 40 sonetos ajenos por un solo lector (una IA, Claude), 11 de los 20 marcados eran satíricos, y se escapó 1 de los otros 20. Falta un segundo lector.

## 12. Textos

Dos sonetos, el 464 y el 468, están incompletos en la versión digital de Carreira y se toman de ADSO.

## Cómo repetirlo

`./ejecutar.sh CARPETA_DATOS CARPETA_SALIDA` (unos 25 minutos). La carpeta de datos debe contener `gongora_obra-poetica.txt`, `corpus/adso` y `corpus/rantanplan`.
