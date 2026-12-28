# Accesibilidad al AICM en transporte público

¿Qué tan accesible es el Aeropuerto Internacional de la Ciudad de México (AICM) para quienes usan el transporte público de la ciudad?

**[Ver los mapas en línea](https://roavroberto.github.io/accesibilidad-aicm-delfin2026/)**

Proyecto del Programa Delfín 2026, Laboratorio de Inteligencia Artificial Geoespacial, UPIITA-IPN.
Autores: Roberto Alfonso Rojas Ávila.

> **Corrección (diciembre de 2026).** Versiones anteriores presentaban como hallazgos cifras de contaminación, viajes y tiempos durante eventos que provienen de **datos simulados**. También incluían conclusiones que los datos no sostienen. Abajo se indica qué es real, qué es simulado y qué se retiró.

## Qué es real y qué es simulado

| Parte | Origen | ¿Se puede citar? |
|---|---|---|
| Paradas y distancia al AICM | GTFS de la CDMX | Sí |
| Frecuencia en hora pico y valle | GTFS (`frequencies.txt`) | Sí, como servicio programado |
| Tiempo y velocidad al AICM | GTFS, solo rutas directas (162 paradas con velocidad válida) | Solo con sus límites |
| Datos socioeconómicos | Valores aproximados escritos en el código, sin fuente verificada | No |
| Contaminación durante eventos | **Simulado** | No |
| Series de viajes y anomalías | **Simulado** | No |
| Tiempos de viaje durante eventos | **Simulado**, con un modelo de congestión propio | No |

## Resultados con datos del GTFS

- **Cobertura:** 11,362 paradas analizadas.
- **Distancia:** Venustiano Carranza (4.2 km en promedio) e Iztacalco (5.6 km) son las alcaldías más cercanas; Cuajimalpa (27.5 km) y Milpa Alta (27.3 km), las más lejanas.
- **Frecuencia programada:** 27.1 viajes por hora por parada, en promedio, tanto en hora pico como en valle.
- **Diferencia por distancia:** en hora pico, las paradas a menos de 10 km del AICM tienen 36.7 viajes por hora; las de 20 km o más, 13.1 (2.8 veces menos).

### Límites

- La distancia es en línea recta y la frecuencia es la programada, no la observada.
- El tiempo de viaje solo considera rutas directas, sin transbordos. Por eso falta en 10 de las 16 alcaldías.
- Cada parada se asignó a la alcaldía con el centroide más cercano, no por sus límites oficiales. Los promedios por alcaldía son aproximados.

## Ejercicios con datos simulados

Muestran el método y las visualizaciones. **No describen lo que ocurrió.**

- **Contaminación** (`analisis_eventos_contaminacion.py`): valores base con ruido aleatorio y un aumento por evento fijado en el código. Los incrementos son un supuesto de entrada, no un resultado.
- **Series de viajes** (`analisis_series_temporales.py`): la hora pico, el día más activo y las anomalías se definieron al generar la serie.
- **Tiempos durante eventos** (`mapas_accesibilidad_eventos.py`): aplican un factor de congestión inventado sobre una velocidad supuesta de 15 km/h para todas las paradas.

## Conclusiones retiradas

- **"Los eventos masivos duplican la contaminación":** proviene de datos simulados.
- **"El transporte es 1.9 veces más lento donde hay menor IDH":** compara solo seis alcaldías, la correlación no es significativa (r = 0.56, n = 6, p ≈ 0.24) y los valores de IDH no tienen fuente verificada.
- **"El 78.7 % del área son desiertos de transporte":** el área era un rectángulo de 4,800 km², mucho mayor que la ciudad, con zonas que el análisis no cubre.
- **"Cuauhtémoc concentra el 62 % de las paradas":** el conteo suma más paradas de las que existen.
- **"El Autódromo y el Foro Sol operan al límite" (1.19x y 1.78x):** el cálculo multiplica por 60 una cifra que ya estaba por hora.

Las imágenes y los documentos anteriores se conservan como registro y pueden contener estas cifras.

## Cómo ejecutarlo

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Los datos no están en el repositorio. Descarga el GTFS del [portal de Datos Abiertos de la CDMX](https://datos.cdmx.gob.mx/) y descomprímelo en `datos/gtfs/`. Los scripts se ejecutan desde la raíz del repositorio; con los datos ya procesados, el panel se abre así:

```bash
streamlit run codigo/dashboard_streamlit.py
```

## Estructura

- `codigo/`: scripts de procesamiento, análisis y mapas
- `documentacion/`: metodología, estado del arte y reportes
- `visualizaciones/`: mapas y gráficas
- `index.html`: portal de mapas

## Pendientes

1. Sustituir la contaminación simulada por mediciones del [SIMAT](https://www.aire.cdmx.gob.mx/).
2. Usar datos socioeconómicos oficiales, con fuente y año.
3. Calcular tiempos con transbordos.
4. Repetir el análisis de cobertura con los límites reales de la ciudad.
5. Asignar las paradas por los límites oficiales de las alcaldías.

Mapas base: © colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright).
