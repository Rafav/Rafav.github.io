# Góngora v8: resumen para seguir en Claude Code

30 de diciembre de 2026. Los documentos para compartir son `informe_gongora_v8.md` (y su `.docx`), `nota_fechado_gongora.md` y `pruebas/informe_pruebas.md`: sin historial, sin segunda persona y con los términos definidos. El historial va aquí.

## Qué es

Calcula cuánto apoya el estilo que un soneto sea de Góngora. La v7 medía la distancia al centro de Góngora, y eso no distingue autores (AUC 0,50). La v8 compara cada soneto con los de 51 contemporáneos y se prueba con autores que el modelo no ha visto: AUC 0,97 en general y 0,94 entre satíricos. Suma, a partes iguales, n-gramas de caracteres y de palabras. Da una razón de verosimilitud (RV) con su margen, no un veredicto.

| Fichero | Para qué | Tarda |
|---|---|--:|
| `gongora_v8.py` | Autoría | 3 min |
| `gongora_fecha.py` | Año aproximado (necesita `gongora_v8.py` al lado) | 1,5 min |
| `gongora_ritmo.py` | Escansión con Rantanplan (94 % de versos exactos; el motor v5.2, 61 %) y Fourier con fase | 1 s por soneto |
| `gongora_escansion_curada_v8.csv` | El CSV de escansión de Rafa, con los grupos corregidos según Carreira | — |

## Arrancar

```
pip install numpy scikit-learn
git clone --depth 1 https://github.com/bncolorado/CorpusSonetosSigloDeOro adso
git clone --depth 1 https://github.com/linhd-postdata/rantanplan
python3 gongora_v8.py --carreira gongora_obra-poetica.txt --adso adso --eval 449 439
python3 gongora_fecha.py --carreira gongora_obra-poetica.txt --eval 449 439
python3 gongora_ritmo.py --rantanplan rantanplan --texto soneto.txt
```

- `gongora_obra-poetica.txt` es la edición de Carreira en texto plano. La tiene Rafa; no va en el zip.
- `adso/` y `rantanplan/` son clones: no los subas al repositorio.
- Comprobación: entre satíricos, el 449 da RV 0,94 [0,53–1,49] y el 439, 0,65 [0,30–1,03]. Fechas: 1613 y 1600, con 13 años de margen a cada lado.

## Conclusiones

- **«Con poca luz» (449):** muy probablemente de Góngora, por los testimonios (Vicuña, Pellicer, ms. Gor). La estilometría no decide.
- **«Pálido sol» (439):** sin decidir. Carreira lo da por probable; sus rimas y su vocabulario van en contra.
- **443:** caracteres (0,25) y palabras (4,0) se contradicen; los testimonios resisten. **470:** las dos van en contra; es el más dudoso por estilo, pero cinco manuscritos lo dan a Góngora (Matas 2019, n.º 207), en tres grupos como mucho: AP (March B87-V3-10) y su derivado SS (March B106-V1-25); E (Estrada) y R (Rennert); CS (Cuesta Saavedra, BNE 3906).
- **Inéditos de Góngora:** ninguno localizado.

## Reglas

- Entrena solo con los n.os 1-418 de Carreira. Los 419-477 son probables: se evalúan, no entrenan.
- Nada de «compatible» o «atípico». En el 24 % de las sátiras seguras la RV queda entre 1/3 y 3, y eso no decide nada.
- Valida con autores no vistos. Al fechar, deja fuera el año entero.
- Verso 7 del 449: «gofo», no «golfo».
- Antes de transcribir o anunciar un inédito, comprueba que no esté publicado.
- Español, breve y en Markdown.

## Ya probado, no repetir

- **Que el 0,96 venga de la edición (Carreira frente a ADSO):** no. Véase `pruebas/informe_pruebas.md`.
- **Fourier de los acentos:** AUC 0,59, con fase o sin ella.
- **Fourier de sonidos y límites de palabra:** AUC 0,79 (0,77 sin la frecuencia). Es señal real, pero sumada a los caracteres no añade nada.
- **Duelos contra un solo poeta** (`pruebas/capas_duelos.py`): n-gramas 0,98-1,00, sonidos 0,78-0,95, acentos 0,68-0,92. Fourier no mejora los n-gramas. Frente a Quevedo, el 439 y el 470 quedan más cerca de Quevedo; no es una atribución.
- **¿470 del Góngora joven (McGrady 1977)?** (`pruebas/capas_joven.py`): poco probable. Ninguno de los 32 sonetos de 1582-1585 puntúa tan bajo, y el módulo de fechas da 1614. No descarta un poema anterior a 1582.
- **Sumar la prosodia de la v7 a la v8:** no mejora (0,000).
- **Fechar por el ritmo:** falla más que decir siempre 1609.
- **Fechar por n-gramas:** falla 7,8 años, frente a 11,6 de decir siempre 1609. En los satíricos la mejora puede ser nula.

## Historial

- **30-12-2026.** Lector corregido (466; 464 y 468 desde ADSO). Etiqueta «satírico» común: AUC satírico de 0,84 a 0,88. Suma de palabras a los caracteres: de 0,88 a 0,94. Las RV publicadas ese día en el commit `9c7b0b9` son las de solo caracteres.
- Las palabras gramaticales, el tema enmascarado y los pares raros se rehicieron con código nuevo (`pruebas/capas.py`): no son comparables con las cifras del informe del día 29.

## Pendiente

1. **Hecho el 30-12-2026: la etiqueta «satírico».** La pone `registro`, con la misma regla para todos y sin entrenar con Góngora. Reproduce la lista a ojo con AUC 0,94. En 40 sonetos ajenos leídos a ciegas: AUC 0,94, pero casi la mitad de los marcados (9 de 20) no me parecieron satíricos. Falta un segundo lector.
2. **Los márgenes de la RV** son optimistas: no incluyen la incertidumbre del entrenamiento.
3. **La columna `sinalefas` del CSV** cuenta de menos en unos 200 versos. Rantanplan puede servir para rehacerla.
4. **Faltan README y pruebas automáticas.**
5. **Los sonetos 464 y 468:** OBVIL pierde el texto que sigue a las cursivas; se toman de ADSO (`RESCATE`).
6. **Por leer:** Matas Caballero (*Sonetos*, Cátedra, 2019; comentario al 470) y López Bueno (2012).

## Manuscritos, parado

- **Sevilla, A 331/247 y 248:** no traen a Góngora en los índices ni en los ff. 1-30 del 248.
- **BNE 22852, 14070/3 y R-8104:** traen o pueden traer poemas atribuidos a Góngora. Mira primero si Carreira ya los publicó; luego coteja los primeros versos con su índice.
