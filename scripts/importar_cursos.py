#!/usr/bin/env python3
"""Importa metadatos factuales de cursos de Formación Profesional de CABA.

Mantiene atribución y enlaza a los portales oficiales. No copia textos
descriptivos originales ni materiales didácticos. No requiere dependencias.
"""
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

API = "https://formacionesagencia.bue.edu.ar/inscribiteba/api/formaciones/buscar"
SEARCH_URL = "https://formacionesagencia.bue.edu.ar/buscar"
PARAMS = {"area": "Centro de Formación Profesional"}
ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "cursos.json"
META_PATH = ROOT / "data" / "metadata.json"
USER_AGENT = "CursosGratuitosCatalog/0.1 (+https://github.com/aprendIAmos/cursos-gratuitos; source attribution)"

def safe_url(value, fallback=None):
    if not value:
        return fallback
    try:
        result = urlparse(str(value).strip())
        if result.scheme in ("https", "http") and result.netloc:
            return str(value).strip()
    except ValueError:
        pass
    return fallback

def normalize(value):
    return " ".join(str(value or "").strip().split())

def as_course(record):
    if not isinstance(record, dict):
        return None
    title = normalize(record.get("name"))
    record_id = record.get("id")
    if not title or record_id is None:
        return None
    category = normalize(record.get("sector")) or "Formación Profesional"
    place = normalize(record.get("lugar"))
    neighborhood = normalize(record.get("barrio"))
    modality = normalize(record.get("modalidad"))
    duration = normalize(record.get("duracion"))
    days = normalize(record.get("dias"))
    time = normalize(record.get("horario"))
    parts = [f"Área: {category.capitalize()}."]
    if place:
        parts.append(f"Se dicta en {place}" + (f", {neighborhood}." if neighborhood else "."))
    if modality:
        parts.append(f"Modalidad: {modality}.")
    if duration:
        parts.append(f"Duración: {duration}.")
    if days or time:
        parts.append("Cursada: " + " · ".join(filter(None, (days, time))) + ".")
    url = safe_url(record.get("inscripcion"), SEARCH_URL)
    return {
        "id": str(record_id),
        "title": title,
        "description": " ".join(parts),
        "category": category.title(),
        "neighborhood": neighborhood,
        "modality": modality,
        "institution": place,
        "duration": duration,
        "schedule": " · ".join(filter(None, (days, time))),
        "certificate": normalize(record.get("tipoCertificacion")),
        "status": normalize(record.get("disponible")),
        "url": url,
        "source_url": SEARCH_URL,
        "image": None,
    }

def main():
    url = API + "?" + urlencode(PARAMS)
    robots_url = "https://formacionesagencia.bue.edu.ar/robots.txt"
    # Best-effort technical safeguard; if robots.txt is unavailable, the import
    # needs a separate policy review before making ongoing requests.
    robot = RobotFileParser()
    robot.set_url(robots_url)
    try:
        robot.read()
        print("Robots.txt status: consulted")
        if not robot.can_fetch(USER_AGENT, url):
            raise RuntimeError("robots.txt no permite la consulta de la API.")
    except RuntimeError:
        raise
    except Exception as exc:
        print("Aviso: robots.txt no se pudo consultar:", str(exc)[:200])
    request = Request(url, headers={"Accept": "application/json", "User-Agent": USER_AGENT})
    with urlopen(request, timeout=40) as response:
        print("HTTP:", response.status, "Content-Type:", response.headers.get("Content-Type"))
        if response.status != 200:
            raise RuntimeError(f"API HTTP {response.status}")
        payload = response.read(10_000_001)
        if len(payload) > 10_000_000:
            raise RuntimeError("Respuesta demasiado grande")
        items = json.loads(payload)
    if not isinstance(items, list):
        raise RuntimeError("La API cambió: se esperaba una lista JSON")
    if len(items) < 25:
        raise RuntimeError(f"Resultado inusualmente pequeño: {len(items)}; se conserva el catálogo anterior")
    courses = [row for item in items if (row := as_course(item))]
    if len(courses) < 25:
        raise RuntimeError("No se pudieron mapear cursos; se conserva el catálogo anterior")
    unique = {row["id"]: row for row in courses}
    courses = sorted(unique.values(), key=lambda x: (x["category"], x["title"].casefold(), x["id"]))
    content = json.dumps(courses, ensure_ascii=False, indent=2) + "\n"
    previous = DATA_PATH.read_text(encoding="utf-8") if DATA_PATH.exists() else ""
    if content != previous:
        DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        DATA_PATH.write_text(content, encoding="utf-8")
        print("Catálogo modificado:", len(courses), "cursos")
    else:
        print("Catálogo sin cambios:", len(courses), "cursos")
    meta = {
        "source": SEARCH_URL,
        "api": API,
        "count": len(courses),
        "updated_at_utc": datetime.now(timezone.utc).isoformat(),
        "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        "notes": "Catálogo informativo independiente; los horarios, disponibilidad e inscripciones deben verificarse en la fuente oficial.",
    }
    META_PATH.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Total:", len(courses), "Primeros títulos:", [c["title"] for c in courses[:5]])

if __name__ == "__main__":
    main()
