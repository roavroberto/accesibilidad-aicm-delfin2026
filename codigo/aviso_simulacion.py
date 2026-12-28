"""Aviso visible para los mapas construidos con datos simulados."""
import folium

AVISO_HTML = """
<div id="aviso-simulacion" style="position:fixed; top:10px; left:60px; right:60px;
     max-width:640px; margin:0 auto; z-index:9999; background:#fff3cd; color:#5c4400;
     border:2px solid #d39e00; border-radius:6px; padding:8px 12px;
     font:14px/1.35 sans-serif; text-align:center;">
  <b>DATOS SIMULADOS.</b> {detalle}
</div>
<style>.leaflet-tile-pane {{ filter: grayscale(1) brightness(1.05); }}</style>
"""

CONTAMINACION = ("Los valores de contaminación salen de un modelo inventado, "
                 "no de mediciones de estaciones.")
CONGESTION = ("Los tiempos de viaje salen de un modelo con velocidad y congestión "
              "supuestas, no de mediciones.")


def agregar_aviso(mapa, detalle):
    """Inserta el aviso en un mapa de Folium; llamar antes de mapa.save()."""
    mapa.get_root().html.add_child(folium.Element(AVISO_HTML.format(detalle=detalle)))
