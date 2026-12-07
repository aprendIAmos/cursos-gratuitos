# Cursos Gratuitos

Buscador independiente de ofertas de **Formación Profesional de CABA**, con enlaces a la fuente oficial.

## Primera versión

- Buscador por palabras clave y filtros por temática, barrio, modalidad e institución.
- Resultados con descripción, imagen ilustrativa y enlace de consulta a la fuente oficial.
- Diseño responsive, accesible y sin registro de usuarios.
- Catálogo alojado como archivo JSON; sin backend ni base de datos en el MVP.
- Script en Python para **inspeccionar** el esquema JSON del endpoint oficial. La transformación y actualización automática quedan pendientes hasta validar el esquema y las condiciones de reutilización.

## Estado de los datos

**La oferta todavía no está importada.** No publicamos nombres, vacantes, horarios, precios ni fechas ficticias. Hasta que se valide el esquema y la autorización de reutilización, el buscador mostrará un estado vacío y un enlace al portal oficial.

## Desarrollo local

Para visualizar el buscador, ejecutá `python -m http.server 8000` desde la raíz del repositorio y visitá `http://localhost:8000`. El servidor local es necesario para que `fetch()` cargue el JSON.\n\nPara inspeccionar la estructura de la API, ejecutá `python scripts/inspeccionar_api.py`. Alternativamente, guardá una respuesta JSON y ejecutá `python scripts/inspeccionar_api.py --input respuesta.json`.

## Fuente

https://formacionesagencia.bue.edu.ar/buscar

Este sitio es independiente y no representa al Gobierno de la Ciudad de Buenos Aires.

## Próximos pasos

1. Verificar los campos de la respuesta del endpoint `GET /inscribiteba/api/formaciones/buscar?area=Centro%20de%20Formaci%C3%B3n%20Profesional`.
2. Revisar las condiciones de acceso, reutilización y frecuencia de consultas.
3. Implementar un importador basado en el esquema real y validar enlaces individuales y contenido.
4. Habilitar la actualización programada únicamente después de comprobar que está permitido.
5. Activar el hosting y agregar las mediciones de Metricool cuando el portal esté publicado.
