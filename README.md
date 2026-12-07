# Cursos Gratuitos

Buscador independiente de ofertas de **Formación Profesional de CABA**, con enlaces de consulta e inscripción a las fuentes oficiales.

## Estado actual

✅ **921 registros reales obtenidos de la API oficial el 7/12/2026.** La cantidad puede variar en posteriores consultas. No representa necesariamente 921 títulos distintos: varias ofertas pueden compartir nombre, pero tener distinto ID, centro u horario.

✅ La API responde a la consulta `GET /inscribiteba/api/formaciones/buscar?area=Centro%20de%20Formaci%C3%B3n%20Profesional`.

✅ El importador guarda `data/cursos.json` y `data/metadata.json` y verifica un mínimo de registros, los IDs y los enlaces.

**Importante:** el endpoint proporciona habitualmente enlaces a un *portal general de inscripción* (por ejemplo, Guaraní), no URL individuales a cada curso. El botón «Consultar inscripción» puede llevar al portal general. Los campos `disponible`, horario y duración reflejan los datos consultados, no una garantía de cupos ni de matrícula.

## Qué incluye

- Búsqueda por palabras clave y filtros por temática, barrio, modalidad e institución.
- Resultados con centro, barrio, horario, duración y acceso al portal oficial.
- Diseño responsive, accesible, sin registro ni almacenamiento de datos personales.
- Catálogo estático en JSON; sin backend ni base de datos en esta versión.
- Fichas con descripciones redactadas a partir de **metadatos factuales** (sector, centro, duración, horario), sin reproducir los textos descriptivos completos de terceros.
- Procesos GitHub Actions para importar el catálogo y probar el sitio en navegador con Playwright.

## Desarrollo local

Ejecutá `python -m http.server 8000` desde la carpeta del repositorio. Abrí `http://localhost:8000`.

Inspección de la estructura de la API: `python scripts/inspeccionar_api.py`.

Importación puntual: `python scripts/importar_cursos.py`.

Prueba de navegador: instalá `playwright`, instalá Chromium con `npx playwright install chromium`, iniciá el servidor local y ejecutá `node scripts/probar_web.mjs`.

## Fuentes y atribución

Buscador oficial: https://formacionesagencia.bue.edu.ar/buscar

Fuente de datos: https://formacionesagencia.bue.edu.ar/inscribiteba/api/formaciones/buscar?area=Centro%20de%20Formaci%C3%B3n%20Profesional

El sitio es independiente y **no representa al Gobierno de la Ciudad de Buenos Aires**. Los horarios, la disponibilidad y las condiciones deben comprobarse en el portal oficial antes de inscribirse. La posibilidad técnica de acceder al endpoint no constituye una licencia de reutilización de contenidos; antes de ampliar el uso se deben revisar las condiciones vigentes.

## Próximos pasos

1. Corroborar el comportamiento de los enlaces de inscripción para los usuarios finales.
2. Confirmar las condiciones legales y la frecuencia permitida de actualización.
3. Activar las actualizaciones programadas cuando corresponda.
4. Agregar el seguimiento de Metricool y Google Analytics cuando se obtengan los identificadores correspondientes.
5. Incorporar imágenes propias o con licencia de uso y mejoras SEO.


## Fotografías ilustrativas

Se incorporó una fotografía por sector, según la disponibilidad de imágenes reutilizables en Wikimedia Commons (12 sectores con imagen y cobertura de la categoría Tecnología con una imagen de Informática). El buscador utiliza automáticamente la categoría del registro para mostrar la foto y una etiqueta visible «Imagen ilustrativa». No se afirma que las personas o lugares fotografiados pertenezcan a los centros oficiales.

Los autores, licencias y enlaces a las fuentes de las fotografías están publicados en [Créditos de imágenes](https://aprendiamos.github.io/cursos-gratuitos/creditos.html) y guardados en `data/creditos-imagenes.json`. Las imágenes están alojadas en `assets/sectores/` y no dependen de servicios de imágenes aleatorias.

El script `scripts/obtener_imagenes.py` permite repetir la selección bajo demanda, revisando el resultado y respetando las licencias. Las imágenes no se regeneran a diario.
