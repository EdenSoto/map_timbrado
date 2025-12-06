"""
convert_csv_to_geojson.py

Convierte un CSV con columnas:
NOMBDEP, NOMBPROV, NOMBDIST, Sitio, DIVICAU, CTO, X, Y, RUTA, FECHA
a un archivo data.geojson listo para servir en GitHub Pages.

Asume X = longitud, Y = latitud. Si está invertido, intercambia X/Y en el script.
"""
import pandas as pd
import json
from pathlib import Path

INPUT = "input.csv"   # pon aquí tu CSV descargado
OUTPUT = "data.geojson"

# Intentar varios delimitadores comunes
delims = [',', ';', '\\t', '|']
for d in delims:
    try:
        df = pd.read_csv(INPUT, delimiter=d, encoding='utf-8')
        # si leyó múltiples columnas y contiene X y Y, rompemos
        if 'X' in df.columns and 'Y' in df.columns:
            break
    except Exception:
        df = None

if df is None or not('X' in df.columns and 'Y' in df.columns):
    raise SystemExit("No pude leer el CSV o no encontré columnas X y Y. Revisa el archivo y los nombres de columnas.")

features = []
for _, row in df.iterrows():
    try:
        lon = float(row['X'])
        lat = float(row['Y'])
    except Exception:
        # Ignorar filas sin coordenadas válidas
        continue

    props = {}
    for c in df.columns:
        if c not in ['X','Y']:
            props[c] = "" if pd.isna(row[c]) else str(row[c])

    feat = {
        "type": "Feature",
        "properties": props,
        "geometry": {
            "type": "Point",
            "coordinates": [lon, lat]
        }
    }
    features.append(feat)

geo = {"type":"FeatureCollection", "features": features}

Path(OUTPUT).write_text(json.dumps(geo, ensure_ascii=False, indent=2), encoding='utf-8')
print(f"Generado {OUTPUT} con {len(features)} puntos.")
