#!/usr/bin/env python3
"""Descarga imágenes de Wikimedia Commons con licencia permisiva y guarda créditos.

Se ejecuta bajo demanda, no diariamente; el catálogo referenciará archivos locales.
No usa imágenes de centros educativos concretos ni sostiene que describan cada curso.
"""
import json
import re
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen
from html import unescape

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "sectores"
CREDITS = ROOT / "data" / "creditos-imagenes.json"
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "CursosGratuitos/0.1 (https://github.com/aprendIAmos/cursos-gratuitos; educational image attribution)", "Accept": "application/json"}
QUERIES = {
    "informatica": "coding computer laptop programming students 2023",
    "diseno": "graphic design computer studio",
    "construccion": "carpenter woodworking workshop",
    "administracion": "modern office meeting people laptops",
    "gastronomia": "cooking culinary school kitchen",
    "energia": "electrician electrical wiring",
    "industria": "industrial manufacturing lathe",
    "salud": "nursing CPR training mannequin",
    "tecnologia": "Arduino electronics robot workshop",
    "automotriz": "automotive repair mechanic garage 2022",
    "educacion": "classroom adults learning laptops",
    "turismo": "hotel receptionist desk",
    "industriaseguridad": "industrial safety protective equipment",
}
GOOD_LICENSE = ("CC BY", "CC-BY", "CC0", "PUBLIC DOMAIN", "PD-")
BLOCKED = ("NC", "NONCOMMERCIAL", "ND", "NODERIVATIVES")
def clean(value):
    return re.sub("<[^>]*>", "", unescape(value or "")).strip()
def request_json(params):
    url=API + "?" + urlencode(params)
    with urlopen(Request(url, headers=HEADERS), timeout=30) as res:
        return json.load(res)
def license_ok(name):
    value = name.upper()
    return any(x in value for x in GOOD_LICENSE) and not any(x in value for x in BLOCKED)
def fetch(query):
    info = request_json({
        "action":"query","format":"json","generator":"search",
        "gsrsearch":query + " filetype:bitmap","gsrnamespace":"6","gsrlimit":"35",
        "prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":"640"
    })
    pages=info.get("query",{}).get("pages",{})
    for item in sorted(pages.values(), key=lambda x:x.get("index",999)):
        if not item.get("imageinfo"):
            continue
        data=item["imageinfo"][0]
        meta=data.get("extmetadata") or {}
        lic=clean(meta.get("LicenseShortName",{}).get("value",""))
        url=data.get("thumburl","")
        if not lic or not license_ok(lic) or not url:
            continue
        if not any(url.lower().split("?")[0].endswith(e) for e in (".jpg",".jpeg",".png",".webp")):
            continue
        title=item.get("title","")
        if any(w in title.lower() for w in ("logo", "diagram", "map", "icon", "flag", "poster", "screenshot", "world war", "fortepan", "1960", "1944", "1942", "1920", "1930", "1950", "vintage", "historic")):
            continue
        return {
          "url":url,
          "original":data.get("descriptionurl"),
          "title":title,
          "license":lic,
          "author":clean(meta.get("Artist",{}).get("value","")),
          "attribution":clean(meta.get("Attribution",{}).get("value",""))
        }
    return None
def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    results=json.loads(CREDITS.read_text(encoding="utf-8")) if CREDITS.exists() else {}
    for sector, search in QUERIES.items():
        try:
            match=fetch(search)
            if not match:
                print("SIN IMAGEN CON LICENCIA:",sector)
                continue
            with urlopen(Request(match["url"], headers=HEADERS),timeout=30) as res:
                data=res.read(750_001)
                mime=res.headers.get("Content-Type","").lower()
            if len(data)>750_000 or not mime.startswith("image/"):
                print("DESCARTADA por tipo/peso:",sector)
                continue
            ext=".png" if "png" in mime else ".webp" if "webp" in mime else ".jpg"
            name=sector+ext
            (OUTPUT/name).write_bytes(data)
            match["file"]="assets/sectores/"+name
            results[sector]=match
            print("OK",sector, len(data),"bytes",match["title"],"licencia",match["license"])
        except Exception as ex:
            print("ERROR",sector,type(ex).__name__,str(ex)[:130])
    CREDITS.write_text(json.dumps(results,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print("TOTAL SECTORES:",len(results))
    if len(results)<6:
        raise RuntimeError("No se obtuvo un conjunto útil de imágenes con licencia")

if __name__=="__main__":
    main()
