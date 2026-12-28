# Accesibilidad al AICM en transporte público y efecto del Gran Premio de F1

**Reporte final, versión 2.0** · Diciembre de 2026

Roberto Alfonso Rojas Ávila<br>
Programa Delfín 2026, Laboratorio de Inteligencia Artificial Geoespacial, UPIITA-IPN

> **Esta versión sustituye a la 1.0 (julio de 2026).** La anterior presentaba como hallazgos resultados obtenidos con datos simulados y conclusiones que los datos no sostienen. La sección 2 indica qué cambia. La versión 1.0 no debe citarse. Fue un trabajo en equipo; esta revisión y sus resultados nuevos son responsabilidad de quien la firma.

## 1. Resumen

Este reporte estudia la accesibilidad al Aeropuerto Internacional de la Ciudad de México (AICM) en transporte público y lo que ocurre a su alrededor durante un evento masivo: el Gran Premio de la Ciudad de México, que se corre en el Autódromo Hermanos Rodríguez.

1. **La distancia al aeropuerto es muy desigual.** En promedio, las paradas de Venustiano Carranza están a 4.2 km en línea recta; las de Cuajimalpa, a 27.5 km.
2. **Las zonas lejanas también tienen menos servicio programado:** entre semana, 7.6 viajes por hora por parada a 20 km o más del AICM, contra 23.7 a menos de 10 km (3.1 veces menos).
3. **La F1 casi duplica las entradas al Metro junto al Autódromo:** +90 %, con un intervalo de 95 % de +69 % a +113 % (seis carreras, 2021 a 2026).
4. **En Terminal Aérea, la estación del aeropuerto, no se observa un cambio claro:** +1 %, de −3 % a +5 %.
5. **No se observa un aumento claro de contaminación en las estaciones cercanas al Autódromo:** el PM2.5 cambió −0.7 µg/m³, de −1.6 a +0.2 (diez carreras, 2015 a 2025).

No se midió cuánto tarda en llegar al aeropuerto la mayoría de las personas usuarias. Esa parte de la pregunta original sigue abierta.

## 2. Qué cambia respecto a la versión 1.0

| Afirmación de la versión 1.0 | Estado | Motivo |
|---|---|---|
| La F1 aumenta el PM2.5 en 107 % y el NO2 en 112 % | Retirada | Las series eran simuladas y el aumento se fijó en el código. Las mediciones no muestran un aumento claro |
| Hora pico, día más activo y 280 anomalías | Retirada | Provenían de una serie de viajes simulada |
| Correlación entre viajes y contaminación (0.5 a 0.6) | Retirada | Comparaba dos series simuladas |
| Servicio 1.9 veces más lento donde el IDH es menor | Retirada | Solo compara seis alcaldías, no es significativa (r = 0.56, p ≈ 0.24) y los valores de IDH no tienen fuente verificada |
| El Autódromo y el Foro Sol operan al límite (1.19x y 1.78x) | Retirada | El cálculo multiplicaba por 60 una cifra que ya estaba por hora |
| Frecuencia de 27.1 viajes por hora y 2.8 veces menos en zonas lejanas | Corregida: 18.2 entre semana y 3.1 veces menos | Se sumaban en una sola cifra los servicios de entre semana, sábado y domingo |
| El servicio es igual en hora pico y valle | Retirada | El GTFS declara un solo intervalo para ambas franjas en el 74 % de los recorridos, incluido todo el Metro. No permite saber si el servicio cambia |
| Velocidad de 15.8 km/h y 54 minutos en promedio | Retirada | Solo 162 paradas tienen una velocidad válida, las de ruta directa; no representan a la ciudad |
| Distancia promedio de 14.2 km | Corregida: 13.2 km | Recalculada con las 11,362 paradas |
| 1,205 rutas | Corregida: 301 | 1,205 es el número de recorridos (`trips`), no de rutas |

Las recomendaciones de la versión 1.0 basadas en estos puntos también quedan retiradas.

## 3. Datos

| Fuente | Uso | Periodo |
|---|---|---|
| GTFS de la CDMX: 11,362 paradas, 301 rutas, 10 agencias | Distancia de cada parada al AICM y frecuencia programada | Archivos del 16 de febrero de 2026 |
| SIMAT, red RAMA: PM2.5, PM10, NO2 y CO por hora y estación | Contaminación en la F1 | 2015 a octubre de 2026 |
| Afluencia diaria del Metro, por estación | Entradas al Metro en la F1 | 2021 a noviembre de 2026 |

## 4. Métodos

**Distancia.** Línea recta entre cada parada y el AICM. Cada parada se asignó a la alcaldía con el centroide más cercano. Ese método evita contar dos veces las paradas, pero es aproximado: no usa los límites oficiales.

**Frecuencia.** Viajes programados por hora en cada parada, según `frequencies.txt`, por separado para entre semana, sábado y domingo. Hora pico: 7 a 9 y 18 a 20 h. Hora valle: 10 a 16 h.

**Efecto de la F1.** Se comparó el fin de semana de carrera, de viernes a domingo, con las cuatro semanas anteriores y las cuatro posteriores. Las reglas se fijaron antes de calcular los resultados.

- *Contaminación.* Promedio por estación de monitoreo, con al menos 75 % de las horas. Al cambio de las estaciones a menos de 9 km del Autódromo se le resta el de las que están a más de 10 km, para descontar lo que ocurrió en toda la ciudad. PM2.5 fue el contaminante principal.
- *Metro.* Cada día se comparó con la mediana del mismo día de la semana. Lo esperado se ajustó por el cambio del resto de la red, sin las Líneas 5 y 9.
- *Intervalos.* t de 95 % entre carreras. En el Metro se calculó sobre logaritmos.

En 2020 no hubo carrera. Ese año no entra en el promedio y sirve de comparación.

## 5. Resultados

### 5.1 Distancia al aeropuerto

| Alcaldía | Paradas | Distancia media (km) |
|---|---|---|
| Venustiano Carranza | 1,201 | 4.2 |
| Iztacalco | 540 | 5.6 |
| Cuauhtémoc | 599 | 8.7 |
| Gustavo A. Madero | 1,333 | 9.6 |
| Iztapalapa | 822 | 11.1 |
| Azcapotzalco | 979 | 12.7 |
| Benito Juárez | 820 | 13.0 |
| Miguel Hidalgo | 1,191 | 13.3 |
| Coyoacán | 1,398 | 16.3 |
| Tláhuac | 290 | 19.2 |
| Álvaro Obregón | 973 | 20.1 |
| Xochimilco | 698 | 21.5 |
| Magdalena Contreras | 113 | 24.0 |
| Tlalpan | 193 | 26.0 |
| Milpa Alta | 73 | 27.3 |
| Cuajimalpa | 139 | 27.5 |

En diez de las dieciséis alcaldías no hay un tiempo de viaje calculado, porque el análisis solo consideró rutas directas, sin transbordos.

### 5.2 Frecuencia programada

Viajes por hora por parada, en hora pico (media):

| Distancia al AICM | Entre semana | Sábado | Domingo |
|---|---|---|---|
| Menos de 10 km | 23.7 | 21.7 | 20.9 |
| De 10 a 20 km | 18.0 | 16.7 | 16.4 |
| 20 km o más | 7.6 | 6.7 | 6.2 |
| **Todas las paradas** | **18.2** | **16.7** | **16.2** |

La diferencia por distancia se mantiene los tres tipos de día. La mediana entre semana también baja, de 12.0 a 4.4. Unas pocas paradas con mucho servicio elevan la media.

### 5.3 Entradas al Metro en la F1

| Zona | Cambio medio | Intervalo de 95 % | Entradas adicionales por carrera |
|---|---|---|---|
| Velódromo, Ciudad Deportiva y Puebla | +90 % | +69 % a +113 % | unas 110,000 |
| Terminal Aérea | +1 % | −3 % a +5 % | sin cambio claro |

![Figura 1](../visualizaciones/f1_metro/efecto_f1_metro.png)

*Figura 1. Cambio en las entradas al Metro, de viernes a domingo, en cada carrera. El rombo es la media de seis carreras con su intervalo de 95 %.*

El aumento junto al Autódromo aparece en las seis carreras, entre +56 % (2022) y +108 % (2024). Al tratar cada fin de semana vecino como si fuera la carrera, el mayor aumento fue de 32 %. Sin las fechas del Corona Capital, que se hace en el mismo recinto, la media es +91 %.

### 5.4 Contaminación en la F1

| Contaminante | Nivel normal | Cambio medio | Intervalo de 95 % |
|---|---|---|---|
| PM2.5 | 20.1 µg/m³ | −0.7 | −1.6 a +0.2 |
| PM10 | 37.4 µg/m³ | −1.0 | −3.3 a +1.4 |
| NO2 | 26.0 ppb | +0.2 | −1.1 a +1.6 |
| CO | 0.53 ppm | −0.02 | −0.06 a +0.02 |

![Figura 2](../visualizaciones/f1_contaminacion/efecto_f1_pm25.png)

*Figura 2. Cambio de PM2.5 en las estaciones cercanas al Autódromo, descontando el de las lejanas. El círculo vacío es 2020, sin carrera.*

Los cuatro intervalos incluyen el cero: no se puede afirmar que la carrera empeore ni que mejore el aire. A esa distancia sí queda descartado un aumento de PM2.5 parecido al 107 % de la versión 1.0. En 2020, sin carrera, el mismo cálculo da −0.9 µg/m³.

## 6. Límites

- **La estación de monitoreo más cercana está a casi 4 km del Autódromo.** No se mide lo que ocurre junto a la pista ni en sus accesos.
- **Son pocas carreras:** diez para el aire y seis para el Metro. En 2024 y 2025 solo hubo dos estaciones cercanas con PM2.5.
- **El promedio de tres días puede ocultar picos** de pocas horas.
- **El clima se descuenta solo de forma indirecta**, con las estaciones lejanas.
- **Se cuentan entradas al Metro, no personas.** Quien viaja varias veces cuenta varias veces, y no se registran las salidas.
- **Que Terminal Aérea no cambie no significa que el trayecto tarde lo mismo.** No hay mediciones de tiempo de viaje durante la carrera.
- **La frecuencia es la programada, no la observada.** Además, casi todos los calendarios del GTFS publicado vencían el 31 de diciembre de 2025.
- **El AICM se representa con un solo punto**, no con cada terminal.
- **La distancia no es accesibilidad.** Faltan los transbordos, las esperas y el costo.

## 7. Conclusiones

La F1 concentra una demanda adicional muy grande en tres estaciones de la Línea 9, y esa demanda no se refleja en la estación del aeropuerto. Con la red de monitoreo existente no se observa un aumento claro de contaminación asociado a la carrera.

Sobre la pregunta original, este trabajo describe qué tan lejos está cada zona del AICM y cuánto servicio programado tiene, pero todavía no responde qué tan accesible es. Para eso hace falta calcular viajes completos, con transbordos y tiempos de espera.

## 8. Recomendaciones

1. **Para la operación de eventos:** planear la capacidad de Velódromo, Ciudad Deportiva y Puebla con un aumento cercano al doble de lo habitual durante los tres días.
2. **Para medir el aire en eventos:** colocar monitores temporales junto al Autódromo y sus accesos. La red actual no puede responder por esa zona.

## 9. Trabajo pendiente

1. Calcular tiempos de viaje con transbordos.
2. Usar datos socioeconómicos oficiales, con fuente y año.
3. Asignar las paradas con los límites oficiales de las alcaldías.
4. Agregar la carrera de 2026 al análisis de contaminación. Los datos disponibles terminaban el 31 de octubre, un día antes.

## 10. Cómo repetir los análisis

```bash
pip install -r requirements.txt
python codigo/frecuencia_por_tipo_de_dia.py --descargar
python codigo/efecto_f1_contaminacion.py --descargar
python codigo/efecto_f1_metro.py --descargar
```

La tabla por alcaldía de la sección 5.1 proviene de la versión 1.0 y no se recalculó. La distancia media general sí.

## Referencias

- Gobierno de la Ciudad de México. *Afluencia diaria del Metro CDMX.* Portal de Datos Abiertos. https://datos.cdmx.gob.mx/dataset/afluencia-diaria-del-metro-cdmx
- Sistema de Monitoreo Atmosférico de la Ciudad de México (SIMAT). *Bases de datos, Red Automática de Monitoreo Atmosférico (RAMA).* https://www.aire.cdmx.gob.mx/rama.php
- Coordenadas de las estaciones del SIMAT: metadatos en Zenodo. https://zenodo.org/record/4543547
- Portal de Datos Abiertos de la Ciudad de México. *GTFS estático de la Ciudad de México.* https://datos.cdmx.gob.mx/dataset/gtfs
- Fechas de las carreras: RacingNews365, Autódromo Hermanos Rodríguez. https://racingnews365.com/circuits/autodromo-hermanos-rodriguez/events
- Código y resultados: https://github.com/roavroberto/accesibilidad-aicm-delfin2026

## Agradecimientos

Al Programa Delfín 2026, al Laboratorio de Inteligencia Artificial Geoespacial de UPIITA-IPN, a Datos Abiertos CDMX y al SIMAT.
