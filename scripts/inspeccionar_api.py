#!/usr/bin/env python3
"""Inspección de la API oficial. NO publica registros ni ejecuta scraping masivo.

Uso:
  python scripts/inspeccionar_api.py
  python scripts/inspeccionar_api.py --input respuesta.json

El comando informa la estructura sin mostrar información personal ni guardar datos
externos automáticamente. Validar condiciones de acceso y reutilización previamente.
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = "https://formacionesagencia.bue.edu.ar/inscribiteba/api/formaciones/buscar"
PARAMETERS = {"area": "Centro de Formación Profesional"}

def summarize(data):
    print("Tipo de respuesta:", type(data).__name__)
    if isinstance(data, dict):
        print("Claves raíz:", ", ".join(map(str, data.keys())))
        for name, value in data.items():
            if isinstance(value, list):
                print(f"Lista candidata: {name}, elementos={len(value)}")
                if value and isinstance(value[0], dict):
                    print("Campos de ejemplo:", ", ".join(map(str, value[0].keys())))
            elif isinstance(value, dict):
                print(f"Objeto anidado: {name}; claves: {', '.join(map(str, value.keys()))}")
    elif isinstance(data, list):
        print("Elementos:", len(data))
        if data and isinstance(data[0], dict):
            print("Campos del primer registro:", ", ".join(map(str, data[0].keys())))
            print("Campos más frecuentes:", dict(Counter(k for row in data[:100] if isinstance(row, dict) for k in row).most_common(30)))
            for idx, record in enumerate(data[:3], 1):
                print(f"REGISTRO {idx}:", json.dumps(record, ensure_ascii=False, default=str)[:4500])
            for field in ("inscripcion", "disponible", "modalidad", "area", "institucion", "lugar", "sector", "barrio"):
                samples = [record.get(field) for record in data if isinstance(record, dict) and record.get(field) is not None][:3]
                print(f"MUESTRAS {field}:", json.dumps(samples, ensure_ascii=False, default=str)[:1000])
            print("Valores de disponible:", dict(Counter(str(x.get("disponible")) for x in data if isinstance(x, dict)).most_common(10)))
    else:
        print("La respuesta no es una lista ni un objeto JSON.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, help="JSON guardado manualmente desde la respuesta de la API")
    args = parser.parse_args()
    try:
        if args.input:
            data = json.loads(args.input.read_text(encoding="utf-8"))
        else:
            url = BASE + "?" + urlencode(PARAMETERS)
            request = Request(url, headers={"Accept": "application/json", "User-Agent": "CursosGratuitosResearch/0.1"})
            with urlopen(request, timeout=30) as response:
                print("Estado HTTP:", response.status)
                print("Content-Type:", response.headers.get("Content-Type"))
                payload = response.read(8_000_001)
                if len(payload) > 8_000_000:
                    raise ValueError("Respuesta superior al límite de inspección de 8 MB")
                data = json.loads(payload)
        summarize(data)
    except Exception as exc:
        print(f"No se pudo inspeccionar el origen: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
