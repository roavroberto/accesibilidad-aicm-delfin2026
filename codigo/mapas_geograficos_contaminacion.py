#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mapas Geográficos de Contaminación: Evolución Espacial alrededor del AICM
Programa Delfín 2026 - Accesibilidad al AICM

Genera mapas geográficos reales de la CDMX mostrando cómo la contaminación
se incrementa y dispersa alrededor del AICM durante eventos masivos.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime, timedelta
import folium
from aviso_simulacion import agregar_aviso, CONTAMINACION
from capa_contornos import COLORES, agregar_contornos, leyenda, rejilla
import warnings
warnings.filterwarnings('ignore')

# Configuración
RESULTADOS_DIR = Path("datos/resultados")
SERIES_DIR = RESULTADOS_DIR / "series_temporales"
VIZ_DIR = Path("visualizaciones")
MAPAS_GEO_DIR = VIZ_DIR / "mapas_geograficos_contaminacion"

# Coordenadas del AICM
AICM_LAT = 19.43531
AICM_LON = -99.08367

# Mismos intervalos en todos los períodos, para poder compararlos (µg/m³)
NIVELES = [30, 50, 70, 90, 110, 130]
LIMITES = (19.25, 19.60, -99.30, -98.90)

# Estaciones del SIMAT cercanas al AICM
ESTACIONES_SIMAT = {
    'Peñones': {'lat': 19.4097, 'lon': -99.0847, 'distancia_km': 2.85},
    'Merced': {'lat': 19.4241, 'lon': -99.1192, 'distancia_km': 3.93},
    'UAM-Iztapalapa': {'lat': 19.3573, 'lon': -99.0739, 'distancia_km': 8.73},
    'Xalostoc': {'lat': 19.5244, 'lon': -99.0817, 'distancia_km': 9.91}
}

# Eventos masivos con coordenadas de venues
EVENTOS = [
    {
        'nombre': 'Concierto Foro Sol',
        'fecha_inicio': '2025-03-15 18:00:00',
        'duracion_horas': 6,
        'asistentes': 65000,
        'tipo': 'concierto',
        'venue_lat': 19.39472,
        'venue_lon': -99.09333
    },
    {
        'nombre': 'Gran Premio F1',
        'fecha_inicio': '2025-10-25 10:00:00',
        'duracion_horas': 72,
        'asistentes': 80000,
        'tipo': 'deportivo',
        'venue_lat': 19.39167,
        'venue_lon': -99.09833
    },
    {
        'nombre': 'Temporada Decembrina',
        'fecha_inicio': '2025-12-20 00:00:00',
        'duracion_horas': 288,
        'asistentes': 30000,
        'tipo': 'temporada',
        'venue_lat': 19.43531,
        'venue_lon': -99.08367
    }
]

def haversine(lat1, lon1, lat2, lon2):
    """Calcula distancia en km entre dos puntos"""
    R = 6371
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi/2)**2 + np.cos(phi1)*np.cos(phi2)*np.sin(dlambda/2)**2
    return R * 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))

def cargar_datos():
    """Carga las series de contaminación"""
    print("="*80)
    print("CARGA DE DATOS")
    print("="*80)
    
    df_contaminacion = pd.read_csv(SERIES_DIR / "series_contaminacion_aicm.csv")
    df_contaminacion['fecha'] = pd.to_datetime(df_contaminacion['fecha'])
    
    print(f"✓ Series de contaminación cargadas: {len(df_contaminacion):,} registros")
    
    return df_contaminacion

def calcular_contaminacion_punto(lat, lon, evento, periodo, df_contaminacion):
    """
    Calcula el nivel de contaminación en un punto específico.
    Modelo mejorado con incrementos más dramáticos durante eventos.
    """
    # Distancia al venue
    dist_venue = haversine(lat, lon, evento['venue_lat'], evento['venue_lon'])
    
    # Distancia al AICM
    dist_aicm = haversine(lat, lon, AICM_LAT, AICM_LON)
    
    # Contaminación base
    contam_base = 25  # µg/m³
    
    # Factor de evento según período (MUCHO MÁS DRAMÁTICO)
    if periodo == 'antes':
        factor_evento = 1.0
        dispersion = 2.0
    elif periodo == 'durante':
        # Incremento masivo durante eventos
        factor_evento = 4.0  # 300% incremento
        dispersion = 5.0  # Dispersión más amplia
    else:  # después
        factor_evento = 1.8  # 80% incremento residual
        dispersion = 3.5
    
    # Impacto del venue (gaussiana más amplia y pronunciada)
    impacto_venue = np.exp(-(dist_venue ** 2) / (2 * dispersion ** 2)) * factor_evento
    
    # Impacto del AICM (tráfico aeroportuario constante)
    impacto_aicm = np.exp(-(dist_aicm ** 2) / (2 * 4 ** 2)) * 1.5
    
    # Contaminación total
    contam_total = contam_base * (1 + impacto_venue + impacto_aicm)
    
    # Limitar a valores razonables pero más altos
    contam_total = np.clip(contam_total, 10, 200)
    
    return contam_total

def generar_mapa_geografico(evento, df_contaminacion, periodo='durante'):
    """Genera un mapa geográfico con contaminación distribuida espacialmente"""
    print(f"\nGenerando mapa {periodo} para: {evento['nombre']}")
    
    # Crear mapa base centrado en el AICM
    mapa = folium.Map(
        location=[AICM_LAT, AICM_LON],
        zoom_start=11,
        tiles='OpenStreetMap'
    )
    
    # Zonas con el valor del modelo
    lats, lons = rejilla(*LIMITES)
    valores = calcular_contaminacion_punto(lats, lons, evento, periodo, df_contaminacion)
    agregar_contornos(mapa, lats, lons, valores, NIVELES)
    
    # Agregar marcador del AICM
    folium.Marker(
        location=[AICM_LAT, AICM_LON],
        popup='<b>AICM</b><br>Aeropuerto Internacional',
        icon=folium.Icon(color='red', icon='plane', prefix='fa')
    ).add_to(mapa)
    
    # Agregar marcador del venue
    folium.Marker(
        location=[evento['venue_lat'], evento['venue_lon']],
        popup=f'<b>{evento["nombre"]}</b><br>{evento["asistentes"]:,} asistentes',
        icon=folium.Icon(color='orange', icon='star', prefix='fa')
    ).add_to(mapa)
    
    # Agregar marcadores de estaciones SIMAT
    for nombre, coords in ESTACIONES_SIMAT.items():
        folium.Marker(
            location=[coords['lat'], coords['lon']],
            popup=f'<b>Estación {nombre}</b><br>Distancia: {coords["distancia_km"]:.2f} km',
            icon=folium.Icon(color='blue', icon='info-sign')
        ).add_to(mapa)
    
    # Agregar leyenda
    periodo_nombres = {
        'antes': 'Antes del Evento',
        'durante': 'Durante el Evento',
        'despues': 'Después del Evento'
    }
    
    mapa.get_root().html.add_child(
        leyenda(periodo_nombres[periodo], evento['nombre'], NIVELES))
    
    return mapa

def guardar_mapa(mapa, evento, periodo):
    """Guarda el mapa en formato HTML"""
    nombre_archivo = f"mapa_geografico_{evento['nombre'].replace(' ', '_')}_{periodo}.html"
    MAPAS_GEO_DIR.mkdir(parents=True, exist_ok=True)
    agregar_aviso(mapa, CONTAMINACION)
    mapa.save(MAPAS_GEO_DIR / nombre_archivo)
    print(f"✓ Mapa guardado: {MAPAS_GEO_DIR / nombre_archivo}")

def generar_comparativa_visual(evento, df_contaminacion):
    """Compara los 3 períodos con una sola escala de color"""
    print(f"\nGenerando comparativa visual para: {evento['nombre']}")
    
    fig, axes = plt.subplots(1, 3, figsize=(16, 6), sharey=True, layout='constrained')
    lats, lons = rejilla(*LIMITES)
    
    for ax, periodo, titulo in zip(axes, ['antes', 'durante', 'despues'],
                                   ['Antes', 'Durante', 'Después']):
        valores = calcular_contaminacion_punto(lats, lons, evento, periodo, df_contaminacion)
        zonas = ax.contourf(lons, lats, valores, levels=NIVELES + [150], colors=COLORES)
        ax.plot(AICM_LON, AICM_LAT, '^', color='black', ms=9, label='AICM')
        if evento['tipo'] != 'temporada':
            ax.plot(evento['venue_lon'], evento['venue_lat'], 's', color='white',
                    mec='black', ms=9, label='Recinto')
        ax.set_title(titulo, fontsize=13)
        ax.set_xlabel('Longitud')
        ax.set_aspect(1 / np.cos(np.radians(AICM_LAT)))
        ax.locator_params(axis='x', nbins=5)
    
    axes[0].set_ylabel('Latitud')
    axes[0].legend(loc='upper left')
    fig.colorbar(zonas, ax=axes, label='PM2.5 simulado (µg/m³)', shrink=0.8)
    fig.suptitle(f"{evento['nombre']}: DATOS SIMULADOS, no son mediciones", fontsize=15)
    
    nombre_archivo = f"comparativa_espacial_{evento['nombre'].replace(' ', '_')}.png"
    plt.savefig(MAPAS_GEO_DIR / nombre_archivo, dpi=130)
    print(f"✓ Comparativa guardada: {MAPAS_GEO_DIR / nombre_archivo}")
    plt.close()

def main():
    print("\n" + "="*80)
    print("MAPAS GEOGRÁFICOS DE CONTAMINACIÓN: EVOLUCIÓN ESPACIAL")
    print("Programa Delfín 2026 - Roberto Rojas")
    print("="*80)
    
    # 1. Cargar datos
    df_contaminacion = cargar_datos()
    
    # 2. Generar mapas para cada evento
    print("\n" + "="*80)
    print("GENERACIÓN DE MAPAS GEOGRÁFICOS")
    print("="*80)
    
    for evento in EVENTOS:
        print(f"\n{'='*80}")
        print(f"Procesando: {evento['nombre']}")
        print(f"{'='*80}")
        
        # Generar mapas para los 3 períodos
        for periodo in ['antes', 'durante', 'despues']:
            mapa = generar_mapa_geografico(evento, df_contaminacion, periodo)
            guardar_mapa(mapa, evento, periodo)
        
        # Generar comparativa visual
        generar_comparativa_visual(evento, df_contaminacion)
    
    print("\n" + "="*80)
    print("ANÁLISIS COMPLETADO")
    print("="*80)
    print(f"\n📁 Archivos generados en: {MAPAS_GEO_DIR}")
    print(f"  - 9 mapas geográficos interactivos (HTML)")
    print(f"  - 3 comparativas visuales (PNG)")
    print(f"\n💡 Abre los archivos HTML en tu navegador para explorar:")
    print(f"  - Contaminación distribuida espacialmente")
    print(f"  - Ubicación del AICM, venues y estaciones SIMAT")
    print(f"  - Evolución antes, durante y después de eventos")

if __name__ == "__main__":
    main()
