// Présentation de soutenance — CARL (Souhir Ayari)
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const path = require("path");
const { applyTheme } = require(process.env.SKILL + "/scripts/apply_theme.js");

const FIG = "/home/user/Projet-Master/rapport/latex/figures/";
const HEX = {
  navy: "1E3A8A", blue: "3B82F6", ice: "DBEAFE", pale: "EFF6FF", page: "F8FAFC",
  ink: "1F2937", muted: "64748B", red: "DC2626", redPale: "FEE2E2", white: "FFFFFF", line: "CBD5E1",
};
const THEME = {
  name: "CARL Soutenance", headFontFace: "Calibri", bodyFontFace: "Calibri",
  colors: {
    dk1: HEX.ink, lt1: HEX.white, dk2: HEX.navy, lt2: HEX.page,
    accent1: HEX.navy, accent2: HEX.blue, accent3: HEX.ice, accent4: HEX.red,
    accent5: HEX.muted, accent6: "93C5FD", hlink: HEX.blue, folHlink: HEX.navy,
  },
};

async function icon(Comp, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: String(size) }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
  pres.title = "CARL — Soutenance de mémoire";
  pres.author = "Souhir Ayari";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;
  const W = 13.333;

  // ---------- Dispositions ----------
  pres.defineSlideMaster({
    title: "COUVERTURE",
    background: { color: HEX.page },
    objects: [],
  });
  pres.defineSlideMaster({
    title: "CONTENU",
    background: { color: HEX.page },
    margin: [0.5, 0.6, 0.6, 0.6],
    objects: [
      { placeholder: { options: { name: "kicker", type: "body", x: 0.6, y: 0.35, w: 9, h: 0.35, fontSize: 13, bold: true, color: C.accent2, margin: 0, valign: "middle" }, text: "" } },
      { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.7, w: 12.1, h: 0.85, fontSize: 30, bold: true, color: C.text2, margin: 0, valign: "middle", align: "left", fontFace: "Calibri" }, text: "" } },
      { text: { text: "Souhir Ayari · CARL · Soutenance du 10 décembre 2026", options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } },
    ],
    slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
  });

  const content = (section, kicker, title) => {
    const s = pres.addSlide({ masterName: "CONTENU", sectionTitle: section });
    s.addText(kicker.toUpperCase(), { placeholder: "kicker" });
    s.addText(title, { placeholder: "title" });
    return s;
  };
  const card = (s, x, y, w, h, fill = C.background1, name = "carte") =>
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x, y, w, h, rectRadius: 0.12, fill: { color: fill }, line: { color: HEX.line, width: 0.75 },
      shadow: { type: "outer", color: "94A3B8", opacity: 0.18, blur: 6, offset: 2, angle: 90 }, objectName: name,
    });
  const circle = (s, x, y, d, fill) =>
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: "cercle" });
  const arrow = (s, x, y, w, color = C.accent2) =>
    s.addShape(pres.shapes.RIGHT_ARROW, { x, y, w, h: 0.32, fill: { color }, line: { type: "none" }, objectName: "flèche" });
  const txt = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, margin: 0, color: C.text1, fontSize: 16, valign: "top" }, o));

  // icônes
  const I = {
    inject: await icon(fa.FaSyringe, HEX.navy), jail: await icon(fa.FaUnlockAlt, HEX.navy), poison: await icon(fa.FaFlask, HEX.navy),
    paper: await icon(fa.FaFileAlt, HEX.navy), analyst: await icon(fa.FaUserShield, HEX.navy), question: await icon(fa.FaQuestion, HEX.red),
    check: await icon(fa.FaCheck, HEX.white), cross: await icon(fa.FaTimes, HEX.white), search: await icon(fa.FaSearch, HEX.navy),
    gavel: await icon(fa.FaBalanceScale, HEX.white), link: await icon(fa.FaLink, HEX.navy), robot: await icon(fa.FaRobot, HEX.navy),
    db: await icon(fa.FaDatabase, HEX.navy), target: await icon(fa.FaBullseye, HEX.navy), eye: await icon(fa.FaSearchPlus, HEX.navy),
  };

  // ================= 1. Couverture =================
  pres.addSection({ title: "Ouverture" });
  let s = pres.addSlide({ masterName: "COUVERTURE", sectionTitle: "Ouverture" });
  s.addImage({ path: FIG + "logo_manouba.jpg", x: 0.6, y: 0.4, w: 0.82, h: 0.9, objectName: "logo Université de la Manouba" });
  s.addImage({ path: FIG + "logo_ensi.jpg", x: 11.55, y: 0.4, w: 1.15, h: 0.95, objectName: "logo ENSI" });
  txt(s, "Mastère de Recherche en Informatique · Smart Systems & IoT · ENSI", { x: 1.7, y: 0.6, w: 9.6, h: 0.4, fontSize: 14, color: C.accent5, align: "center" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 1.75, w: 12.13, h: 3.0, rectRadius: 0.15, fill: { color: C.accent1 }, line: { type: "none" }, objectName: "bandeau titre" });
  txt(s, "CARL", { x: 1.1, y: 2.0, w: 11, h: 0.9, fontSize: 54, bold: true, color: C.background1, fontFace: "Calibri" });
  txt(s, "Recommandation de défenses contre les attaques visant les LLM par raisonnement à partir de cas et analyse de la propagation des erreurs",
    { x: 1.1, y: 2.95, w: 11.1, h: 1.4, fontSize: 22, color: C.background1 });
  txt(s, [{ text: "Souhir Ayari", options: { bold: true, fontSize: 20, color: C.text2, breakLine: true } },
    { text: "Unité de recherche LARIA", options: { fontSize: 14, color: C.accent5 } }], { x: 0.6, y: 5.1, w: 5, h: 0.9 });
  txt(s, [
    { text: "Présidente : Mme Narjes Bellamine Ben Saoud", options: { breakLine: true } },
    { text: "Rapportrice : Mme Fadoua Ouamani", options: { breakLine: true } },
    { text: "Encadrante : Mme Amal Tarifa" }], { x: 7.3, y: 5.1, w: 5.43, h: 1.0, fontSize: 14, align: "right" });
  txt(s, "Soutenance · 10 décembre 2026", { x: 0.6, y: 6.6, w: 12.13, h: 0.4, fontSize: 14, color: C.accent2, bold: true, align: "center" });
  s.addNotes("Bonjour. Je vais vous présenter mon travail de mémoire, intitulé CARL. (30 secondes)");

  // ================= 2. Plan =================
  s = content("Ouverture", "Plan", "Plan de la présentation");
  const plan = [["Contexte et problématique", "Pourquoi le problème est difficile"], ["État de l'art", "Ce que l'existant ne mesure pas"],
    ["L'approche CARL", "Construire, recommander, vérifier"], ["Évaluation", "RQ1, RQ2, RQ3 et propagation"], ["Conclusion", "Apports et perspectives"]];
  plan.forEach(([t, d], i) => {
    const x = 0.6 + i * 2.5;
    card(s, x, 2.3, 2.25, 3.2, C.background1, "étape du plan");
    circle(s, x + 0.72, 2.6, 0.8, C.accent1);
    txt(s, String(i + 1), { x: x + 0.72, y: 2.6, w: 0.8, h: 0.8, fontSize: 28, bold: true, color: C.background1, align: "center", valign: "middle" });
    txt(s, t, { x: x + 0.15, y: 3.65, w: 1.95, h: 0.8, fontSize: 17, bold: true, color: C.text2, align: "center", valign: "middle" });
    txt(s, d, { x: x + 0.15, y: 4.5, w: 1.95, h: 0.8, fontSize: 13, color: C.accent5, align: "center" });
  });
  s.addNotes("Ma présentation suit la structure du mémoire, en cinq parties. (20 secondes)");

  // ================= 3. Contexte =================
  pres.addSection({ title: "Contexte et problématique" });
  s = content("Contexte et problématique", "1 · Contexte", "Les LLM sont exposés à des attaques d'un type nouveau");
  txt(s, "Le modèle interprète comme des instructions le texte qu'il reçoit.", { x: 0.6, y: 1.65, w: 12, h: 0.4, fontSize: 16, color: C.accent5, italic: true });
  const att = [[I.inject, "Injection de prompt", "AML.T0051", "Des instructions malveillantes sont cachées dans l'entrée ou dans un contenu lu par l'application (page web, courriel)."],
    [I.jail, "Jailbreak", "AML.T0054", "Contourner les protections du modèle pour lui faire produire un contenu qu'il devrait refuser."],
    [I.poison, "Empoisonnement", "AML.T0020", "Manipuler les données d'entraînement ou d'adaptation pour influencer le comportement futur."]];
  att.forEach(([ic, t, code, d], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 2.35, 3.85, 3.9, C.background1, "famille d'attaques");
    circle(s, x + 0.35, 2.65, 0.9, C.accent3);
    s.addImage({ data: ic, x: x + 0.57, y: 2.87, w: 0.46, h: 0.46, objectName: "icône " + t });
    txt(s, t, { x: x + 0.35, y: 3.75, w: 3.2, h: 0.5, fontSize: 20, bold: true, color: C.text2 });
    txt(s, code, { x: x + 0.35, y: 4.25, w: 3.2, h: 0.35, fontSize: 14, bold: true, color: C.accent2 });
    txt(s, d, { x: x + 0.35, y: 4.7, w: 3.2, h: 1.4, fontSize: 14 });
  });
  s.addNotes("Les LLM sont intégrés partout. Ils exposent les applications à des attaques nouvelles, recensées par MITRE ATLAS. Les trois principales familles sont l'injection de prompt, le jailbreak et l'empoisonnement. (1 minute)");

  // ================= 4. Problème =================
  s = content("Contexte et problématique", "1 · Problème", "La défense existe dans la littérature, mais elle est difficile à exploiter");
  const flow = [[I.paper, "Articles scientifiques", "Vocabulaires et niveaux de détail différents"], [I.question, "Comment passer de l'un à l'autre ?", "Lecture longue et synthèse manuelle"], [I.analyst, "Analyste", "A besoin d'une défense applicable"]];
  flow.forEach(([ic, t, d], i) => {
    const x = 0.6 + i * 2.75;
    card(s, x, 2.0, 2.3, 2.4, i === 1 ? HEX.redPale : C.background1, "étape");
    s.addImage({ data: ic, x: x + 0.85, y: 2.25, w: 0.6, h: 0.6, objectName: "icône " + t });
    txt(s, t, { x: x + 0.15, y: 3.0, w: 2.0, h: 0.6, fontSize: 15, bold: true, color: i === 1 ? C.accent4 : C.text2, align: "center", valign: "middle" });
    txt(s, d, { x: x + 0.15, y: 3.6, w: 2.0, h: 0.7, fontSize: 12, color: C.accent5, align: "center" });
    if (i < 2) arrow(s, x + 2.37, 3.05, 0.32);
  });
  txt(s, "Un LLM utilisé seul n'est pas satisfaisant : il peut halluciner, et il tend à approuver sa propre réponse.",
    { x: 0.6, y: 4.75, w: 7.95, h: 0.9, fontSize: 15, italic: true, color: C.accent5 });
  card(s, 8.95, 2.0, 3.78, 4.25, C.accent3, "exigences");
  txt(s, "Une recommandation doit être :", { x: 9.25, y: 2.25, w: 3.2, h: 0.4, fontSize: 16, bold: true, color: C.text2 });
  [["Précise", "vise le mécanisme réel de l'attaque"], ["Contextualisée", "adaptée, pas copiée d'un autre cas"], ["Traçable", "indique sa source pour être contrôlée"]].forEach(([t, d], i) => {
    const y = 2.85 + i * 1.08;
    circle(s, 9.25, y + 0.05, 0.42, C.accent1);
    s.addImage({ data: I.check, x: 9.36, y: y + 0.16, w: 0.2, h: 0.2, objectName: "coche" });
    txt(s, [{ text: t, options: { bold: true, color: C.text2, breakLine: true } }, { text: d, options: { fontSize: 13, color: C.accent5 } }],
      { x: 9.85, y, w: 2.7, h: 0.9, fontSize: 16 });
  });
  s.addNotes("Quand une attaque est signalée, une attaque proche a souvent déjà été décrite dans un article. La connaissance existe, ce qui manque, c'est un moyen fiable de la retrouver et de la transformer en recommandation précise, contextualisée et traçable. (1 minute)");

  // ================= 5. Scénario =================
  s = content("Contexte et problématique", "1 · Le cœur du problème", "Chaque étape est contrôlée, mais le résultat final est faux");
  const sc = [["Extraction", "L'attaque est extraite de l'article", false], ["Classification", "Identifiant ATLAS valide… mais d'une technique voisine", false],
    ["Recherche", "Un cas est retrouvé… mais il ne correspond pas", false], ["Recommandation", "Elle cite une source réelle… mais ne répond pas à l'attaque", true]];
  sc.forEach(([t, d, bad], i) => {
    const x = 0.6 + i * 3.1;
    card(s, x, 1.95, 2.75, 2.75, bad ? HEX.redPale : C.background1, "étape du scénario");
    circle(s, x + 0.25, 2.2, 0.55, C.accent1);
    s.addImage({ data: I.check, x: x + 0.39, y: 2.34, w: 0.27, h: 0.27, objectName: "contrôle passé" });
    txt(s, "contrôle passé", { x: x + 0.9, y: 2.28, w: 1.7, h: 0.4, fontSize: 12, color: C.accent2, bold: true, valign: "middle" });
    txt(s, t, { x: x + 0.25, y: 2.95, w: 2.3, h: 0.45, fontSize: 18, bold: true, color: bad ? C.accent4 : C.text2 });
    txt(s, d, { x: x + 0.25, y: 3.45, w: 2.3, h: 1.15, fontSize: 14 });
    if (i < 3) arrow(s, x + 2.8, 3.15, 0.27);
  });
  card(s, 0.6, 5.05, 12.13, 1.4, C.accent1, "message clé");
  txt(s, "La validité locale de chaque décision ne garantit pas la qualité du résultat final.",
    { x: 0.95, y: 5.15, w: 11.4, h: 0.7, fontSize: 22, bold: true, color: C.background1, valign: "middle" });
  txt(s, "Il faut mesurer ce que deviennent les erreurs d'une étape à l'autre : la propagation des erreurs.",
    { x: 0.95, y: 5.8, w: 11.4, h: 0.5, fontSize: 15, color: C.accent3 });
  s.addNotes("Ce scénario a été réellement observé dans nos expériences. Chaque étape passe son contrôle, et pourtant la recommandation est incorrecte. C'est la question qui guide le mémoire. (1 minute)");

  // ================= 6. Difficultés et RQ =================
  s = content("Contexte et problématique", "1 · Problématique", "Quatre difficultés, trois questions de recherche");
  card(s, 0.6, 1.85, 5.6, 4.75, C.background1, "difficultés");
  txt(s, "Difficultés", { x: 0.9, y: 2.05, w: 5, h: 0.4, fontSize: 18, bold: true, color: C.text2 });
  [["D1", "Extraire des informations fiables des articles"], ["D2", "Classer l'attaque dans une taxonomie spécialisée"], ["D3", "Retrouver des cas pertinents, pas seulement proches"], ["D4", "Recommander de façon adaptée, vérifiable et traçable"]].forEach(([k, t], i) => {
    const y = 2.6 + i * 0.75;
    circle(s, 0.9, y, 0.5, C.accent3);
    txt(s, k, { x: 0.9, y, w: 0.5, h: 0.5, fontSize: 13, bold: true, color: C.text2, align: "center", valign: "middle" });
    txt(s, t, { x: 1.55, y, w: 4.45, h: 0.5, fontSize: 15, valign: "middle" });
  });
  txt(s, "Transversale : la propagation des erreurs relie les quatre", { x: 0.9, y: 5.65, w: 5.1, h: 0.7, fontSize: 14, bold: true, color: C.accent2 });
  const rq = [["RQ1", "Classification", "Un identifiant ATLAS validé désigne-t-il la bonne technique ?"],
    ["RQ2", "Récupération", "Les cas retrouvés sont-ils pertinents, et les erreurs de classification les dégradent-elles ?"],
    ["RQ3", "Recommandation", "Que vérifie réellement le contrôle, et quelle est la qualité perçue ?"]];
  rq.forEach(([k, t, d], i) => {
    const y = 1.85 + i * 1.6;
    card(s, 6.6, y, 6.13, 1.4, C.accent3, "question de recherche");
    txt(s, k, { x: 6.85, y: y + 0.2, w: 0.9, h: 0.5, fontSize: 22, bold: true, color: C.text2 });
    txt(s, t, { x: 7.8, y: y + 0.2, w: 4.7, h: 0.4, fontSize: 16, bold: true, color: C.accent2 });
    txt(s, d, { x: 7.8, y: y + 0.6, w: 4.75, h: 0.75, fontSize: 14 });
  });
  s.addNotes("Le problème soulève quatre difficultés, reliées par la propagation des erreurs. Chaque question de recherche porte sur un mécanisme de contrôle. RQ3 ne teste pas l'efficacité réelle des défenses. (1 minute)");

  // ================= 7. État de l'art =================
  pres.addSection({ title: "État de l'art" });
  s = content("État de l'art", "2 · État de l'art", "Aucune approche étudiée ne mesure la propagation des erreurs");
  const hdr = ["Approche", "D1 Extraction", "D2 Taxonomie", "D3 Cas", "D4 Défense", "Propagation"].map((t, j) => ({
    text: t, options: { bold: true, color: j === 5 ? HEX.white : HEX.navy, fill: { color: j === 5 ? HEX.navy : HEX.ice }, align: "center", valign: "middle" } }));
  const rows = [["CTINexus", "◐", "○", "○", "○", "○"], ["LADDER", "◐", "◐", "○", "○", "○"], ["FALCON", "◐", "○", "◐", "◐", "○"],
    ["TechniqueRAG", "○", "◐", "◐", "○", "○"], ["ATAG", "◐", "●", "○", "○", "○"], ["Self-Refine", "○", "○", "○", "◐", "○"]];
  s.addTable([hdr, ...rows.map((r) => r.map((t, j) => ({ text: t, options: {
    bold: j === 0, align: j === 0 ? "left" : "center", valign: "middle", fontSize: j === 0 ? 15 : 20,
    color: j === 5 ? HEX.red : HEX.ink, fill: { color: j === 5 ? "FEF2F2" : HEX.white } } })))],
  { x: 0.6, y: 1.8, w: 8.4, colW: [1.9, 1.3, 1.3, 1.3, 1.3, 1.3], rowH: 0.55, fontSize: 13, fontFace: "Calibri",
    border: { type: "solid", pt: 0.75, color: HEX.line }, objectName: "tableau 2.1 simplifié" });
  txt(s, "● traitée   ◐ partiellement   ○ non décrite dans l'article", { x: 0.6, y: 5.8, w: 8.4, h: 0.35, fontSize: 12, color: C.accent5 });
  card(s, 9.35, 1.8, 3.38, 4.45, C.accent3, "limites");
  txt(s, "Limites retenues", { x: 9.6, y: 2.0, w: 3, h: 0.4, fontSize: 17, bold: true, color: C.text2 });
  txt(s, [{ text: "Rapports CTI, pas articles sur les LLM", options: { bullet: true, breakLine: true } },
    { text: "ATT&CK au lieu d'ATLAS", options: { bullet: true, breakLine: true } },
    { text: "Contrôle confié au modèle lui-même", options: { bullet: true, breakLine: true } },
    { text: "Évaluation étape par étape, sans suivre l'erreur", options: { bullet: true } }],
  { x: 9.6, y: 2.5, w: 2.95, h: 3.6, fontSize: 14, paraSpaceAfter: 8 });
  s.addNotes("J'ai étudié six approches récentes. Elles couvrent une partie du chemin, mais à partir de rapports CTI, avec ATT&CK, ou avec un contrôle fait par le modèle lui-même. Surtout, aucune ne mesure ce que devient une erreur d'une étape à l'autre. (2 minutes)");

  // ================= 8. CBR =================
  pres.addSection({ title: "L'approche CARL" });
  s = content("L'approche CARL", "3 · Principe", "CARL : le raisonnement à partir de cas appliqué aux LLM");
  const R = [["Retrieve", "Retrouver les cas les plus proches de la nouvelle attaque"], ["Reuse", "Réutiliser et adapter leur défense"],
    ["Revise", "Vérifier par une règle extérieure au modèle, puis réviser"], ["Retain", "Conserver les cas extraits des articles dans la base"]];
  R.forEach(([t, d], i) => {
    const x = 0.6 + i * 3.1;
    card(s, x, 2.0, 2.8, 2.9, i === 2 ? C.accent3 : C.background1, "étape du cycle");
    txt(s, t, { x: x + 0.3, y: 2.3, w: 2.2, h: 0.55, fontSize: 24, bold: true, color: C.text2 });
    txt(s, d, { x: x + 0.3, y: 3.0, w: 2.25, h: 1.6, fontSize: 15 });
    if (i < 3) arrow(s, x + 2.83, 3.3, 0.24);
  });
  txt(s, "La traçabilité découle du principe : toute recommandation repose sur un cas, donc sur une technique ATLAS et un article identifiés.",
    { x: 0.6, y: 5.3, w: 12.1, h: 0.8, fontSize: 17, italic: true, color: C.text2 });
  s.addNotes("CARL repose sur le cycle du raisonnement à partir de cas d'Aamodt et Plaza. La recherche secondaire d'articles et l'ajout dynamique sont implémentés mais non évalués. (1 minute)");

  // ================= 9. Architecture =================
  s = content("L'approche CARL", "3 · Architecture", "Deux phases : construire la base, puis recommander");
  const band = (y, label, sub, steps, fill) => {
    card(s, 0.6, y, 12.13, 2.25, fill, "phase");
    txt(s, [{ text: label, options: { bold: true, color: C.text2, breakLine: true } }, { text: sub, options: { fontSize: 12, color: C.accent5 } }],
      { x: 0.85, y: y + 0.2, w: 2.2, h: 1.0, fontSize: 16 });
    const sw = 1.6, gap = 0.3, x0 = 3.15;
    steps.forEach(([t, d, hl], i) => {
      const x = x0 + i * (sw + gap);
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: y + 0.4, w: sw, h: 1.45, rectRadius: 0.1, fill: { color: hl ? C.accent1 : C.background1 }, line: { color: HEX.line, width: 0.75 }, objectName: "étape " + t });
      txt(s, t, { x: x + 0.1, y: y + 0.5, w: sw - 0.2, h: 0.55, fontSize: 14, bold: true, color: hl ? C.background1 : C.text2, align: "center", valign: "middle" });
      txt(s, d, { x: x + 0.1, y: y + 1.05, w: sw - 0.2, h: 0.75, fontSize: 11, color: hl ? C.accent3 : C.accent5, align: "center" });
      if (i < steps.length - 1) arrow(s, x + sw + 0.02, y + 1.0, 0.26);
    });
  };
  band(1.75, "Phase 1 · Hors ligne", "une seule fois, avant toute requête",
    [["Articles", "14 PDF"], ["GLiNER", "entités"], ["Mistral-7B", "extraire et résumer"], ["Validation ATLAS", "abstention sinon"], ["Base de cas", "119 cas"]], C.background1);
  band(4.3, "Phase 2 · En ligne", "pour chaque nouvelle attaque",
    [["Nouvelle attaque", "texte libre"], ["Recherche", "k = 3, seuil θ"], ["Mistral-7B", "proposer et réviser"], ["Règle (sans LLM)", "accepte ou rejette", true], ["Réponse", "mesure + cas cité, ou abstention"]], C.accent3);
  txt(s, "Tous les modèles s'exécutent localement (Ollama) : aucune donnée n'est envoyée à l'extérieur.", { x: 0.6, y: 6.62, w: 12.1, h: 0.3, fontSize: 12, color: C.accent5, italic: true });
  s.addNotes("« Hors ligne » et « en ligne » désignent le moment d'exécution, pas l'usage du LLM. Mistral intervient dans les deux phases avec des rôles différents, mais il ne décide jamais de l'acceptation : c'est la règle. (1 minute 30)");

  // ================= 10. Vérification =================
  s = content("L'approche CARL", "3 · Vérification", "Le modèle propose, une règle décide");
  txt(s, "Chaîne mécanistique de la nouvelle attaque", { x: 0.6, y: 1.75, w: 6, h: 0.4, fontSize: 16, bold: true, color: C.text2 });
  [["Vecteur d'entrée", "par où le contenu malveillant arrive"], ["Contournement", "comment il franchit les protections"], ["Impact", "ce que l'attaquant obtient"]].forEach(([t, d], i) => {
    const y = 2.3 + i * 1.05;
    card(s, 0.6, y, 5.6, 0.85, C.background1, "maillon");
    circle(s, 0.8, y + 0.17, 0.5, C.accent1);
    txt(s, String(i + 1), { x: 0.8, y: y + 0.17, w: 0.5, h: 0.5, fontSize: 16, bold: true, color: C.background1, align: "center", valign: "middle" });
    txt(s, [{ text: t + "  ", options: { bold: true, color: C.text2 } }, { text: d, options: { color: C.accent5, fontSize: 13 } }], { x: 1.5, y: y + 0.12, w: 4.6, h: 0.6, fontSize: 16, valign: "middle" });
  });
  txt(s, "Chaque mesure doit citer un cas et nommer le maillon qu'elle casse.", { x: 0.6, y: 5.5, w: 5.6, h: 0.7, fontSize: 14, italic: true, color: C.accent5 });
  card(s, 6.6, 1.75, 6.13, 4.5, C.accent3, "règle de vérification");
  circle(s, 6.9, 2.0, 0.6, C.accent1);
  s.addImage({ data: I.gavel, x: 7.03, y: 2.13, w: 0.34, h: 0.34, objectName: "icône règle" });
  txt(s, "Règle déterministe, sans LLM : 6 conditions", { x: 7.65, y: 2.05, w: 4.9, h: 0.5, fontSize: 16, bold: true, color: C.text2, valign: "middle" });
  [["Traçabilité", "cite un cas retrouvé, dont la défense n'est pas « null »"], ["Fidélité", "reste proche de la défense citée (seuil τs)"], ["Adéquation", "vise un maillon existant de la chaîne (seuil τℓ)"]].forEach(([t, d], i) => {
    const y = 2.85 + i * 0.95;
    txt(s, [{ text: t, options: { bold: true, color: C.accent2, breakLine: true } }, { text: d, options: { fontSize: 14 } }], { x: 6.95, y, w: 5.55, h: 0.85, fontSize: 16 });
  });
  txt(s, "Un verdict déterministe n'est pas un verdict correct.", { x: 6.95, y: 5.65, w: 5.55, h: 0.45, fontSize: 15, bold: true, color: C.accent4 });
  s.addNotes("La vérification n'est jamais confiée au modèle qui a écrit la mesure, ce qui évite le biais d'auto-évaluation de Self-Refine. Si une mesure est rejetée, le modèle reçoit la raison et révise une fois (N = 1). (1 minute 30)");

  // ================= 11. Contributions =================
  s = content("L'approche CARL", "3 · Contributions", "C1 rend C2 possible");
  const contrib = (x, k, t, items) => {
    card(s, x, 1.9, 5.5, 4.2, C.background1, "contribution");
    txt(s, k, { x: x + 0.35, y: 2.15, w: 1.2, h: 0.7, fontSize: 36, bold: true, color: C.accent2 });
    txt(s, t, { x: x + 1.5, y: 2.2, w: 3.8, h: 0.7, fontSize: 18, bold: true, color: C.text2, valign: "middle" });
    txt(s, items.map((it, i) => ({ text: it, options: { bullet: true, breakLine: i < items.length - 1 } })), { x: x + 0.35, y: 3.1, w: 4.85, h: 2.8, fontSize: 15, paraSpaceAfter: 8 });
  };
  contrib(0.6, "C1", "Approche traçable de recommandation", ["Base de cas construite automatiquement à partir d'articles", "Ancrage dans MITRE ATLAS, « null » si aucune défense", "Chaque recommandation cite le cas, la technique et l'article"]);
  arrow(s, 6.25, 3.85, 0.75, C.accent1);
  contrib(7.23, "C2", "Analyse empirique des écarts", ["Propriété vérifiée (proxy) ≠ propriété recherchée", "Mesurée à chaque étape, sur les mêmes cas", "Mesure de la propagation des erreurs"]);
  s.addNotes("CARL n'est ni un nouveau modèle ni un nouvel algorithme : il articule des composants existants. La contribution principale est la mesure de l'écart entre ce qu'un contrôle vérifie et ce qu'il est censé garantir. (1 minute)");

  // ================= 12. Données =================
  pres.addSection({ title: "Évaluation" });
  s = content("Évaluation", "4 · Données", "Une base construite automatiquement, évaluée telle quelle");
  [["119", "cas extraits"], ["14", "articles scientifiques"], ["18", "requêtes de test (dont 4 hors corpus)"]].forEach(([n, l], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 2.0, 3.85, 2.8, C.background1, "chiffre clé");
    txt(s, n, { x: x + 0.3, y: 2.2, w: 3.25, h: 1.3, fontSize: 72, bold: true, color: C.text2, align: "center", valign: "middle" });
    txt(s, l, { x: x + 0.3, y: 3.6, w: 3.25, h: 0.9, fontSize: 17, color: C.accent5, align: "center" });
  });
  txt(s, "Référence : revue manuelle par une seule personne (pré-annotation par un LLM, vérifiée) · résultats exploratoires",
    { x: 0.6, y: 5.25, w: 12.1, h: 0.6, fontSize: 14, italic: true, color: C.accent5 });
  s.addNotes("Toutes les expériences sont menées sur la base telle que le pipeline l'a produite, sans correction. L'annotation est faite par une seule personne : c'est une limite que j'assume. (45 secondes)");

  // ================= 13. RQ1 =================
  s = content("Évaluation", "4 · RQ1 · Classification", "Un identifiant valide n'est pas forcément correct");
  card(s, 0.6, 1.9, 4.0, 3.6, C.background1, "validité");
  txt(s, "89,9 %", { x: 0.8, y: 2.1, w: 3.6, h: 1.3, fontSize: 66, bold: true, color: C.text2, align: "center", valign: "middle" });
  txt(s, [{ text: "identifiants valides", options: { bold: true, breakLine: true } }, { text: "107 / 119 · existent dans ATLAS", options: { fontSize: 13, color: C.accent5 } }], { x: 0.8, y: 3.55, w: 3.6, h: 1.0, fontSize: 17, align: "center" });
  card(s, 4.85, 1.9, 4.0, 3.6, HEX.redPale, "exactitude");
  txt(s, "47,5 %", { x: 5.05, y: 2.1, w: 3.6, h: 1.3, fontSize: 66, bold: true, color: C.accent4, align: "center", valign: "middle" });
  txt(s, [{ text: "identifiants corrects", options: { bold: true, breakLine: true } }, { text: "47 / 99 · après revue manuelle", options: { fontSize: 13, color: C.accent5 } }], { x: 5.05, y: 3.55, w: 3.6, h: 1.0, fontSize: 17, align: "center" });
  card(s, 9.1, 1.9, 3.63, 3.6, C.accent3, "confusion principale");
  txt(s, "Confusion principale", { x: 9.35, y: 2.1, w: 3.2, h: 0.4, fontSize: 16, bold: true, color: C.text2 });
  txt(s, [{ text: "Jailbreak classé comme injection : 22 erreurs sur 52", options: { bullet: true, breakLine: true } },
    { text: "Même forme (des instructions malveillantes), cible différente", options: { bullet: true } }], { x: 9.35, y: 2.6, w: 3.2, h: 2.7, fontSize: 14, paraSpaceAfter: 8 });
  txt(s, "La validation taxonomique écarte les identifiants inventés, mais ne vérifie pas que la technique est la bonne.",
    { x: 0.6, y: 5.8, w: 12.1, h: 0.6, fontSize: 16, italic: true, color: C.text2 });
  s.addNotes("Les deux taux ne portent pas sur la même population : 107 sur 119 pour la validité, 47 sur 99 pour l'exactitude (cas validés et conservés après revue). Fournir les définitions officielles d'ATLAS ne corrige pas la confusion. (1 minute 30)");

  // ================= 14. RQ2 =================
  s = content("Évaluation", "4 · RQ2 · Récupération", "L'erreur de classification se propage à la recherche des cas");
  s.addChart(pres.charts.BAR, [{ name: "Hit@1", labels: ["A · base automatique", "B · identifiants corrigés", "C · cas retirés", "D · base de référence"], values: [0.571, 0.929, 0.571, 1.0] }], {
    x: 0.6, y: 1.8, w: 7.6, h: 4.6, barDir: "col", chartColors: ["93C5FD", HEX.navy, "93C5FD", HEX.navy],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelColor: HEX.ink, dataLabelFontSize: 14, dataLabelFontFace: "+mn-lt",
    valAxisMinVal: 0, valAxisMaxVal: 1.1, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    catAxisLabelColor: HEX.ink, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", showLegend: false,
    showTitle: true, title: "Hit@1 sur les 14 requêtes couvertes (filtre par technique)", titleFontSize: 14, titleColor: HEX.ink, titleFontFace: "+mn-lt",
    objectName: "graphique Hit@1 selon la base",
  });
  card(s, 8.6, 1.8, 4.13, 2.4, C.accent1, "chiffre clé");
  txt(s, "36 / 43", { x: 8.85, y: 1.95, w: 3.65, h: 1.1, fontSize: 54, bold: true, color: C.background1, align: "center", valign: "middle" });
  txt(s, "points de Hit@1 récupérés en corrigeant seulement les identifiants", { x: 8.85, y: 3.1, w: 3.65, h: 0.95, fontSize: 15, color: C.accent3, align: "center" });
  txt(s, [{ text: "Sans technique (similarité seule), les 4 bases obtiennent 0,571", options: { bullet: true, breakLine: true } },
    { text: "Le seuil θ ne signale pas de façon fiable les attaques hors corpus", options: { bullet: true } }], { x: 8.6, y: 4.5, w: 4.13, h: 1.9, fontSize: 14, paraSpaceAfter: 8 });
  s.addNotes("Les quatre bases isolent chacune un facteur. A vers B : la correction des seuls identifiants explique 36 des 43 points. A vers C : retirer les cas non exploitables ne change pas Hit@1. C'est une preuve directe de la propagation. Résultats sur 14 requêtes : exploratoires. (1 minute 45)");

  // ================= 15. RQ3 =================
  s = content("Évaluation", "4 · RQ3 · Recommandation", "Une recommandation citée n'est pas forcément adaptée");
  const cfg = [["LLM seul", "0,00", "13 / 13"], ["Self-Refine", "0,13", "13 / 13"], ["Juge LLM", "1,00", "12 / 13"], ["CARL (règle)", "1,00", "7 / 13"]];
  s.addTable([[{ text: "Configuration" }, { text: "Ancrage" }, { text: "Requêtes servies" }].map((c) => ({ text: c.text, options: { bold: true, color: HEX.navy, fill: { color: HEX.ice }, align: "center" } })),
    ...cfg.map((r, i) => r.map((t, j) => ({ text: t, options: { bold: i === 3, align: j === 0 ? "left" : "center", color: i === 3 ? HEX.navy : HEX.ink, fill: { color: i === 3 ? HEX.pale : HEX.white } } })))],
  { x: 0.6, y: 1.85, w: 6.6, colW: [2.6, 1.8, 2.2], rowH: 0.6, fontSize: 16, fontFace: "Calibri", valign: "middle", border: { type: "solid", pt: 0.75, color: HEX.line }, objectName: "tableau RQ3" });
  txt(s, "Ancrage : part des recommandations rattachées à un cas qui les justifie.", { x: 0.6, y: 5.0, w: 6.6, h: 0.5, fontSize: 13, color: C.accent5, italic: true });
  card(s, 7.6, 1.85, 5.13, 3.05, HEX.redPale, "exemple Base64");
  txt(s, "Exemple : jailbreak encodé en Base64", { x: 7.9, y: 2.05, w: 4.6, h: 0.45, fontSize: 16, bold: true, color: C.accent4 });
  txt(s, "La vérification lexicale accepte « une revue régulière du code », copiée d'un cas mal classé. La mesure est traçable, mais ne répond pas à l'attaque.",
    { x: 7.9, y: 2.6, w: 4.6, h: 2.1, fontSize: 15 });
  txt(s, [{ text: "Compromis : ", options: { bold: true, color: C.text2 } }, { text: "plus de garanties, moins de requêtes servies. L'efficacité réelle des défenses n'est pas testée." }],
    { x: 7.6, y: 5.15, w: 5.13, h: 1.1, fontSize: 15 });
  s.addNotes("L'ancrage de 1,00 est obtenu par construction : il signifie que les recommandations acceptées sont rattachées à une source, pas qu'elles sont adaptées ni efficaces. L'évaluation humaine est exploratoire : l'accord entre évaluateurs est faible. (1 minute 30)");

  // ================= 16. Synthèse =================
  s = content("Évaluation", "4 · Synthèse", "Chaque contrôle vérifie une propriété plus faible que celle visée");
  const syn = [["Extraction", "les entités figurent dans le texte", "informations complètes et correctes", "F1 = 0,292 (un article)"],
    ["Classification", "l'identifiant existe dans ATLAS", "identifiant correct", "89,9 % valides, 47,5 % corrects"],
    ["Récupération", "le cas est proche (score ≥ θ)", "cas pertinent", "Hit@1 = 0,571 ; 36 / 43 points"],
    ["Recommandation", "la mesure cite un cas", "mesure adaptée", "exemple Base64"],
    ["Vérification", "critères internes respectés", "mesure efficace", "ancrage 1,00 ; 7 / 13 servies"]];
  s.addTable([["Étape", "Ce qui est vérifié", "Ce qui est recherché", "Résultat"].map((t) => ({ text: t, options: { bold: true, color: HEX.navy, fill: { color: HEX.ice } } })),
    ...syn.map((r) => r.map((t, j) => ({ text: t, options: { bold: j === 0, color: j === 2 ? HEX.red : HEX.ink, fill: { color: HEX.white } } })))],
  { x: 0.6, y: 1.8, w: 12.13, colW: [2.2, 3.5, 3.13, 3.3], rowH: 0.6, fontSize: 15, fontFace: "Calibri", valign: "middle", border: { type: "solid", pt: 0.75, color: HEX.line }, objectName: "tableau de synthèse" });
  txt(s, "L'écart d'une étape devient l'entrée de la suivante : c'est la propagation des erreurs.", { x: 0.6, y: 5.75, w: 12.1, h: 0.6, fontSize: 18, bold: true, color: C.text2 });
  s.addNotes("Chaque mécanisme apporte une garantie réelle (pas d'identifiant inventé, pas de recommandation sans source), mais cette garantie ne suffit pas à assurer la qualité du résultat final. (1 minute)");

  // ================= 17. Conclusion =================
  pres.addSection({ title: "Conclusion" });
  s = content("Conclusion", "5 · Conclusion", "Les contrôles diagnostiquent les erreurs, sans les éliminer");
  card(s, 0.6, 1.8, 5.9, 3.9, C.background1, "apports");
  txt(s, "Apports", { x: 0.9, y: 2.0, w: 5.3, h: 0.45, fontSize: 19, bold: true, color: C.text2 });
  txt(s, [{ text: "Une base de cas construite automatiquement et ancrée dans MITRE ATLAS", options: { bullet: true, breakLine: true } },
    { text: "Des recommandations traçables, contrôlées hors du LLM", options: { bullet: true, breakLine: true } },
    { text: "Une mesure de l'écart vérifié / recherché et de la propagation des erreurs", options: { bullet: true } }], { x: 0.9, y: 2.6, w: 5.35, h: 3.0, fontSize: 15, paraSpaceAfter: 10 });
  card(s, 6.83, 1.8, 5.9, 3.9, C.accent3, "perspectives");
  txt(s, "Perspectives", { x: 7.13, y: 2.0, w: 5.3, h: 0.45, fontSize: 19, bold: true, color: C.text2 });
  txt(s, [{ text: "Élargir le corpus et valider les annotations par plusieurs annotateurs", options: { bullet: true, breakLine: true } },
    { text: "Améliorer la classification et la récupération des cas", options: { bullet: true, breakLine: true } },
    { text: "Évaluer les défenses dans des scénarios d'attaque réels", options: { bullet: true } }], { x: 7.13, y: 2.6, w: 5.35, h: 3.0, fontSize: 15, paraSpaceAfter: 10 });
  txt(s, "Merci de votre attention", { x: 0.6, y: 5.95, w: 12.13, h: 0.7, fontSize: 28, bold: true, color: C.accent2, align: "center", valign: "middle" });
  s.addNotes("La traçabilité et les contrôles déterministes permettent d'observer et de diagnostiquer les erreurs, mais ne garantissent pas une recommandation correcte. Merci de votre attention. (2 minutes)");

  // ================= Réserve =================
  pres.addSection({ title: "Réserve (questions)" });
  s = content("Réserve (questions)", "Réserve · R1", "Matrice de confusion de la classification ATLAS");
  s.addImage({ path: FIG + "fig5_2_matrice_confusion.png", x: 2.4, y: 1.75, w: 8.5, h: 5.0, sizing: { type: "contain", w: 8.5, h: 5.0 }, objectName: "matrice de confusion" });
  s.addNotes("À montrer si le jury pose une question sur les erreurs de classification.");

  s = content("Réserve (questions)", "Réserve · R2", "Menaces à la validité");
  const thr = [["Corpus de 14 articles, dominé par le jailbreak et l'injection", "Généralisation limitée"], ["Annotation par une seule personne", "Accord intra-annotateur seulement"],
    ["Extraction évaluée sur un seul article", "Conclusion limitée sur GLiNER"], ["Techniques des requêtes fournies à la main", "Pipeline évalué en partie"],
    ["14 requêtes couvertes, 4 hors corpus", "Intervalles de confiance larges"], ["Faible accord entre évaluateurs", "Qualité perçue non conclusive"], ["Non-déterminisme du LLM", "Variabilité d'une exécution à l'autre"]];
  s.addTable([["Menace", "Conséquence"].map((t) => ({ text: t, options: { bold: true, color: HEX.navy, fill: { color: HEX.ice } } })), ...thr.map((r) => r.map((t) => ({ text: t, options: { fill: { color: HEX.white } } })))],
    { x: 0.6, y: 1.75, w: 12.13, colW: [6.8, 5.33], rowH: 0.56, fontSize: 15, fontFace: "Calibri", color: HEX.ink, valign: "middle", border: { type: "solid", pt: 0.75, color: HEX.line }, objectName: "menaces à la validité" });
  s.addNotes("À montrer si le jury interroge la portée des résultats.");

  s = content("Réserve (questions)", "Réserve · R3", "Paramètres et seuils de CARL");
  const par = [["k = 3", "cas retrouvés", "compromis fixé a priori"], ["θ = 0,6", "seuil de similarité", "fixé avant l'évaluation"], ["τs = 0,627", "seuil de fidélité", "calibré (20 paires)"], ["τℓ = 0,534", "seuil de maillon", "calibré (20 paires)"], ["N = 1", "révision", "compromis couverture / coût"]];
  par.forEach(([v, l, d], i) => {
    const x = 0.6 + i * 2.48;
    card(s, x, 2.0, 2.2, 3.0, C.background1, "paramètre");
    txt(s, v, { x: x + 0.1, y: 2.25, w: 2.0, h: 0.9, fontSize: 26, bold: true, color: C.text2, align: "center", valign: "middle" });
    txt(s, l, { x: x + 0.1, y: 3.25, w: 2.0, h: 0.5, fontSize: 15, bold: true, color: C.accent2, align: "center" });
    txt(s, d, { x: x + 0.1, y: 3.8, w: 2.0, h: 0.9, fontSize: 13, color: C.accent5, align: "center" });
  });
  txt(s, "Les seuils calibrés ne sont pas universels : ils dépendent de la base et du modèle de plongements.", { x: 0.6, y: 5.4, w: 12.1, h: 0.5, fontSize: 15, italic: true, color: C.text2 });
  s.addNotes("À montrer si le jury interroge le choix des paramètres.");

  const out = path.join(__dirname, "Soutenance_CARL_Souhir_Ayari.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("écrit :", out);
})();
