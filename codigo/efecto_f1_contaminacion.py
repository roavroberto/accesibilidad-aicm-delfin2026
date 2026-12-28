#!/usr/bin/env python3
"""Efecto del Gran Premio de F1 en la contaminación, con mediciones del SIMAT.

Uso, desde la raíz del repositorio:
    python codigo/efecto_f1_contaminacion.py --descargar   # baja los datos (unos 36 MB)
    python codigo/efecto_f1_contaminacion.py               # si ya están descargados

Método, fijado antes de ver los resultados:
1. Promedio de viernes a domingo por estación (se exige 75% de las horas).
2. Carrera menos la media de las 4 semanas anteriores y las 4 posteriores.
3. Estaciones a menos de 9 km del Autódromo menos estaciones a más de 10 km.
4. Media de las carreras con intervalo t de 95%. 2020, sin carrera, es la prueba.
"""
import argparse
import io
import time
import urllib.request
import zipfile
from pathlib import Path

import folium
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

DATOS = Path('datos/externos/rama')
SALIDA = Path('visualizaciones/f1_contaminacion')
URL = 'https://www.aire.cdmx.gob.mx/descargas/Opendata/Bases_publicas/RAMA/{:02d}RAMA.zip'
CONTAMINANTES = {'PM25': 'PM2.5', 'PM10': 'PM10', 'NO2': 'NO2', 'CO': 'CO'}
UNIDAD = {'PM25': 'µg/m³', 'PM10': 'µg/m³', 'NO2': 'ppb', 'CO': 'ppm'}

# Domingo de cada carrera; en 2020 se canceló y se usa la fecha prevista
CARRERAS = {2015: '2015-11-01', 2016: '2016-10-30', 2017: '2017-10-29', 2018: '2018-10-28',
            2019: '2019-10-27', 2020: '2020-11-01', 2021: '2021-11-07', 2022: '2022-10-30',
            2023: '2023-10-29', 2024: '2024-10-27', 2025: '2025-10-26', 2026: '2026-11-01'}
CARRERAS = {a: pd.Timestamp(d) for a, d in CARRERAS.items()}
SIN_CARRERA = 2020

AUTODROMO = (19.4045, -99.0905)  # aproximado
# Longitud y latitud: https://zenodo.org/record/4543547 (metadatos de estaciones del SIMAT)
ESTACIONES = {
    'MER': ('Merced', -99.120, 19.425), 'HGM': ('Hospital General', -99.152, 19.412),
    'NEZ': ('Nezahualcóyotl', -99.028, 19.394), 'UIZ': ('UAM Iztapalapa', -99.074, 19.361),
    'BJU': ('Benito Juárez', -99.160, 19.370), 'GAM': ('Gustavo A. Madero', -99.095, 19.483),
    'SAC': ('Santiago Acahualtepec', -99.009, 19.346), 'XAL': ('Xalostoc', -99.082, 19.526),
    'UAX': ('UAM Xochimilco', -99.104, 19.304), 'SAG': ('San Agustín', -99.030, 19.533),
    'MGH': ('Miguel Hidalgo', -99.203, 19.404), 'PED': ('Pedregal', -99.204, 19.325),
    'TLA': ('Tlalnepantla', -99.205, 19.529), 'LAA': ('Lab. de Análisis Ambiental', -99.147, 19.484),
    'AJM': ('Ajusco Medio', -99.208, 19.272), 'SFE': ('Santa Fe', -99.263, 19.357),
    'MON': ('Montecillo', -98.903, 19.460), 'CHO': ('Chalco', -98.886, 19.267),
    'TAH': ('Tláhuac', -99.011, 19.246), 'FAC': ('FES Acatlán', -99.244, 19.482),
    'CUA': ('Cuajimalpa', -99.292, 19.365)}


def distancia_km(lat, lon):
    a, b, c, d = map(np.radians, (*AUTODROMO, lat, lon))
    h = np.sin((c - a) / 2)**2 + np.cos(a) * np.cos(c) * np.sin((d - b) / 2)**2
    return 12742 * np.arcsin(np.sqrt(h))


KM = {e: distancia_km(lat, lon) for e, (_, lon, lat) in ESTACIONES.items()}
CERCA = [e for e in KM if KM[e] < 9]
LEJOS = [e for e in KM if KM[e] > 10]
SEMANAS = [-4, -3, -2, -1, 1, 2, 3, 4]


def descargar():
    DATOS.mkdir(parents=True, exist_ok=True)
    for anio in CARRERAS:
        destino = DATOS / f'{anio % 100:02d}RAMA.zip'
        if not destino.exists():
            print('Descargando', destino.name)
            with urllib.request.urlopen(URL.format(anio % 100), timeout=120) as r:
                destino.write_bytes(r.read())
            time.sleep(2)


def leer(contaminante):
    """Une los años en una tabla horaria; -99 (sin dato) pasa a vacío."""
    tablas = []
    for anio in CARRERAS:
        with zipfile.ZipFile(DATOS / f'{anio % 100:02d}RAMA.zip') as z:
            t = pd.read_excel(io.BytesIO(z.read(f'{anio}{contaminante}.xls')), engine='calamine')
        t.columns = [str(c).strip() for c in t.columns]
        # HORA va de 1 a 24; la hora 1 es de 00:00 a 01:00
        t.index = pd.to_datetime(t.pop('FECHA')) + pd.to_timedelta(t.pop('HORA') - 1, unit='h')
        t = t.apply(pd.to_numeric, errors='coerce')
        tablas.append(t.where(t >= 0))
    return pd.concat(tablas)


def fin_de_semana(tabla, estacion, anio, semana=0):
    if estacion not in tabla:
        return np.nan
    domingo = CARRERAS[anio] + pd.Timedelta(weeks=semana)
    v = tabla[estacion]
    v = v[(v.index >= domingo - pd.Timedelta(days=2)) & (v.index < domingo + pd.Timedelta(days=1))].dropna()
    return v.mean() if len(v) >= 54 else np.nan  # 75% de 72 horas


def cambios(tabla, anio):
    """Por estación: (valor en la carrera, valor normal)."""
    salida = {}
    for e in ESTACIONES:
        carrera = fin_de_semana(tabla, e, anio)
        otros = [x for x in (fin_de_semana(tabla, e, anio, s) for s in SEMANAS) if x == x]
        if carrera == carrera and len(otros) >= 4:
            salida[e] = (carrera, np.mean(otros))
    return salida


def analizar(tabla):
    filas, por_estacion = [], []
    for anio in CARRERAS:
        c = cambios(tabla, anio)
        dif = {e: a - b for e, (a, b) in c.items()}
        cerca, lejos = [e for e in CERCA if e in c], [e for e in LEJOS if e in c]
        if not cerca or len(lejos) < 2:
            print(f'  {anio}: sin datos suficientes')
            continue
        filas.append({'anio': anio, 'n_cerca': len(cerca), 'n_lejos': len(lejos),
                      'carrera': np.mean([c[e][0] for e in cerca]), 'normal': np.mean([c[e][1] for e in cerca]),
                      'cambio_cerca': np.mean([dif[e] for e in cerca]),
                      'cambio_lejos': np.mean([dif[e] for e in lejos])})
        if anio != SIN_CARRERA:
            for e in cerca + lejos:
                resto = [dif[k] for k in lejos if k != e]
                por_estacion.append({'estacion': e, 'anio': anio, 'cambio': dif[e] - np.mean(resto)})
    t = pd.DataFrame(filas).set_index('anio')
    t['efecto'] = t.cambio_cerca - t.cambio_lejos
    return t, pd.DataFrame(por_estacion)


def resumir(t):
    x = t.drop(index=SIN_CARRERA, errors='ignore')
    n, m = len(x), x.efecto.mean()
    h = stats.t.ppf(.975, n - 1) * x.efecto.std(ddof=1) / np.sqrt(n)
    return {'carreras': n, 'normal': x.normal.mean(), 'efecto': m, 'ic95_inf': m - h, 'ic95_sup': m + h}


def graficar(t, r):
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, ax = plt.subplots(figsize=(6.4, 4.6), layout='constrained')
    x = t.drop(index=SIN_CARRERA)
    ax.grid(axis='x', color='#e6e6e6', lw=.7)
    ax.axvline(0, color='#555', lw=1.2)
    pos = {a: i for i, a in enumerate(t.index)}
    ax.plot(x.efecto, [pos[a] for a in x.index], 'o', color='#1f5fa8', ms=7)
    ax.plot(t.efecto[SIN_CARRERA], pos[SIN_CARRERA], 'o', mfc='white', mec='#1f5fa8', mew=1.5, ms=7)
    ax.errorbar(r['efecto'], len(t) + 1, xerr=[[r['efecto'] - r['ic95_inf']], [r['ic95_sup'] - r['efecto']]],
                fmt='D', color='black', ms=8, capsize=4, lw=2)
    ax.set_yticks([*pos.values(), len(t) + 1],
                  [f'{a} (sin carrera)' if a == SIN_CARRERA else str(a) for a in t.index]
                  + [f"Media de {r['carreras']} carreras\ne intervalo de 95%"])
    ax.set_ylim(len(t) + 1.8, -.7)
    ax.margins(x=.08)
    ax.set_xlabel('Diferencia de PM2.5 en estaciones cercanas al Autódromo,\ndescontando las lejanas (µg/m³)')
    ax.set_title('Cambio de PM2.5 en el fin de semana de la F1', loc='left')
    fig.savefig(SALIDA / 'efecto_f1_pm25.png', dpi=200)
    plt.close(fig)


def color(v):
    """Azul: baja; gris: casi sin cambio; naranja: sube."""
    for limite, c in ((-2, '#2166ac'), (-1, '#7fb2d8'), (1, '#e8e8e8'), (2, '#f2b06b')):
        if v < limite:
            return c
    return '#c85a00'


def mapear(por_estacion, r):
    m = folium.Map(location=AUTODROMO, zoom_start=11, tiles='OpenStreetMap')
    folium.Circle(AUTODROMO, radius=9000, color='#444', weight=1.5, dash_array='6', fill=False).add_to(m)
    folium.Marker(AUTODROMO, tooltip='Autódromo Hermanos Rodríguez',
                  icon=folium.Icon(color='black', icon='flag-checkered', prefix='fa')).add_to(m)
    resumen = por_estacion.groupby('estacion').cambio.agg(['mean', 'min', 'max', 'count'])
    for e, f in resumen[resumen['count'] >= 3].iterrows():
        nombre, lon, lat = ESTACIONES[e]
        c = color(f['mean'])
        letra = 'white' if c in ('#2166ac', '#c85a00') else 'black'
        texto = (f"<b>{nombre} ({e})</b><br>A {KM[e]:.1f} km del Autódromo<br>"
                 f"Cambio medio de PM2.5: {f['mean']:+.1f} µg/m³<br>"
                 f"Según el año: de {f['min']:+.1f} a {f['max']:+.1f}<br>Carreras con datos: {int(f['count'])}")
        folium.Marker((lat, lon), tooltip=texto, popup=folium.Popup(texto, max_width=260), icon=folium.DivIcon(
            icon_size=(44, 44), icon_anchor=(22, 22),
            html=f'<div style="width:40px;height:40px;border-radius:50%;background:{c};color:{letra};'
                 f'border:2px solid #333;display:flex;align-items:center;justify-content:center;'
                 f'font:bold 12px sans-serif">{f["mean"]:+.1f}</div>')).add_to(m)
    filas = ''.join(f'<div><span style="display:inline-block;width:14px;height:14px;border-radius:50%;'
                    f'border:1px solid #333;background:{c};margin-right:6px;vertical-align:-2px"></span>{t}</div>'
                    for c, t in (('#2166ac', 'Baja más de 2'), ('#7fb2d8', 'Baja de 1 a 2'),
                                 ('#e8e8e8', 'Cambia menos de 1'), ('#f2b06b', 'Sube de 1 a 2'),
                                 ('#c85a00', 'Sube más de 2')))
    m.get_root().html.add_child(folium.Element(
        '<div style="position:fixed;bottom:30px;left:12px;z-index:9999;max-width:270px;background:white;'
        'border:1px solid #888;border-radius:6px;padding:10px 12px;font:13px/1.45 sans-serif">'
        '<b>PM2.5 en el fin de semana de la F1</b><br>Mediciones del SIMAT, 2015 a 2025<br>'
        'Cambio frente a las semanas vecinas, descontando el de las estaciones lejanas (µg/m³)'
        f'<div style="margin:6px 0">{filas}</div>'
        f"<b>Estaciones dentro del círculo (9 km):</b> {r['efecto']:+.1f}, intervalo de 95% de "
        f"{r['ic95_inf']:+.1f} a {r['ic95_sup']:+.1f}. No hay un aumento claro.</div>"
        '<style>.leaflet-tile-pane{filter:grayscale(1) brightness(1.05)}</style>'))
    m.save(SALIDA / 'mapa_f1_pm25.html')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--descargar', action='store_true', help='baja los archivos del SIMAT que falten')
    if p.parse_args().descargar:
        descargar()
    SALIDA.mkdir(parents=True, exist_ok=True)
    resumen = []
    for clave, nombre in CONTAMINANTES.items():
        print(nombre)
        t, por_estacion = analizar(leer(clave))
        r = resumir(t)
        resumen.append({'contaminante': nombre, 'unidad': UNIDAD[clave], **r})
        if clave == 'PM25':
            t.round(3).to_csv(SALIDA / 'efecto_por_anio_pm25.csv')
            graficar(t, r)
            mapear(por_estacion, r)
    resumen = pd.DataFrame(resumen).round(3)
    resumen.to_csv(SALIDA / 'resumen_por_contaminante.csv', index=False)
    print(resumen.to_string(index=False))


if __name__ == '__main__':
    main()
