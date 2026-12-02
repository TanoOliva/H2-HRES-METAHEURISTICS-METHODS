"""Figuras de la presentacion de defensa, generadas desde notebooks/results/*.csv.

Las figuras de la tesis salen del cuaderno; estas se dibujan aparte porque la lamina
necesita otro recorte: ocho instancias a la vez, el hibrido PSO+GA frente a sus padres
y a la linea base (o frente a los siete, en la distribucion de la brecha), y texto que
se lea proyectado. Dos figuras no son datos sino el modelo de la tesis en mathtext; otras tres
(``pres_calculo_*``) son las formulas de P1, P2 y P3 con los numeros de un caso sustituidos, que
``calculos_respaldo`` recalcula con ``analisis_estadistico`` y compara con los CSV antes de dibujar. Cada figura se guarda al tamano en
pulgadas con que entra en la lamina (``TAMANOS``), de modo que los 11 pt del grafico
son 11 pt en la diapositiva.

Ningun veredicto va escrito en las figuras: solo datos, ejes y leyendas. Los conteos
(replicas, solicitudes, instancias) se leen de los CSV.

Uso:
    python scripts/figuras_presentacion.py [--resultados notebooks/results] [--salida presentacion/figuras]
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, PathPatch
from matplotlib.path import Path as MplPath
from matplotlib.textpath import text_to_path
from matplotlib.ticker import MaxNLocator
from matplotlib.transforms import Affine2D
from scipy import stats

import analisis_estadistico as ae   # la misma implementación que usa el notebook

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "notebooks" / "results"

ORDER = ("gwo", "pso", "ga", "sho", "woa", "pso_ga", "random")
LABELS = {"gwo": "GWO", "pso": "PSO", "ga": "GA", "sho": "SHO", "woa": "WOA",
          "pso_ga": "PSO+GA", "random": "RANDOM"}
COLORS = {"gwo": "#2a78d6", "pso": "#eb6834", "ga": "#1baf7a", "sho": "#eda100", "woa": "#e87ba4",
          "pso_ga": "#a8431a", "random": "#898781"}
CONTROL, BASELINE = "pso_ga", "random"
# Protagonista de la defensa y sus contrastes confirmatorios: los dos padres y la linea base.
FOCO = ("pso_ga", "pso", "ga", "random")
# Grosor de las curvas de convergencia: finas, para que PSO no quede tapado por PSO+GA.
GROSOR = {"pso_ga": 1.5, "pso": 1.1, "ga": 1.1, "random": 1.0}
TINTA, GRIS = "#33333d", "#555555"

# Tamano (ancho, alto) en pulgadas de cada figura dentro de la lamina de 10 x 5,625.
TAMANOS = {
    "pres_convergencia.png": (9.0, 3.1),
    "pres_brecha_siete.png": (9.0, 2.75),
    "pres_modelo.png": (9.0, 2.5),
    "pres_ecuaciones.png": (9.0, 3.6),
    "pres_a12_foco.png": (9.0, 2.6),
    "pres_a12_control_resto.png": (9.0, 2.6),
    "pres_a12_linea_base.png": (9.0, 2.6),
    "pres_diferencia_critica.png": (9.0, 2.3),
    "pres_duplicados.png": (5.3, 3.3),
    # Respaldo de cálculo: fórmulas con los números del caso sustituidos (P1, P2 y P3).
    "pres_calculo_p1.png": (5.0, 3.45),
    "pres_calculo_p2.png": (9.0, 1.45),
    "pres_calculo_p3.png": (4.45, 3.5),
}

plt.rcParams.update({
    "figure.dpi": 100, "savefig.dpi": 250, "font.size": 11, "font.family": "DejaVu Sans",
    "axes.titlesize": 11.5, "axes.labelsize": 11, "xtick.labelsize": 11, "ytick.labelsize": 11,
    "legend.fontsize": 11, "axes.grid": True, "grid.alpha": 0.25,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": GRIS, "axes.labelcolor": TINTA, "xtick.color": TINTA, "ytick.color": TINTA,
    "text.color": TINTA,
})


def coma(x, d=2) -> str:
    return f"{float(x):.{d}f}".replace(".", ",").replace("-", "−")


def truthy(v) -> bool:
    return str(v).strip().lower() in ("true", "1", "1.0")


def guardar(fig, salida: Path, nombre: str) -> None:
    fig.set_size_inches(*TAMANOS[nombre])
    fig.savefig(salida / nombre)
    plt.close(fig)


def con_brecha(tabla: pd.DataFrame, brute: pd.DataFrame, columna: str) -> pd.DataFrame:
    """Anade ``gap``: brecha relativa al optimo exacto de la instancia, en porcentaje."""
    optimo = brute.set_index("instance")["optimum_lcoe_cny_per_kwh"]
    tabla = tabla.copy()
    tabla["gap"] = (tabla[columna] / tabla["instance"].map(optimo) - 1.0) * 100.0
    return tabla


# --------------------------------------------------------------------------- explorar
def fig_convergencia(history: pd.DataFrame, brute: pd.DataFrame, instances: list[str], salida: Path) -> None:
    """Mediana e IQR de la brecha al optimo frente a las solicitudes, un panel por instancia."""
    nombre = "pres_convergencia.png"
    h = con_brecha(history[history["algorithm"].isin(FOCO)], brute, "best_score")
    h["gap"] = h["gap"].fillna(np.inf)            # sin diseno factible todavia
    presupuesto = int(h["n_evaluations"].max())
    ncols = 4
    nrows = int(np.ceil(len(instances) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=TAMANOS[nombre], sharex=True, sharey=True, squeeze=False)
    resumen, techo, piso = {}, [], [0.0]
    for inst in instances:
        for a in FOCO:
            g = h[(h["instance"] == inst) & (h["algorithm"] == a)]
            if g.empty:
                continue
            res = g.groupby("n_evaluations")["gap"].quantile([0.25, 0.5, 0.75]).unstack()
            resumen[(inst, a)] = res
            # Techo del eje: la mediana al 25 % del presupuesto. Deja ver la caída inicial y da
            # altura al tramo final, donde se separan (o no) las curvas.
            temprano = res.loc[res.index >= 0.25 * presupuesto, 0.5]
            if len(temprano) and np.isfinite(temprano.iloc[0]):
                techo.append(float(temprano.iloc[0]))
            if np.isfinite(res[0.25].iloc[-1]):
                piso.append(float(res[0.25].iloc[-1]))
    ymax = (max(techo) if techo else 5.0) * 1.12
    ymin = min(piso) - 0.04 * ymax
    for ax, inst in zip(axes.ravel(), instances):
        for a in FOCO:
            res = resumen.get((inst, a))
            if res is None:
                continue
            recorte = res.clip(upper=ymax * 3)
            ax.fill_between(res.index, recorte[0.25], recorte[0.75], color=COLORS[a], alpha=0.07, linewidth=0)
            ax.plot(res.index, recorte[0.5], color=COLORS[a], lw=GROSOR[a],
                    dashes=(3, 1.5) if a == BASELINE else (None, None), zorder=3 if a == CONTROL else 2)
        ax.axhline(0.0, color="#111111", lw=0.9, linestyle=":")
        ax.text(0.96, 0.9, inst, transform=ax.transAxes, ha="right", va="top", fontsize=11.5, fontweight="bold")
        ax.set_ylim(ymin, ymax)
        ax.set_xlim(0, presupuesto)
        ax.set_xticks([0, presupuesto // 2, presupuesto])
        for etiqueta, alineacion in zip(ax.get_xticklabels(), ("left", "center", "right")):
            etiqueta.set_horizontalalignment(alineacion)   # evita que 600 y 0 se pisen entre paneles
        ax.yaxis.set_major_locator(MaxNLocator(4))
    for ax in axes.ravel()[len(instances):]:
        ax.axis("off")
    handles = [Line2D([], [], color=COLORS[a], lw=GROSOR[a] + 0.6,
                      dashes=(3, 1.5) if a == BASELINE else (None, None), label=LABELS[a]) for a in FOCO]
    handles.append(Line2D([], [], color="#111111", lw=0.9, linestyle=":", label="óptimo exacto"))
    fig.legend(handles=handles, loc="upper center", ncol=len(handles), frameon=False,
               bbox_to_anchor=(0.5, 1.0), columnspacing=1.6, handlelength=1.8)
    fig.supxlabel("Solicitudes de evaluación acumuladas", fontsize=11, y=0.005)
    fig.supylabel("Brecha al óptimo [%]", fontsize=11, x=0.004)
    fig.subplots_adjust(left=0.075, right=0.99, top=0.885, bottom=0.185, wspace=0.08, hspace=0.16)
    guardar(fig, salida, nombre)


def fig_brecha(runs: pd.DataFrame, brute: pd.DataFrame, instances: list[str], salida: Path,
               algs=FOCO, nombre: str = "pres_brecha_siete.png") -> None:
    """Distribucion de la brecha final al optimo: una caja por algoritmo e instancia, con las corridas encima.

    ``algs`` fija que algoritmos entran y en que orden (de izquierda a derecha dentro de cada instancia).
    """
    algs = [a for a in algs if a in set(runs["algorithm"])]
    r = con_brecha(runs[runs["algorithm"].isin(algs)], brute, "score")
    r = r[np.isfinite(r["gap"])]
    fig, ax = plt.subplots(figsize=TAMANOS[nombre])
    ancho = 0.76 / len(algs)
    despl = (np.arange(len(algs)) - (len(algs) - 1) / 2) * ancho
    techo = float(r["gap"].quantile(0.97)) * 1.1 if len(r) else 5.0
    rng = np.random.default_rng(7)
    recortadas = 0
    punto = 7 if len(algs) <= 4 else 3.5
    for k, a in enumerate(algs):
        datos, pos = [], []
        for i, inst in enumerate(instances):
            v = r.loc[(r["instance"] == inst) & (r["algorithm"] == a), "gap"].to_numpy()
            if len(v) == 0:
                continue
            datos.append(v)
            pos.append(i + despl[k])
            recortadas += int((v > techo).sum())
            if len(algs) <= 4:          # con siete cajas por instancia, los puntos tapan las cajas
                ax.scatter(i + despl[k] + rng.uniform(-ancho * 0.28, ancho * 0.28, len(v)), np.minimum(v, techo),
                           s=punto, color=COLORS[a], alpha=0.45, linewidths=0, zorder=3)
        if not datos:
            continue
        fino = len(algs) > 4
        caja = ax.boxplot(datos, positions=pos, widths=ancho * 0.86, patch_artist=True, showfliers=False,
                          medianprops={"color": "#111111", "lw": 1.2 if fino else 1.5},
                          whiskerprops={"color": GRIS, "lw": 0.7 if fino else 0.9},
                          capprops={"color": GRIS, "lw": 0.7 if fino else 0.9}, manage_ticks=False)
        for parche in caja["boxes"]:
            parche.set_facecolor(COLORS[a])
            parche.set_alpha(0.85 if a == CONTROL else 0.6)
            parche.set_edgecolor(GRIS)
            parche.set_linewidth(0.6 if fino else 0.8)
    ax.axhline(0.0, color="#111111", lw=0.9, linestyle=":")
    for i in range(1, len(instances)):
        ax.axvline(i - 0.5, color="#dddddd", lw=0.8, zorder=0)
    ax.set_xticks(range(len(instances)), instances)
    ax.set_xlim(-0.5, len(instances) - 0.5)
    piso = min(0.0, float(r["gap"].min()) if len(r) else 0.0)
    ax.set_ylim(piso - 0.04 * techo, techo)
    ax.grid(axis="x", visible=False)
    ax.set_ylabel("Brecha al óptimo [%]")
    if recortadas:
        ax.text(0.012, 0.975, "eje recortado: {} corridas quedan por encima".format(recortadas), transform=ax.transAxes,
                ha="left", va="top", fontsize=11, color=GRIS, style="italic",
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.8, "pad": 1.5})
    handles = [Patch(facecolor=COLORS[a], edgecolor=GRIS, alpha=0.85 if a == CONTROL else 0.55, label=LABELS[a])
               for a in algs]
    handles.append(Line2D([], [], color="#111111", lw=0.9, linestyle=":", label="óptimo exacto"))
    fig.legend(handles=handles, loc="upper center", ncol=len(handles), frameon=False,
               bbox_to_anchor=(0.5, 1.0), columnspacing=1.6 if len(algs) <= 4 else 1.0, handlelength=1.6)
    fig.subplots_adjust(left=0.075, right=0.99, top=0.87, bottom=0.11)
    guardar(fig, salida, nombre)


# --------------------------------------------------------------------------- modelo
# Ecuaciones de la tesis (latex/sections/descripcion_problema.tex y marco_teorico.tex), en mathtext:
# no dependen de una instalacion de LaTeX. Son texto fijo del modelo, no resultados.
# Las variables de decision x = (W, n_E, B^P, k) van en negrita y ``ecuacion`` las pinta en rojo:
# mathtext no admite colores, pero la negrita sale de otra fuente y eso permite separar sus trazos.
ROJO = "#e53a34"  # el mismo RED de construir_presentacion.py
VW, VN, VBP, VK, VX = (r"\boldsymbol{W}", r"\boldsymbol{n}_{\boldsymbol{E}}", r"\boldsymbol{B}^{\boldsymbol{P}}",
                       r"\boldsymbol{k}", r"\mathbf{x}")
MODELO = [
    ("Objetivo", rf"$\min_{{{VX}\in\mathcal{{X}}}}\ \mathrm{{LCOE}}({VX})=\dfrac{{C_{{ann}}({VX})}}{{1000\,E_{{use}}({VX})}},"
                 r"\qquad E_{use}=\sum_{t=1}^{8760}\left(P_{el,t}+P_{grid,t}\right)\Delta t$", ""),
    ("C1  balance horario", r"$P_{ren,t}+P_{desc,t}=P_{el,t}+P_{carga,t}+P_{grid,t}+P_{vert,t}\quad\forall t$", "despacho"),
    ("C2  capacidad", rf"${VW}+P=C_{{tot}},\qquad {VW}\geq 0,\quad P\geq 0$", "dominio"),
    ("C3  electrolizador", rf"$0<E=u\,{VN}\leq 0{{,}}5\,C_{{tot}}$", "dominio"),
    ("C4  operación", rf"$0\leq SOC_t\leq B^E={VBP}h_{{{VK}}},\ \ P_{{carga,t}},\,P_{{desc,t}}\leq {VBP},\ \ "
                      r"P_{el,t}\in\{0\}\cup[\rho_{min}E,\,E]\ \ \forall t$", "despacho"),
    ("C5  venta a red", rf"$\mathrm{{AGSR}}({VX})=E_{{grid}}\,/\,E_{{ren}}\leq \mathrm{{AGSR}}_{{max}}$", "al cerrar el año"),
]

ECUACIONES = [
    ("Dominio", rf"${VX}=({VW},\,{VN},\,{VBP},\,{VK})\in\mathcal{{X}}=[0,C_{{tot}}]\times\{{n_{{min}},\ldots,n_{{max}}\}}"
                r"\times\{0,\Delta_B,\ldots,B_{max}\}\times\{0,\ldots,K-1\}$"),
    ("Costo presente", r"$NPC=\sum_j\left(C^{cap}_j+C^{rep}_j+C^{om}_j-S_j\right),\qquad C^{rep}_j=\sum_{m\in\mathcal{R}_j}\dfrac{K_j\,c^{rep}_j}{(1+i)^m},\qquad C^{om}_j=\sum_{y=1}^{N}\dfrac{K_j\,c^{om}_j}{(1+i)^y}$"),
    ("Anualización", r"$CRF(i,N)=\dfrac{i(1+i)^N}{(1+i)^N-1},\qquad C_{ann}=CRF(i,N)\cdot NPC$"),
    ("Objetivo", r"$\mathrm{LCOE}=\dfrac{C_{ann}}{1000\,E_{use}},\qquad E_{use}=E_{el}+E_{grid}$"),
    ("Hidrógeno", r"$M_{H_2}=\dfrac{1000\,\eta_{rect}\,\eta_{el}\,E_{el}}{HHV_{H_2}},\qquad \mathrm{LCOH}_{tesis}=\dfrac{C_{ann}}{M_{H_2}}$"),
    ("Batería", r"$SOC_{t+1}=SOC_t+\eta_{carga}P_{carga,t}\Delta t-\dfrac{P_{desc,t}\Delta t}{\eta_{desc}},\qquad \eta_{carga}=\eta_{desc}=\sqrt{\eta_{rt}}\,\eta_{bid}$"),
    ("Despacho", r"$P_{grid,t}=P_{ren,t}+P_{desc,t}-P_{el,t}-P_{carga,t}\geq 0$" + "   (electrolizador → batería → red; sin compras)"),
    ("Venta a red", r"$\mathrm{AGSR}=\dfrac{E_{grid}}{E_{ren}}\leq\mathrm{AGSR}_{max},\qquad E_{grid}=\sum_{t}P_{grid,t}\,\Delta t$"),
]
AZUL = "#3c4975"


def ecuacion(fig, x: float, y: float, s: str, size: float, ha: str = "left", color: str = "black") -> float:
    """Dibuja ``s`` (mathtext) en coordenadas de figura, con las variables de decision en rojo.

    Los glifos en negrita (``\\boldsymbol``, ``\\mathbf``) son las variables de decision y van en
    ``ROJO``; el resto, incluidas las barras de fraccion, en ``color``. Alinea en ``x`` segun ``ha`` y
    centra en vertical en ``y``, como ``fig.text(..., va="center")``. Devuelve el ancho en pulgadas.
    """
    info, mapa, rects = text_to_path.get_glyphs_mathtext(FontProperties(family="DejaVu Sans", size=size), s)
    capas = {False: ([], []), True: ([], [])}
    for gid, ox, oy, esc in info:
        v, c = mapa[gid]
        capa = capas["-Bold" in gid]
        capa[0].append(np.asarray(v) * esc + [ox, oy])
        capa[1].append(np.asarray(c))
    for v, c in rects:
        capas[False][0].append(np.asarray(v))
        capas[False][1].append(np.asarray(c))
    if ("\\boldsymbol" in s or "\\mathbf" in s) and not capas[True][0]:
        raise ValueError(f"La ecuación marca variables de decisión, pero ninguna salió en rojo: {s}")
    paths = {rojo: MplPath(np.concatenate(v), np.concatenate(c)) for rojo, (v, c) in capas.items() if v}
    ext = MplPath.make_compound_path(*paths.values()).get_extents()
    ancho_pt = ext.x1 * size / text_to_path.FONT_SCALE
    ancho_fig, alto_fig = fig.get_size_inches()
    x_in = x * ancho_fig - {"left": 0.0, "right": ancho_pt / 72, "center": ancho_pt / 144}[ha]
    escala = size / text_to_path.FONT_SCALE / 72  # unidades de glifo -> pulgadas
    tr = (Affine2D().translate(0, -(ext.y0 + ext.y1) / 2).scale(escala).translate(x_in, y * alto_fig)
          + fig.dpi_scale_trans)
    for rojo, p in paths.items():
        fig.add_artist(PathPatch(p, transform=tr, facecolor=ROJO if rojo else color, edgecolor="none", lw=0))
    return ancho_pt / 72


def fig_modelo(salida: Path) -> None:
    """El problema en una vista: objetivo arriba, restricciones C1-C5 con quien las garantiza."""
    nombre = "pres_modelo.png"
    fig = plt.figure(figsize=TAMANOS[nombre])
    fig.text(0.0, 0.985, "Función objetivo", ha="left", va="top", fontsize=11, color=AZUL, fontweight="bold")
    ecuacion(fig, 1.0, 0.94, rf"en rojo, las decisiones:  ${VX}=({VW},\,{VN},\,{VBP},\,{VK})$", 10.5, ha="right",
             color=ROJO)
    ecuacion(fig, 0.0, 0.80, MODELO[0][1], 14.5)
    y0, paso = 0.555, 0.128
    fig.text(0.0, y0 + 0.095, "Restricciones", ha="left", va="center", fontsize=11, color=AZUL, fontweight="bold")
    fig.text(1.0, y0 + 0.095, "se garantiza por", ha="right", va="center", fontsize=10, color=GRIS, style="italic")
    for k, (etiqueta, formula, quien) in enumerate(MODELO[1:]):
        y = y0 - k * paso
        fig.text(0.0, y, etiqueta, ha="left", va="center", fontsize=11, fontweight="bold")
        ecuacion(fig, 0.2, y, formula, 12.5)
        fig.text(1.0, y, quien, ha="right", va="center", fontsize=10.5,
                 color="#a8431a" if quien.startswith("al") else GRIS, fontweight="bold" if quien.startswith("al") else "normal")
    guardar(fig, salida, nombre)


def fig_ecuaciones(salida: Path) -> None:
    """Respaldo: las ecuaciones del modelo de costos, hidrogeno, bateria y despacho."""
    nombre = "pres_ecuaciones.png"
    fig = plt.figure(figsize=TAMANOS[nombre])
    paso = 1.0 / len(ECUACIONES)
    for k, (etiqueta, formula) in enumerate(ECUACIONES):
        y = 1.0 - (k + 0.5) * paso
        fig.text(0.0, y, etiqueta, ha="left", va="center", fontsize=11, fontweight="bold", color=AZUL)
        ecuacion(fig, 0.185, y, formula, 12)
    guardar(fig, salida, nombre)


# --------------------------------------------------------------------------- P1
def fig_a12(tests: pd.DataFrame, pares: list[tuple[str, str]], instances: list[str], salida: Path,
            nombre: str, foco: str = "b") -> None:
    """A12 por instancia con IC al 95 %, un panel por par (a frente a b).

    Marcador lleno: significativo tras Holm. Banda gris: efecto despreciable (0,44 a 0,56).
    ``foco`` indica que algoritmo del par cambia entre paneles y da color y titulo al panel.
    """
    fig, axes = plt.subplots(1, len(pares), figsize=TAMANOS[nombre], sharex=True, sharey=True, squeeze=False)
    posiciones = np.arange(len(instances))[::-1]
    for ax, (a, b) in zip(axes.ravel(), pares):
        sub = tests[(tests["algoritmo_a"] == a) & (tests["algoritmo_b"] == b)].drop_duplicates("instance") \
            .set_index("instance").reindex(instances)
        color = COLORS[b if foco == "b" else a]
        ax.axvspan(0.44, 0.56, color="#e9e7e1", zorder=0)
        ax.axvline(0.5, color=GRIS, lw=1.0, linestyle="--", zorder=1)
        for y, (_, fila) in zip(posiciones, sub.iterrows()):
            if not np.isfinite(fila.get("a12", np.nan)):
                continue
            ax.plot([fila["a12_ci_low"], fila["a12_ci_high"]], [y, y], color=color, lw=1.8, zorder=2,
                    solid_capstyle="butt")
            ax.scatter([fila["a12"]], [y], s=62, zorder=3, edgecolor=color, linewidths=1.7, clip_on=False,
                       facecolor=color if truthy(fila["significativo"]) else "white")
        # Con mas de tres paneles el titulo completo no cabe: el rival comun pasa al pie de la figura.
        nombre_panel = "{} frente a {}".format(LABELS[a], LABELS[b]) if len(pares) <= 3 else LABELS[b if foco == "b" else a]
        ax.set_title(nombre_panel, fontsize=11.5, color=color, fontweight="bold", pad=5)
        ax.set_xlim(-0.03, 1.03)
        ax.set_xticks([0, 0.5, 1] if len(pares) > 3 else [0, 0.25, 0.5, 0.75, 1])
        ax.set_xticklabels(["0", "0,5", "1"] if len(pares) > 3 else ["0", "0,25", "0,5", "0,75", "1"])
        ax.set_yticks(posiciones, instances)
        ax.set_ylim(-0.7, len(instances) - 0.3)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
    if foco == "b":
        pie = r"$\hat{A}_{12}$ con IC bootstrap al 95 %" + "  ·  a la derecha de 0,5: {} obtiene menor LCOE".format(LABELS[pares[0][0]])
    else:
        pie = r"$\hat{A}_{12}$" + " frente a {}, IC al 95 %  ·  a la derecha de 0,5: la metaheurística obtiene menor LCOE".format(LABELS[pares[0][1]])
    fig.supxlabel(pie, fontsize=11, y=0.005)
    fig.subplots_adjust(left=0.05, right=0.99, top=0.89, bottom=0.225, wspace=0.07)
    guardar(fig, salida, nombre)


# --------------------------------------------------------------------------- P3
def grupos_cd(rangos: np.ndarray, cd: float) -> list[tuple[int, int]]:
    """Grupos maximales de algoritmos consecutivos cuyo rango medio difiere menos que la diferencia critica."""
    grupos, n = [], len(rangos)
    for inicio in range(n):
        fin = inicio
        while fin + 1 < n and rangos[fin + 1] - rangos[inicio] <= cd:
            fin += 1
        if fin > inicio and not any(s <= inicio and fin <= e for s, e in grupos):
            grupos.append((inicio, fin))
    return grupos


def fig_diferencia_critica(ranks: pd.DataFrame, friedman: pd.Series, salida: Path) -> None:
    """Diagrama de diferencia critica (Nemenyi) sobre los rangos medios por instancia."""
    nombre = "pres_diferencia_critica.png"
    ranks = ranks.sort_values("mean_rank").reset_index(drop=True)
    k = len(ranks)
    cd = float(friedman["critical_difference"])
    valores = ranks["mean_rank"].to_numpy()
    fig, ax = plt.subplots(figsize=TAMANOS[nombre])
    ax.hlines(0, 1, k, color="#222222", lw=1.3)
    for marca in range(1, k + 1):
        ax.vlines(marca, -0.07, 0.07, color="#222222", lw=1.3)
        ax.text(marca, 0.13, str(marca), ha="center", va="bottom", fontsize=11)
    ax.text(1, 0.43, "mejor", ha="center", va="bottom", fontsize=11, color=GRIS, style="italic")
    ax.text(k, 0.43, "peor", ha="center", va="bottom", fontsize=11, color=GRIS, style="italic")
    # Regla de la diferencia critica, centrada sobre el eje.
    x0 = (1 + k) / 2 - min(cd, k - 1) / 2
    ax.hlines(0.62, x0, x0 + min(cd, k - 1), color="#8a1c1c", lw=2.6)
    ax.vlines([x0, x0 + min(cd, k - 1)], 0.56, 0.68, color="#8a1c1c", lw=1.6)
    ax.text((1 + k) / 2, 0.72, "diferencia crítica (Nemenyi) = {}".format(coma(cd, 2)), ha="center", va="bottom",
            fontsize=11, color="#8a1c1c")
    mitad = int(np.ceil(k / 2))
    paso = 0.27
    for i, fila in ranks.iterrows():
        izquierda = i < mitad
        profundidad = (i if izquierda else k - 1 - i) + 1
        y = -0.42 - paso * profundidad
        x_texto = 0.55 if izquierda else k + 0.45
        color = COLORS.get(fila["algorithm"], "#444444")
        ax.plot([fila["mean_rank"], fila["mean_rank"], x_texto], [0, y, y], color=color, lw=1.5)
        ax.text(x_texto - 0.06 if izquierda else x_texto + 0.06, y,
                "{} ({})".format(LABELS.get(fila["algorithm"], fila["algorithm"]), coma(fila["mean_rank"], 2)),
                ha="right" if izquierda else "left", va="center", fontsize=11.5, color=color, fontweight="bold")
    for nivel, (inicio, fin) in enumerate(grupos_cd(valores, cd)):
        y = -0.15 - 0.1 * nivel
        ax.hlines(y, valores[inicio] - 0.04, valores[fin] + 0.04, color="#222222", lw=3.4)
    ax.set_xlim(1 - 2.3, k + 2.3)
    ax.set_ylim(-0.42 - paso * (mitad + 0.55), 1.02)
    ax.axis("off")
    fig.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0)
    guardar(fig, salida, nombre)


# --------------------------------------------------------------------------- lectura
def fig_duplicados(summary: pd.DataFrame, salida: Path) -> None:
    """Porcentaje de las solicitudes que repite un diseno ya evaluado: media y rango entre instancias."""
    nombre = "pres_duplicados.png"
    s = summary[summary["algorithm"].isin(ORDER)].copy()
    s["share"] = 100.0 * s["mean_duplicates"] / (s["mean_duplicates"] + s["mean_unique"])
    res = s.groupby("algorithm")["share"].agg(["mean", "min", "max"]).reindex([a for a in ORDER if a in set(s["algorithm"])])
    res = res.sort_values("mean")
    fig, ax = plt.subplots(figsize=TAMANOS[nombre])
    ys = np.arange(len(res))
    ax.barh(ys, res["mean"], color=[COLORS[a] for a in res.index], alpha=0.9, height=0.62)
    ax.errorbar(res["mean"], ys, xerr=[res["mean"] - res["min"], res["max"] - res["mean"]], fmt="none",
                ecolor="#333333", elinewidth=1.2, capsize=3)
    tope = max(float(res["max"].max()), 1.0)
    for y, (_, fila) in zip(ys, res.iterrows()):
        ax.text(fila["max"] + tope * 0.03, y, coma(fila["mean"], 1) + " %", va="center", ha="left", fontsize=11)
    ax.set_yticks(ys, [LABELS[a] for a in res.index])
    for etiqueta, a in zip(ax.get_yticklabels(), res.index):
        if a == CONTROL:
            etiqueta.set_fontweight("bold")
    ax.set_xlim(0, tope * 1.28)
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.grid(axis="y", visible=False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Solicitudes duplicadas [% del presupuesto]\nmedia y rango entre instancias")
    fig.subplots_adjust(left=0.2, right=0.98, top=0.98, bottom=0.2)
    guardar(fig, salida, nombre)


# --------------------------------------------------------------------------- respaldo de cálculo
def _igual(calculado: float, guardado: float, que: str) -> None:
    """El respaldo muestra cálculos, no reconstrucciones: si no coincide con el CSV, se detiene."""
    if not np.isclose(float(calculado), float(guardado), rtol=1e-9, atol=1e-12):
        raise ValueError(f"Respaldo de cálculo: {que} da {calculado}, pero el CSV dice {guardado}.")


def _holm_pasos(p_values) -> list[dict]:
    """Los pasos de Holm: orden, multiplicador (m − i + 1), producto y máximo acumulado."""
    p_values = np.asarray(p_values, dtype=float)
    m, maximo, pasos = len(p_values), 0.0, []
    for i, indice in enumerate(np.argsort(p_values, kind="stable"), 1):
        producto = min((m - i + 1) * p_values[indice], 1.0)
        maximo = max(maximo, producto)
        pasos.append({"indice": int(indice), "orden": i, "p": float(p_values[indice]), "mult": m - i + 1,
                      "producto": producto, "p_holm": maximo})
    return pasos


def _wilcoxon_exacto(d) -> dict:
    """W+, W− y, si no hay ceros ni rangos empatados, p exacto bilateral contando los 2^n signos.

    Con ceros o empates el notebook usa la aproximación normal: ``exacto`` queda en False y ``p`` en None.
    """
    d = np.asarray(d, dtype=float)
    distinto = d[d != 0]
    rangos = stats.rankdata(np.abs(distinto))
    w_mas, w_menos = float(rangos[distinto > 0].sum()), float(rangos[distinto < 0].sum())
    w = min(w_mas, w_menos)
    n = len(distinto)
    exacto = n == len(d) and len(np.unique(rangos)) == len(rangos)
    casos = p = None
    if exacto:
        sumas = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1) @ rangos   # W+ de cada asignación de signos
        casos = int(np.sum(sumas <= w))
        p = min(1.0, 2.0 * casos / 2 ** n)
    rango_completo = np.full(len(d), np.nan)
    rango_completo[d != 0] = rangos
    return {"rangos": rango_completo, "w_mas": w_mas, "w_menos": w_menos, "w": w, "n": n, "casos": casos,
            "p": p, "exacto": exacto}


def calculos_respaldo(runs: pd.DataFrame, brute: pd.DataFrame, tests: pd.DataFrame, globales: pd.DataFrame,
                      friedman: pd.Series, ranks: pd.DataFrame) -> dict:
    """Valores intermedios de P1, P2 y P3 para las láminas de cálculo del respaldo.

    Recalcula con ``analisis_estadistico`` (la misma implementación del notebook) y comprueba cada
    resultado contra los CSV ``stat_*``. Lo usan esta figura y el generador del deck.
    """
    optimos = brute.set_index("instance")["optimum_lcoe_cny_per_kwh"].to_dict()
    fr = ae.prepare(runs, optimos)
    control = tests[tests["family"] == "control"]
    instancias = list(dict.fromkeys(control["instance"]))

    # ---- P1: el padre o la línea base con celdas «+» y «≈» a la vez ilustra mejor a Holm; la celda, la de menor p.
    def mixto(b):
        sig = control.loc[control["algoritmo_b"] == b, "significativo"].map(truthy)
        return 0 < sig.sum() < len(sig)
    rival1 = next((b for b in ("pso", "ga", "random") if mixto(b)), "ga")
    par = control[control["algoritmo_b"] == rival1].reset_index(drop=True)
    celda = par.loc[par["p_value"].astype(float).idxmin()]
    c1 = celda["instance"]
    a = fr.loc[(fr["instance"] == c1) & (fr["algorithm"] == CONTROL), "gap_eps_pct"].to_numpy()
    b = fr.loc[(fr["instance"] == c1) & (fr["algorithm"] == rival1), "gap_eps_pct"].to_numpy()
    menor = int(np.sum(a[:, None] < b[None, :]))
    empate = int(np.sum(a[:, None] == b[None, :]))
    mayor = int(np.sum(a[:, None] > b[None, :]))
    n1, n2 = len(a), len(b)
    u = mayor + 0.5 * empate
    _, t = np.unique(np.concatenate([a, b]), return_counts=True)
    n = n1 + n2
    sigma = float(np.sqrt(n1 * n2 / 12.0 * ((n + 1) - np.sum(t ** 3 - t) / (n * (n - 1)))))
    z = (abs(u - n1 * n2 / 2.0) - 0.5) / sigma        # aproximación normal con corrección de continuidad
    p_celda = min(1.0, 2.0 * float(stats.norm.sf(z)))
    _igual(u, celda["U"], f"U de P1 ({c1})")
    _igual((menor + 0.5 * empate) / (n1 * n2), celda["a12"], f"A12 de P1 ({c1})")
    _igual(p_celda, celda["p_value"], f"p de P1 ({c1})")
    pasos1 = _holm_pasos(par["p_value"].astype(float))
    for paso in pasos1:
        _igual(paso["p_holm"], par.loc[paso["indice"], "p_value_holm"], "p Holm de P1")
        paso.update({"instancia": par.loc[paso["indice"], "instance"], "simbolo": str(par.loc[paso["indice"], "simbolo"]).strip()})
    p1 = {"rival": rival1, "instancia": c1, "n1": n1, "n2": n2, "pares": n1 * n2, "menor": menor, "empate": empate,
          "mayor": mayor, "u": u, "a12": (menor + 0.5 * empate) / (n1 * n2), "mu": n1 * n2 / 2.0, "sigma": sigma,
          "grupos_empate": int(np.sum(t > 1)), "z": z, "p": p_celda, "p_holm": float(celda["p_value_holm"]),
          "simbolo": str(celda["simbolo"]).strip(), "holm": pasos1}

    # ---- P2: una mediana por instancia; el caso resuelto es el padre PSO (el contraste significativo, pero no robusto).
    med_lcoe = fr.pivot_table(index="instance", columns="algorithm", values="score", aggfunc="median").reindex(instancias)
    med_gap = fr.pivot_table(index="instance", columns="algorithm", values="gap_eps_pct", aggfunc="median").reindex(instancias)
    fam = globales[globales["family"] == "control"].reset_index(drop=True)
    contrastes = {}
    for _, g in fam.iterrows():
        rival = g["algoritmo_b"]
        d_lcoe = (med_lcoe[CONTROL] - med_lcoe[rival]).to_numpy()
        d_gap = (med_gap[CONTROL] - med_gap[rival]).to_numpy()
        w = _wilcoxon_exacto(d_lcoe)
        if w["exacto"]:
            _igual(w["p"], g["p_value"], f"p de Wilcoxon de P2 frente a {rival}")
        else:
            w["p"] = float(g["p_value"])          # aproximación normal del notebook
        _igual(w["w"], g["wilcoxon_w"], f"W de P2 frente a {rival}")
        walsh = [(d_gap[i] + d_gap[j]) / 2.0 for i in range(len(d_gap)) for j in range(i, len(d_gap))]
        _igual(np.median(walsh), g["hl_pareado_gap_pp"], f"HL de P2 frente a {rival}")
        gana, pierde = int(np.sum(d_gap < 0)), int(np.sum(d_gap > 0))
        k = min(gana, pierde)
        p_signos = min(1.0, 2.0 * sum(math.comb(gana + pierde, x) for x in range(k + 1)) / 2 ** (gana + pierde))
        _igual(p_signos, g["p_value_signos"], f"p de signos de P2 frente a {rival}")
        contrastes[rival] = {"d_lcoe": d_lcoe, "d_gap": d_gap, "w": w, "walsh": len(walsh), "hl": float(np.median(walsh)),
                             "gana": gana, "empata": int(np.sum(d_gap == 0)), "pierde": pierde, "k_signos": k,
                             "p_signos": p_signos, "p_relativa": float(g["p_value_relativa"])}
    pasos2 = _holm_pasos(fam["p_value"].astype(float))
    for paso in pasos2:
        _igual(paso["p_holm"], fam.loc[paso["indice"], "p_value_holm"], "p Holm de P2")
        paso["rival"] = fam.loc[paso["indice"], "algoritmo_b"]
    rival2 = "pso" if "pso" in contrastes else next(iter(contrastes))
    if not contrastes[rival2]["w"]["exacto"]:
        raise ValueError(f"El caso resuelto de P2 (frente a {rival2}) no admite el Wilcoxon exacto: revisar la lámina.")
    p2 = {"rival": rival2, "instancias": instancias, "lcoe_a": med_lcoe[CONTROL].to_numpy(),
          "lcoe_b": med_lcoe[rival2].to_numpy(), "gap_a": med_gap[CONTROL].to_numpy(), "gap_b": med_gap[rival2].to_numpy(),
          "contrastes": contrastes, "holm": pasos2}

    # ---- P3: rangos medios, Friedman, Iman–Davenport y diferencia crítica, con la fórmula de libro.
    r = ranks.sort_values("mean_rank").reset_index(drop=True)
    rbar = r["mean_rank"].to_numpy(dtype=float)
    N, k = int(friedman["n_instances"]), int(friedman["k_algorithms"])
    suma_r2 = float(np.sum(rbar ** 2))
    chi2 = 12.0 * N / (k * (k + 1)) * (suma_r2 - k * (k + 1) ** 2 / 4.0)
    f_id = (N - 1) * chi2 / (N * (k - 1) - chi2)
    cd = float(friedman["q_alpha"]) * math.sqrt(k * (k + 1) / (6.0 * N))
    _igual(chi2, friedman["friedman_chi2"], "χ² de Friedman")
    _igual(f_id, friedman["iman_davenport_f"], "F de Iman–Davenport")
    _igual(cd, friedman["critical_difference"], "diferencia crítica")
    p3 = {"algoritmos": list(r["algorithm"]), "rbar": rbar, "N": N, "k": k, "suma_r2": suma_r2, "chi2": chi2,
          "p_chi2": float(friedman["friedman_p"]), "f": f_id, "df1": int(friedman["iman_davenport_df1"]),
          "df2": int(friedman["iman_davenport_df2"]), "p_f": float(friedman["iman_davenport_p"]),
          "q": float(friedman["q_alpha"]), "cd": cd, "dif": np.abs(rbar[:, None] - rbar[None, :])}
    return {"p1": p1, "p2": p2, "p3": p3}


def _m(x: float, d: int = 2) -> str:
    """Número para mathtext con coma decimal (``{,}`` evita el espacio tras la coma)."""
    return f"{float(x):.{d}f}".replace(".", "{,}")


def _p_math(p: float) -> str:
    return r"<0{,}001" if p < 0.001 else "=" + _m(p, 4 if p < 0.01 else 3)


def _lineas(fig, lineas: list[str], size: float, x: float = 0.0, arriba: float = 0.95, abajo: float = 0.05) -> None:
    paso = (arriba - abajo) / max(len(lineas) - 1, 1)
    for i, s in enumerate(lineas):
        if s:
            ecuacion(fig, x, arriba - i * paso, s, size, color=TINTA)


def fig_calculo_p1(c: dict, salida: Path) -> None:
    """Una celda de P1 paso a paso: pares, Â12, U, σ_U con empates, z y p."""
    nombre = "pres_calculo_p1.png"
    q = c["p1"]
    rival = LABELS[q["rival"]]
    fig = plt.figure(figsize=TAMANOS[nombre])
    _lineas(fig, [
        r"Brecha: $g=100\,(\mathrm{LCOE}/\mathrm{LCOE}^{*}-1)$;  si $g\leq 0{,}01\,\%$, $g=0$",
        rf"Pares $n_1n_2={q['pares']}$:  PSO+GA menor en {q['menor']}, igual en {q['empate']}, mayor en {q['mayor']}",
        rf"$\hat{{A}}_{{12}}=\dfrac{{{q['menor']}+0{{,}}5\cdot {q['empate']}}}{{{q['pares']}}}={_m(q['a12'], 3)}$"
        + ("   (> 0,5: gana PSO+GA)" if q["a12"] > 0.5 else "   (< 0,5: gana " + rival + ")"),
        rf"$U={q['mayor']}+0{{,}}5\cdot {q['empate']}={_m(q['u'], 1)}$,   $\mu_U=n_1n_2/2={_m(q['mu'], 1)}$",
        rf"$\sigma_U=\sqrt{{\dfrac{{n_1n_2}}{{12}}\left[(n+1)-\dfrac{{\sum(t^3-t)}}{{n(n-1)}}\right]}}={_m(q['sigma'], 2)}$",
        rf"$z=\dfrac{{|U-\mu_U|-0{{,}}5}}{{\sigma_U}}=\dfrac{{{_m(abs(q['u'] - q['mu']), 1)}-0{{,}}5}}{{{_m(q['sigma'], 2)}}}"
        rf"={_m(q['z'], 3)}$,   $p=2\,[1-\Phi(z)]{_p_math(q['p'])}$",
        rf"Holm en las {len(q['holm'])} instancias del par (tabla): $p_{{Holm}}{_p_math(q['p_holm'])}$  →  "
        + "«{}»".format({"+": "+", "-": "−", "=": "≈"}.get(q["simbolo"], q["simbolo"])),
    ], 10.5, arriba=0.95, abajo=0.06)
    guardar(fig, salida, nombre)


def fig_calculo_p2(c: dict, salida: Path) -> None:
    """P2 frente a un rival paso a paso: W, p exacto, signos y Hodges–Lehmann pareado."""
    nombre = "pres_calculo_p2.png"
    q = c["p2"]
    k = q["contrastes"][q["rival"]]
    w = k["w"]
    holm = next(paso for paso in q["holm"] if paso["rival"] == q["rival"])
    fig = plt.figure(figsize=TAMANOS[nombre])
    _lineas(fig, [
        rf"$W^{{+}}=\sum_{{d_i>0}}\mathrm{{rango}}_i={_m(w['w_mas'], 0)}$,  $W^{{-}}={_m(w['w_menos'], 0)}$,  "
        rf"$W=\min(W^{{+}},W^{{-}})={_m(w['w'], 0)}$",
        rf"$p=2\cdot\dfrac{{\#\{{W^{{+}}\leq {_m(w['w'], 0)}\}}}}{{2^{{{w['n']}}}}}=2\cdot\dfrac{{{w['casos']}}}{{{2 ** w['n']}}}"
        rf"={_m(w['p'], 4)}$   →  Holm: $p_{{Holm}}={_m(holm['p_holm'], 3)}$",
        "W y p: $d$ del LCOE;   a favor, signos y HL: $\\Delta$ de la brecha",
    ], 10.5, x=0.0, arriba=0.86, abajo=0.12)
    n_s = k["gana"] + k["pierde"]
    binomios = "+".join(rf"\binom{{{n_s}}}{{{x}}}" for x in range(k["k_signos"] + 1))
    total = sum(math.comb(n_s, x) for x in range(k["k_signos"] + 1))
    _lineas(fig, [
        rf"A favor: $\Delta<0$ en {k['gana']} de {len(k['d_gap'])} instancias ({k['gana']}–{k['empata']}–{k['pierde']})",
        rf"Signos: $p=2\cdot\dfrac{{{binomios}}}{{2^{{{n_s}}}}}=\dfrac{{{2 * total}}}{{{2 ** n_s}}}={_m(k['p_signos'], 3)}$",
        rf"$HL=\mathrm{{mediana}}\left\{{\dfrac{{\Delta_i+\Delta_j}}{{2}}\right\}}_{{i\leq j}}$ ({k['walsh']} promedios) $={_m(k['hl'], 2)}$ pp",
    ], 10.5, x=0.55, arriba=0.86, abajo=0.12)
    guardar(fig, salida, nombre)


def fig_calculo_p3(c: dict, salida: Path) -> None:
    """P3 paso a paso: suma de rangos al cuadrado, χ² de Friedman, F de Iman–Davenport y CD de Nemenyi."""
    nombre = "pres_calculo_p3.png"
    q = c["p3"]
    N, k = q["N"], q["k"]
    cuadrados = "+".join(_m(r, 3) + "^2" for r in q["rbar"][:2]) + r"+\cdots+" + _m(q["rbar"][-1], 3) + "^2"
    fig = plt.figure(figsize=TAMANOS[nombre])
    _lineas(fig, [
        rf"$\bar{{R}}_j=\dfrac{{1}}{{N}}\sum_i r_{{ij}}$,  $r_{{ij}}$: rango de $j$ en la instancia $i$",
        rf"$\sum_j\bar{{R}}_j^2={cuadrados}={_m(q['suma_r2'], 2)}$",
        rf"$\chi^2_F=\dfrac{{12N}}{{k(k+1)}}\left[\sum_j\bar{{R}}_j^2-\dfrac{{k(k+1)^2}}{{4}}\right]"
        rf"=\dfrac{{{12 * N}}}{{{k * (k + 1)}}}\,({_m(q['suma_r2'], 2)}-{_m(k * (k + 1) ** 2 / 4, 0)})={_m(q['chi2'], 2)}$",
        rf"$p=P(\chi^2_{{{k - 1}}}\geq {_m(q['chi2'], 2)}){_p_math(q['p_chi2'])}$",
        rf"$F_{{ID}}=\dfrac{{(N-1)\,\chi^2_F}}{{N(k-1)-\chi^2_F}}=\dfrac{{{N - 1}\cdot {_m(q['chi2'], 2)}}}"
        rf"{{{N * (k - 1)}-{_m(q['chi2'], 2)}}}={_m(q['f'], 2)}$",
        rf"gl $({q['df1']},\,{q['df2']})$,  $p{_p_math(q['p_f'])}$",
        rf"$CD=q_{{\alpha}}\sqrt{{\dfrac{{k(k+1)}}{{6N}}}}={_m(q['q'], 3)}\cdot\sqrt{{\dfrac{{{k * (k + 1)}}}{{{6 * N}}}}}"
        rf"={_m(q['cd'], 2)}$",
    ], 10.5, arriba=0.95, abajo=0.05)
    guardar(fig, salida, nombre)


# --------------------------------------------------------------------------- principal
def main(argv=None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--resultados", type=Path, default=RESULTS)
    parser.add_argument("--salida", type=Path, default=ROOT / "presentacion" / "figuras")
    args = parser.parse_args(argv)
    args.salida.mkdir(parents=True, exist_ok=True)

    def read(name: str) -> pd.DataFrame:
        return pd.read_csv(args.resultados / name)

    instances = list(read("instances.csv")["instance"])
    brute = read("brute_force_summary.csv")
    instances = [i for i in instances if i in set(brute["instance"])]
    summary = read("algorithm_summary.csv")
    runs = read("algorithm_runs.csv")
    history = read("algorithm_history.csv")
    tests = read("stat_per_instance.csv")
    ranks = read("stat_ranks.csv")
    friedman = read("stat_friedman.csv").iloc[0]

    fig_convergencia(history, brute, instances, args.salida)
    # Los siete, en el orden de su rango medio de Friedman: de izquierda a derecha, de mejor a peor.
    orden = list(ranks.sort_values("mean_rank")["algorithm"])
    fig_brecha(runs, brute, instances, args.salida, algs=orden, nombre="pres_brecha_siete.png")
    fig_modelo(args.salida)
    fig_ecuaciones(args.salida)
    control = tests[tests["family"] == "control"]
    base = tests[tests["family"] == "linea_base"]
    fig_a12(control, [(CONTROL, b) for b in ("pso", "ga", "random")], instances, args.salida, "pres_a12_foco.png")
    fig_a12(control, [(CONTROL, b) for b in ("gwo", "sho", "woa")], instances, args.salida, "pres_a12_control_resto.png")
    fig_a12(base, [(a, BASELINE) for a in ("gwo", "pso", "ga", "sho", "woa")], instances, args.salida,
            "pres_a12_linea_base.png", foco="a")
    fig_diferencia_critica(ranks, friedman, args.salida)
    fig_duplicados(summary, args.salida)
    # Respaldo de cálculo: cada cifra se recalcula y se compara con los CSV antes de dibujarla.
    calculos = calculos_respaldo(runs, brute, tests, read("stat_global.csv"), friedman, ranks)
    fig_calculo_p1(calculos, args.salida)
    fig_calculo_p2(calculos, args.salida)
    fig_calculo_p3(calculos, args.salida)

    # Las figuras pres_* de versiones anteriores del guion ya no se usan: se retiran.
    for viejo in sorted(args.salida.glob("pres_*.png")):
        if viejo.name not in TAMANOS:
            viejo.unlink()
            print("eliminada", viejo.name)
    replicas = sorted(set(runs.groupby(["instance", "algorithm"]).size()))
    print("datos: {} instancias, réplicas por celda {}, hasta {} solicitudes".format(
        len(instances), replicas, int(runs["n_evaluations"].max())))
    for nombre in TAMANOS:
        print(args.salida / nombre)


if __name__ == "__main__":
    main()
