# ¿Puede la estilometría desmontar un testimonio?

30 de diciembre de 2026. Marcas: [L] comprobado en local o visto en facsímil. [W] leído en la web. [I] inferencia.

Se repite con `./ejecutar.sh CARPETA_DATOS CARPETA_SALIDA`. La carpeta de datos debe contener `gongora_obra-poetica.txt` y `corpus/adso`.

## 1. La edición no explica el AUC [L]

En la v8, Góngora sale de Carreira y los demás, de ADSO. Hay 78 sonetos seguros en ambas ediciones:

| Modelo entrenado con | AUC, texto de Carreira | AUC, texto de ADSO |
|---|--:|--:|
| Góngora de la v8 (167, Carreira) | 0,946 | 0,945 |
| Solo esos 78, de Carreira | 0,908 | 0,907 |
| Solo esos 78, de ADSO | 0,907 | 0,907 |

## 2. Potencia [L]

Sonetos con RV de 1/10 o menos (evidencia seria en contra):

| | Ajenos detectados | Góngora auténtico rechazado |
|---|--:|--:|
| Todos | 58 % | 1 % |
| Satíricos | 10 % | 3 % (1 de 32) |

- «Con poca luz» (449): RV satírica 0,96. Con la misma regla satírica para todos, de 0,7 a 1,2.
- «Un valentón de espátula», que ADSO da a Góngora y suele atribuirse a Cervantes: 0,98. El método no lo detecta.
- «De humildes padres hija», apócrifo según las *Censuras* de Pólemos: RV general de 21, a favor de Góngora. También hay errores en ese sentido.

## 3. N.º 443, «¿Yo en justa injusta expuesto a la sentencia»

RV 0,21 [0,13–0,32] general; 0,25 [0,05–0,47] satírica.

- **BNE Ms. 2892**: «Soneto 7», con la nota «Al P.e Juan de Pineda de la Compañía porque no le premió un soneto» [L, facsímil en poesi.as]. Colección de obras de Góngora; el colofón dice copiar las copias del «Cardenal de Haro», con «muchos yerros». Jammes duda de que la mención de Faria sea auténtica [W, Todo Góngora, TG040].
- **BNE Ms. 8645**, f. 28: abre los «Sonetos satíricos» [L, facsímil en poesi.as]. Carreira relaciona el códice con la edición de Vicuña de 1627 [W, TG111].
- **Contexto**: justa de Sevilla por la beatificación de san Ignacio, 7 de febrero de 1610. Góngora participó y Pineda fue jurado. Las *Censuras* de Pólemos lo dan por suyo, pero catalogan como «probables» los de esa sección de Carreira [W].
- Pineda no lo cita en su censura de Vicuña de 1628 [W]. No sé si es porque no estaba impreso o porque prefirió callarlo.

**Valoración [I]:** los testimonios resisten. Quien habla es el concursante agraviado, y eso encaja con Góngora. No he comprobado que los dos códices sean independientes.

## 4. N.º 470, «No de la sangre de la diosa bella»

RV 0,14 [0,08–0,22] general; 0,12 [0,06–0,19] entre serios.

- Carreira lo deja como «probable» y sin fecha [L].
- Perugi (*Limite* 9, 2015, n. 62) lo llama «atribuido» y, a través de Martos Pérez (2008: 132), remite a Lara Garrido 1988, p. 291: es la edición del *Cancionero antequerano*, que recopiló Ignacio de Toledo y Godoy en 1627-1628 [W].
- No he localizado ningún otro testimonio. El catálogo de Todo Góngora no lista íncipits de sonetos: su silencio no prueba nada.

**Valoración [I]:** es el que tiene el apoyo más débil de los dos. Quizá su testimonio sea el *Cancionero antequerano* (Antequera, M/6), pero no he visto esa página ni sé qué atribución trae.

## 5. ¿Otro autor? [L]

Clasificación entre 36 autores con al menos 25 sonetos (acierta el 67 %; con Góngora, el 74 %):

| Soneto | Más cercanos | Puesto de Góngora |
|---|---|--:|
| 443 | Bocángel, Hurtado de Mendoza, L. de Argensola, Villamediana: casi empatados | 10 |
| 470 | Villamediana, F. de Borja, Quevedo | 8 |
| 449 | Góngora, Villamediana, Quevedo | 1 |
| 439 | Quevedo, Góngora | 2 |

Ningún candidato destaca. Quedan fuera los antequeranos: Martín de la Plaza (18 sonetos) y Espinosa (20) no llegan al mínimo, y Tejada no está en ADSO.

## 6. Cautelas

- Se han mirado 25 «probables»: alguno puede salir bajo por azar.
- Los apartados 2 y 3 usan la etiqueta satírica antigua.

## 6 bis. Lector y etiqueta satírica, corregidos el 30-12-2026 [L]

- **Lector:** el n.º 466 se perdía porque se le pegaba el 466bis. En el 464 y el 468, el texto de OBVIL pierde lo que sigue a las cursivas, así que se toman de ADSO. Ningún soneto seguro estaba afectado.
- **Etiqueta:** la misma regla para todos los autores, aprendida sin Góngora. Coincide con la lista a ojo con AUC 0,94. En 40 sonetos ajenos leídos a ciegas por un solo lector (Claude), AUC 0,94: 11 de los 20 marcados eran satíricos, y se escapó 1 de los otros 20.

| Entre satíricos | Antes | Ahora |
|---|--:|--:|
| Sonetos (Góngora / ajenos) | 32 / 115 | 29 / 486 |
| AUC | 0,84 | 0,88 |
| Ajenos con RV de 1/10 o menos | 10 % | 22 % |
| Góngora auténtico con RV de 1/10 o menos | 1 de 32 | 1 de 29 |
| 449 «Con poca luz» | 0,96 [0,53–1,51] | 1,45 [0,75–1,98] |
| 439 «Pálido sol» | 1,39 [0,89–2,35] | 2,20 [1,38–3,78] |
| 443 «¿Yo en justa injusta…?» | 0,25 [0,05–0,49] | 0,25 [0,05–0,50] |
| 466 «Quedando con tal peso» | no se leía | 0,60 [0,23–0,93] |

La regla no marca como satírico el 449, así que su RV general, 1,16 [0,89–1,61], es igual de pertinente.

## 7. Por consultar

1. Lara Garrido, *Cancionero antequerano. I: Variedad de sonetos*, 1988, p. 291: folio y atribución del 470.
2. Matas Caballero, Góngora, *Sonetos*, 2019, pp. 1000-1010 (443) y su entrada del 470.
3. Ciplijauskaité, *Sonetos completos*, 1981: aparato de ambos.

## Fuentes

- https://www.poesi.as/index101.htm
- https://arxiu-web.upf.edu/todogongora/_pdf/manus.pdf
- https://research.dial.uclouvain.be/server/api/core/bitstreams/ea107e2a-4b9c-4b5e-b76e-3d53b1127791/content
- https://dialnet.unirioja.es/descarga/articulo/5905443.pdf
