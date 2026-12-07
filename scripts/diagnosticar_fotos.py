import sys
sys.path.insert(0,"scripts")
import obtener_imagenes as src
queries={
"informatica":["computer science students","students laptops classroom","coding workshop"],
"administracion":["modern office","business office employees","office meeting"],
"salud":["CPR training","nursing school","nursing students"],
"automotriz":["auto mechanic workshop","car mechanic","engine repair garage"],
"educacion":["adult classroom","teachers classroom","adult education learning"],
"tecnologia":["Arduino electronics","robotics school","robotics workshop"]
}
for sector, terms in queries.items():
    print("SECTOR:",sector,flush=True)
    for term in terms:
        try:
            m=src.fetch(term)
            print("  QUERY:",term,"RESULT:",m["title"] if m else "SIN RESULTADO",flush=True)
        except Exception as e:
            print("  ERROR:",str(e)[:150],flush=True)
