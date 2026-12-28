"""Zonas de contorno para los mapas simulados de contaminación.

Sustituye al HeatMap de Folium, que suma puntos cercanos: con una rejilla
uniforme pinta la densidad de la rejilla (un cuadro) y no el valor del modelo.
"""
import folium
import numpy as np
from contourpy import FillType, contour_generator

COLORES = ['#fcd5ce', '#f7a8b8', '#e5739d', '#c2407f', '#8f1f66', '#560d45']


def rejilla(lat_min, lat_max, lon_min, lon_max, n=160):
    """Devuelve matrices de latitud y longitud."""
    lons, lats = np.meshgrid(np.linspace(lon_min, lon_max, n),
                             np.linspace(lat_min, lat_max, n))
    return lats, lons


def etiquetas(niveles):
    """Texto de cada zona; la última no tiene límite superior."""
    return [f"{a} a {b}" for a, b in zip(niveles, niveles[1:])] + [f"Más de {niveles[-1]}"]


def agregar_contornos(destino, lats, lons, valores, niveles):
    """Dibuja una zona por intervalo. Bajo el primer nivel no se pinta nada."""
    gen = contour_generator(lons, lats, valores, fill_type=FillType.OuterOffset)
    limites = list(niveles) + [1e6]
    zonas = []
    for i, texto in enumerate(etiquetas(niveles)):
        poligonos = []
        for puntos, cortes in zip(*gen.filled(limites[i], limites[i + 1])):
            anillos = [np.round(puntos[a:b], 5).tolist() for a, b in zip(cortes, cortes[1:])]
            poligonos.append(anillos)
        if poligonos:
            zonas.append({'type': 'Feature',
                          'properties': {'zona': f'{texto} µg/m³', 'color': COLORES[i]},
                          'geometry': {'type': 'MultiPolygon', 'coordinates': poligonos}})
    if zonas:
        folium.GeoJson(
            {'type': 'FeatureCollection', 'features': zonas},
            style_function=lambda f: {'fillColor': f['properties']['color'], 'fillOpacity': 0.5,
                                      'color': f['properties']['color'], 'weight': 1.5},
            tooltip=folium.GeoJsonTooltip(fields=['zona'], aliases=['PM2.5 simulado:']),
        ).add_to(destino)


def leyenda(titulo, subtitulo, niveles):
    """Leyenda con los mismos colores e intervalos que las zonas."""
    filas = ''.join(
        f'<div><span style="display:inline-block;width:16px;height:12px;margin-right:6px;'
        f'background:{c};opacity:.75;border:1px solid {c}"></span>{t}</div>'
        for c, t in zip(COLORES, etiquetas(niveles)))
    return folium.Element(
        '<div style="position:fixed;bottom:30px;left:12px;z-index:9999;background:white;'
        'border:1px solid #888;border-radius:6px;padding:10px 12px;font:13px/1.5 sans-serif">'
        f'<b>{titulo}</b><br>{subtitulo}<br><b>PM2.5 simulado (µg/m³)</b>{filas}'
        f'<div style="color:#555">Sin color: menos de {niveles[0]}</div></div>')
