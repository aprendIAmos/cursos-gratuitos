"use strict";

const SOURCE_URL = "https://formacionesagencia.bue.edu.ar/buscar";
const PAGE_SIZE = 12;
const elements = {
  search: document.querySelector("#search"),
  category: document.querySelector("#category"),
  neighborhood: document.querySelector("#neighborhood"),
  modality: document.querySelector("#modality"),
  institution: document.querySelector("#institution"),
  cards: document.querySelector("#cards"),
  counter: document.querySelector("#counter"),
  notice: document.querySelector("#notice"),
  empty: document.querySelector("#empty"),
  emptyTitle: document.querySelector("#empty-title"),
  emptyDescription: document.querySelector("#empty-description"),
  more: document.querySelector("#more"),
  pagination: document.querySelector("#pagination"),
  reset: document.querySelector("#reset"),
};
let allCourses = [];
let sectorImages = {};
let visible = PAGE_SIZE;
function sectorKey(value) {
  return normalize(value).replace(/[^a-z0-9]/g,"");
}

function normalize(value) {
  return String(value ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
}
function text(tag, content, className) {
  const el = document.createElement(tag);
  el.textContent = String(content ?? "");
  if (className) el.className = className;
  return el;
}
function validUrl(value) {
  try {
    const url = new URL(String(value ?? ""));
    return ["http:", "https:"].includes(url.protocol) ? url.href : null;
  } catch { return null; }
}
function putOptions(select, key) {
  const current = select.value;
  select.replaceChildren(select.options[0]);
  const vals = [...new Set(allCourses.map(course => course[key]).filter(Boolean))].sort((a,b) => a.localeCompare(b,"es"));
  vals.forEach(value => select.add(new Option(value,value)));
  if (vals.includes(current)) select.value = current;
}
function matches(course) {
  const query = normalize(elements.search.value);
  const haystack = normalize([course.title,course.description,course.category,course.neighborhood,course.institution].join(" "));
  return (!query || haystack.includes(query)) &&
    (!elements.category.value || course.category === elements.category.value) &&
    (!elements.neighborhood.value || course.neighborhood === elements.neighborhood.value) &&
    (!elements.modality.value || course.modality === elements.modality.value) &&
    (!elements.institution.value || course.institution === elements.institution.value);
}
function courseCard(course) {
  const article = document.createElement("article");
  article.className = "course-card";
  const cover = text("div","","card-cover");
  const sector = sectorKey(course.category);
  const picture = sectorImages[sector] || sectorImages[sector === "tecnologia" ? "informatica" : ""] || null;
  const photo = picture ? "./" + picture.file : validUrl(course.image);
  if (photo) {
    const img = document.createElement("img");
    img.src = photo;
    img.alt = ""; // decorative; title is textual
    img.loading = "lazy";
    img.referrerPolicy = "no-referrer";
    img.addEventListener("error", () => { img.remove(); cover.append(text("span","✳","card-placeholder")); });
    cover.append(img);
    cover.append(text("span","Imagen ilustrativa","image-illustrative"));
  } else cover.append(text("span","✳","card-placeholder"));
  const body = text("div","","course-card-body");
  body.append(text("span",course.category || "Formación Profesional","card-category"));
  body.append(text("h3",course.title));
  const short = (course.description || "").split(" Cursada:")[0].replace(/^Área: [^.]+\. /,"");
  body.append(text("p",short || "Consultá la información y los requisitos de esta formación en la fuente oficial."));
  const meta = text("div","","card-meta");
  [course.institution && "⌂  " + course.institution,course.neighborhood && "⌖  " + course.neighborhood,course.modality && "◉  " + course.modality,course.duration && "◷  " + course.duration,course.schedule && "▦  " + course.schedule].filter(Boolean).forEach(value => meta.append(text("span",value)));
  body.append(meta);
  const footer = text("div","","card-footer");
  footer.append(text("span",course.status || "Formación Profesional","card-free"));
  const link = text("a","Consultar inscripción ↗");
  link.href = validUrl(course.url) || SOURCE_URL;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  link.setAttribute("aria-label", "Abrir el portal oficial de inscripción para: " + course.title);
  footer.append(link);
  body.append(footer);
  article.append(cover,body);
  return article;
}
function render() {
  const found = allCourses.filter(matches);
  elements.cards.replaceChildren(...found.slice(0,visible).map(courseCard));
  elements.counter.textContent = found.length + (found.length === 1 ? " curso" : " cursos");
  elements.empty.hidden = found.length > 0;
  elements.pagination.hidden = found.length <= visible;
  if (allCourses.length === 0) {
    elements.emptyTitle.textContent = "Estamos preparando el catálogo";
    elements.emptyDescription.textContent = "Todavía estamos verificando e importando los cursos oficiales. Mientras tanto, consultá la oferta directamente en el portal de la Ciudad.";
    elements.counter.textContent = "Próximamente";
  } else {
    elements.emptyTitle.textContent = "No encontramos resultados";
    elements.emptyDescription.textContent = "Probá otra palabra o cambiá los filtros.";
  }
}
function reset() {
  elements.search.value = "";
  [elements.category,elements.neighborhood,elements.modality,elements.institution].forEach(el => el.value = "");
  visible = PAGE_SIZE;
  render();
}
[elements.search,elements.category,elements.neighborhood,elements.modality,elements.institution].forEach(el =>
  el.addEventListener(el === elements.search ? "input" : "change", () => { visible = PAGE_SIZE; render(); })
);
elements.reset.addEventListener("click",reset);
elements.more.addEventListener("click",() => { visible += PAGE_SIZE; render(); });
document.querySelector("#year").textContent = new Date().getFullYear();

(async function load() {
  try {
    try {
      const assetsResponse = await fetch("./data/creditos-imagenes.json",{cache:"no-store"});
      if (assetsResponse.ok) sectorImages = await assetsResponse.json();
    } catch { sectorImages = {}; }
    const response = await fetch("./data/cursos.json",{cache:"no-store"});
    if (!response.ok) throw new Error("Catálogo no disponible");
    const data = await response.json();
    if (!Array.isArray(data)) throw new Error("El catálogo debe ser una lista");
    allCourses = data.filter(item => item && typeof item.title === "string" && item.title.trim())
      .map(course => ({
        title: course.title.trim(),
        description: String(course.description || "").trim(),
        category: String(course.category || "").trim(),
        neighborhood: String(course.neighborhood || "").trim(),
        modality: String(course.modality || "").trim(),
        institution: String(course.institution || "").trim(),
        duration: String(course.duration || "").trim(),
        schedule: String(course.schedule || "").trim(),
        status: String(course.status || "").trim(),
        url: validUrl(course.url) || SOURCE_URL,
        image: validUrl(course.image) || null,
      }));
    ["category","neighborhood","modality","institution"].forEach(key => putOptions(elements[key],key));
    if (allCourses.length) {
      elements.notice.hidden = false;
      elements.notice.textContent = "Información recopilada del catálogo público de CABA. Los enlaces de inscripción pueden llevar al portal general: confirmá allí la disponibilidad, los requisitos y la inscripción de cada curso.";
    }
    if (!allCourses.length) {
      elements.notice.hidden = false;
      elements.notice.textContent = "Catálogo en preparación: todavía no hay cursos importados y verificados. Podés consultar la oferta vigente desde el portal oficial.";
    }
  } catch {
    elements.notice.hidden = false;
    elements.notice.textContent = "No pudimos cargar el catálogo. Consultá las formaciones disponibles en el portal oficial.";
  }
  render();
})();
