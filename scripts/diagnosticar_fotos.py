import sys
sys.path.insert(0,"scripts")
import obtener_imagenes as src
queries={
"administracion":["people working on computers office","coworking space people","office work computers","business meeting laptop people","administrative assistant office desk"],
"educacion":["teachers classroom","adult education learning"]
}
for sector, terms in queries.items():
    print("SECTOR:",sector,flush=True)
    for term in terms:
        try:
            m=src.fetch(term)
            print("  QUERY:",term,"RESULT:",m["title"] if m else "SIN RESULTADO",flush=True)
        except Exception as e:
            print("  ERROR:",str(e)[:150],flush=True)
