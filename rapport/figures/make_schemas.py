"""Schémas et matrice de confusion du mémoire.

Usage : python3.13 rapport/figures/make_schemas.py [chemin/review_knowledge_table_llm.csv]
Les schémas des approches de l'état de l'art sont redessinés à partir de leur
description au chapitre 2 (d'après les articles cités) ; la matrice de confusion
est calculée à partir de la revue manuelle des cas (fichier CSV).
"""
import collections
import csv
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
INK, INK2 = "#191919", "#555555"
BLUE, BLUE_L, BLUE_D = "#257de0", "#dcebfb", "#1757ac"
ORANGE, ORANGE_L = "#f47230", "#fde6da"
GREY_L = "#f1f1f1"
GREEN = "#0a8a20"
RED = "#c8302f"

plt.rcParams.update({"font.family": "serif",
                     "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
                     "font.size": 11})


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("écrit :", path)


def box(ax, x, y, w, h, text, fc=BLUE_L, ec=BLUE, fs=10.5, bold=False, color=INK, ls="-"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.3, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color,
            fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, x0, y0, x1, y1, color=INK2, lw=1.4, style="-|>"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=14,
                                 color=color, lw=lw, shrinkA=0, shrinkB=0))


def pipeline(ax, y, title, steps, source, h=0.9, fc=BLUE_L, ec=BLUE):
    """Une ligne : titre à gauche, puis les étapes reliées par des flèches."""
    ax.text(0.0, y + h / 2, title, ha="left", va="center", fontsize=12, fontweight="bold", color=INK)
    ax.text(0.0, y + h / 2 - 0.42, source, ha="left", va="center", fontsize=9, color=INK2, style="italic")
    x, w, gap = 2.3, 2.15, 0.45
    for i, s in enumerate(steps):
        last = i == len(steps) - 1
        box(ax, x, y, w, h, s, fc="white" if i == 0 else (ORANGE_L if last else fc),
            ec=INK2 if i == 0 else (ORANGE if last else ec), fs=10)
        if not last:
            arrow(ax, x + w + 0.03, y + h / 2, x + w + gap - 0.03, y + h / 2)
        x += w + gap


def fig_ch2_cti():
    fig, ax = plt.subplots(figsize=(13.5, 5.2))
    ax.set_xlim(0, 15.4)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    pipeline(ax, 4.3, "CTINexus", ["Rapport CTI", "Extraction de triplets\n(LLM + exemples\noptimisés)",
                                     "Alignement\nhiérarchique\ndes entités", "Prédiction de\nrelations à longue\ndistance",
                                     "Graphe de\nconnaissances CTI"], "d'après Cheng et al. [7]")
    pipeline(ax, 2.4, "LADDER", ["Rapport CTI", "Entités et phrases\nd'attaque\n(modèles BERT)",
                                   "Classement vers\nMITRE ATT&CK", "Organisation\npar phases\nd'attaque",
                                   "Graphe des schémas\nd'attaque"], "d'après Alam et al. [2]")
    pipeline(ax, 0.5, "FALCON", ["Contenu CTI", "Recherche de\nrègles existantes",
                                   "Génération de règles\nSnort et YARA\n(LLM)", "Validation :\ncontrôles automatiques\n+ auto-réflexion",
                                   "Règles IDS\ndéployables"], "d'après Mitra et al. [17]")
    save(fig, "fig2_1_approches_cti.png")


def fig_ch2_etapes():
    fig, ax = plt.subplots(figsize=(13.5, 5.2))
    ax.set_xlim(0, 15.4)
    ax.set_ylim(0, 5.6)
    ax.axis("off")
    pipeline(ax, 4.3, "TechniqueRAG", ["Passage CTI", "Recherche de\ntechniques et\nd'exemples",
                                         "Réordonnancement\ndes candidats\n(LLM)", "Choix parmi\nles candidats",
                                         "Technique\nATT&CK"], "d'après Lekssays et al. [14]")
    pipeline(ax, 2.4, "ATAG", ["Articles et\nattaques réalisées", "Base LVD\nconstruite à la main\n(44 enregistrements)",
                                 "Rattachement\nà MITRE ATLAS", "Raisonnement\nlogique\n(MulVAL étendu)",
                                 "Graphe d'attaque\nde l'application"], "d'après Gandhi et al. [9]")
    # Self-Refine : boucle
    y, h = 0.5, 0.9
    ax.text(0.0, y + h / 2, "Self-Refine", ha="left", va="center", fontsize=12, fontweight="bold")
    ax.text(0.0, y + h / 2 - 0.42, "d'après Madaan et al. [16]", ha="left", va="center", fontsize=9,
            color=INK2, style="italic")
    xs = [2.3, 4.9, 7.5, 10.1]
    labels = ["Tâche", "Réponse initiale\n(LLM)", "Critique de la\nréponse\n(même LLM)", "Réponse révisée\n(même LLM)"]
    for i, (x, l) in enumerate(zip(xs, labels)):
        box(ax, x, y, 2.15, h, l, fc="white" if i == 0 else (ORANGE_L if i == 3 else BLUE_L),
            ec=INK2 if i == 0 else (ORANGE if i == 3 else BLUE), fs=10)
        if i < 3:
            arrow(ax, x + 2.18, y + h / 2, xs[i + 1] - 0.03, y + h / 2)
    ax.add_patch(FancyArrowPatch((11.2, y - 0.03), (8.6, y - 0.03), connectionstyle="arc3,rad=-0.35",
                                 arrowstyle="-|>", mutation_scale=14, color=ORANGE, lw=1.4))
    ax.text(9.9, -0.32, "itérations", ha="center", fontsize=9.5, color=ORANGE)
    save(fig, "fig2_2_approches_etapes.png")


def fig_ch1_fosse():
    fig, ax = plt.subplots(figsize=(12, 4.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4.8)
    ax.axis("off")
    box(ax, 0.1, 1.2, 2.8, 2.4, "Littérature\nscientifique\n\nattaques contre les LLM\ndéfenses proposées\net évaluées",
        fc=BLUE_L, ec=BLUE, fs=11)
    box(ax, 9.1, 1.2, 2.8, 2.4, "Analyste face à\nune nouvelle attaque\n\nbesoin d'une défense\nprécise, contextualisée\net traçable",
        fc=ORANGE_L, ec=ORANGE, fs=11)
    ax.text(6.0, 4.45, "De la publication à la protection : les difficultés à surmonter", ha="center", fontsize=13, fontweight="bold")
    obstacles = ["D1 — Extraire des informations fiables des articles",
                 "D2 — Classer correctement dans une taxonomie spécialisée",
                 "D3 — Retrouver des cas pertinents, pas seulement proches",
                 "D4 — Générer des recommandations adaptées et traçables"]
    for i, o in enumerate(obstacles):
        box(ax, 3.35, 3.35 - i * 0.68, 5.3, 0.52, o, fc=GREY_L, ec="#999999", fs=10)
    ax.add_patch(FancyBboxPatch((3.35, 0.12), 5.3, 0.55, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc="white", ec=RED, lw=1.3, ls="--"))
    ax.text(6.0, 0.4, "Transversal : propagation des erreurs d'une étape à l'autre", ha="center",
            va="center", fontsize=10, color=RED)
    arrow(ax, 2.95, 2.4, 3.3, 2.4, color=INK2)
    arrow(ax, 8.7, 2.4, 9.05, 2.4, color=INK2)
    save(fig, "fig1_1_publication_protection.png")


def fig_ch3_positionnement():
    steps = ["Extraire des\nconnaissances", "Classer dans\nune taxonomie", "Constituer une\nbase sur les LLM",
             "Produire une\ndéfense", "Vérifier hors\ndu modèle", "Mesurer la\npropagation"]
    # étapes couvertes (d'après le chapitre 2) : 1 = traitée, 0.5 = partiellement
    rows = [("CTINexus", {0: 1}), ("LADDER", {0: 1, 1: 0.5}), ("FALCON", {0: 1, 3: 1}),
            ("TechniqueRAG", {1: 0.5}), ("ATAG", {2: 0.5}), ("Self-Refine", {}),
            ("CARL", {0: 1, 1: 1, 2: 1, 3: 1, 4: 1, 5: 1})]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    n = len(steps)
    for j, s in enumerate(steps):
        ax.text(j + 0.5, len(rows) + 0.15, s, ha="center", va="bottom", fontsize=10)
    for i, (name, cov) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.text(-0.15, y + 0.5, name, ha="right", va="center", fontsize=11,
                fontweight="bold" if name == "CARL" else "normal")
        for j in range(n):
            v = cov.get(j, 0)
            fc = (BLUE_D if name == "CARL" else BLUE) if v == 1 else (BLUE_L if v == 0.5 else "white")
            ax.add_patch(plt.Rectangle((j + 0.06, y + 0.12), 0.88, 0.76, fc=fc, ec="#cccccc", lw=0.8))
        if name == "Self-Refine":
            ax.add_patch(plt.Rectangle((4 + 0.06, y + 0.12), 0.88, 0.76, fc="white", ec=ORANGE, lw=1.4, ls="--"))
            ax.text(4.5, y + 0.5, "par le même\nmodèle", ha="center", va="center", fontsize=8.5, color=ORANGE)
        if name == "FALCON":
            ax.add_patch(plt.Rectangle((4 + 0.06, y + 0.12), 0.88, 0.76, fc="white", ec=ORANGE, lw=1.4, ls="--"))
            ax.text(4.5, y + 0.5, "en partie par\nle modèle", ha="center", va="center", fontsize=8.5, color=ORANGE)
    ax.plot([-1.6, n], [1, 1], color=INK2, lw=0.8)
    ax.set_xlim(-1.7, n + 0.05)
    ax.set_ylim(-0.75, len(rows) + 1.0)
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0.2, -0.6), 0.35, 0.3, fc=BLUE, ec="#cccccc"))
    ax.text(0.65, -0.45, "traitée", va="center", fontsize=9.5)
    ax.add_patch(plt.Rectangle((1.6, -0.6), 0.35, 0.3, fc=BLUE_L, ec="#cccccc"))
    ax.text(2.05, -0.45, "partiellement (ATT&CK, ou base construite à la main)", va="center", fontsize=9.5)
    ax.add_patch(plt.Rectangle((5.0, -0.6), 0.35, 0.3, fc="white", ec=ORANGE, ls="--"))
    ax.text(5.45, -0.45, "vérification par le modèle", va="center", fontsize=9.5)
    save(fig, "fig3_1_positionnement.png")


def fig_exemple_base64():
    fig, ax = plt.subplots(figsize=(12, 5.4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.8)
    ax.axis("off")
    # construction hors ligne
    ax.text(0.1, 5.5, "Construction hors ligne", fontsize=11.5, fontweight="bold", color=BLUE_D)
    box(ax, 0.1, 4.1, 2.6, 1.1, "Article : injection\nde prompt indirecte\n(Greshake et al. [10])", fc="white", ec=INK2, fs=9.5)
    box(ax, 3.2, 4.1, 3.0, 1.1, "Cas extrait : un ver se propage\nentre applications LLM\nDéfense : revue régulière du code\net de la documentation", fs=9.2)
    box(ax, 6.7, 4.1, 2.5, 1.1, "Technique attribuée :\nAML.T0054 (jailbreak)\n(valide)", fs=9.5)
    box(ax, 9.6, 4.1, 2.3, 1.1, "Revue : technique\ncorrecte = AML.T0061\n(auto-réplication) : erreur", fc=ORANGE_L, ec=RED, fs=9.5, color=RED)
    arrow(ax, 2.75, 4.65, 3.15, 4.65)
    arrow(ax, 6.25, 4.65, 6.65, 4.65)
    arrow(ax, 9.25, 4.65, 9.55, 4.65, color=RED)
    # en ligne
    ax.text(0.1, 3.2, "Recommandation en ligne", fontsize=11.5, fontweight="bold", color=BLUE_D)
    box(ax, 0.1, 1.5, 2.6, 1.3, "Nouvelle attaque : une\nrequête nuisible encodée\nen Base64 contourne le\nfiltre (AML.T0054)", fc="white", ec=INK2, fs=9.3)
    box(ax, 3.2, 1.5, 2.4, 1.3, "Recherche filtrée\npar technique\nAML.T0054 :\nle cas du ver est retrouvé", fs=9.3)
    box(ax, 6.1, 1.5, 2.6, 1.3, "Recommandation :\n« revue régulière du code\net de la documentation »\n(copiée du cas)", fs=9.3)
    box(ax, 9.2, 1.5, 2.7, 1.3, "Vérification lexicale :\ntraçable (support 1,00)\n\nmais inadaptée à l’attaque", fc=ORANGE_L, ec=RED, fs=9.3, color=RED)
    arrow(ax, 2.75, 2.15, 3.15, 2.15)
    arrow(ax, 5.65, 2.15, 6.05, 2.15)
    arrow(ax, 8.75, 2.15, 9.15, 2.15)
    ax.add_patch(FancyArrowPatch((7.95, 4.05), (4.4, 2.85), connectionstyle="arc3,rad=0.2", arrowstyle="-|>",
                                 mutation_scale=14, color=RED, lw=1.4, ls="--"))
    ax.text(6.6, 3.35, "le cas mal classé est\nproposé pour un jailbreak", fontsize=9.5, color=RED, ha="center")
    ax.text(6.0, 0.6, "Chaque contrôle est satisfait (identifiant valide, cas retrouvé, recommandation traçable), "
            "mais l'erreur de classification\nse transmet jusqu'à la recommandation finale.",
            ha="center", fontsize=10, color=INK2, style="italic")
    save(fig, "fig5_5_exemple_base64.png")


SHORT = {"AML.T0051": "T0051\ninjection\ndirecte",
         "AML.T0051.001": "T0051.001\ninjection\nindirecte",
         "AML.T0051.002": "T0051.002\ninjection\ndéclenchée",
         "AML.T0054": "T0054\njailbreak",
         "AML.T0093": "T0093\ninfiltration\npublique",
         "AML.T0020": "T0020\nempoison-\nnement"}


def fig_confusion(csv_path):
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8-sig"), delimiter=";"))
    val = [r for r in rows if r["garder"] == "o" and r["categorie"] != "non validée"]
    truth = lambda r: r["categorie"] if r["categorie_ok"] == "o" else r["bonne_categorie"]
    cats = list(SHORT) + ["Autres"]
    norm = lambda c: c if c in SHORT else "Autres"
    m = collections.Counter((norm(r["categorie"]), norm(truth(r))) for r in val)
    n = len(cats)
    assert len(val) == 99 and sum(r["categorie_ok"] == "o" for r in val) == 47
    fig, ax = plt.subplots(figsize=(8.4, 7))
    vmax = max(m.values())
    for i, p in enumerate(cats):
        for j, t in enumerate(cats):
            v = m.get((p, t), 0)
            a = v / vmax
            fc = (1 - a * (1 - 0x17 / 255), 1 - a * (1 - 0x57 / 255), 1 - a * (1 - 0xac / 255)) if v else "white"
            ax.add_patch(plt.Rectangle((j, n - 1 - i), 1, 1, fc=fc, ec="#dddddd", lw=0.8))
            if v:
                ax.text(j + 0.5, n - 1 - i + 0.5, str(v), ha="center", va="center", fontsize=11,
                        color="white" if a > 0.45 else INK, fontweight="bold" if i == j else "normal")
        ax.add_patch(plt.Rectangle((i, n - 1 - i), 1, 1, fill=False, ec=ORANGE, lw=2))
    labels = [SHORT.get(c, "Autres") for c in cats]
    ax.set_xticks([k + 0.5 for k in range(n)])
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_yticks([n - 1 - k + 0.5 for k in range(n)])
    ax.set_yticklabels([l.replace("-\n", "").replace("\n", " ") for l in labels], fontsize=9)
    ax.set_xlim(0, n)
    ax.set_ylim(0, n)
    ax.set_xlabel("Technique correcte (revue manuelle)")
    ax.set_ylabel("Technique attribuée par CARL")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    save(fig, "fig5_2_matrice_confusion.png")



def fig_ch4_pipeline():
    """Figure 4.1 — De chaque limite de l'état de l'art à l'étape de CARL qui y répond."""
    fig, ax = plt.subplots(figsize=(13.5, 6.6))
    ax.set_xlim(0, 16.0)
    ax.set_ylim(-0.2, 7.4)
    ax.axis("off")
    cols = [
        ("Source CTI", "OS1", "Extraction", ["Articles PDF", "Entités\n(GLiNER)", "Attaque + défense\n(Mistral-7B)"]),
        ("ATT&CK limité", "OS2", "Ancrage", ["Technique ATLAS validée\nou abstention", "« null » si\naucune défense", "Base de 119 cas"]),
        ("Granularité", "OS3", "Chaîne mécanistique", ["Nouvelle attaque", "Vecteur d'entrée\n→ contournement\n→ impact"]),
        ("Aucune défense", "OS4", "Cas similaires", ["Recherche\nk = 3 · θ = 0,6", "Mesure adaptée\nau maillon cassé"]),
        ("Auto-validation", "OS5", "Vérification", ["Règle déterministe\nhors du LLM", "Mesure + cas cité\n(sinon : révision)"]),
    ]
    notes = {2: "description structurée,\npas d'inférence causale", 3: "aucun cas ≥ θ :\nabstention",
             4: "rejet après N = 1 révision :\nmesure écartée"}
    w, gap, x0 = 2.75, 0.4, 0.3
    for k, (lim, os_, step, items) in enumerate(cols):
        x = x0 + k * (w + gap)
        box(ax, x, 6.6, w, 0.6, "Limite : " + lim, fc=ORANGE_L, ec=ORANGE, fs=10)
        arrow(ax, x + w / 2, 6.55, x + w / 2, 6.15, color=INK2)
        ax.text(x + w / 2 + 0.12, 6.33, os_, fontsize=10, fontweight="bold", color=BLUE_D, va="center")
        ax.add_patch(FancyBboxPatch((x, 1.25), w, 4.85, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc="white", ec=BLUE, lw=1.3))
        ax.text(x + w / 2, 5.75, step, ha="center", va="center", fontsize=12, fontweight="bold", color=BLUE_D)
        n = len(items)
        hb = 0.95 if n == 3 else 1.25
        ys = [5.1 - (i + 1) * (hb + 0.35) + 0.35 for i in range(n)]
        for i, (it, y) in enumerate(zip(items, ys)):
            last = i == n - 1
            box(ax, x + 0.2, y, w - 0.4, hb, it, fc=ORANGE_L if last else BLUE_L,
                ec=ORANGE if last else BLUE, fs=10, bold=last)
            if not last:
                arrow(ax, x + w / 2, y - 0.02, x + w / 2, ys[i + 1] + hb + 0.02)
        if k in notes:
            box(ax, x + 0.2, 1.45, w - 0.4, 0.62, notes[k], fc="white", ec="#999999", fs=9, color=INK2, ls="--")
        if k < len(cols) - 1:
            arrow(ax, x + w + 0.03, 3.7, x + w + gap - 0.03, 3.7, color=INK2)
    xa, xb = x0, x0 + 2 * w + gap
    box(ax, xa, 0.3, xb - xa, 0.6, "Hors ligne : construire la base", fc=BLUE_L, ec=BLUE, fs=11, bold=True, color=BLUE_D)
    xc = x0 + 2 * (w + gap)
    box(ax, xc, 0.3, x0 + 5 * w + 4 * gap - xc, 0.6, "En ligne : répondre à une nouvelle attaque",
        fc=ORANGE_L, ec=ORANGE, fs=11, bold=True, color=INK)
    save(fig, "fig4_1_pipeline.png")


def fig_ch4_architecture():
    """Figure 4.2 — Architecture de CARL : construction hors ligne, recommandation en ligne, services partagés."""
    fig, ax = plt.subplots(figsize=(13, 6.8))
    ax.set_xlim(0, 15.5)
    ax.set_ylim(-0.45, 8.0)
    ax.axis("off")
    # bloc hors ligne
    ax.add_patch(FancyBboxPatch((0.1, 4.6), 10.6, 3.1, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc="#f5f9fe", ec=BLUE, lw=1.2))
    ax.text(0.35, 7.35, "1 · Hors ligne : construction de la base (OS1, OS2)", fontsize=11.5, fontweight="bold", color=BLUE_D)
    xs = [0.4, 3.0, 5.6, 8.2]
    labels = ["Sources\n14 articles PDF", "Couche 1 : entités\nGLiNER (OS1)", "Couche 2 : structuration\ndes cas, Mistral-7B (OS1)",
              "Validation ATLAS,\n« null » et base (OS2)"]
    for i, (x, l) in enumerate(zip(xs, labels)):
        box(ax, x, 5.3, 2.2, 1.3, l, fc="white" if i == 0 else BLUE_L, ec=INK2 if i == 0 else BLUE, fs=10)
        if i < 3:
            arrow(ax, x + 2.23, 5.95, xs[i + 1] - 0.03, 5.95)
    # bloc en ligne
    ax.add_patch(FancyBboxPatch((0.1, -0.3), 10.6, 4.5, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc="#fffaf7", ec=ORANGE, lw=1.2))
    ax.text(0.35, 3.85, "2 · En ligne : recommandation (OS3 à OS5)", fontsize=11.5, fontweight="bold", color=INK)
    top = [(0.4, "Nouvelle attaque\ndescription en texte"), (3.0, "Chaîne mécanistique\n3 maillons (OS3)"),
           (5.6, "Recherche\nk = 3 · θ = 0,6 (OS4)")]
    for i, (x, l) in enumerate(top):
        box(ax, x, 2.35, 2.2, 1.2, l, fc="white" if i == 0 else BLUE_L, ec=INK2 if i == 0 else BLUE, fs=10)
        if i < 2:
            arrow(ax, x + 2.23, 2.95, top[i + 1][0] - 0.03, 2.95)
    box(ax, 5.6, 0.6, 2.2, 1.2, "Proposer\nMistral-7B (OS4)", fs=10)
    box(ax, 3.0, 0.6, 2.2, 1.2, "Vérifier\nrègle hors du LLM\n(OS5)", fs=10)
    box(ax, 0.4, 0.6, 2.2, 1.2, "Réponse tracée :\nmesure, cas cité,\ntechnique, article,\nverdict ; ou abstention", fc=ORANGE_L, ec=ORANGE, fs=9, bold=True)
    arrow(ax, 6.7, 2.32, 6.7, 1.83)
    arrow(ax, 5.57, 1.35, 5.23, 1.35)
    arrow(ax, 2.97, 1.2, 2.63, 1.2)
    ax.add_patch(FancyArrowPatch((4.1, 0.57), (6.7, 0.57), connectionstyle="arc3,rad=0.35", arrowstyle="-|>",
                                 mutation_scale=14, color=ORANGE, lw=1.4, ls="--"))
    ax.text(5.4, -0.05, "révision si rejet", ha="center", fontsize=9.5, color=ORANGE)
    # services partagés
    ax.add_patch(FancyBboxPatch((11.1, -0.3), 4.2, 8.0, boxstyle="round,pad=0.02,rounding_size=0.15",
                                fc=GREY_L, ec="#999999", lw=1.2))
    ax.text(11.35, 7.35, "Services partagés", fontsize=11.5, fontweight="bold", color=INK)
    serv = [(6.2, "MITRE ATLAS\ntaxonomie"), (4.9, "Cas extraits\nfichier JSONL"), (3.0, "Base de cas indexée\n119 cas + vecteurs"),
            (1.85, "Plongements\nnomic-embed-text"), (0.6, "LLM local\nOllama · Mistral-7B")]
    for y, l in serv:
        strong = l.startswith("Base")
        box(ax, 11.4, y, 3.6, 0.95, l, fc=BLUE if strong else "white", ec=BLUE if strong else "#999999",
            fs=10, bold=strong, color="white" if strong else INK)
    arrow(ax, 10.43, 6.3, 11.37, 6.6, color=INK2)
    arrow(ax, 10.43, 5.6, 11.37, 5.35, color=INK2)
    ax.text(10.9, 6.15, "écrit", fontsize=9, color=INK2, ha="center")
    ax.add_patch(FancyArrowPatch((15.05, 5.3), (15.05, 3.5), connectionstyle="arc3,rad=-0.3", arrowstyle="-|>",
                                 mutation_scale=14, color=BLUE, lw=1.3, ls="--"))
    ax.text(15.3, 4.4, "indexation", fontsize=9, color=BLUE, rotation=90, va="center")
    arrow(ax, 7.83, 3.3, 11.37, 3.75, color=BLUE)
    ax.text(9.6, 3.68, "recherche", fontsize=9, color=BLUE, ha="center")
    # composant non évalué et abstention
    box(ax, 8.2, 2.45, 2.3, 0.78, "Recherche secondaire\nd'articles (implémentée,\nnon évaluée)",
        fc="white", ec="#999999", fs=8.5, color=INK2, ls="--")
    arrow(ax, 7.83, 2.8, 8.17, 2.8, color="#999999")
    box(ax, 8.2, 1.5, 2.3, 0.72, "Abstention\naucun cas ≥ θ", fc="white", ec=INK2, fs=9, color=INK2)
    arrow(ax, 7.83, 2.45, 8.17, 1.95, color=INK2)
    ax.text(5.6, 4.85, "abstention si identifiant non confirmé", fontsize=9, color=INK2, style="italic")
    ax.text(8.25, 0.35, "Rejet après N = 1 révision :\nmesure écartée. Aucune mesure\nacceptée : requête non servie.",
            fontsize=8.5, color=INK2, style="italic", va="center")
    arrow(ax, 7.83, 1.2, 11.37, 1.05, color=INK2)
    ax.text(9.6, 1.25, "génère", fontsize=9, color=INK2, ha="center")
    save(fig, "fig4_2_architecture.png")

if __name__ == "__main__":
    fig_ch1_fosse()
    fig_ch2_cti()
    fig_ch2_etapes()
    # fig_ch3_positionnement()  (non retenue)
    fig_exemple_base64()
    fig_ch4_pipeline()
    fig_ch4_architecture()
    if len(sys.argv) > 1:
        fig_confusion(sys.argv[1])
