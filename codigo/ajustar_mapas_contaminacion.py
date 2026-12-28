#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ajuste de Mapas Interactivos de Contaminación
Reduce saturación y mejora gradación de colores
"""

import pandas as pd
import numpy as np
import folium
from aviso_simulacion import agregar_aviso, CONTAMINACION
from capa_contornos import agregar_contornos, leyenda, rejilla
from pathlib import Path

# Configuración
RESULTADOS_DIR = Path("datos/resultados")
SERIES_DIR = RESULTADOS_DIR / "series_temporales"
VIZ_DIR = Path("visualizaciones")
MAPAS_DIR = VIZ_DIR / "mapas_contaminacion"

# Coordenadas del AICM
AICM_LAT = 19.43531
AICM_LON = -99.08367

# Mismos intervalos en todos los períodos (µg/m³)
NIVELES = [10, 20, 30, 40, 50]

# Estaciones del SIMAT
ESTACIONES_SIMAT = {
    'Peñones': {'lat': 19.4097, 'lon': -99.0847, 'distancia_km': 2.85},
    'Merced': {'lat': 19.4241, 'lon': -99.1192, 'distancia_km': 3.93},
    'UAM-Iztapalapa': {'lat': 19.3573, 'lon': -99.0739, 'distancia_km': 8.73},
    'Xalostoc': {'lat': 19.5244, 'lon': -99.0817, 'distancia_km': 9.91}
}

# Eventos masivos
EVENTOS = [
    {
        'nombre': 'Concierto Foro Sol',
        'fecha_inicio': '2025-03-15 18:00:00',
        'duracion_horas': 6,
        'asistentes': 65000,
        'venue_lat': 19.39472,
        'venue_lon': -99.09333
    },
    {
        'nombre': 'Gran Premio F1',
        'fecha_inicio': '2025-10-25 10:00:00',
        'duracion_horas': 72,
        'asistentes': 80000,
        'venue_lat': 19.39167,
        'venue_lon': -99.09833
    },
    {
        'nombre': 'Temporada Decembrina',
        'fecha_inicio': '2025-12-20 00:00:00',
        'duracion_horas': 288,
        'asistentes': 30000,
        'venue_lat': 19.43531,
        'venue_lon': -99.08367
    }
]

def cargar_datos():
    """Carga las series de contaminación"""
    print("Cargando datos de contaminación...")
    df = pd.read_csv(SERIES_DIR / "series_contaminacion_aicm.csv")
    df['fecha'] = pd.to_datetime(df['fecha'])
    print(f"✓ {len(df):,} registros cargados")
    return df

def extraer_ventanas(df, evento):
    """Extrae ventanas temporales"""
    from datetime import timedelta
    fecha_inicio = pd.Timestamp(evento['fecha_inicio'])
    duracion = timedelta(hours=evento['duracion_horas'])
    fecha_fin = fecha_inicio + duracion
    
    ventanas = {
        'antes': df[(df['fecha'] >= fecha_inicio - timedelta(days=7)) & (df['fecha'] < fecha_inicio)],
        'durante': df[(df['fecha'] >= fecha_inicio) & (df['fecha'] <= fecha_fin)],
        'despues': df[(df['fecha'] > fecha_fin) & (df['fecha'] <= fecha_fin + timedelta(days=7))]
    }
    return ventanas

def generar_mapa_ajustado(evento, ventanas):
    """Genera mapa con HeatMap ajustado (menos saturado)"""
    print(f"\nGenerando mapa para: {evento['nombre']}")
    
    # Crear mapa base
    mapa = folium.Map(
        location=[AICM_LAT, AICM_LON],
        zoom_start=12,
        tiles=None
    )
    folium.TileLayer('OpenStreetMap', control=False).add_to(mapa)
    
    # Marcadores
    folium.Marker(
        location=[AICM_LAT, AICM_LON],
        popup='<b>AICM</b>',
        icon=folium.Icon(color='red', icon='plane', prefix='fa')
    ).add_to(mapa)
    
    for nombre, coords in ESTACIONES_SIMAT.items():
        folium.Marker(
            location=[coords['lat'], coords['lon']],
            popup=f'<b>{nombre}</b><br>{coords["distancia_km"]:.2f} km',
            icon=folium.Icon(color='blue', icon='info-sign')
        ).add_to(mapa)
    
    folium.Marker(
        location=[evento['venue_lat'], evento['venue_lon']],
        popup=f'<b>{evento["nombre"]}</b><br>{evento["asistentes"]:,} asistentes',
        icon=folium.Icon(color='orange', icon='star', prefix='fa')
    ).add_to(mapa)
    
    # Generar HeatMap para cada período
    periodos_nombres = {
        'antes': 'Antes del Evento',
        'durante': 'Durante el Evento',
        'despues': 'Después del Evento'
    }
    
    for periodo, datos in ventanas.items():
        if len(datos) > 0:
            pm25_prom = datos['PM25'].mean()
            print(f"  {periodo}: PM2.5 promedio = {pm25_prom:.1f} µg/m³")
            
            # Zonas con el valor del modelo; solo un período visible a la vez
            lats, lons = rejilla(AICM_LAT - 0.2, AICM_LAT + 0.2, AICM_LON - 0.2, AICM_LON + 0.2)
            dist_aicm = np.hypot(lats - AICM_LAT, lons - AICM_LON)
            dist_venue = np.hypot(lats - evento['venue_lat'], lons - evento['venue_lon'])
            valores = pm25_prom * (
                np.exp(-dist_aicm**2 / (2 * 0.05**2)) * 0.6 +
                np.exp(-dist_venue**2 / (2 * 0.03**2)) * 0.4
            )
            capa = folium.FeatureGroup(name=periodos_nombres[periodo], overlay=False,
                                       show=(periodo == 'durante'))
            agregar_contornos(capa, lats, lons, valores, NIVELES)
            capa.add_to(mapa)
    
    # Control de capas
    folium.LayerControl(position='bottomright', collapsed=False).add_to(mapa)
    
    # Leyenda
    mapa.get_root().html.add_child(
        leyenda(evento['nombre'], 'Elige el período abajo a la derecha', NIVELES))
    
    # Guardar
    nombre = f"mapa_interactivo_{evento['nombre'].replace(' ', '_')}.html"
    agregar_aviso(mapa, CONTAMINACION)
    mapa.save(MAPAS_DIR / nombre)
    print(f"✓ Guardado: {nombre}")

def main():
    print("="*80)
    print("AJUSTE DE MAPAS INTERACTIVOS DE CONTAMINACIÓN")
    print("="*80)
    
    df = cargar_datos()
    
    for evento in EVENTOS:
        ventanas = extraer_ventanas(df, evento)
        generar_mapa_ajustado(evento, ventanas)
    
    print("\n" + "="*80)
    print("PROCESO COMPLETADO")
    print("="*80)

if __name__ == "__main__":
    main()

