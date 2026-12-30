# Fechar sonetos de Góngora: el módulo y su error

Diciembre de 2026 · Programa: `gongora_fecha.py` (necesita `gongora_v8.py` en la misma carpeta)

## Resultado

**El módulo falla 7,8 años de media. Decir siempre 1609, la fecha mediana, falla 11,6.** Mejora, pero no basta para fechar un soneto suelto.

| Sonetos | Módulo | Siempre 1609 | Mejora, al 95 % |
|---|--:|--:|---|
| 167 seguros | 7,8 | 11,6 | de 1,0 a 6,7 años |
| — 135 serios | 8,1 | 12,6 | de 1,6 a 7,4 |
| — 32 satíricos | 6,8 | 7,6 | de −2,7 a 4,9: puede ser nula |
| 23 probables con fecha en Carreira | 8,7 | 8,6 | de −2,7 a 2,4: ninguna |

Son errores medios en años. Cada soneto seguro se fecha sin que el módulo haya visto ningún poema de su año. Si solo se aparta el soneto, falla 7,4 (serios 7,6; satíricos 6,8) y la mediana 11,2 (12,2 y 7,0).

La última fila es la que más se parece al uso real, y ahí no se gana nada. Tampoco es una prueba limpia: 18 de esas 23 fechas son aproximadas o llevan interrogación en Carreira.

**Lo que sí hace es ordenar.** Si dos sonetos seguros distan diez años o más, acierta cuál es anterior en el 85 % de las parejas [80–90]. Entre satíricos, en el 86 % [74–95]. Si distan de uno a tres años, acierta el 55 %: casi cara o cruz.

**Tira hacia el centro.** Los sonetos de 1582-1589 los fecha 11 años tarde de media, y los de 1616-1624, 8 años pronto. «Mientras por competir con tu cabello», de 1582, le sale hacia 1603.

## Los cuatro sonetos en duda

| Soneto | Módulo | Margen del 80 % | Carreira | López Bueno |
|---|--:|---|---|---|
| «Con poca luz» (449) | 1613 | 1600–1626 | ¿1613? | 1615 |
| «Pálido sol» (439) | 1600 | 1587–1613 | ¿1609? | — |
| «¿Yo en justa injusta…?» (443) | 1600 | 1587–1613 | ¿1609? | — |
| «No de la sangre» (470) | 1614 | 1601–1627 | ¿? | — |

**Las fechas presuponen que los sonetos son de Góngora. Ni lo prueban ni lo desmienten.** Además, los cuatro son solo probables, y los tres primeros, satíricos: justo donde la mejora no está demostrada.

- **«Con poca luz»**: coincidir con 1613 no confirma nada. Con un margen de 13 años a cada lado no se puede elegir entre 1613 y 1615. Tampoco lo arrastran las *Soledades*: si se quita del aprendizaje todo lo de 1613-1615, sale 1611.
- **«Pálido sol»**: 1600 no contradice a Carreira, porque 1609 cae dentro del margen. A los satíricos, además, los fecha de media 4,7 años antes de la cuenta.
- **«¿Yo en justa injusta…?»**: ocurre lo mismo. La justa sevillana con la que se relaciona es de 1610, dentro del margen.
- **«No de la sangre»**: McGrady (1977) lo creyó un poema de juventud, y la fecha no lo apoya. De los 49 sonetos seguros anteriores a 1600, fechados sin ver los de su año, ninguno sale después de 1611.

## Cómo usarlo

```
python3 gongora_fecha.py --carreira gongora_obra-poetica.txt --eval 449 439 443 470
python3 gongora_fecha.py --carreira gongora_obra-poetica.txt --eval probables
python3 gongora_fecha.py --carreira gongora_obra-poetica.txt --texto soneto.txt
python3 gongora_fecha.py --carreira gongora_obra-poetica.txt --validar
```

- Tarda cerca de un minuto; con `--validar`, unos siete. No necesita ADSO.
- `soneto.txt` lleva un verso por línea y ortografía moderna, como la de Carreira.
- Si pides un soneto seguro, da la fecha calculada sin los poemas de su año.
- La edición influye poco: con el texto de ADSO en vez del de Carreira, la fecha cambia 0,6 años de media en 78 sonetos.

## Cómo se ha probado

Antes de probar nada se fijaron siete variantes y la regla para elegir: gana la que menos falle dejando fuera el año entero. Se quita el año entero porque los sonetos escritos para una misma ocasión se reconocen por el tema. Después se añadieron otras dos, y no se eligió ninguna de ellas. Ya se sabía que los caracteres separan antes y después de 1610 y que el ritmo no.

| Variante | Error (años) |
|---|--:|
| Siempre la fecha mediana | 11,6 |
| Dos rasgos: letras por verso y terminaciones distintas | 11,2 |
| 4-gramas de rima, como vocabulario | 12,4 |
| Las 100 palabras más frecuentes | 9,7 |
| N-gramas de caracteres, solo con sonetos | 9,1 |
| Media de las cuatro anteriores (añadida después) | 10,0 |
| N-gramas de caracteres + esos dos rasgos | 8,7 |
| **N-gramas de caracteres, con toda la obra segura (elegida)** | **7,8** |
| La elegida + esos dos rasgos (añadida después) | 7,7 |
| Ritmo: 28 rasgos prosódicos, en los 78 sonetos con escansión | 13,8 (mediana en esos 78: 13,6) |

Lo que más ayuda es aprender también de lo que no es soneto: 253 textos, contando las *Soledades* como tres. Si se apartan además los años vecinos, uno o dos por cada lado, la ventaja sobre la mediana sigue en 3,7 y 3,6 años.

## Una pista para leer

Al mirar en qué se apoya el módulo aparecen palabras que cambian con los años, y en el mismo sentido en los sonetos y en las demás formas:

| Palabra | Sonetos: antes de 1600 → desde 1610 | Otras formas |
|---|---|---|
| aun, aún | 6 % → 32 % | 3 % → 23 % |
| si, sí | 33 % → 61 % | 24 % → 57 % |
| esplendor | 0 % → 14 % | 0 % → 7 % |
| por | 47 % → 17 % | 59 % → 35 % |
| y | 98 % → 80 % | 94 % → 70 % |

Es el porcentaje de poemas que usan la palabra: 49 sonetos antes de 1600 y 76 desde 1610. En las otras formas se cuenta solo el comienzo, unas 95 palabras. Se escogieron entre 206 después de ver los datos, así que son una hipótesis. En los sonetos solo «aun» e «y» pasan el umbral estricto para tantas comparaciones.

## Límites

- El módulo hereda las fechas de Carreira. Si alguna está mal, aprende el error.
- No se ha separado cuánto de la señal es estilo y cuánto es tema.
- El margen del 80 % se cumple en el 81 % de los sonetos seguros, pero solo en el 62 % de los de 1582-1589.
- La lista de satíricos está hecha a mano, y son solo 32.
