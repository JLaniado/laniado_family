// Build-time map data: Natural Earth land (world-atlas), simplified with more detail in the
// Mediterranean, projected to Web-Mercator-like world units (world width = 2000).
import { createRequire } from "module";
const require = createRequire(process.argv[2] + "/");
const fs = require("fs");
const topo = require("topojson-client");
const simp = require("topojson-simplify");
const d3 = require("d3-geo");

const inBox = ([x, y]) => x > -13 && x < 50 && y > 24 && y < 52;
const t = JSON.parse(fs.readFileSync(process.argv[2] + "/node_modules/world-atlas/land-10m.json"));
const p = simp.presimplify(t);
const wIn = 0.002, wOut = 0.12;
for (const arc of p.arcs) for (const pt of arc) if (!inBox(pt) && pt[2] !== Infinity) pt[2] *= wIn / wOut;
let s = simp.simplify(p, wIn);
s = simp.filter(s, simp.filterWeight(s, 0.04));
const land = topo.feature(s, s.objects.land);

const proj = d3.geoMercator().scale(2000 / (2 * Math.PI)).translate([1000, 1000]).clipExtent([[0, 330], [2000, 1560]]);
const path = d3.geoPath(proj).digits(1);
const landD = path(land);

// graticule every 10 degrees (we draw only lines, in world units)
const grat = [];
for (let lon = -180; lon <= 180; lon += 10) {
  const a = proj([lon, -60]), b = proj([lon, 75]);
  grat.push(`M${a[0].toFixed(1)} ${b[1].toFixed(1)}V${a[1].toFixed(1)}`);
}
for (let lat = -60; lat <= 70; lat += 10) {
  const a = proj([-180, lat]), b = proj([180, lat]);
  grat.push(`M${a[0].toFixed(1)} ${a[1].toFixed(1)}H${b[0].toFixed(1)}`);
}

const P = {
  castile:      ["Castile", "קסטיליה", -4.02, 39.86],
  adrianople:   ["Adrianople", "אדריאנופולי", 26.56, 41.68],
  constantinople: ["Constantinople", "קושטא", 28.98, 41.01],
  aleppo:       ["Aleppo", "ארם צובא", 37.16, 36.2],
  tedef:        ["Tedef", "תאדף", 37.53, 36.35],
  tzefat:       ["Tzefat", "צפת", 35.5, 32.97],
  venice:       ["Venice", "ויניציאה", 12.33, 45.44],
  prague:       ["Prague", "פראג", 14.43, 50.08],
  pressburg:    ["Pressburg", "פרשבורג", 17.1, 48.15],
  alexandria:   ["Alexandria", "נא אמון", 29.92, 31.2],
  damascus:     ["Damascus", "דמשק", 36.29, 33.51],
  baghdad:      ["Baghdad", "בגדאד", 44.36, 33.31],
  jerusalem:    ["Jerusalem", "ירושלים", 35.23, 31.78],
  hebron:       ["Hebron", "חברון", 35.1, 31.53],
  telaviv:      ["Tel Aviv", "תל אביב", 34.78, 32.08],
  ashdod:       ["Ashdod", "אשדוד", 34.65, 31.8],
  netanya:      ["Netanya", "נתניה", 34.86, 32.33],
  salonika:     ["Salonika", "שאלוניקי", 22.94, 40.64],
  izmir:        ["Izmir", "איזמיר", 27.14, 38.42],
  italy:        ["Italy", "איטליה", 12.5, 41.9],
  boston:       ["Boston", "בוסטון", -71.06, 42.36],
  newyork:      ["New York", "ניו יורק", -74.0, 40.71],
  deal:         ["Deal", "דיל", -74.0, 40.25],
  mexico:       ["Mexico City", "מקסיקו", -99.13, 19.43],
  buenosaires:  ["Buenos Aires", "בואנוס איירס", -58.38, -34.6],
  saopaulo:     ["São Paulo", "סאו פאולו", -46.63, -23.55],
};
const places = {};
for (const [k, [en, he, lon, lat]] of Object.entries(P)) {
  const [x, y] = proj([lon, lat]);
  places[k] = { en, he, x: +x.toFixed(2), y: +y.toFixed(2) };
}
// helper for cameras: a lon/lat box -> world box
const box = {};
for (const [k, b] of Object.entries({
  iberia: [[-11, 34], [6, 46]], med: [[-8, 28], [45, 48]], levant: [[32.5, 30.6], [39.5, 37.6]],
  aegean: [[19, 36], [33, 44]], adriatic: [[6, 40], [20, 51]], eastmed: [[27, 29.5], [46, 38.5]],
  holyland: [[33.8, 30.9], [36.4, 33.4]], atlantic: [[-105, -40], [45, 52]], world: [[-110, -42], [48, 54]],
  americas: [[-105, -38], [-40, 48]], northeast: [[-80, 37], [-66, 45]]
})) {
  const a = proj(b[0]), c = proj(b[1]);
  box[k] = [+a[0].toFixed(1), +c[1].toFixed(1), +c[0].toFixed(1), +a[1].toFixed(1)];
}
const out = "/* Generated at build time from Natural Earth (public domain) via world-atlas. */\n" +
  "window.LANIADO_MAP = " + JSON.stringify({ land: landD, grat: grat.join(""), places, box }) + ";\n";
fs.writeFileSync(process.argv[3] + "/assets/js/map-data.js", out);
console.log("map-data.js", (out.length / 1024).toFixed(0), "KB");
