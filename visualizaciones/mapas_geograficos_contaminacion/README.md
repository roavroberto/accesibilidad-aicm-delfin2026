# Mapas Geográficos de Contaminación - AICM

> **Datos simulados.** Estos mapas salen de un modelo inventado, no de mediciones. Detalle en el [README principal](../../README.md).


## 🗺️ Cómo ver los mapas interactivos

### Opción 1: Ver directamente en tu navegador (RECOMENDADO)

1. **Descarga el repositorio completo:**
   - Haz clic en el botón verde "Code" en GitHub
   - Selecciona "Download ZIP"
   - Descomprime el archivo

2. **Abre los mapas:**
   - Navega a esta carpeta: `visualizaciones/mapas_geograficos_contaminacion/`
   - Haz doble clic en cualquier archivo `.html`
   - Se abrirá en tu navegador (Chrome, Firefox, Edge)

3. **Explora los mapas:**
   - Usa el mouse para hacer zoom
   - Haz clic en los marcadores para ver información
   - Observa la leyenda en la esquina inferior izquierda

### Opción 2: Ver las imágenes estáticas

Si solo quieres ver una vista rápida, abre los archivos PNG en esta carpeta:
- `comparativa_espacial_Concierto_Foro_Sol.png`
- `comparativa_espacial_Gran_Premio_F1.png`
- `comparativa_espacial_Temporada_Decembrina.png`

## 📂 Lista de mapas disponibles

### Concierto Foro Sol (65,000 asistentes)
- [Antes del evento](mapa_geografico_Concierto_Foro_Sol_antes.html)
- [Durante el evento](mapa_geografico_Concierto_Foro_Sol_durante.html)
- [Después del evento](mapa_geografico_Concierto_Foro_Sol_despues.html)

### Gran Premio F1 (80,000 asistentes)
- [Antes del evento](mapa_geografico_Gran_Premio_F1_antes.html)
- [Durante el evento](mapa_geografico_Gran_Premio_F1_durante.html)
- [Después del evento](mapa_geografico_Gran_Premio_F1_despues.html)

### Temporada Decembrina (30,000 asistentes)
- [Antes del evento](mapa_geografico_Temporada_Decembrina_antes.html)
- [Durante el evento](mapa_geografico_Temporada_Decembrina_durante.html)
- [Después del evento](mapa_geografico_Temporada_Decembrina_despues.html)

### Comparativas visuales
- [Comparativa Concierto Foro Sol](comparativa_espacial_Concierto_Foro_Sol.png)
- [Comparativa Gran Premio F1](comparativa_espacial_Gran_Premio_F1.png)
- [Comparativa Temporada Decembrina](comparativa_espacial_Temporada_Decembrina.png)

## 📊 ¿Qué muestran los mapas?

Cada mapa muestra:
- **Zonas de color:** valor de PM2.5 que asigna el modelo simulado, con los mismos intervalos en los tres períodos
- **AICM:** Marcador rojo con icono de avión
- **Venue del evento:** Marcador naranja con estrella
- **Estaciones SIMAT:** Marcadores azules con información

##  Notas importantes

- Los archivos HTML requieren conexión a internet para cargar los mapas base
- Se recomienda usar Chrome o Firefox para mejor compatibilidad
- Los mapas son completamente interactivos (zoom, pan, popups)
- Los colores van de rosa claro a morado oscuro; sin color significa menos de 30 µg/m³ simulados
