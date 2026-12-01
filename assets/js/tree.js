/* ===========================================================
   The Laniado Family — interactive family tree renderer
   Simple hierarchical layout + SVG render, no external deps.
   =========================================================== */

const TREE_DATA = {
  id: "shmuel-harishon", en: "Shmuel Laniado", title: "HaRishon (“the First”)",
  he: "ר׳ שמואל לניאדו הראשון", dates: "d. 1531–32", founder: true,
  desc: "Exile from Spain; settled in Adrianople, then Aleppo. The first of the family known by name.",
  link: "rabbis/shmuel-harishon.html",
  children: [
    { id: "moshe-1", en: "Moshe", he: "ר׳ משה",
      desc: "Named in the family's chart as a son of Shmuel HaRishon, linked to the 1537 deed to settle in the Land of Israel.", children: [] },
    { id: "avraham-hadarshan", en: "Avraham Laniado", title: "“HaDarshan” (the Preacher)",
      he: "ר׳ אברהם לניאדו ״הרב הדרשן״", dates: "d. 1584–85",
      desc: "Lived in Tzefat in its glory; his book of derashot is lost.", link: "rabbis/avraham-hadarshan.html",
      children: [
        { id: "shmuel-baal-hakelim", en: "Shmuel Laniado", title: "Ba’al HaKelim · Gen. 1",
          he: "ר׳ שמואל לניאדו ״בעל הכלים״", dates: "d. 1604–05 or 1609–10", chiefRabbi: true,
          desc: "Sent to Aleppo by the Beit Yosef. Chief Rabbi for close to forty years; author of Keli Chemdah, Keli Yakar and Keli Paz.",
          link: "rabbis/shmuel-baal-hakelim.html",
          children: [
            { id: "avraham-hamusmach", en: "Avraham Laniado", title: "HaMusmach · Gen. 2",
              he: "רב אברהם לניאדו ״הרב המוסמך״", dates: "d. 1644–45", chiefRabbi: true,
              desc: "The Ordained Rav. Led Aleppo for forty years from 1604–05. Six sons.",
              link: "rabbis/avraham-hamusmach.html",
              children: [
                { id: "shlomo-hazaken", en: "Shlomo Laniado", title: "HaZaken · Gen. 3",
                  he: "ר׳ שלמה לניאדו ״הזקן״", dates: "17th c.", chiefRabbi: true,
                  desc: "The Elder Rav, Mar Kashisha. His papers were scattered and lost.",
                  link: "rabbis/shlomo-hazakein.html",
                  children: [
                    { id: "avraham-gen4", en: "Avraham", title: "Gen. 4 · per R. Meir's record",
                      he: "ר׳ אברהם", uncertain: true,
                      desc: "Rabbi Meir Laniado's 1902 genealogy places a Rabbi Avraham here. Rabbi Shmuel HaMufla signed himself 'son of R. Shlomo', so the link is uncertain.",
                      children: [
                        { id: "shmuel-hamufla", en: "Shmuel Laniado", title: "HaMufla · Gen. 5",
                          he: "ר׳ שמואל לניאדו ״הרב המופלא״", dates: "d. 1750", chiefRabbi: true,
                          desc: "The Wondrous Rav. Judged Aleppo for about forty years; sent his student Tzedakah Chutzin to Baghdad.",
                          link: "rabbis/shmuel-hamufla.html",
                          children: [
                            { id: "maharshal", en: "Refael Shlomo Laniado", title: "MaHaRaShal · Gen. 6",
                              he: "ר׳ רפאל שלמה לניאדו", dates: "d. 1794", chiefRabbi: true,
                              desc: "Señor Chacham. Dayan and leader of Aleppo for fifty-four years; author of Beis Dino shel Shlomo.",
                              link: "rabbis/refael-shlomo-beit-dino.html",
                              children: [
                                { id: "efraim", en: "Ezra Efraim Laniado", title: "The Rav the Dayan · Gen. 7",
                                  he: "ר׳ עזרא אפרים לניאדו", dates: "d. 1805", chiefRabbi: true,
                                  desc: "The last Laniado chief rabbi of Aleppo. Had no sons.", link: "rabbis/efraim.html", children: [] },
                                { id: "maharshal-daughter", en: "(daughter)", he: "בת",
                                  desc: "Married Rabbi Shmuel son of Shlomo, author of Shulchan HaMelech.", children: [] }
                              ] },
                            { id: "avraham-g6", en: "Avraham", he: "ר׳ אברהם", desc: "Son of Shmuel HaMufla; signed a ruling in Beis Dino shel Shlomo.", children: [] },
                            { id: "yitzchak-g6", en: "Yitzchak", he: "ר׳ יצחק", desc: "Son of Shmuel HaMufla.", children: [] },
                            { id: "eliyahu-mekubal", en: "Eliyahu", title: "the Kabbalist",
                              he: "ר׳ אליהו", desc: "The MaHaRaShal's brother; wrote an introduction to Beis Dino shel Shlomo.",
                              children: [
                                { id: "shmuel-g7", en: "Shmuel Laniado", title: "Gen. 7", he: "ר׳ שמואל",
                                  desc: "Cousin of Rabbi Efraim. The family line continues through him.",
                                  children: [
                                    { id: "ovadyah", en: "Ovadyah Laniado", title: "The Rav the Chasid · Gen. 8",
                                      he: "ר׳ עובדיה לניאדו", dates: "d. 1817",
                                      desc: "Hoped to settle in the Land of Israel; died in Aleppo.", link: "rabbis/ovadyah.html",
                                      children: [
                                        { id: "avraham-hamechaven", en: "Avraham Laniado", title: "HaMechaven · Gen. 9",
                                          he: "ר׳ אברהם לניאדו ״הרב המכוון״", dates: "c. 1805–1882",
                                          desc: "Went up to Jerusalem and prayed with the Kabbalists of Beit El.", link: "rabbis/avraham-hamechaven.html",
                                          children: [
                                            { id: "meir-hasofer", en: "Meir Laniado", title: "HaSofer · Gen. 10",
                                              he: "ר׳ מאיר לניאדו ״הרב הסופר״", dates: "d. 1911",
                                              desc: "The Scribe. Wrote the family genealogy in 1902.", link: "rabbis/meir-hasofer.html",
                                              children: [
                                                { id: "avraham-g11", en: "Avraham", he: "אברהם", desc: "Eldest son of Rabbi Meir.", children: [] },
                                                { id: "refael-shlomo-py", en: "Refael Shlomo Laniado", title: "Porat Yosef · Gen. 11",
                                                  he: "ר׳ רפאל שלמה לניאדו", dates: "1876–1925",
                                                  desc: "First Rosh Yeshiva of Porat Yosef.", link: "rabbis/refael-shlomo-porat-yosef.html",
                                                  children: [
                                                    { id: "meir-attorney", en: "Meir Laniado", title: "Attorney · Gen. 12", he: "מאיר", dates: "b. 1898",
                                                      desc: "President of Jerusalem's Sephardi community from 1932.", link: "rabbis/meir-and-avraham.html", children: [] },
                                                    { id: "avraham-attorney", en: "Avraham Laniado", title: "Gen. 12", he: "אברהם",
                                                      desc: "Joined the Jewish Legion at sixteen; later at the Jewish Agency's Arab Bureau.", link: "rabbis/meir-and-avraham.html", children: [] }
                                                  ] },
                                                { id: "ovadyah-g11", en: "Ovadyah", he: "עובדיה", desc: "Son of Rabbi Meir.", children: [] },
                                                { id: "dovid-g11", en: "Dovid", he: "דוד", desc: "Son of Rabbi Meir.", children: [] },
                                                { id: "meir-daughter", en: "(daughter)", he: "בת",
                                                  desc: "Married Rabbi Moshe Dweck HaKohen, a physician who treated the poor for free.", children: [] }
                                              ] }
                                          ] }
                                      ] }
                                  ] }
                              ] },
                            { id: "dovid-g6", en: "Dovid", he: "ר׳ דוד", desc: "Youngest son of Shmuel HaMufla; sat on the beit din of Aleppo.", children: [] }
                          ] }
                      ] }
                  ] },
                { id: "levi", en: "Levi Laniado", title: "Gen. 3 · Alexandria", he: "ר׳ לוי לניאדו",
                  desc: "Printed Keli Paz in Venice with his brother; rav and head of the yeshiva of Alexandria.",
                  children: [
                    { id: "shmuel-muvhak", en: "Shmuel Laniado", title: "the Outstanding Rav", he: "ר׳ שמואל בן ר׳ לוי",
                      desc: "Succeeded his father as rav of Alexandria.", children: [] }
                  ] },
                { id: "yitzchak-g3", en: "Yitzchak Laniado", title: "Gen. 3", he: "ר׳ יצחק לניאדו",
                  desc: "Printed Keli Paz in Venice with his brother Levi, 1656–57.", children: [] }
              ] },
            { id: "mordechai-ashkenazi", en: "Mordechai HaKohen", title: "son-in-law", he: "ר׳ מרדכי הכהן אשכנזי",
              desc: "Married a daughter of the Ba'al HaKelim; author of Rosh Mor Deror.", link: "rabbis/sons-in-law.html", children: [] },
            { id: "shulchan-hamelech", en: "Shmuel Laniado", title: "Shulchan HaMelech", he: "ר׳ שמואל בן שלמה",
              dates: "c. 1804", uncertain: true,
              desc: "Son of R. Shlomo and son-in-law of the MaHaRaShal. A descendant of the Ba'al HaKelim, but by which line is not known. Head of the Malchi Shuvah branch.",
              link: "rabbis/shulchan-hamelech.html",
              children: [
                { id: "shlomo-sm", en: "Shlomo Laniado", he: "ר׳ שלמה לניאדו", desc: "'The sweet singer of Israel, who pursued charity and kindness.'",
                  children: [
                    { id: "eliyahu-sm", en: "Eliyahu Laniado", he: "ר׳ אליהו לניאדו", desc: "Died young, at about thirty. Married Esther.",
                      children: [
                        { id: "refael-shlomo-sm", en: "Refael Shlomo Laniado", he: "ר׳ רפאל שלמה לניאדו", dates: "d. 1932",
                          desc: "Died in Aleppo. Father of Chacham Dovid Zion.", link: "rabbis/shulchan-hamelech.html",
                          children: [
                            { id: "dovid-zion", en: "Dovid Zion Laniado", title: "“Chacham Dovid”", he: "חכם דוד ציון לניאדו",
                              dates: "1899–1969", historian: true,
                              desc: "Author of LaKedoshim Asher BaAretz. Survived the Hebron riots of 1929.", link: "rabbis/dovid-zion.html",
                              children: [
                                { id: "c1", en: "Refael Shlomo", he: "רפאל שלמה", dates: "1927–2000", desc: "Served Chief Rabbi Unterman and Rabbi Ovadia Yosef.", children: [] },
                                { id: "c2", en: "Yitzchak Eliezer", he: "יצחק אליעזר", dates: "b. 1929", desc: "Bank of Israel, Jerusalem.", children: [] },
                                { id: "c3", en: "Yaakov Chayim", he: "יעקב חיים", dates: "b. 1930", desc: "Served as a soldier; Jerusalem.", children: [] },
                                { id: "c4", en: "Sarah", he: "שרה", dates: "b. 1932", desc: "Married Rabbi Shabsai Shamai; Tel Aviv.", children: [] },
                                { id: "c5", en: "Rachel", he: "רחל", dates: "b. 1935", desc: "Married Rabbi Shlomo Mattos.", children: [] },
                                { id: "c6", en: "Esther", he: "אסתר", dates: "b. 1937", desc: "Married Rabbi Saadyah Lofes.", children: [] },
                                { id: "c7", en: "Avraham Moshe", he: "אברהם משה", dates: "b. 1939", desc: "Rav in Italy, then Deal, New Jersey.", children: [] },
                                { id: "c8", en: "Aharon Yosef", he: "אהרן יוסף", dates: "b. 1940", desc: "United States, then Jerusalem.", children: [] },
                                { id: "c9", en: "Efraim Ezra", he: "אפרים עזרא", dates: "b. 1941", desc: "Rav of Beit Yaakov, São Paulo.", children: [] },
                                { id: "c10", en: "Eliyahu Pinchas", he: "אליהו פנחס", dates: "b. 1943", desc: "Secretary to the Chief Rabbi of Jerusalem.", children: [] },
                                { id: "c11", en: "Shmuel Meir", he: "שמואל מאיר", dates: "b. 1944", desc: "Brooklyn, New York.", children: [] },
                                { id: "c12", en: "Tziporah", he: "ציפורה", dates: "b. 1947", desc: "Married Rabbi Michael Malah.", children: [] },
                                { id: "c13", en: "Yisrael Ovadyah", he: "ישראל עובדיה", dates: "b. 1950", desc: "Ashdod.", children: [] },
                                { id: "c14", en: "Rinah", he: "רינה", dates: "b. 1952", desc: "Married Roni Avraham.", children: [] }
                              ] }
                          ] },
                        { id: "yitzchak-vy", en: "Yitzchak Laniado", title: "Vayizra Yitzchak", he: "ר׳ יצחק לניאדו",
                          dates: "c. 1869–1918", desc: "Kabbalist and preacher; died in Buenos Aires. Married Salha.",
                          link: "rabbis/yitzchak-vayizra-yitzchak.html",
                          children: [
                            { id: "y1", en: "Mazal-Tov Hannah", he: "מזל טוב חנה", desc: "Married Yaakov Sithon; Buenos Aires. Twelve children.", children: [] },
                            { id: "y2", en: "Jamila", he: "ג׳מילה", desc: "Married Ezra Dahab in New York, 1915. Eight children.", children: [] },
                            { id: "y3", en: "Jacobo (Yaakov David)", he: "יעקב דוד", desc: "Mexico City. Married Maria Azrak; about thirteen children, among them Isaac, José (Pepe), Jeanette, Ramón, Elvira, Elías and Moisés.", children: [] },
                            { id: "y4", en: "Avraham Kamel", he: "אברהם כמאל", desc: "Printed Vayizra Yitzchak in Aleppo, 1927–28. Six children.", children: [] },
                            { id: "y5", en: "Eliyahu Hayyim", he: "אליהו חיים", desc: "Son of Hacham Yitzchak.", children: [] },
                            { id: "y6", en: "Haviv Ben Tziyyon", he: "חביב בן ציון", desc: "Son of Hacham Yitzchak.", children: [] }
                          ] }
                      ] }
                  ] }
              ] }
          ] },
        { id: "yitzchak-g0", en: "Yitzchak Laniado", title: "the Outstanding Rav", he: "ר׳ יצחק",
          desc: "Brother of the Ba'al HaKelim; died in Tzefat.",
          children: [
            { id: "avraham-magen", en: "Avraham Laniado", title: "Magen Avraham · son-in-law", he: "ר׳ אברהם בן ר׳ יצחק",
              dates: "c. 1545 – after 1620",
              desc: "Married his cousin, the Ba'al HaKelim's daughter. Author of Magen Avraham and Nekudos HaKesef.",
              link: "rabbis/sons-in-law.html",
              children: [
                { id: "moshe-son-in-law", en: "Moshe Laniado", title: "son-in-law", he: "ר׳ משה לניאדו",
                  desc: "'A son of martyrs.' Printed his father-in-law's Nekudos HaKesef in Venice, 1618–19.", children: [] }
              ] }
          ] }
      ] }
  ]
};

/* ---------------- layout + render ---------------- */

const NODE_W = 220;
const NODE_H = 80;
const H_GAP = 22;
const V_GAP = 112;
const ROW_GAP = 16;
const GRID_THRESHOLD = 7; // wrap into a grid when a node has more leaf children than this

function nodeY(n) {
  return n.depth * V_GAP + (n.row || 0) * (NODE_H + ROW_GAP);
}

function layout(node, depth = 0) {
  node.depth = depth;
  node.row = node.row || 0;

  if (!node.children || node.children.length === 0) {
    node._width = NODE_W;
    return node._width;
  }

  const allLeaves = node.children.every(c => !c.children || c.children.length === 0);

  if (allLeaves && node.children.length > GRID_THRESHOLD) {
    // Wrap a large flat set of children (e.g. a big sibling group) into a compact grid
    // instead of one very long row, so the whole tree stays a reasonable width.
    const n = node.children.length;
    const cols = Math.ceil(Math.sqrt(n));
    node._gridCols = cols;
    node.children.forEach((c, i) => {
      c.depth = depth + 1;
      c.row = Math.floor(i / cols);
      c._col = i % cols;
      c._width = NODE_W;
    });
    node._width = Math.max(cols * NODE_W + (cols - 1) * H_GAP, NODE_W);
    return node._width;
  }

  let total = 0;
  node.children.forEach((c, i) => {
    if (i > 0) total += H_GAP;
    total += layout(c, depth + 1);
  });
  node._width = Math.max(total, NODE_W);
  return node._width;
}

function assignX(node, leftEdge) {
  if (!node.children || node.children.length === 0) {
    node._cx = leftEdge + node._width / 2;
    return;
  }

  if (node._gridCols) {
    node.children.forEach(c => {
      c._cx = leftEdge + c._col * (NODE_W + H_GAP) + NODE_W / 2;
    });
    node._cx = leftEdge + node._width / 2;
    return;
  }

  let cursor = leftEdge + (node._width - subtreeChildrenWidth(node)) / 2;
  node.children.forEach((c, i) => {
    assignX(c, cursor);
    cursor += c._width + H_GAP;
  });
  const first = node.children[0];
  const last = node.children[node.children.length - 1];
  node._cx = (first._cx + last._cx) / 2;
}

function subtreeChildrenWidth(node) {
  let total = 0;
  node.children.forEach((c, i) => {
    if (i > 0) total += H_GAP;
    total += c._width;
  });
  return total;
}

function collectNodes(node, out) {
  out.push(node);
  (node.children || []).forEach(c => collectNodes(c, out));
  return out;
}

function svgEl(tag, attrs) {
  const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const k in attrs) el.setAttribute(k, attrs[k]);
  return el;
}

function renderTree() {
  const root = TREE_DATA;
  layout(root, 0);
  assignX(root, 0);

  const all = collectNodes(root, []);
  const totalWidth = root._width + 80;
  const totalHeight = Math.max(...all.map(n => nodeY(n) + NODE_H)) + 60;

  const svg = svgEl("svg", {
    id: "tree-svg",
    width: totalWidth,
    height: totalHeight,
    viewBox: `0 0 ${totalWidth} ${totalHeight}`
  });

  const g = svgEl("g", { transform: "translate(40,30)" });
  svg.appendChild(g);

  // links first (so they sit behind nodes)
  all.forEach(n => {
    if (!n.children) return;
    n.children.forEach(c => {
      const x1 = n._cx, y1 = nodeY(n) + NODE_H;
      const x2 = c._cx, y2 = nodeY(c);
      const midY = (y1 + y2) / 2;
      const d = `M ${x1} ${y1} C ${x1} ${midY}, ${x2} ${midY}, ${x2} ${y2}`;
      g.appendChild(svgEl("path", { class: c.uncertain ? "link uncertain" : "link", d }));
    });
  });

  const tooltip = document.getElementById("tree-tooltip");

  all.forEach(n => {
    const x = n._cx - NODE_W / 2;
    const y = nodeY(n);
    let cls = "node";
    if (n.link) cls += " has-link";
    if (n.founder) cls += " founder";
    else if (n.chiefRabbi) cls += " chief-rabbi";

    const node = svgEl("g", { class: cls, transform: `translate(${x},${y})` });

    node.appendChild(svgEl("rect", { width: NODE_W, height: NODE_H }));

    const hebText = svgEl("text", { class: "node-heb", x: NODE_W - 10, y: 17, "text-anchor": "end" });
    hebText.textContent = n.he;
    node.appendChild(hebText);

    const nameText = svgEl("text", { x: 10, y: 34, style: "font-weight:500;" });
    nameText.textContent = n.en.length > 26 ? n.en.slice(0, 25) + "…" : n.en;
    node.appendChild(nameText);

    if (n.title) {
      const titleText = svgEl("text", { class: "node-title", x: 10, y: 48 });
      titleText.textContent = n.title.length > 30 ? n.title.slice(0, 29) + "…" : n.title;
      node.appendChild(titleText);
    }

    const datesText = svgEl("text", { class: "node-dates", x: 10, y: NODE_H - 8 });
    datesText.textContent = n.dates || "";
    node.appendChild(datesText);

    if (n.link) {
      const linkTag = svgEl("text", { class: "node-link", x: NODE_W - 10, y: NODE_H - 8, "text-anchor": "end" });
      linkTag.textContent = "Profile →";
      node.appendChild(linkTag);
    }

    node.addEventListener("mouseenter", (evt) => {
      tooltip.innerHTML = `<span class="heb">${n.he || ""}</span><strong>${n.en}</strong>${n.title ? " — " + n.title : ""}${n.dates ? " (" + n.dates + ")" : ""}<br>${n.desc || ""}`;
      tooltip.classList.add("visible");
    });
    node.addEventListener("mousemove", (evt) => {
      tooltip.style.left = Math.min(evt.clientX + 16, window.innerWidth - 340) + "px";
      tooltip.style.top = Math.min(evt.clientY + 16, window.innerHeight - 140) + "px";
    });
    node.addEventListener("mouseleave", () => {
      tooltip.classList.remove("visible");
    });
    if (n.link) {
      node.addEventListener("click", () => { window.location.href = n.link; });
    }

    g.appendChild(node);
  });

  const container = document.getElementById("tree-container");
  container.appendChild(svg);

  // Center the scroll view on the founder so the tree doesn't open on blank space.
  const wrap = container.closest(".tree-wrap");
  if (wrap) {
    const rootScreenX = root._cx + 40; // + g translate
    wrap.scrollLeft = Math.max(0, rootScreenX - wrap.clientWidth / 2);
  }
}

document.addEventListener("DOMContentLoaded", renderTree);
