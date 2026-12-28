# Accesibilidad al AICM en transporte público

¿Qué tan accesible es el Aeropuerto Internacional de la Ciudad de México (AICM) para quienes usan el transporte público de la ciudad?

**[Ver los mapas en línea](https://roavroberto.github.io/accesibilidad-aicm-delfin2026/)**

Proyecto del Programa Delfín 2026, Laboratorio de Inteligencia Artificial Geoespacial, UPIITA-IPN.
Responsable: Roberto Alfonso Rojas Ávila. La versión original (Delfín 2026) fue un trabajo en equipo; la revisión y el reporte 2.0 (diciembre de 2026) son solo suyos.

> **Corrección (diciembre de 2026).** Versiones anteriores presentaban como hallazgos cifras de contaminación, viajes y tiempos durante eventos que provienen de **datos simulados**. También incluían conclusiones que los datos no sostienen. Abajo se indica qué es real, qué es simulado y qué se retiró.

## Qué es real y qué es simulado

| Parte | Origen | ¿Se puede citar? |
|---|---|---|
| Paradas y distancia al AICM | GTFS de la CDMX | Sí |
| Frecuencia en hora pico y valle | GTFS (`frequencies.txt`) | Sí, por tipo de día y como servicio programado |
| Tiempo y velocidad al AICM | GTFS, solo rutas directas (162 paradas con velocidad válida) | Solo con sus límites |
| Datos socioeconómicos | Valores aproximados escritos en el código, sin fuente verificada | No |
| Contaminación en la F1, 2015 a 2025 | Mediciones por hora del SIMAT | Sí, con sus límites |
| Entradas al Metro en la F1, 2021 a 2026 | Datos abiertos del Metro, por día y estación | Sí, con sus límites |
| Series de viajes y anomalías | **Simulado** | No |

## Contaminación en el fin de semana de la F1

**No se observa un aumento claro de contaminación en las estaciones cercanas al Autódromo.** Promedio de 10 carreras (2015 a 2025, sin 2020):

| Contaminante | Nivel normal | Cambio medio | Intervalo de 95 % |
|---|---|---|---|
| **PM2.5 (principal)** | 20.1 µg/m³ | −0.7 | −1.6 a +0.2 |
| PM10 | 37.4 µg/m³ | −1.0 | −3.3 a +1.4 |
| NO2 | 26.0 ppb | +0.2 | −1.1 a +1.6 |
| CO | 0.53 ppm | −0.02 | −0.06 a +0.02 |

![Cambio de PM2.5 por carrera](visualizaciones/f1_contaminacion/efecto_f1_pm25.png)

**Método.** Se compara el promedio de viernes a domingo de la carrera con las cuatro semanas anteriores y las cuatro posteriores, y se resta el cambio de las estaciones a más de 10 km. Las cercanas son las que están a menos de 9 km. Las reglas se fijaron antes de calcular. En 2020, sin carrera, el mismo cálculo da −0.9 µg/m³ de PM2.5.

**Límites**

- La estación más cercana está a casi 4 km: no se mide lo que ocurre junto a la pista ni en sus accesos.
- Son 10 carreras, y en 2024 y 2025 solo hubo dos estaciones cercanas con PM2.5.
- El promedio de tres días puede ocultar picos de pocas horas.
- El clima solo se descuenta de forma indirecta, con las estaciones lejanas.
- 2026 no está incluido: al descargar los datos, terminaban el 31 de octubre, un día antes de la carrera.

## Entradas al Metro en el fin de semana de la F1

**La F1 casi duplica las entradas al Metro junto al Autódromo, y no se observa un cambio claro en la estación del aeropuerto.** Seis carreras (2021 a 2026), de viernes a domingo:

| Zona | Cambio medio | Intervalo de 95 % | Entradas adicionales por carrera |
|---|---|---|---|
| **Velódromo, Ciudad Deportiva y Puebla** | +90 % | +69 % a +113 % | unas 110,000 |
| Terminal Aérea | +1 % | −3 % a +5 % | sin cambio claro |

![Cambio en las entradas al Metro por carrera](visualizaciones/f1_metro/efecto_f1_metro.png)

**Método.** Cada día de la carrera se compara con la mediana del mismo día de la semana en las cuatro semanas anteriores y las cuatro posteriores, ajustada por el cambio del resto de la red (estaciones abiertas todo el periodo, sin las Líneas 5 y 9). Las reglas se fijaron antes de calcular. Sin las fechas del Corona Capital, que se hace en el mismo recinto, el resultado junto al Autódromo es +91 %.

**Límites**

- Se cuentan entradas, no personas: quien viaja varios días o hace varios viajes cuenta varias veces.
- Solo se registran las entradas a cada estación. Reflejan más el regreso de la carrera que la llegada.
- Que Terminal Aérea no cambie no significa que llegar al aeropuerto tome el mismo tiempo. Eso no se mide aquí.
- Son seis carreras: el archivo publicado empieza en 2021.

## Resultados con datos del GTFS

- **Cobertura:** 11,362 paradas analizadas.
- **Distancia:** Venustiano Carranza (4.2 km en promedio) e Iztacalco (5.6 km) son las alcaldías más cercanas; Cuajimalpa (27.5 km) y Milpa Alta (27.3 km), las más lejanas.
- **Frecuencia programada, entre semana en hora pico:** 18.2 viajes por hora por parada, en promedio. A menos de 10 km del AICM son 23.7; a 20 km o más, 7.6 (3.1 veces menos).

### Límites

- La distancia es en línea recta y la frecuencia es la programada, no la observada.
- El GTFS no permite comparar hora pico y valle: el 74 % de los recorridos declara el mismo intervalo para ambas, incluido todo el Metro.
- El tiempo de viaje solo considera rutas directas, sin transbordos. Por eso falta en 10 de las 16 alcaldías.
- Cada parada se asignó a la alcaldía con el centroide más cercano, no por sus límites oficiales. Los promedios por alcaldía son aproximados.

## Ejercicios con datos simulados

Muestran el método y las visualizaciones. **No describen lo que ocurrió.**

- **Contaminación en eventos** (`analisis_eventos_contaminacion.py`): valores base con ruido aleatorio y un aumento fijado en el código. Lo sustituye el análisis de la F1 con datos reales.
- **Series de viajes** (`analisis_series_temporales.py`): la hora pico, el día más activo y las anomalías se definieron al generar la serie. Para la F1, la sustituye el análisis del Metro con datos reales.

Los mapas simulados de contaminación y de tiempos de viaje se retiraron en diciembre de 2026. Siguen en el historial de Git.

## Conclusiones retiradas

- **"Los eventos masivos duplican la contaminación":** provenía de datos simulados. Las mediciones no muestran un aumento claro en la F1.
- **"El transporte es 1.9 veces más lento donde hay menor IDH":** compara solo seis alcaldías, la correlación no es significativa (r = 0.56, n = 6, p ≈ 0.24) y los valores de IDH no tienen fuente verificada.
- **"El 78.7 % del área son desiertos de transporte":** el área era un rectángulo de 4,800 km², mucho mayor que la ciudad, con zonas que el análisis no cubre.
- **"Cuauhtémoc concentra el 62 % de las paradas":** el conteo suma más paradas de las que existen.
- **"La frecuencia es igual en hora pico y valle (27.1 viajes por hora)":** se sumaban los servicios de entre semana, sábado y domingo, y el GTFS no distingue ambas franjas en la mayoría de los recorridos.
- **"El Autódromo y el Foro Sol operan al límite" (1.19x y 1.78x):** el cálculo multiplica por 60 una cifra que ya estaba por hora.

Las imágenes y los documentos anteriores se conservan como registro y pueden contener estas cifras.

## Cómo ejecutarlo

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Los datos no están en el repositorio. Este comando descarga el GTFS en `datos/gtfs/` y calcula la frecuencia: `python codigo/frecuencia_por_tipo_de_dia.py --descargar`. Los scripts se ejecutan desde la raíz del repositorio; con los datos ya procesados, el panel se abre así:

```bash
streamlit run codigo/dashboard_streamlit.py
```

Para repetir los análisis de la F1, estos comandos descargan los datos del SIMAT (unos 36 MB) y del Metro (unos 21 MB) y generan las gráficas, el mapa y las tablas:

```bash
python codigo/efecto_f1_contaminacion.py --descargar
python codigo/efecto_f1_metro.py --descargar
```

## Estructura

- `codigo/`: scripts de procesamiento, análisis y mapas
- `documentacion/`: metodología, estado del arte y reportes. El vigente es [reporte_final_v2.md](documentacion/reporte_final_v2.md)
- `visualizaciones/`: mapas y gráficas
- `index.html`: portal de mapas

## Pendientes

1. Agregar la carrera de 2026 al análisis de contaminación cuando el [SIMAT](https://www.aire.cdmx.gob.mx/) publique los datos, y repetir el análisis con el Vive Latino.
2. Usar datos socioeconómicos oficiales, con fuente y año.
3. Calcular tiempos con transbordos.
4. Repetir el análisis de cobertura con los límites reales de la ciudad.
5. Asignar las paradas por los límites oficiales de las alcaldías.

Datos de contaminación: Sistema de Monitoreo Atmosférico de la Ciudad de México (SIMAT), red RAMA. Coordenadas de estaciones: [Zenodo 4543547](https://zenodo.org/record/4543547).

Datos del Metro: [Afluencia diaria del Metro CDMX](https://datos.cdmx.gob.mx/dataset/afluencia-diaria-del-metro-cdmx), Portal de Datos Abiertos de la CDMX.

Mapas base: © colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright).
