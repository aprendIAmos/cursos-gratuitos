import { chromium } from "playwright";

const URL = "https://aprendiamos.github.io/cursos-gratuitos/";
const browser = await chromium.launch({headless:true});
const context = await browser.newContext({viewport:{width:1365,height:900}});
const page = await context.newPage();
const sent = [];
const finished = [];
const responses = [];
const failures = [];
const scripts = [];
const errors = [];
page.on("request", request => {
  const url=request.url();
  if (/google-analytics\.com\/g\/collect|google-analytics\.com\/collect|analytics\.google\.com\/g\/collect/.test(url)) sent.push({url: url.replace(/(&|\?)cid=[^&]*/g,"$1cid=[redacted]").slice(0,350),method:request.method(),resource:request.resourceType()});
  if (/googletagmanager\.com\/(gtag\/js|gtm\.js)/.test(url)) scripts.push(url);
});
page.on("requestfinished", request => {
  if (request.url().includes("google-analytics.com/g/collect")) finished.push("finished");
});
page.on("response", response => {
  const url=response.url();
  if (url.includes("google-analytics.com/g/collect") || url.includes("googletagmanager.com/gtm.js") || url.includes("googletagmanager.com/gtag/js")) {
    responses.push({service:url.split("?")[0],status:response.status()});
  }
});
page.on("requestfailed", request => {
  const url = request.url();
  if (/google-analytics|googletagmanager/.test(url)) failures.push({url:url.slice(0,130),failure:request.failure()?.errorText});
});
page.on("pageerror",e=>errors.push(e.message));
try {
  const response=await page.goto(URL,{waitUntil:"domcontentloaded",timeout:30000});
  console.log("SITE_STATUS:",response.status());
  await page.waitForTimeout(16000);
  console.log("GTM_GA_SCRIPTS:",JSON.stringify(scripts));
  console.log("GA_EVENT_REQUESTS:",JSON.stringify(sent));
  console.log("FAILED_TRACKER_REQUESTS:",JSON.stringify(failures));
  console.log("TRACKER_RESPONSES:",JSON.stringify(responses));
  console.log("EVENT_REQUESTS_FINISHED:",finished.length);
  console.log("JAVASCRIPT_ERRORS:",JSON.stringify(errors));
  console.log("GTM_REQUESTS:",scripts.filter(url=>url.includes("/gtm.js")).length);
  console.log("GA_DATA_LAYER:",JSON.stringify(await page.evaluate(() => (window.dataLayer||[]).slice(0,8).map(item => {try{return JSON.stringify(item).slice(0,350)}catch{return String(item)}}))));
  if (response.status() !== 200) throw Error("La página no respondió 200");
  if (!scripts.some(url=>url.includes("gtag/js?id=G-4L8BYH47Q7"))) throw Error("No se solicitó el script gtag/js");
  if (scripts.some(url=>url.includes("/gtm.js"))) throw Error("Se detectó un contenedor GTM");
  if (!responses.some(x=>x.service.includes("/g/collect") && x.status===204)) throw Error("No se observó respuesta HTTP 204 de GA4");
  if (sent.length === 0) throw Error("No se detectaron solicitudes de eventos a Google Analytics");
  console.log("RESULTADO_GA4: script descargado y solicitud de evento observada (no confirma recepción en la propiedad).");
} finally {
 await browser.close();
}
