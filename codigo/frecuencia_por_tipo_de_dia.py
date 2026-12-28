#!/usr/bin/env python3
"""Frecuencia programada por parada, separada por tipo de día.

Sustituye a analisis_horas_pico_valle_v2.py, que sumaba en una sola cifra los
servicios de entre semana, sábado y domingo.

Uso, desde la raíz del repositorio:
    python codigo/frecuencia_por_tipo_de_dia.py --descargar   # baja el GTFS (2.3 MB)
    python codigo/frecuencia_por_tipo_de_dia.py               # si ya está en datos/gtfs/
"""
import argparse
import io
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

GTFS = Path('datos/gtfs')
SALIDA = Path('visualizaciones/frecuencia')
URL = ('https://datos.cdmx.gob.mx/dataset/75538d96-3ade-4bc5-ae7d-d85595e4522d/resource/'
       '32ed1b6b-41cd-49b3-b7f0-b57acb0eb819/download/32ed1b6b-41cd-49b3-b7f0-b57acb0eb819.zip')
AICM = (19.4361, -99.0719)
PICO = [(7, 9), (18, 20)]
VALLE = [(10, 16)]
DIAS = {'Entre semana': 'wednesday', 'Sábado': 'saturday', 'Domingo': 'sunday'}


def descargar():
    GTFS.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(URL, timeout=120) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    for n in z.namelist():
        if n.endswith('.txt'):
            (GTFS / Path(n).name).write_bytes(z.read(n))


def horas(texto):
    h, m, s = map(int, texto.split(':'))
    return h + m / 60 + s / 3600


def por_hora(inicio, fin, intervalo, franjas):
    """Viajes por hora dentro de las franjas, según cuánto dura el servicio en ellas."""
    dentro = sum(max(0, min(fin, b) - max(inicio, a)) for a, b in franjas)
    return dentro * 3600 / intervalo / sum(b - a for a, b in franjas)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--descargar', action='store_true')
    if p.parse_args().descargar:
        descargar()
    paradas, viajes, tiempos, frec, cal, rutas = (
        pd.read_csv(GTFS / f'{n}.txt', low_memory=False)
        for n in ('stops', 'trips', 'stop_times', 'frequencies', 'calendar', 'routes'))

    la, lo, a, b = map(np.radians, (paradas.stop_lat, paradas.stop_lon, *AICM))
    paradas['km'] = 12742 * np.arcsin(np.sqrt(
        np.sin((a - la) / 2)**2 + np.cos(la) * np.cos(a) * np.sin((b - lo) / 2)**2))
    print(f'{len(paradas):,} paradas, {len(rutas)} rutas; distancia media {paradas.km.mean():.1f} km')

    ini, fin = frec.start_time.map(horas), frec.end_time.map(horas)
    for col, franjas in (('pico', PICO), ('valle', VALLE)):
        frec[col] = [por_hora(x, y, h, franjas) for x, y, h in zip(ini, fin, frec.headway_secs)]
    servicio = (frec.groupby('trip_id')[['pico', 'valle']].sum().reset_index()
                .merge(viajes, on='trip_id').merge(cal, on='service_id').merge(rutas, on='route_id'))
    pasa = tiempos[['trip_id', 'stop_id']].drop_duplicates()

    filas = []
    for nombre, dia in DIAS.items():
        x = servicio[servicio[dia] == 1].merge(pasa, on='trip_id').groupby('stop_id')[['pico', 'valle']].sum()
        x = paradas.set_index('stop_id')[['km']].join(x, how='inner')
        for zona, m in (('Todas', x.km >= 0), ('Menos de 10 km', x.km < 10),
                        ('De 10 a 20 km', (x.km >= 10) & (x.km < 20)), ('20 km o más', x.km >= 20)):
            filas.append({'dia': nombre, 'zona': zona, 'paradas': int(m.sum()),
                          'pico_media': x.pico[m].mean(), 'valle_media': x.valle[m].mean(),
                          'pico_mediana': x.pico[m].median()})
    t = pd.DataFrame(filas).round(1)
    SALIDA.mkdir(parents=True, exist_ok=True)
    t.to_csv(SALIDA / 'frecuencia_por_tipo_de_dia.csv', index=False)
    print(t.to_string(index=False))

    s = servicio[servicio.wednesday == 1]
    igual = np.isclose(s.pico, s.valle)
    print('\nRecorridos entre semana con el mismo intervalo en pico y valle, por agencia:')
    print(pd.Series(igual, index=s.agency_id).groupby(level=0).agg(['size', 'mean']).round(2).to_string())
    print(f'Total: {igual.mean():.0%}')


if __name__ == '__main__':
    main()
