"""Figures du mémoire construites à partir des résultats rapportés (article ICAART).

Usage : python3.13 rapport/figures/make_figures.py
Toutes les valeurs proviennent des tableaux du chapitre 5 ; aucune n'est estimée.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))

INK = "#191919"
INK2 = "#666666"
GRID = "#e6e6e6"
BLUE = "#257de0"     # ce qui est réellement obtenu
BLUE_D = "#1757ac"
GREY = "#b8b8b8"     # ce que le contrôle vérifie / référence
ORANGE = "#f47230"   # perte, erreur transmise

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
    "font.size": 11,
    "axes.edgecolor": INK2,
    "axes.labelcolor": INK,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("écrit :", path)


def bar(ax, x, h, color, label, w=0.34, hatch=None, edge=None, ls="-"):
    ax.bar(x, h, width=w, color=color, edgecolor=edge or "white", linewidth=1.2 if edge else 2,
           hatch=hatch, linestyle=ls, zorder=3)
    ax.text(x, h + 2.5, label, ha="center", va="bottom", fontsize=11, color=INK, fontweight="bold")


def figure_propagation():
    """Figure 5.1 — De la classification à la recommandation : l'erreur se transmet."""
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.6), sharey=True)
    fig.subplots_adjust(wspace=0.55)
    titles = ["1. Classer (RQ1)", "2. Chercher (RQ2) : Hit@1", "3. Vérifier (RQ3)"]
    for ax, t in zip(axes, titles):
        ax.set_ylim(0, 115)
        ax.set_xlim(-0.6, 1.75)
        ax.set_xticks([0, 1])
        ax.yaxis.grid(True, color=GRID, zorder=0)
        ax.set_title(t, fontsize=13, fontweight="bold", color=INK, pad=10)
    axes[0].set_ylabel("Pourcentage (%)")

    a = axes[0]
    bar(a, 0, 89.9, GREY, "89,9 %")
    bar(a, 1, 47.5, BLUE, "47,5 %")
    a.set_xticklabels(["Identifiants\nvalides", "Identifiants\ncorrects"])

    a = axes[1]
    bar(a, 0, 100, GREY, "100 %")
    bar(a, 1, 57.1, BLUE, "57,1 %")
    a.set_xticklabels(["Base de\nréférence", "Base\nautomatique"])
    a.plot([0.17, 1.3], [100, 100], color=ORANGE, lw=1, ls=":", zorder=2)
    a.annotate("", xy=(1.3, 58), xytext=(1.3, 99),
               arrowprops=dict(arrowstyle="->", color=ORANGE, lw=1.8))
    a.text(1.36, 80, "−43\npoints", color=ORANGE, fontsize=11, fontweight="bold", va="center")

    a = axes[2]
    bar(a, 0, 100, GREY, "100 %")
    a.bar(1, 100, width=0.34, color="white", edgecolor=BLUE_D, linewidth=1.4, linestyle="--", zorder=3)
    a.text(1, 50, "non\ngarantie", ha="center", va="center", fontsize=11, color=BLUE_D, fontweight="bold",
           bbox=dict(facecolor="white", edgecolor="none", pad=2), zorder=4)
    a.set_xticklabels(["Ancrage\n(défense citée)", "Défense adaptée\nà l'attaque"])

    for i in range(2):
        arr = FancyArrowPatch((0.0, 0.5), (1.0, 0.5), transform=fig.transFigure,
                              arrowstyle="-|>", mutation_scale=18, color=ORANGE, lw=2)
        x0 = axes[i].get_position().x1 + 0.012
        x1 = axes[i + 1].get_position().x0 - 0.045
        arr = FancyArrowPatch((x0, 0.55), (x1, 0.55), transform=fig.transFigure,
                              arrowstyle="-|>", mutation_scale=18, color=ORANGE, lw=2)
        fig.patches.append(arr)
        fig.text((x0 + x1) / 2, 0.60, "erreur\ntransmise", ha="center", va="bottom",
                 fontsize=10, color=ORANGE)

    fig.text(0.5, -0.06,
             "Gris : ce que le contrôle vérifie (ou la référence sans erreur de classification). "
             "Bleu : ce qui est réellement obtenu.",
             ha="center", fontsize=10, color=INK2)
    save(fig, "fig5_6_propagation.png")


def figure_recuperation():
    """Figure 4.3 — Hit@1 : configurations (A vs D) et expérience contrôlée A/B/C/D (filtre)."""
    labels = ["Similarité seule\n(α = 0)", "Bonus de\ntechnique\n(α = 0,05)", "Filtre par\ntechnique\n(retenu)"]
    auto = [0.571, 0.571, 0.571]
    ref = [0.571, 0.786, 1.000]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw={"width_ratios": [1.1, 1]})
    fig.subplots_adjust(wspace=0.28)
    x = range(3)
    w = 0.34
    for i in x:
        ax.bar(i - w / 2 - 0.01, auto[i], w, color=BLUE, edgecolor="white", linewidth=2, zorder=3)
        ax.bar(i + w / 2 + 0.01, ref[i], w, color=GREY, edgecolor="white", linewidth=2, zorder=3)
        ax.text(i - w / 2 - 0.01, auto[i] + 0.02, f"{auto[i]:.3f}".replace(".", ","), ha="center", fontsize=9.5)
        ax.text(i + w / 2 + 0.01, ref[i] + 0.02, f"{ref[i]:.3f}".replace(".", ","), ha="center", fontsize=9.5)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=9.5)
    ax.set_ylim(0, 1.25)
    ax.set_ylabel("Hit@1")
    ax.set_title("(a) Selon la configuration", fontsize=11)
    ax.yaxis.grid(True, color=GRID, zorder=0)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color=GREY)],
              labels=["A — base automatique (119 cas)", "D — base de référence (108 cas)"],
              frameon=False, loc="upper left", fontsize=9.5)
    bases = ["A\nautomatique", "B\nidentifiants\ncorrigés", "C\ncas non exploitables\nretirés", "D\nles deux\ncorrections"]
    vals = [0.571, 0.929, 0.571, 1.000]
    cols = [BLUE, BLUE_D, BLUE, GREY]
    bx.bar(range(4), vals, 0.55, color=cols, edgecolor="white", linewidth=2, zorder=3)
    for i, v in enumerate(vals):
        bx.text(i, v + 0.02, f"{v:.3f}".replace(".", ","), ha="center", fontsize=9.5)
    bx.set_xticks(range(4))
    bx.set_xticklabels(bases, fontsize=9.5)
    bx.set_ylim(0, 1.25)
    bx.set_title("(b) Expérience contrôlée (filtre par technique)", fontsize=11)
    bx.yaxis.grid(True, color=GRID, zorder=0)
    save(fig, "fig5_3_recuperation.png")


def figure_rq3():
    """Figure 5.4 — Ancrage et requêtes servies selon la configuration (13 requêtes couvertes)."""
    configs = ["LLM seul", "Récupération\nsans vérification", "Vérification\nlexicale", "Règle\nmécanistique\n(a priori)",
               "Règle\nmécanistique\navec étiquettes", "LLM juge", "Self-Refine", "CARL\n(seuils calibrés)"]
    ancrage = [0.00, 0.42, 1.00, 1.00, 1.00, 1.00, 0.13, 1.00]
    servies = [13, 13, 9, 6, 3, 12, 13, 7]
    fig, axes = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True)
    fig.subplots_adjust(hspace=0.25)
    x = range(len(configs))
    cols = [BLUE_D if c.startswith("CARL") else BLUE for c in configs]
    a = axes[0]
    a.bar(x, ancrage, 0.6, color=cols, edgecolor="white", linewidth=2, zorder=3)
    for i, v in enumerate(ancrage):
        a.text(i, v + 0.03, f"{v:.2f}".replace(".", ","), ha="center", fontsize=10)
    a.set_ylim(0, 1.18)
    a.set_ylabel("Ancrage")
    a.yaxis.grid(True, color=GRID, zorder=0)
    b = axes[1]
    b.bar(x, servies, 0.6, color=cols, edgecolor="white", linewidth=2, zorder=3)
    for i, v in enumerate(servies):
        b.text(i, v + 0.3, str(v), ha="center", fontsize=10)
    b.set_ylim(0, 15)
    b.set_yticks([0, 3, 6, 9, 12])
    b.set_ylabel("Requêtes servies\n(sur 13)")
    b.yaxis.grid(True, color=GRID, zorder=0)
    b.set_xticks(list(x))
    b.set_xticklabels(configs, fontsize=9.5)
    save(fig, "fig5_4_rq3_configurations.png")


def figure_extracteurs():
    """Figure 5.2 — Précision, rappel, F1 des extracteurs de la couche 1."""
    methods = ["GLiNER", "Mistral\n(naïve)", "Mistral\n(travaillée)", "Mistral\n(personnalisée)", "Mistral\n(thématique)"]
    p = [0.296, 0.104, 0.115, 0.212, 0.121]
    r = [0.289, 0.667, 0.244, 0.156, 0.467]
    f = [0.292, 0.180, 0.156, 0.180, 0.192]
    fig, ax = plt.subplots(figsize=(9, 4))
    w = 0.25
    series = [(p, "Précision", GREY), (r, "Rappel", "#84b9f3"), (f, "F1", BLUE_D)]
    for k, (vals, name, col) in enumerate(series):
        for i, v in enumerate(vals):
            ax.bar(i + (k - 1) * (w + 0.02), v, w, color=col, edgecolor="white", linewidth=1.5, zorder=3,
                   label=name if i == 0 else None)
    for i, v in enumerate(f):
        ax.text(i + (w + 0.02), v + 0.015, f"{v:.3f}".replace(".", ","), ha="center", fontsize=9)
    ax.set_xticks(range(5))
    ax.set_xticklabels(methods)
    ax.set_ylim(0, 0.75)
    ax.yaxis.grid(True, color=GRID, zorder=0)
    ax.legend(frameon=False, ncol=3, loc="upper right", fontsize=10)
    save(fig, "fig5_1_extracteurs.png")


if __name__ == "__main__":
    figure_propagation()
    figure_extracteurs()
    figure_recuperation()
    figure_rq3()
