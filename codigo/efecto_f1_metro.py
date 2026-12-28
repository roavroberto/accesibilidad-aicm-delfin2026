#!/usr/bin/env python3
"""Efecto del Gran Premio de F1 en las entradas al Metro, con datos abiertos de la CDMX.

Uso, desde la raíz del repositorio:
    python codigo/efecto_f1_metro.py --descargar   # baja los datos (unos 21 MB)
    python codigo/efecto_f1_metro.py               # si ya están descargados

Método, fijado antes de ver los resultados:
1. Viernes, sábado y domingo de la carrera contra la mediana del mismo día en
   las 4 semanas anteriores y las 4 posteriores.
2. Lo esperado se ajusta por el cambio del resto de la red: estaciones abiertas
   todo el periodo, sin las Líneas 5 y 9.
3. Cambio = entradas reales de los 3 días entre las esperadas.
4. Media geométrica de las carreras, con intervalo t de 95% sobre logaritmos.
"""
import argparse
import json
import re
import unicodedata
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ARCHIVO = Path('datos/externos/metro/afluencia_simple.csv')
SALIDA = Path('visualizaciones/f1_metro')
API = 'https://datos.cdmx.gob.mx/api/3/action/package_show?id=afluencia-diaria-del-metro-cdmx'

CARRERAS = {2021: '2021-11-07', 2022: '2022-10-30', 2023: '2023-10-29',
            2024: '2024-10-27', 2025: '2025-10-26', 2026: '2026-11-01'}
CARRERAS = {a: pd.Timestamp(d) for a, d in CARRERAS.items()}
SEMANAS = [-4, -3, -2, -1, 1, 2, 3, 4]
# Semana en que cae el Corona Capital, que se hace en el mismo recinto
CORONA_CAPITAL = {2021: 2, 2022: 3, 2023: 3, 2024: 3, 2025: 3, 2026: 3}

ZONAS = {'Junto al Autódromo': ['L9 velodromo', 'L9 ciudad deportiva', 'L9 puebla'],
         'Terminal Aérea': ['L5 terminal aerea']}
DIAS = ['viernes', 'sabado', 'domingo']


def descargar():
    """El nombre del archivo cambia cada mes, así que se busca en el catálogo."""
    with urllib.request.urlopen(API, timeout=60) as r:
        recursos = json.load(r)['result']['resources']
    url = next(x['url'] for x in recursos if '(Simple)' in x['name'])
    ARCHIVO.parent.mkdir(parents=True, exist_ok=True)
    print('Descargando', url.rsplit('/', 1)[-1])
    with urllib.request.urlopen(url, timeout=180) as r:
        ARCHIVO.write_bytes(r.read())


def limpiar(texto):
    """Repara acentos dañados ('LÃ\\xadnea') y quita acentos y mayúsculas."""
    for _ in range(2):
        for cod in ('latin-1', 'cp1252'):
            try:
                texto = texto.encode(cod).decode('utf-8')
                break
            except (UnicodeEncodeError, UnicodeDecodeError):
                pass
    texto = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode()
    return re.sub(r'\s+', ' ', texto).strip().lower()


def leer():
    """Tabla de entradas: una fila por día y una columna por línea y estación."""
    t = pd.read_csv(ARCHIVO)
    linea = t.linea.map({x: re.sub(r'^l.?nea ', 'L', limpiar(x)).upper() for x in t.linea.unique()})
    estacion = t.estacion.map({x: limpiar(x) for x in t.estacion.unique()})
    t['clave'], t['dia'] = linea + ' ' + estacion, pd.to_datetime(t.fecha)
    t = t.pivot(index='dia', columns='clave', values='afluencia')
    faltan = [e for z in ZONAS.values() for e in z if e not in t]
    if faltan or t.isna().any().any():
        raise SystemExit(f'Datos incompletos o nombres nuevos: {faltan}')
    return t


def analizar(t, estaciones, anio, sin_semanas=()):
    def fecha(semana, dia):
        return CARRERAS[anio] + pd.Timedelta(weeks=semana, days=dia - 2)
    ventana = [fecha(s, d) for s in range(-4, 5) for d in range(3)]
    red = [c for c in t if not c.startswith(('L5 ', 'L9 ')) and (t.loc[ventana, c] > 0).all()]
    f = {}
    for d, nombre in enumerate(DIAS):
        base = [fecha(s, d) for s in SEMANAS if s not in sin_semanas]
        ajuste = t.loc[fecha(0, d), red].sum() / t.loc[base, red].sum(axis=1).median()
        f[nombre] = t.loc[fecha(0, d), estaciones].sum()
        f[nombre + '_esperado'] = t.loc[base, estaciones].sum(axis=1).median() * ajuste
    f['entradas'] = sum(f[d] for d in DIAS)
    f['esperadas'] = sum(f[d + '_esperado'] for d in DIAS)
    f['adicionales'] = f['entradas'] - f['esperadas']
    f['cambio_pct'] = 100 * (f['entradas'] / f['esperadas'] - 1)
    return f


def media_ic(pct):
    x = np.log1p(np.asarray(pct) / 100)
    h = stats.t.ppf(.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return [100 * np.expm1(v) for v in (x.mean(), x.mean() - h, x.mean() + h)]


def graficar(res):
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, ejes = plt.subplots(1, 2, figsize=(7.2, 3.9), sharex=True, sharey=True, layout='constrained')
    titulos = ['Junto al Autódromo\n(tres estaciones, Línea 9)', 'Estación del aeropuerto\n(Terminal Aérea)']
    for ax, t, titulo, color, marca in zip(ejes, res.values(), titulos, ['#1f5fa8', '#a34a00'], 'os'):
        n = len(t)
        m, lo, hi = media_ic(t.cambio_pct)
        ax.grid(axis='x', color='#e6e6e6', lw=.7)
        ax.axvline(0, color='#555', lw=1.2)
        ax.plot(t.cambio_pct, range(n), marca, color=color, ms=7)
        ax.errorbar(m, n + 1, xerr=[[m - lo], [hi - m]], fmt='D', color='black', ms=8, capsize=4, lw=2)
        ax.annotate(f'{m:+.0f}%', (hi, n + 1), xytext=(8, 0), textcoords='offset points', va='center')
        ax.set_title(titulo, loc='left', fontsize=11)
        ax.set_yticks([*range(n), n + 1], [*map(str, t.index), 'Media e\nintervalo de 95%'])
        ax.set_ylim(n + 1.8, -.7)
    ejes[0].set_xlim(-20, 145)
    ejes[0].set_xticks([0, 25, 50, 75, 100, 125], ['0', '+25', '+50', '+75', '+100', '+125'])
    fig.supxlabel('Cambio en las entradas al Metro, de viernes a domingo de la F1 (%)', fontsize=11)
    fig.savefig(SALIDA / 'efecto_f1_metro.png', dpi=200)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--descargar', action='store_true', help='baja el archivo vigente de Datos Abiertos')
    if p.parse_args().descargar:
        descargar()
    SALIDA.mkdir(parents=True, exist_ok=True)
    t = leer()
    print(f'{t.shape[1]} estaciones, de {t.index.min():%Y-%m-%d} a {t.index.max():%Y-%m-%d}')
    res, resumen = {}, []
    for zona, est in ZONAS.items():
        res[zona] = pd.DataFrame({a: analizar(t, est, a) for a in CARRERAS}).T.rename_axis('anio')
        sin_cc = [analizar(t, est, a, (CORONA_CAPITAL[a],))['cambio_pct'] for a in CARRERAS]
        m, lo, hi = media_ic(res[zona].cambio_pct)
        resumen.append({'zona': zona, 'carreras': len(CARRERAS), 'adicionales_por_carrera': res[zona].adicionales.mean(),
                        'cambio_pct': m, 'ic95_inf': lo, 'ic95_sup': hi, 'sin_corona_capital_pct': media_ic(sin_cc)[0]})
    pd.concat(res, names=['zona']).round(1).to_csv(SALIDA / 'efecto_por_anio_metro.csv')
    resumen = pd.DataFrame(resumen).round(1)
    resumen.to_csv(SALIDA / 'resumen_por_zona.csv', index=False)
    graficar(res)
    print(resumen.to_string(index=False))


if __name__ == '__main__':
    main()
