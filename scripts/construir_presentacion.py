"""Construye la presentación de la defensa a partir del deck de avance.

Conserva la plantilla (paleta, logo, banda inferior, tipografía) del deck
``presentacion/Presentacion_avance_tesis_LOliva.pptx`` y reescribe el guion en cinco
bloques (v4, 20–25 min, 23 láminas de cuerpo), sin láminas divisoras: el antetítulo de
cada lámina indica el bloque. El híbrido se plantea como hipótesis (qué debilidad de PSO
pretende corregir) y los resultados dicen con cifras qué ganó y qué no.

    1. Contexto y problema        H₂ verde y el costo de dimensionar mal · objetivos
    2. Modelo matemático          sistema y decisiones · el modelo en una vista · ocho instancias · por qué no
                                  basta lo exacto
    3. Metaheurísticas            siete competidores · híbrido: qué corrige · híbrido: flujo
    4. Resultados                 protocolo · banco de pruebas · convergencia · estabilidad · P1 · P2 · P3 ·
                                  uso del presupuesto · el óptimo en términos de ingeniería
    5. Conclusiones               respuesta a cada objetivo · qué aportó la hibridación y trabajo futuro · cierre
    Respaldo                      ecuaciones · hiperparámetros · sensibilidad y supuestos · una iteración en
                                  detalle · instancias, condiciones y mapa de decisión · Â12 · rangos · anexos

Regla del guion: ningún resultado va escrito a mano. Las constantes del diseño (siete
algoritmos, ocho instancias, R = 30, 600 solicitudes, hiperparámetros) son texto fijo;
todo título, viñeta, tabla o nota que diga cuánto o quién gana se redacta desde los CSV
de ``notebooks/results`` con las funciones ``frase_*``, ``voz_*`` y ``titulo_*``. Al
llegar una corrida nueva basta volver a ejecutar los dos scripts:

    python scripts/figuras_presentacion.py          # figuras pres_*.png
    python scripts/construir_presentacion.py        # escribe el .pptx de la defensa

Si los CSV no corresponden al diseño (por ejemplo, una corrida rápida de prueba), las
láminas de resultados llevan una marca «DATOS PROVISIONALES» que desaparece sola.
"""

from __future__ import annotations

import argparse
import copy
import math
import re
from pathlib import Path

import matplotlib
import pandas as pd
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE, PP_PLACEHOLDER
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

from figuras_presentacion import TAMANOS

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "notebooks" / "results"
FIGS_PRES = ROOT / "presentacion" / "figuras"
ORIGEN = ROOT / "presentacion" / "Presentacion_avance_tesis_LOliva.pptx"
DESTINO = ROOT / "presentacion" / "Presentacion_defensa_tesis_LOliva_v4.pptx"

# ---- Constantes del diseño experimental (fijas; no dependen de la corrida) ----------
N_ALG, N_INST = 7, 8
R_DISENO, PRESUPUESTO, POB, ITER, HIJOS = 30, 600, 20, 30, 5
SEMILLAS = "42–71"
H = "pso_ga"                               # el híbrido es el algoritmo de control
CONFIRMATORIOS = ("pso", "ga", "random")   # sus padres y la línea base
RESTO_CONTROL = ("gwo", "sho", "woa")
CLASICAS = ("gwo", "pso", "ga", "sho", "woa")

LABELS = {"gwo": "GWO", "pso": "PSO", "ga": "GA", "sho": "SHO", "woa": "WOA",
          "pso_ga": "PSO+GA", "random": "RANDOM"}
COLOR_ALG = {"gwo": "2A78D6", "pso": "EB6834", "ga": "1BAF7A", "sho": "EDA100", "woa": "E87BA4",
             "pso_ga": "A8431A", "random": "898781"}
SIMB = {"+": "+", "=": "≈", "-": "−"}
NBSP = chr(0x00A0)                         # espacio de no separación

# Paleta de la plantilla
NAVY, BLUE, LIGHT, TEXT = "3C4975", "497DB5", "F1F4F9", "33333D"
RED, GREEN, BROWN = "E53A34", "1BAF7A", "A8431A"
VERDE_SUAVE, ROJO_SUAVE, GRIS_SUAVE = "D5EFE3", "F9D9D7", "F1F4F9"


# --------------------------------------------------------------------------- formato
def lab(a: str) -> str:
    return LABELS.get(str(a), str(a).upper())


def num(x, d=2) -> str:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return "--"
    if pd.isna(x):
        return "--"
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def entero(x) -> str:
    return f"{int(round(float(x))):,}".replace(",", ".")


def pct(x, d=1) -> str:
    return num(100 * float(x), d) + " %"


def truthy(v) -> bool:
    return str(v).strip().lower() in ("true", "1", "1.0")


def pvalor(p) -> str:
    """Valor p para tablas."""
    try:
        p = float(p)
    except (TypeError, ValueError):
        return "--"
    if pd.isna(p):
        return "--"
    if p < 0.001:
        return "< 0,001"
    return num(p, 3)


def ptxt(p) -> str:
    """Valor p para prosa: «p = 0,032» o «p < 0,001»."""
    v = pvalor(p)
    texto = "p " + v if v.startswith("<") else "p = " + v
    return texto.replace(" ", NBSP)        # sin salto de línea entre «p», el signo y el valor


_ACENTOS = (("jerarquico", "jerárquico"), ("lideres", "líderes"), ("mutacion", "mutación"), ("hibrido", "híbrido"),
            ("heterogeneo", "heterogéneo"), ("linea base", "línea base"), ("identico", "idéntico"),
            ("iteracion", "iteración"), ("geneticos", "genéticos"), ("catalogo", "catálogo"), ("->", "→"),
            ("<=", "≤"), ("chi=", "χ = "), ("sigma=", "σ = "))


def acentuar(texto) -> str:
    """Los CSV guardan descripciones en ASCII; aquí se devuelven las tildes y símbolos para mostrarlas."""
    texto = str(texto)
    for sin, con in _ACENTOS:
        texto = texto.replace(sin, con)
    return texto


def enumerar(items, final="y") -> str:
    items = [str(i) for i in items]
    if not items:
        return "ninguno"
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + f" {final} " + items[-1]


def entre_parentesis(codigos, maximo=4) -> str:
    """Lista de instancias entre paréntesis solo si es corta: el texto no crece con los datos."""
    return " ({})".format(", ".join(codigos)) if 1 <= len(codigos) <= maximo else ""


def rango(valores, d=2) -> str:
    valores = [float(v) for v in valores if not pd.isna(v)]
    if not valores:
        return "--"
    a, b = min(valores), max(valores)
    return num(a, d) if num(a, d) == num(b, d) else "{} a {}".format(num(a, d), num(b, d))


# --------------------------------------------------------------------------- medida de texto
_FUENTES: dict = {}


def ancho_texto_in(texto: str, pt: float, bold: bool = False) -> float:
    """Ancho prudente del texto en pulgadas.

    Roboto puede no estar instalada donde se proyecte; se mide con DejaVu Sans, la más ancha de
    las sustitutas habituales (es la que usa LibreOffice), para que el texto quepa con cualquiera.
    """
    if bold not in _FUENTES:
        _FUENTES[bold] = None
        candidatas = [Path(matplotlib.get_data_path()) / "fonts" / "ttf" / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
                      "arialbd.ttf" if bold else "arial.ttf"]
        for candidata in candidatas:
            try:
                _FUENTES[bold] = ImageFont.truetype(str(candidata), 100)
                break
            except OSError:
                continue
    fuente = _FUENTES[bold]
    if fuente is None:
        return len(texto) * (0.68 if bold else 0.6) * pt / 72.0
    return fuente.getlength(texto) / 100.0 * pt / 72.0


def alto_estimado(paras, pt: float, ancho_in: float, espacio_pt: float = 4.0) -> float:
    total = 0.0
    for item in paras:
        texto = item if isinstance(item, str) else "".join(item)
        lineas = max(1, math.ceil(ancho_texto_in(texto, pt) * 1.03 / ancho_in))
        total += lineas * pt * 1.2 / 72.0 + espacio_pt / 72.0
    return total


# --------------------------------------------------------------------------- utilidades pptx
def shape_by_name(slide, name: str):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    raise KeyError(f"{name!r} no está en {slide.part.partname}")


def delete_shapes(slide, names) -> None:
    for name in names:
        sh = shape_by_name(slide, name)
        sh._element.getparent().remove(sh._element)


def set_paragraphs(shape, paras) -> None:
    """Reemplaza el texto conservando el formato de los runs de la plantilla."""
    tf = shape.text_frame
    ps = list(tf.paragraphs)
    while len(ps) < len(paras):
        nuevo = copy.deepcopy(ps[-1]._p)
        ps[-1]._p.addnext(nuevo)
        ps = list(tf.paragraphs)
    for p in ps[len(paras):]:
        p._p.getparent().remove(p._p)
    for p, item in zip(list(tf.paragraphs), paras):
        for br in p._p.findall(qn("a:br")):
            p._p.remove(br)
        textos = [item] if isinstance(item, str) else list(item)
        runs = list(p.runs)
        if not runs:
            p.add_run()
            runs = list(p.runs)
        while len(runs) < len(textos):
            nuevo = copy.deepcopy(runs[-1]._r)
            runs[-1]._r.addnext(nuevo)
            runs = list(p.runs)
        for r in runs[len(textos):]:
            r._r.getparent().remove(r._r)
        for r, t in zip(list(p.runs), textos):
            r.text = t


def set_text(slide, name: str, paras) -> None:
    set_paragraphs(shape_by_name(slide, name), paras if isinstance(paras, list) else [paras])


def set_size(shape, pt: float) -> None:
    for p in shape.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(pt)


def encoger(shape, alto_max_in: float, minimo_pt: float = 8.5) -> None:
    """Reduce la letra de una caja de la plantilla hasta que su texto quepa en ``alto_max_in``."""
    paras = [p.text for p in shape.text_frame.paragraphs]
    runs = [r for p in shape.text_frame.paragraphs for r in p.runs if r.font.size]
    if not runs:
        return
    pt = max(r.font.size.pt for r in runs)
    ancho = shape.width / 914400.0
    while pt > minimo_pt and alto_estimado(paras, pt, ancho) > alto_max_in:
        pt -= 0.5
    for r in runs:
        r.font.size = Pt(min(r.font.size.pt, pt))


def titulo(slide, kicker: str, texto: str, dos_lineas: bool = False) -> None:
    """Antetítulo y título. ``dos_lineas`` solo en láminas cuyo contenido empieza en y >= 1,08 pulgadas."""
    set_text(slide, "TextBox 3", kicker)
    set_text(slide, "TextBox 4", texto)
    ajustar_titulo(slide, dos_lineas)


def ajustar_titulo(slide, dos_lineas: bool = False) -> None:
    """Ajusta solo el tamaño de letra del título (TextBox 4) al ancho disponible; no cambia el texto.

    Una línea: de 22 pt hacia abajo hasta que quepa. Si se admiten dos líneas (títulos redactados
    desde los datos, de largo variable), se prefiere 18 pt en dos líneas antes que una letra menor.
    """
    caja = shape_by_name(slide, "TextBox 4")
    texto = caja.text_frame.text
    ancho = caja.width / 914400.0 * 0.98
    cabe = lambda pt, lineas=1.0: ancho_texto_in(texto, pt, bold=True) <= lineas * ancho
    pt = next((t for t in (22, 20, 18) if cabe(t)), None)
    if pt is None and dos_lineas:
        pt = next((t for t in (18, 17, 16) if cabe(t, 1.85)), None)
    if pt is None:
        pt = next((t for t in (17, 16, 15, 14) if cabe(t)), 14)
        if not cabe(pt):
            print("AVISO: el título no cabe en el espacio previsto:", texto)
    set_size(caja, pt)


def clonar(slide, name: str, dx: float = 0.0, dy: float = 0.0, nuevo: str | None = None):
    """Duplica una forma dentro de la misma lámina, desplazada (dx, dy) pulgadas."""
    src = shape_by_name(slide, name)
    siguiente = max(int(e.get("id")) for e in slide.shapes._spTree.iter(qn("p:cNvPr"))) + 1
    el = copy.deepcopy(src._element)
    next(el.iter(qn("p:cNvPr"))).set("id", str(siguiente))
    src._element.addnext(el)
    sh = next(s for s in slide.shapes if s._element is el)
    sh.left, sh.top = src.left + Inches(dx), src.top + Inches(dy)
    sh.name = nuevo or f"{name} copia {siguiente}"
    return sh


def _sin_ext(el):
    """Copia de un elemento sin su extLst (lleva identificadores a16 que no deben repetirse)."""
    nuevo = copy.deepcopy(el)
    for ext in nuevo.findall(qn("a:extLst")):
        nuevo.remove(ext)
    return nuevo


def ensure_rows(table, n: int) -> None:
    tbl = table._tbl
    trs = tbl.tr_lst
    while len(trs) < n:
        trs[-1].addnext(_sin_ext(trs[-1]))
        trs = tbl.tr_lst
    for tr in trs[n:]:
        tbl.remove(tr)


def ensure_cols(table, n: int) -> None:
    tbl = table._tbl
    grid = tbl.tblGrid
    cols = grid.findall(qn("a:gridCol"))
    total = sum(int(c.get("w")) for c in cols)
    while len(cols) < n:
        # La celda nueva va junto a la última celda, nunca después del extLst de la fila:
        # PowerPoint ignora una celda en esa posición y la columna se ve vacía.
        cols[-1].addnext(_sin_ext(cols[-1]))
        for tr in tbl.tr_lst:
            tcs = tr.findall(qn("a:tc"))
            tcs[-1].addnext(copy.deepcopy(tcs[-1]))
        cols = grid.findall(qn("a:gridCol"))
    for c in cols[n:]:
        grid.remove(c)
    for tr in tbl.tr_lst:
        for tc in tr.findall(qn("a:tc"))[n:]:
            tr.remove(tc)
    cols = grid.findall(qn("a:gridCol"))
    for c in cols:
        c.set("w", str(total // len(cols)))


def set_cell(cell, text: str) -> None:
    p = cell.text_frame.paragraphs[0]
    for extra in list(cell.text_frame.paragraphs)[1:]:
        extra._p.getparent().remove(extra._p)
    runs = list(p.runs)
    if not runs:
        p.add_run()
        runs = list(p.runs)
    for r in runs[1:]:
        r._r.getparent().remove(r._r)
    p.runs[0].text = text


def fill_table(slide, name: str, filas: list[list[str]], col_widths_in: list[float] | None = None,
               font_pt: float | None = None, row_height_in: float | None = None, top_in: float | None = None):
    marco = shape_by_name(slide, name)
    table = marco.table
    ensure_rows(table, len(filas))
    ensure_cols(table, len(filas[0]))
    for i, fila in enumerate(filas):
        for j, valor in enumerate(fila):
            celda = table.cell(i, j)
            set_cell(celda, valor)
            if font_pt is not None:
                for p in celda.text_frame.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(font_pt)
                celda.margin_top = Emu(int(0.02 * 914400))
                celda.margin_bottom = Emu(int(0.02 * 914400))
    if col_widths_in:
        for j, w in enumerate(col_widths_in):
            table.columns[j].width = Emu(int(w * 914400))
    if row_height_in is not None:
        for fila in table.rows:
            fila.height = Emu(int(row_height_in * 914400))
        marco.height = Emu(int(row_height_in * 914400 * len(filas)))
    if top_in is not None:
        marco.top = Inches(top_in)
    return table


def pintar_celda(cell, fill: str | None = None, bold: bool | None = None, color: str | None = None,
                 align=None) -> None:
    if fill:
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor.from_string(fill)
    for p in cell.text_frame.paragraphs:
        if align is not None:
            p.alignment = align
        for r in p.runs:
            if bold is not None:
                r.font.bold = bold
            if color:
                r.font.color.rgb = RGBColor.from_string(color)


NOTAS_MODELO = None   # notes slide de una diapositiva original, para clonar su marcador de cuerpo


def set_notes(slide, texto: str) -> None:
    notas = slide.notes_slide
    if notas.notes_text_frame is None:
        modelo = next(sh for sh in NOTAS_MODELO.shapes
                      if sh.is_placeholder and sh.placeholder_format.type == PP_PLACEHOLDER.BODY)
        notas.shapes._spTree.insert_element_before(copy.deepcopy(modelo._element), "p:extLst")
    notas.notes_text_frame.text = texto


def duplicate_slide(prs, src):
    """Copia una diapositiva (formas e imágenes) al final de la presentación."""
    nuevo = prs.slides.add_slide(src.slide_layout)
    for sh in list(nuevo.shapes):
        sh._element.getparent().remove(sh._element)
    remap = {}
    for rel in list(src.part.rels.values()):
        if rel.is_external:
            continue
        if rel.reltype.endswith("/image"):
            remap[rel.rId] = nuevo.part.rels.get_or_add(rel.reltype, rel._target)
    for sh in src.shapes:
        el = copy.deepcopy(sh._element)
        for blip in el.iter(qn("a:blip")):
            old = blip.get(qn("r:embed"))
            if old in remap:
                blip.set(qn("r:embed"), remap[old])
        nuevo.shapes._spTree.insert_element_before(el, "p:extLst")
    return nuevo


def reorder_and_prune(prs, keep: list) -> None:
    """Deja en ``prs`` exactamente las diapositivas de ``keep`` en ese orden."""
    sldIdLst = prs.slides._sldIdLst
    por_id = {sldId.rId: sldId for sldId in list(sldIdLst)}
    keep_rids, orden = set(), []
    for slide in keep:
        rid = prs.part.relate_to(slide.part, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide")
        keep_rids.add(rid)
        orden.append(por_id[rid])
    for sldId in list(sldIdLst):
        sldIdLst.remove(sldId)
        if sldId.rId not in keep_rids:
            prs.part.drop_rel(sldId.rId)
    for sldId in orden:
        sldIdLst.append(sldId)


def set_vinetas(slide, items: list[str], paso: float = 0.405) -> None:
    """Viñetas «En esta sección» de un divisor: tantas como ``items``, con el recuadro a su medida."""
    for oval, caja in (("Oval 12", "TextBox 13"), ("Oval 14", "TextBox 15"), ("Oval 16", "TextBox 17"),
                       ("Oval 18", "TextBox 19"), ("Oval 20", "TextBox 21")):
        if any(sh.name == oval for sh in slide.shapes):
            delete_shapes(slide, (oval, caja))
    set_text(slide, "TextBox 11", items[0])
    for k, item in enumerate(items[1:], 1):
        clonar(slide, "Oval 10", dy=paso * k, nuevo=f"Oval viñeta {k + 1}")
        caja = clonar(slide, "TextBox 11", dy=paso * k, nuevo=f"TextBox viñeta {k + 1}")
        set_paragraphs(caja, [item])
    shape_by_name(slide, "Rounded Rectangle 8").height = Inches(0.86 + paso * len(items))


def divisor(slide, n: int, nombre: str, descripcion: str, vinetas: list[str], nota: str) -> None:
    set_text(slide, "TextBox 3", f"SECCIÓN {n} DE 5")
    set_text(slide, "TextBox 4", f"{n:02d}")
    set_text(slide, "TextBox 5", nombre)
    set_text(slide, "TextBox 7", descripcion)
    set_vinetas(slide, vinetas)
    set_notes(slide, nota)


# --------------------------------------------------------------------------- dibujo con formas
def add_box(slide, x, y, w, h, lines, fill=NAVY, color="FFFFFF", size=9.5, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
            bold_first=True, name=None, first_size=None):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = RGBColor.from_string(fill)
    sh.line.fill.background()
    sh.shadow.inherit = False
    if name:
        sh.name = name
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = line
        r.font.size = Pt((first_size or size + 1) if i == 0 else size)
        r.font.bold = bool(i == 0 and bold_first)
        r.font.color.rgb = RGBColor.from_string(color)
        r.font.name = "Roboto"
    return sh


def add_arrow(slide, x1, y1, x2, y2, color=NAVY, dashed=False, head=True, width=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = RGBColor.from_string(color)
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if dashed:
        ln.append(ln.makeelement(qn("a:prstDash"), {"val": "dash"}))
    if head:
        ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    return c


def add_label(slide, x, y, w, h, paras, size=10.5, color=TEXT, align=PP_ALIGN.LEFT, bold_label=True,
              italic=False, ajustar=False, minimo=8.5):
    """Caja de texto con párrafos; cada párrafo es str o [etiqueta_negrita, texto].

    Con ``ajustar`` la letra baja (hasta ``minimo``) si el texto, que puede venir de los datos,
    no cabe en el alto ``h``.
    """
    if ajustar:
        while size > minimo and alto_estimado(paras, size, w - 0.04) > h:
            size -= 0.5
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    for i, item in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(4)
        runs = [item] if isinstance(item, str) else list(item)
        for k, texto in enumerate(runs):
            r = p.add_run()
            r.text = texto
            r.font.size = Pt(size)
            r.font.bold = bool(k % 2 == 0 and len(runs) > 1 and bold_label)   # etiqueta, texto, etiqueta, texto…
            r.font.italic = italic
            r.font.color.rgb = RGBColor.from_string(color)
            r.font.name = "Roboto"
    return tb


def add_fig(slide, nombre: str, x: float, y: float, ancho: float | None = None):
    """Inserta una figura ``pres_*.png`` a su tamaño de diseño, centrada en ``ancho`` si se indica."""
    ruta = FIGS_PRES / nombre
    w, h = TAMANOS[nombre]
    iw, ih = Image.open(ruta).size
    h = w * ih / iw
    if ancho is not None:
        x += (ancho - w) / 2.0
    return slide.shapes.add_picture(str(ruta), Inches(x), Inches(y), Inches(w), Inches(h))


def marca_provisional(slide, d) -> None:
    """Etiqueta roja en las láminas con resultados mientras los CSV no sean los de la corrida completa."""
    if d["provisional"]:
        add_box(slide, 5.9, 0.2, 3.6, 0.27, [d["aviso"]], fill="FDECEA", color=RED, size=8, first_size=8,
                name="Marca provisional")


def dibujar_pipeline_psoga(slide):
    """Bucle de PSO en la fila superior, inyección genética en la inferior, cierre con el presupuesto."""
    pop, it, budget = POB, ITER, PRESUPUESTO
    # Fila 1: bucle de PSO (se conserva íntegro)
    y1, h1, w1, g1 = 1.08, 0.86, 2.12, 0.18
    fila1 = [
        ("1 · Inicializar", f"{pop} partículas y velocidades", "uniformes en el dominio"),
        ("2 · Evaluar", "decodificar x → simular 8.760 h", "→ LCOE, AGSR → mérito (Deb) · +1 solicitud"),
        ("3 · Memoria", "actualizar pbest de cada partícula", "y gbest del enjambre"),
        ("4 · Mover", "v = χ[v + c1r1(pbest−x) + c2r2(gbest−x)]", "x ← x + v, recorte a límites"),
    ]
    x1s = []
    for k, (t1, t2, t3) in enumerate(fila1):
        x = 0.5 + k * (w1 + g1)
        x1s.append(x)
        add_box(slide, x, y1, w1, h1, [t1, t2, t3], fill=NAVY, size=8.5, name=f"PSO {k + 1}")
        if k:
            add_arrow(slide, x - g1 + 0.01, y1 + h1 / 2, x - 0.01, y1 + h1 / 2)
    # Fila 2: inyección genética (lo que añade el híbrido), de derecha a izquierda
    y2, h2, w2, g2 = 2.42, 0.86, 1.68, 0.15
    fila2 = [
        ("5 · Elegir", f"las {HIJOS} partículas de", "peor mérito actual"),
        ("6 · Torneo", "k = 3 sobre las mejores", "posiciones personales (pbest)"),
        ("7 · Cruce BLX-α", "pc = 0,9 · α = 0,5", "si no, clona al padre"),
        ("8 · Mutación", "gaussiana por gen", "pm = 0,1 · σ = 10 % del rango"),
        ("9 · Hijos", f"reemplazan a las {HIJOS} peores", "v = 0 · sin memoria (pbest = ∞)"),
    ]
    x2s = []
    for k, (t1, t2, t3) in enumerate(fila2):
        x = 0.5 + (4 - k) * (w2 + g2)      # el flujo corre hacia la izquierda
        x2s.append(x)
        add_box(slide, x, y2, w2, h2, [t1, t2, t3], fill=BROWN, size=8.5, name=f"GA {k + 5}")
        if k:
            add_arrow(slide, x2s[k - 1] - 0.01, y2 + h2 / 2, x + w2 + 0.01, y2 + h2 / 2, color=BROWN)
    add_arrow(slide, x1s[3] + w1 / 2, y1 + h1 + 0.01, x2s[0] + w2 / 2, y2 - 0.01, color=BROWN)
    add_label(slide, x2s[4] + 0.75, y2 + h2 + 0.02, 7.0, 0.24, [["Inyección genética: ", "lo único que añade el híbrido; el bucle de PSO no cambia."]], size=9, color=BROWN)
    # Fila 3: cierre del bucle
    y3, h3 = 3.72, 0.6
    add_box(slide, 0.5, y3, 1.9, h3, [f"¿{budget} solicitudes?", f"{it} iteraciones × {pop}"], fill=LIGHT, color=TEXT, size=8.5, name="Decision")
    add_arrow(slide, x2s[4] + w2 / 2, y2 + h2 + 0.3, x2s[4] + w2 / 2 - 0.2, y3 - 0.01)
    add_box(slide, 2.95, y3, 1.75, h3, ["Mejor diseño", "gbest y su LCOE"], fill=GREEN, size=8.5, name="Mejor diseno")
    add_arrow(slide, 2.41, y3 + h3 / 2, 2.94, y3 + h3 / 2, color=GREEN)
    add_label(slide, 2.45, y3 - 0.22, 0.5, 0.25, ["sí"], size=9, color=GREEN)
    # "no": vuelve a Evaluar por el margen izquierdo
    add_arrow(slide, 0.5, y3 + 0.1, 0.28, y3 + 0.1, head=False, dashed=True)
    add_arrow(slide, 0.28, y3 + 0.1, 0.28, y1 + h1 / 2, head=False, dashed=True)
    add_arrow(slide, 0.28, y1 + h1 / 2, 0.49, y1 + h1 / 2, dashed=True)
    add_label(slide, 0.02, 2.0, 0.3, 0.3, ["no"], size=9, color=NAVY)
    add_label(slide, 5.0, y3 - 0.05, 4.5, 1.0, [
        ["Presupuesto: ", f"{it} iteraciones × {pop} = {budget} solicitudes, las mismas que PSO; los diseños repetidos también cuentan."],
        ["Contrato: ", "toda solicitud pasa por un evaluador con tope duro; al cierre se verifica el total."],
        ["Padres intactos: ", "PSO con constricción de Clerc–Kennedy; operadores y valores del GA sin cambios."],
    ], size=9)


def dibujar_detalle_psoga(slide):
    """Cuándo actúa PSO y cuándo GA: línea de tiempo de una iteración, reparto y cuentas de la corrida."""
    pop, it, k = POB, ITER, HIJOS
    budget = pop * it
    iniciales, movidas, hijos = pop, (it - 1) * (pop - k), (it - 1) * k

    # --- Franja 1: línea de tiempo de una iteración ------------------------------
    y, h = 1.12, 0.74
    add_label(slide, 0.5, 0.86, 5.0, 0.26, [["Una iteración = ", f"{pop} solicitudes · PSO primero, GA al final"]], size=9.5, color=NAVY)
    segmentos = [
        (f"Evaluar las {pop} partículas", f"{pop} solicitudes al simulador (mérito de Deb)", NAVY, 2.55),
        ("Actualizar memorias", "pbest de cada partícula · gbest del enjambre", NAVY, 2.05),
        (f"Mover las {pop} con PSO", "velocidad con constricción · x ← x + v", NAVY, 2.1),
        (f"Reemplazar las {k} peores", "torneo, BLX-α y mutación del GA · 0 solicitudes", BROWN, 2.3),
    ]
    x = 0.5
    for i, (t1, t2, fill, w) in enumerate(segmentos):
        add_box(slide, x, y, w - 0.06, h, [t1, t2], fill=fill, size=8.5, name=f"Tiempo {i + 1}")
        if i:
            add_arrow(slide, x - 0.06, y + h / 2, x - 0.005, y + h / 2, color=fill, width=1.2)
        x += w
    # Retorno: los hijos se evalúan al inicio de la iteración siguiente.
    x_fin, x_ini, yr = 0.5 + 9.0 - 1.15, 0.5 + 1.25, y + h + 0.14
    add_arrow(slide, x_fin, y + h + 0.01, x_fin, yr, color=BROWN, head=False, dashed=True)
    add_arrow(slide, x_fin, yr, x_ini, yr, color=BROWN, head=False, dashed=True)
    add_arrow(slide, x_ini, yr, x_ini, y + h + 0.01, color=BROWN, dashed=True)
    add_label(slide, 2.0, yr + 0.02, 6.0, 0.26,
              [[f"Los {k} hijos se evalúan al inicio de la iteración siguiente, dentro de las {pop} solicitudes"]],
              size=9, color=BROWN, align=PP_ALIGN.CENTER)

    # --- Franja 2: reparto de trabajo --------------------------------------------
    y2, h2, w2 = 2.3, 1.52, 4.4
    for x2, titulo_tarjeta, color, filas in (
        (0.5, "PSO actúa sobre todo el enjambre", NAVY, [
            ["Sobre quién: ", f"las {pop} partículas, en todas las iteraciones"],
            ["Con qué: ", "su velocidad, su pbest y el gbest del enjambre"],
            ["Qué produce: ", "una posición nueva, con memoria y velocidad"],
            ["Cuánto cuesta: ", f"las {pop} solicitudes de la iteración"]]),
        (5.1, f"GA actúa sobre las {k} peores", BROWN, [
            ["Sobre quién: ", f"las {k} partículas de peor mérito en la iteración"],
            ["Con qué: ", "los pbest del enjambre; torneo k = 3, BLX-α, mutación"],
            ["Qué produce: ", f"{k} hijos con velocidad 0 y sin memoria"],
            ["Cuánto cuesta: ", "0 solicitudes; se evalúan en la siguiente"]]),
    ):
        add_box(slide, x2, y2, w2, h2, [], fill=LIGHT, name="Tarjeta " + titulo_tarjeta[:3])
        add_label(slide, x2 + 0.15, y2 + 0.06, w2 - 0.3, 0.3, [[titulo_tarjeta]], size=11.5, color=color, bold_label=False)
        tb = add_label(slide, x2 + 0.15, y2 + 0.4, w2 - 0.3, h2 - 0.45, filas, size=9)
        for p in tb.text_frame.paragraphs:
            if p.runs:
                p.runs[0].font.bold = True

    # --- Franja 3: cuentas de la corrida ------------------------------------------
    y3, h3, ancho = 3.94, 0.34, 9.0
    partes = [(iniciales, "D9D9D9", TEXT, f"{iniciales}"),
              (movidas, NAVY, "FFFFFF", f"{movidas} posiciones movidas por PSO"),
              (hijos, BROWN, "FFFFFF", f"{hijos} hijos del GA")]
    x = 0.5
    for n, fill, color, texto in partes:
        w = ancho * n / budget
        add_box(slide, x, y3, w, h3, [texto], fill=fill, color=color, size=8.5, shape=MSO_SHAPE.RECTANGLE, name="Cuenta " + texto[:6])
        x += w
    add_label(slide, 0.5, y3 + h3 + 0.02, 9.0, 0.32, [[
        f"{budget} solicitudes = ", f"{pop} iniciales + {it - 1} × {pop - k} movidas por PSO + {it - 1} × {k} hijos del GA. "
        f"Desde la segunda iteración, {pop - k} partículas siguen al enjambre y {k} vienen del GA: tres de cada cuatro evaluaciones siguen siendo del PSO."]], size=9)


def dibujar_protocolo(slide, d):
    """Los siete pasos del protocolo de comparación y, bajo cada uno, lo que se hizo en la tesis."""
    alfa, eps = d["alfa"], d["eps"]
    pasos = [
        ("1 · Diseñar", "¿Con qué reglas se corre?",
         [f"{N_INST} instancias, {N_ALG} algoritmos", f"R = {R_DISENO} réplicas ({SEMILLAS})", f"{PRESUPUESTO} solicitudes por corrida"]),
        ("2 · Preguntar", "Hipótesis antes de los datos",
         ["P1, P2 y P3 declaradas", f"Bilateral, α = {alfa}", f"Tolerancia ε = {eps}"]),
        ("3 · Explorar", "Mirar antes de contrastar",
         ["Convergencia", "Distribución de la brecha", "Shapiro–Wilk por muestra"]),
        ("4 · Elegir la prueba", "¿Cuántos? ¿Pareado?",
         ["P1: Mann–Whitney", "P2: Wilcoxon con signo", "P3: Friedman"]),
        ("5 · Cuantificar", "Tamaño de efecto e intervalo",
         ["Â12 de Vargha–Delaney", "IC bootstrap al 95 %", "Hodges–Lehmann"]),
        ("6 · Corregir", "Comparaciones múltiples",
         ["Holm por familia", f"P1: {N_INST} instancias por par", "P2: contrastes globales"]),
        ("7 · Reportar", "También lo no significativo",
         ["Símbolos +, ≈ y −", "p ajustado, efecto e IC", "Tablas y figuras desde CSV"]),
        ("Dos familias", "Contrastes planificados",
         ["Control: PSO+GA vs rival", "Confirman: padres y RANDOM", "Base: clásica vs RANDOM"]),
    ]
    w, h, gx, gy, x0, y0, cab = 2.16, 1.52, 0.12, 0.16, 0.5, 1.12, 0.36
    for k, (nombre, guia, hecho) in enumerate(pasos):
        fila, col = divmod(k, 4)
        x, y = x0 + col * (w + gx), y0 + fila * (h + gy)
        es_paso = k < 7
        add_box(slide, x, y, w, h, [], fill=LIGHT, name=f"Paso {k + 1} tarjeta")
        add_box(slide, x, y, w, cab, [nombre], fill=NAVY if es_paso else BROWN, size=11, first_size=11.5,
                name=f"Paso {k + 1} cabecera")
        add_label(slide, x + 0.08, y + cab + 0.06, w - 0.16, 0.24, [guia], size=9.5, color=BLUE if es_paso else BROWN,
                  italic=True, ajustar=True, minimo=8.0)
        add_label(slide, x + 0.08, y + cab + 0.34, w - 0.16, 0.66, hecho, size=9.5, ajustar=True, minimo=8.0)
        if es_paso and col:
            add_arrow(slide, x - gx + 0.015, y + cab / 2, x - 0.015, y + cab / 2, width=1.3)
    # Del paso 4 al 5: baja por el margen derecho y vuelve al inicio de la segunda fila.
    xd, ym = x0 + 4 * w + 3 * gx + 0.1, y0 + h + gy / 2
    add_arrow(slide, x0 + 4 * w + 3 * gx, y0 + cab / 2, xd, y0 + cab / 2, head=False, width=1.3)
    add_arrow(slide, xd, y0 + cab / 2, xd, ym, head=False, width=1.3)
    add_arrow(slide, xd, ym, x0 - 0.12, ym, head=False, width=1.3)
    add_arrow(slide, x0 - 0.12, ym, x0 - 0.12, y0 + h + gy + cab / 2, head=False, width=1.3)
    add_arrow(slide, x0 - 0.12, y0 + h + gy + cab / 2, x0 - 0.01, y0 + h + gy + cab / 2, width=1.3)
    add_label(slide, 0.5, y0 + 2 * h + gy + 0.06, 9.0, 0.25,
              ["Protocolo de la guía «Comparación estadística de algoritmos estocásticos de optimización» (E. Vega); bajo cada paso, lo que se hizo en la tesis."],
              size=8.5, color="6B7280", italic=True)


def dibujar_mapa_decision(slide, d):
    """Hipótesis y decisiones a priori arriba; abajo, el mapa de decisión aplicado a P1, P2 y P3."""
    alfa, eps = d["alfa"], d["eps"]
    add_box(slide, 0.5, 1.1, 9.0, 0.78, [], fill=LIGHT, name="Hipotesis tarjeta")
    add_label(slide, 0.65, 1.15, 8.7, 0.7, [
        ["Hipótesis: ", "H0, los algoritmos comparados tienen la misma distribución de brecha; H1, difieren (contraste bilateral)."],
        ["Fijado antes de I5–I8: ", f"α = {alfa} · tolerancia ε = {eps} del óptimo (una brecha ≤ ε cuenta como 0) · variable: brecha relativa al óptimo exacto."],
    ], size=10, ajustar=True)
    anchos = [2.0, 1.75, 1.85, 1.5, 1.6]
    hueco = (9.0 - sum(anchos)) / 4
    xs = [0.5 + sum(anchos[:k]) + k * hueco for k in range(5)]
    for x, w, cab in zip(xs, anchos, ["PREGUNTA", "¿CUÁNTOS?", "¿PAREADO?", "PRUEBA", "EFECTO Y CORRECCIÓN"]):
        add_label(slide, x, 1.95, w, 0.22, [cab], size=8.5, color="6B7280", align=PP_ALIGN.CENTER)
    filas = [
        (["P1 · En una instancia", "¿PSO+GA difiere del rival?"],
         ["2 algoritmos", f"1 instancia, {R_DISENO} corridas"],
         ["No pareado", "flujo aleatorio propio:", "muestras independientes"],
         ["Mann–Whitney"],
         ["Â12 + IC al 95 %", f"Holm: {N_INST} instancias"]),
        (["P2 · En general", f"¿y sobre las {N_INST} instancias?"],
         ["2 algoritmos", f"{N_INST} instancias, 1 mediana"],
         ["Pareado", "por instancia"],
         ["Wilcoxon", "rangos con signo"],
         ["Hodges–Lehmann", "Holm: familia"]),
        ([f"P3 · Entre los {N_ALG}", "¿hay alguna diferencia?"],
         [f"{N_ALG} algoritmos", f"{N_INST} instancias"],
         ["Bloques", "cada instancia es un bloque"],
         ["Friedman", "+ Iman–Davenport"],
         ["Si p < α: post-hoc", "diferencia crítica"]),
    ]
    y0, h, gy = 2.2, 0.66, 0.09
    for i, fila in enumerate(filas):
        y = y0 + i * (h + gy)
        for j, (x, w, lineas) in enumerate(zip(xs, anchos, fila)):
            if j == 0:
                add_box(slide, x, y, w, h, lineas, fill=NAVY, size=9, first_size=10.5, name=f"Mapa P{i + 1} pregunta")
            elif j == 3:
                add_box(slide, x, y, w, h, lineas, fill=BROWN, size=9, first_size=11, name=f"Mapa P{i + 1} prueba")
            else:
                add_box(slide, x, y, w, h, lineas, fill=LIGHT, color=TEXT, size=8.5, first_size=9.5, name=f"Mapa P{i + 1} c{j}")
            if j:
                add_arrow(slide, x - hueco + 0.01, y + h / 2, x - 0.01, y + h / 2, width=1.3)
    add_label(slide, 0.5, y0 + 3 * h + 2 * gy + 0.08, 9.0, 0.25,
              ["Siempre con tamaño de efecto: un valor p dice si hay evidencia de una diferencia, no cuánto mide."],
              size=9.5, color=NAVY, italic=True, align=PP_ALIGN.CENTER)


# --------------------------------------------------------------------------- datos
def cargar_datos(resultados: Path = RESULTS) -> dict:
    leer = lambda nombre: pd.read_csv(resultados / nombre)
    d = {}
    d["inst"] = leer("instances.csv").set_index("instance")
    d["bf"] = leer("brute_force_summary.csv").set_index("instance")
    d["codes"] = [c for c in d["inst"].index if c in d["bf"].index]
    d["sum"] = leer("algorithm_summary.csv")
    d["hyper"] = leer("algorithm_hyperparameters.csv")
    d["runs"] = leer("algorithm_runs.csv")
    d["design"] = leer("stat_design.csv").iloc[0]
    d["norm"] = leer("stat_normality.csv")
    d["p1"] = leer("stat_per_instance.csv")
    d["p2"] = leer("stat_global.csv")
    d["fried"] = leer("stat_friedman.csv").iloc[0]
    d["ranks"] = leer("stat_ranks.csv").sort_values("mean_rank").reset_index(drop=True)
    d["power"] = leer("stat_power.csv")
    # Sensibilidad a igual número de diseños únicos (scripts/analisis_estadistico.py).
    d["p2_unicos"] = leer("stat_unicos_global.csv")
    d["ranks_unicos"] = leer("stat_unicos_ranks.csv").sort_values("mean_rank").reset_index(drop=True)
    # Perfil de convergencia: rango medio en cada punto de control (scripts/analisis_estadistico.py).
    d["conv"] = leer("stat_convergencia.csv")
    # Ingeniería del óptimo, peso de dimensionar mal, validación y sensibilidad (láminas 3, 19 y 20).
    d["top10"] = leer("brute_force_top10.csv")
    d["cat"] = leer("brute_force_per_catalog.csv")
    d["bf_cmp"] = leer("brute_force_comparison.csv")
    d["valid"] = leer("validation_metrics_8760.csv")
    d["sens_agsr"] = leer("sensitivity_agsr.csv")
    d["bisiesto"] = leer("best_design_horizon_sensitivity.csv")
    d["viento"] = leer("wind_height_sensitivity.csv")

    d["alfa"] = num(d["design"]["alpha"], 2)
    d["eps"] = num(d["design"]["eps_gap_pct"], 2) + " %"
    # Conteos reales de la corrida, leídos de los datos (pueden no ser aún los del diseño).
    por_celda = d["runs"].groupby(["instance", "algorithm"]).size()
    d["replicas"] = int(por_celda.max())
    d["solicitudes"] = int(d["runs"]["n_evaluations"].max())
    d["n_alg"] = int(d["sum"]["algorithm"].nunique())
    d["n_inst"] = len(d["codes"])
    d["corridas"] = int(len(d["runs"]))
    coherente = (por_celda.nunique() == 1
                 and int(d["design"]["replicates"]) == d["replicas"]
                 and set(d["sum"]["runs"].astype(int)) == {d["replicas"]})
    completo = (d["replicas"] == R_DISENO and d["solicitudes"] == PRESUPUESTO
                and d["n_alg"] == N_ALG and d["n_inst"] == N_INST)
    d["provisional"] = not (coherente and completo)
    d["aviso"] = "DATOS PROVISIONALES · R = {} · {} solicitudes".format(d["replicas"], d["solicitudes"])
    if not coherente:
        d["aviso"] = "DATOS PROVISIONALES · CSV en transición"
    return d


def resumen(d, code, alg):
    """Fila de algorithm_summary de una instancia y un algoritmo (o None)."""
    r = d["sum"][(d["sum"]["instance"] == code) & (d["sum"]["algorithm"] == alg)]
    return r.iloc[0] if len(r) else None


def brechas_medianas(d, alg) -> list[float]:
    return [float(r["median_gap_pct"]) for r in (resumen(d, c, alg) for c in d["codes"]) if r is not None]


def duplicados(d) -> pd.DataFrame:
    """Porcentaje de solicitudes duplicadas por instancia (filas) y algoritmo (columnas)."""
    s = d["sum"].copy()
    s["share"] = 100.0 * s["mean_duplicates"] / (s["mean_duplicates"] + s["mean_unique"])
    return s.pivot_table(index="instance", columns="algorithm", values="share")


def respuesta_recorte(d) -> str:
    """Respuesta oral a si el recorte a los límites favorece a GWO, WOA y SHO (amenaza declarada)."""
    en_limite = [c for c in d["codes"]
                 if int(d["bf"].loc[c, "optimum_n_units"]) == int(d["inst"].loc[c, "max_units"])]
    gana_gwo = conteo_p1(d, H, "gwo")["-"]
    con = [c for c in gana_gwo if c in en_limite]
    sin = [c for c in gana_gwo if c not in en_limite]
    texto = ("[Si preguntan si el recorte a los límites favorece a GWO, WOA y SHO:] Es posible, y lo declaro como "
             "amenaza a la validez. Los óptimos están en la frontera del dominio: la duración más corta de batería "
             f"en todas las instancias y el máximo de electrolizadores en {enumerar(en_limite, final='e')}. Como el "
             "vector se recorta antes de decodificar, toda propuesta que se sale cae justo en ese extremo, y GWO, WOA "
             f"y SHO previsiblemente proponen más puntos fuera de rango en su fase exploratoria. GWO supera al híbrido en {len(gana_gwo)} "
             f"instancias, {len(con)} de ellas con el electrolizador en el límite")
    if sin:
        texto += f", pero también en {enumerar(sin)}, que no lo tiene"
    return texto + "; y no registré cuántas propuestas se recortan, así que no lo uso como explicación."


# ---- P1: una instancia --------------------------------------------------------------
def filas_p1(d, a, b) -> pd.DataFrame:
    t = d["p1"]
    s = t[(t["algoritmo_a"] == a) & (t["algoritmo_b"] == b)].drop_duplicates("instance").set_index("instance")
    return s.reindex([c for c in d["codes"] if c in s.index])


def conteo_p1(d, a, b) -> dict:
    s = filas_p1(d, a, b)
    c = {k: [i for i, v in s["simbolo"].items() if str(v).strip() == k] for k in ("+", "=", "-")}
    c["n"] = len(s)
    return c


def frase_p1(d, b, a=H, sujeto=True) -> str:
    """«PSO+GA frente a GA: + en 5 de 8 (I1, …), ≈ en 3, − en 0»."""
    c = conteo_p1(d, a, b)
    cuerpo = "+ en {} de {}{}, ≈ en {}, − en {}{}".format(
        len(c["+"]), c["n"], entre_parentesis(c["+"]), len(c["="]), len(c["-"]), entre_parentesis(c["-"]))
    return "{} frente a {}: {}".format(lab(a), lab(b), cuerpo) if sujeto else cuerpo


def voz_p1(d, b, a=H) -> str:
    """La misma lectura, para decirla en voz alta."""
    c = conteo_p1(d, a, b)
    n = c["n"]
    if not c["+"] and not c["-"]:
        return (f"Frente a {lab(b)}, ninguna de las {n} instancias muestra una diferencia significativa tras Holm: "
                "no hay evidencia de diferencia, que no es lo mismo que decir que son iguales.")
    sig = []
    if c["+"]:
        sig.append(f"significativamente mejor en las {n} instancias" if len(c["+"]) == n else
                   f"significativamente mejor en {len(c['+'])} de las {n} instancias{entre_parentesis(c['+'])}")
    if c["-"]:
        sig.append(f"significativamente peor en las {n} instancias" if len(c["-"]) == n else
                   "significativamente peor en {}{}{}".format(
                       len(c["-"]), "" if c["+"] else f" de las {n} instancias", entre_parentesis(c["-"])))
    texto = f"Frente a {lab(b)}, {lab(a)} es " + " y ".join(sig)
    if c["="]:
        texto += "; en {} no hay evidencia de diferencia".format(
            "la restante" if len(c["="]) == 1 else f"las {len(c['='])} restantes")
    return texto + "."


def voz_p1_grupo(d, rivales, a=H) -> str:
    """Como ``voz_p1`` para varios rivales, juntando en una sola frase los que no muestran diferencias."""
    conteos = {b: conteo_p1(d, a, b) for b in rivales}
    sin = [b for b in rivales if not conteos[b]["+"] and not conteos[b]["-"]]
    frases = [voz_p1(d, b, a) for b in rivales if b not in sin]
    if len(sin) == 1:
        frases.append(voz_p1(d, sin[0], a))
    elif sin:
        n = max(conteos[b]["n"] for b in sin)
        frases.append(f"Frente a {enumerar([lab(b) for b in sin])}, ninguna de las {n} instancias muestra una diferencia "
                      "significativa tras Holm: no hay evidencia de diferencia, que no es lo mismo que decir que son iguales.")
    return " ".join(frases)


def voz_base_grupo(d, algs=CLASICAS, base="random") -> str:
    """Cada clásica frente a la línea base, por instancia."""
    conteos = {a: conteo_p1(d, a, base) for a in algs}
    sin = [a for a in algs if not conteos[a]["+"] and not conteos[a]["-"]]
    frases = [voz_p1(d, base, a=a) for a in algs if a not in sin]
    if sin:
        frases.append("{} no {} diferencias significativas frente a {} en ninguna instancia tras Holm.".format(
            enumerar([lab(a) for a in sin]), "muestra" if len(sin) == 1 else "muestran", lab(base)))
    return " ".join(frases)


def totales_p1(d, rivales, a=H) -> dict:
    tot = {"+": 0, "=": 0, "-": 0, "n": 0}
    for b in rivales:
        c = conteo_p1(d, a, b)
        for k in ("+", "=", "-"):
            tot[k] += len(c[k])
        tot["n"] += c["n"]
    return tot


def titulo_p1(d) -> str:
    c = {b: conteo_p1(d, H, b) for b in CONFIRMATORIOS}
    tot = totales_p1(d, CONFIRMATORIOS)
    n = max(v["n"] for v in c.values())
    if tot["+"] == 0 and tot["-"] == 0:
        return "Por instancia, ninguna diferencia de PSO+GA resiste la corrección de Holm"
    if tot["-"] == 0:
        return "PSO+GA supera a RANDOM en {} de {} instancias, a GA en {} y a PSO en {}".format(
            len(c["random"]["+"]), n, len(c["ga"]["+"]), len(c["pso"]["+"]))
    return "Por instancia, PSO+GA gana {} y pierde {} de sus {} contrastes confirmatorios".format(
        tot["+"], tot["-"], tot["n"])


def mayor_efecto_p1(d, rivales, a=H):
    """Fila significativa de mayor desplazamiento de Hodges–Lehmann (o None)."""
    t = d["p1"]
    s = t[(t["algoritmo_a"] == a) & (t["algoritmo_b"].isin(rivales)) & (t["simbolo"].astype(str).str.strip() != "=")]
    s = s[s["hl_gap_pp"].notna()]
    return None if s.empty else s.loc[s["hl_gap_pp"].abs().idxmax()]


def frase_magnitud(d, rivales) -> str:
    f = mayor_efecto_p1(d, rivales)
    if f is None:
        return "ninguna diferencia resiste la corrección, así que no hay desplazamiento que reportar como efecto."
    return "el mayor desplazamiento significativo es de {} puntos porcentuales de brecha ({} CNY/kWh), frente a {} en {}.".format(
        num(abs(f["hl_gap_pp"]), 2), num(abs(f["hl_cny_per_kwh"]), 4), lab(f["algoritmo_b"]), f["instance"])


# ---- P2: en general -----------------------------------------------------------------
def fila_p2(d, a, b):
    t = d["p2"]
    s = t[(t["algoritmo_a"] == a) & (t["algoritmo_b"] == b)]
    return s.iloc[0] if len(s) else None


def veredicto_p2(f) -> str | None:
    """'mejor', 'peor' o 'sin' (sin evidencia de diferencia) para el algoritmo a del contraste."""
    if f is None:
        return None
    if not truthy(f["significativo"]):
        return "sin"
    hl = float(f["hl_pareado_gap_pp"])
    if pd.isna(hl) or hl == 0:
        hl = float(f["pierde_mediana"]) - float(f["gana_mediana"])
    return "mejor" if hl < 0 else "peor"


LECTURA_P2 = {"mejor": "{a} mejor", "peor": "{a} peor", "sin": "sin evidencia de diferencia", None: "--"}


def voz_p2(d, b, a=H) -> str:
    f = fila_p2(d, a, b)
    if f is None:
        return ""
    cierre = {"sin": "no hay evidencia de una diferencia general",
              "mejor": f"la diferencia a favor de {lab(a)} es significativa",
              "peor": f"la diferencia en contra de {lab(a)} es significativa"}[veredicto_p2(f)]
    return "Frente a {}, {} tiene mejor mediana en {} de {} instancias; con p ajustado {}, {}.".format(
        lab(b), lab(a), int(f["gana_mediana"]), int(f["n_instances"]), pvalor(f["p_value_holm"]), cierre)


def voz_p2_grupo(d, rivales, a=H) -> str:
    """Como ``voz_p2`` para varios rivales, juntando en una frase los contrastes sin evidencia de diferencia."""
    filas = {b: fila_p2(d, a, b) for b in rivales}
    sin = [b for b in rivales if veredicto_p2(filas[b]) == "sin"]
    frases = [voz_p2(d, b, a) for b in rivales if veredicto_p2(filas[b]) in ("mejor", "peor")]
    if len(sin) == 1:
        frases.append(voz_p2(d, sin[0], a))
    elif sin:
        ps = sorted(float(filas[b]["p_value_holm"]) for b in sin)
        detalle = ("el p ajustado es {} en todos".format(pvalor(ps[0])) if pvalor(ps[0]) == pvalor(ps[-1])
                   else "los p ajustados van de {} a {}".format(pvalor(ps[0]), pvalor(ps[-1])))
        frases.append("Frente a {} no hay evidencia de una diferencia general: {}.".format(
            enumerar([lab(b) for b in sin]), detalle))
    return " ".join(frases)


def frase_potencia_breve(d) -> str:
    pi = potencia(d, "instancias")
    if pi is None:
        return "la potencia es limitada."
    return "con {} instancias la potencia para un efecto mediano es {}, así que solo se detectan efectos grandes.".format(
        int(pi["n"]), num(pi["potencia_dz_0.5"], 2))


def grupos_p2(d, rivales, a=H) -> dict:
    v = {b: veredicto_p2(fila_p2(d, a, b)) for b in rivales}
    return {k: [lab(b) for b in rivales if v[b] == k] for k in ("mejor", "peor", "sin")}


def veredicto_general(d, rivales=CONFIRMATORIOS) -> str:
    """«supera a …; es superado por …; sin evidencia de diferencia frente a …» (sin sujeto)."""
    g = grupos_p2(d, rivales)
    if not g["mejor"] and not g["peor"]:
        return "sin evidencia de diferencia frente a " + enumerar(g["sin"], "ni")
    partes = []
    if g["mejor"]:
        partes.append("supera a " + enumerar(g["mejor"]))
    if g["peor"]:
        partes.append("es superado por " + enumerar(g["peor"]))
    if g["sin"]:
        partes.append("sin evidencia de diferencia frente a " + enumerar(g["sin"]))
    return "; ".join(partes)


def titulo_p2(d) -> str:
    v = veredicto_general(d)
    return "En general, " + (v if v.startswith("sin") else "PSO+GA " + v)


def frase_robustez(d, family="control") -> str:
    t = d["p2"][d["p2"]["family"] == family]
    alfa = float(d["design"]["alpha"])
    decide = lambda col: (t[col].astype(float) < alfa)
    iguales = int(((decide("p_value") == decide("p_value_relativa")) & (decide("p_value") == decide("p_value_signos"))).sum())
    return "Wilcoxon sobre el LCOE, sobre la brecha relativa y la prueba de signos toman la misma decisión (α = {} sin corregir) en {} de {} contrastes.".format(
        d["alfa"], iguales, len(t))


def voz_robustez(d, family="control") -> str:
    t = d["p2"][d["p2"]["family"] == family]
    alfa = float(d["design"]["alpha"])
    decide = lambda col: (t[col].astype(float) < alfa)
    coincide = (decide("p_value") == decide("p_value_relativa")) & (decide("p_value") == decide("p_value_signos"))
    iguales = int(coincide.sum())
    texto = ("Como control de robustez, el mismo contraste sobre la brecha relativa y la prueba de signos llevan a la misma "
             "decisión que Wilcoxon en {} de {} contrastes.").format(iguales, len(t))
    distintos = [lab(b) for b in t.loc[~coincide, "algoritmo_b"]]
    if distintos:
        texto += (" La excepción es el contraste frente a {}, donde las tres pruebas no coinciden: ese resultado es "
                  "significativo, pero no robusto, y lo presento con esa cautela.").format(enumerar(distintos))
    return texto


def respuesta_hibridacion(d) -> tuple[str, str]:
    """Respuesta a la pregunta de investigación (viñeta, frase hablada), según P2 y los rangos medios."""
    rangos = p3(d)["rangos"]
    rh, padres = rangos[H], {a: rangos[a] for a in ("pso", "ga")}
    mejor_padre = min(padres, key=padres.get)
    g = grupos_p2(d, ("pso", "ga"))
    cifras = "rango medio {} frente a {} de PSO y {} de GA".format(num(rh, 2), num(padres["pso"], 2), num(padres["ga"], 2))
    if len(g["mejor"]) == 2:
        return ("Respuesta: en este banco, PSO+GA supera en general a sus dos padres (" + cifras + ")",
                "La respuesta a la pregunta de investigación es que, en este banco, el híbrido supera a sus dos padres.")
    if rh > padres[mejor_padre]:
        lugar = "queda entre ambos" if rh < max(padres.values()) else "queda detrás de ambos"
        return ("Respuesta: con esta configuración, PSO+GA no mejora al mejor de sus padres ({}); {} ({})".format(
                    lab(mejor_padre), lugar, cifras),
                "Y la respuesta a la pregunta de investigación: con esta configuración y este presupuesto, el híbrido no "
                "mejora al mejor de sus padres, que es {}; {} por rango medio. Hibridar no fue una mejora gratuita: "
                "redistribuye un presupuesto fijo entre el enjambre y la recombinación.".format(lab(mejor_padre), lugar))
    return ("Respuesta: PSO+GA obtiene mejor rango medio que sus padres, pero la ventaja no queda establecida en general (" + cifras + ")",
            "La respuesta a la pregunta de investigación es que el híbrido obtiene mejor rango medio que sus padres, pero "
            "la ventaja no queda establecida en general.")


def potencia(d, unidad: str):
    p = d["power"][d["power"]["unidad"].astype(str).str.startswith(unidad)]
    return p.iloc[0] if len(p) else None


def frase_potencia(d) -> str:
    pi, pr = potencia(d, "instancias"), potencia(d, "replicas")
    if pi is None or pr is None:
        return "sin tabla de potencia."
    return ("con {} instancias la potencia para un efecto mediano es {} y para uno grande, {}: solo se detectan efectos de tamaño "
            "dz ≥ {}. Por instancia, con R = {}, la potencia para un efecto mediano es {}.").format(
        int(pi["n"]), num(pi["potencia_dz_0.5"], 2), num(pi["potencia_dz_0.8"], 2),
        num(pi["dz_detectable_potencia_0.8"], 2), int(pr["n"]), num(pr["potencia_dz_0.5"], 2))


# ---- P3: todos los algoritmos -------------------------------------------------------
def p3(d) -> dict:
    f, r = d["fried"], d["ranks"]
    cd = float(f["critical_difference"])
    rangos = dict(zip(r["algorithm"], r["mean_rank"].astype(float)))
    rh = rangos.get(H, float("nan"))
    algs = list(rangos)
    pares = [(a, b) for i, a in enumerate(algs) for b in algs[i + 1:]]
    return {
        "procede": truthy(f["posthoc_procede"]), "k": int(f["k_algorithms"]), "n": int(f["n_instances"]),
        "cd": cd, "rangos": rangos, "rh": rh,
        "puesto": 1 + sum(1 for v in rangos.values() if v < rh),
        "mejor": r.iloc[0]["algorithm"], "mejor_rango": float(r.iloc[0]["mean_rank"]),
        "distintos_de_h": [a for a in algs if a != H and abs(rangos[a] - rh) > cd],
        "pares_sobre_cd": sum(1 for a, b in pares if abs(rangos[a] - rangos[b]) > cd), "pares": len(pares),
    }


def titulo_p3(d) -> str:
    q = p3(d)
    if q["procede"]:
        return "Hay diferencias globales entre los {} algoritmos ({})".format(q["k"], ptxt(d["fried"]["iman_davenport_p"]))
    return "Sin evidencia de diferencias globales entre los {} algoritmos ({})".format(q["k"], ptxt(d["fried"]["iman_davenport_p"]))


def frase_friedman(d) -> str:
    f = d["fried"]
    return "χ² = {}, {}".format(num(f["friedman_chi2"], 2), ptxt(f["friedman_p"]))


def frase_iman(d) -> str:
    f = d["fried"]
    return "F({}; {}) = {}, {}".format(int(f["iman_davenport_df1"]), int(f["iman_davenport_df2"]),
                                       num(f["iman_davenport_f"], 2), ptxt(f["iman_davenport_p"]))


def frase_decision_p3(d) -> str:
    q = p3(d)
    if q["procede"]:
        return f"se rechaza H0: hay diferencias entre los {q['k']} algoritmos y procede el post-hoc."
    return f"no se rechaza H0: sin evidencia de diferencias entre los {q['k']}; el post-hoc no procede."


def frase_posthoc(d) -> str:
    q = p3(d)
    if not q["procede"]:
        return "no procede; el diagrama queda como descripción de los rangos medios, no como contraste."
    base = "{} de {} pares superan la diferencia crítica ({}); ".format(q["pares_sobre_cd"], q["pares"], num(q["cd"], 2))
    if q["distintos_de_h"]:
        return base + "PSO+GA se separa de " + enumerar([lab(a) for a in q["distintos_de_h"]]) + "."
    return base + "ningún par con PSO+GA la supera."


def frase_puesto(d) -> str:
    q = p3(d)
    texto = "rango medio {}, puesto {} de {}".format(num(q["rh"], 2), q["puesto"], q["k"])
    if q["mejor"] != H:
        texto += "; el mejor rango medio es de {} ({})".format(lab(q["mejor"]), num(q["mejor_rango"], 2))
    return texto + "."


# ---- Explorar y lectura -------------------------------------------------------------
def normalidad(d) -> tuple[int, int]:
    n = d["norm"]
    evaluables = n[n["p_value"].notna()]
    return int(evaluables["rechaza_normalidad"].map(truthy).sum()), int(len(evaluables))


def titulo_normalidad(d) -> str:
    rech, total = normalidad(d)
    if rech:
        return f"Shapiro–Wilk rechaza la normalidad en {rech} de {total} muestras"
    return "Shapiro–Wilk no rechaza la normalidad en ninguna muestra"


def frase_normalidad(d) -> str:
    rech, total = normalidad(d)
    if rech:
        return (f"rechaza la normalidad en {rech} de las {total} muestras (instancia × algoritmo, α = {d['alfa']}): "
                "se usan pruebas no paramétricas, basadas en rangos.")
    return (f"no rechaza la normalidad en ninguna de las {total} muestras; con {d['replicas']} réplicas eso no la demuestra, "
            "y se mantienen las pruebas de rangos fijadas a priori.")


def mejores_medianas(d, algs) -> dict:
    """Para cada algoritmo, instancias en las que tiene la menor brecha mediana del grupo."""
    gana = {a: [] for a in algs}
    for c in d["codes"]:
        filas = {a: resumen(d, c, a) for a in algs}
        validas = {a: float(r["median_gap_pct"]) for a, r in filas.items() if r is not None}
        if validas:
            gana[min(validas, key=validas.get)].append(c)
    return gana


def frase_mejores_medianas(d, algs) -> str:
    gana = mejores_medianas(d, algs)
    partes = ["{} en {}{}".format(lab(a), len(v), entre_parentesis(v, 3)) for a, v in gana.items() if v]
    return "menor brecha mediana del grupo: " + "; ".join(partes) + "."


def voz_mejores_medianas(d, algs) -> str:
    gana = mejores_medianas(d, algs)
    partes = ["{} en {}".format(lab(a), len(v)) for a, v in gana.items() if v]
    return "la menor brecha mediana la tiene " + enumerar(partes) + ", contando instancias."


def frase_brechas_finales(d, algs) -> str:
    return "; ".join("{} {} %".format(lab(a), rango(brechas_medianas(d, a))) for a in algs)


def lectura_convergencia(d) -> dict:
    """Tramo en que el híbrido encabeza el rango medio, orden a mitad de presupuesto y punto de
    estabilización (desde el cual ningún algoritmo se aparta más de un lugar de su puesto final)."""
    rank = d["conv"].pivot(index="n_evaluations", columns="algorithm", values="mean_rank")
    pos = d["conv"].pivot(index="n_evaluations", columns="algorithm", values="position")
    gap = d["conv"].pivot(index="n_evaluations", columns="algorithm", values="mean_median_gap_pct")
    puntos = list(rank.index)
    final, mitad = puntos[-1], max(k for k in puntos if k <= d["solicitudes"] / 2)
    lidera = [k for k in puntos if pos.loc[k, H] == 1]
    desplazamiento = (pos - pos.loc[final]).abs().max(axis=1)
    estable = next(k for k in puntos if (desplazamiento.loc[k:] <= 1).all())
    reduccion = 100 * (gap.loc[mitad] - gap.loc[final]) / gap.loc[mitad]
    return {"desde": lidera[0] if lidera else None, "hasta": lidera[-1] if lidera else None,
            "mitad": mitad, "lider_mitad": [a for a in rank.columns if pos.loc[mitad, a] == 1],
            "puesto_h_mitad": int(pos.loc[mitad, H]), "estable": estable, "reduccion": reduccion}


def titulo_convergencia(d) -> str:
    c = lectura_convergencia(d)
    if c["hasta"] is not None:
        return "PSO+GA converge primero y se estanca después de {} solicitudes".format(entero(c["hasta"]))
    g = brechas_medianas(d, H)
    if not g:
        return "Convergencia a igual número de solicitudes"
    return "PSO+GA termina entre {} y {} % sobre el óptimo".format(num(min(g), 2), num(max(g), 2))


def lectura_duplicados(d) -> dict:
    t = duplicados(d)
    medias = t.mean().sort_values(ascending=False)
    mas = medias.index[0]
    comunes = t[[H, "pso"]].dropna() if {H, "pso"} <= set(t.columns) else pd.DataFrame()
    return {"medias": medias, "mas": mas,
            "h_mas_que_pso": int((comunes[H] > comunes["pso"]).sum()) if len(comunes) else 0,
            "n": len(comunes)}


def titulo_duplicados(d) -> str:
    q = lectura_duplicados(d)
    m = q["medias"]
    if q["mas"] == H:
        return "PSO+GA es el que más repite: {} % de sus solicitudes son duplicadas".format(num(m[H], 1))
    return "{} repite {} % de sus solicitudes; PSO+GA, {} %".format(lab(q["mas"]), num(m[q["mas"]], 1), num(m.get(H, float("nan")), 1))


# --------------------------------------------------------------------------- v4: lecturas de las láminas nuevas
K1, K2, K3, K4, K5 = ("1 · CONTEXTO Y PROBLEMA", "2 · MODELO MATEMÁTICO", "3 · METAHEURÍSTICAS E HIBRIDACIÓN",
                      "4 · RESULTADOS", "5 · CONCLUSIONES")


def optimo_ing(d, code) -> pd.Series:
    """Óptimo exacto de una instancia (rango 1 de la enumeración), con sus magnitudes físicas."""
    t = d["top10"]
    return t[(t["instance"] == code) & (t["rank"] == 1)].iloc[0]


def dimensionar_mal(d) -> dict:
    """Mejor LCOE de la instancia de referencia según el tamaño del electrolizador (solo catálogos factibles)."""
    c = d["codes"][0]
    cat = d["cat"]
    g = cat[(cat["instance"] == c) & cat["has_feasible"].map(truthy)].groupby("electrolyzer_mw")["lcoe_cny_per_kwh"].min()
    opt, e_opt = float(g.min()), float(g.idxmin())
    e_lo, e_hi = float(g.index.min()), float(g.index.max())
    return {"c": c, "e_opt": e_opt, "e_lo": e_lo, "e_hi": e_hi,
            "sube_lo": 100 * (float(g[e_lo]) / opt - 1), "sube_hi": 100 * (float(g[e_hi]) / opt - 1),
            "cf": float(d["bf"].loc[c, "optimum_electrolyzer_cf"])}


def frase_dimensionar_mal(d) -> str:
    q = dimensionar_mal(d)
    partes = []
    if q["e_lo"] < q["e_opt"]:
        partes.append("un electrolizador de {} MW en vez de {} encarece el LCOE {} %".format(
            num(q["e_lo"], 0), num(q["e_opt"], 0), num(q["sube_lo"], 1)))
    if q["e_hi"] > q["e_opt"]:
        partes.append("uno de {}, solo {} %".format(num(q["e_hi"], 0), num(q["sube_hi"], 1)))
    texto = "En {}, {}. ".format(q["c"], "; ".join(partes)) if partes else ""
    return texto + "En el óptimo opera al {} de su capacidad.".format(pct(q["cf"], 0))


def estabilidad(d) -> dict:
    """Brecha mediana e IQR (en puntos de brecha) promediados sobre las instancias, por algoritmo."""
    s = d["sum"].copy()
    s["iqr_pct"] = 100 * s["iqr"] / s["instance"].map(d["bf"]["optimum_lcoe_cny_per_kwh"])
    m = s.groupby("algorithm")[["iqr_pct", "median_gap_pct"]].mean()
    o_iqr = list(m["iqr_pct"].sort_values().index)
    o_med = list(m["median_gap_pct"].sort_values().index)
    return {"m": m, "o_iqr": o_iqr, "o_med": o_med, "p_iqr": o_iqr.index(H) + 1, "p_med": o_med.index(H) + 1,
            "menos_que": [a for a in o_iqr if m.loc[a, "iqr_pct"] > m.loc[H, "iqr_pct"]],
            "mas_que": [a for a in o_iqr if m.loc[a, "iqr_pct"] < m.loc[H, "iqr_pct"]]}


def titulo_estabilidad(d) -> str:
    e = estabilidad(d)
    return "En {} corridas, PSO+GA es {}.º de {} en brecha mediana y {}.º en dispersión".format(
        d["replicas"], e["p_med"], len(e["o_med"]), e["p_iqr"])


def p2_compacto(d, rivales=CONFIRMATORIOS) -> str:
    g = grupos_p2(d, rivales)
    partes = []
    if g["mejor"]:
        partes.append("mejor que " + enumerar(g["mejor"]))
    if g["peor"]:
        partes.append("peor que " + enumerar(g["peor"]))
    if g["sin"]:
        partes.append("sin evidencia frente a " + enumerar(g["sin"]))
    return ", ".join(partes)


def balance_hibridacion(d) -> dict:
    """Qué ganó y qué no ganó el híbrido, con cifras de convergencia, P1, P2 y P3."""
    conv = lectura_convergencia(d)
    red = conv["reduccion"]
    c_rnd, c_ga = conteo_p1(d, H, "random"), conteo_p1(d, H, "ga")
    f_pso, f_ga = fila_p2(d, H, "pso"), fila_p2(d, H, "ga")
    q3 = p3(d)
    resto = totales_p1(d, RESTO_CONTROL)
    gano, no = [], []
    if conv["desde"] is not None:
        gano.append("Converge primero: es 1.º en rango medio entre {} y {} solicitudes".format(
            entero(conv["desde"]), entero(conv["hasta"])))
    if c_rnd["+"]:
        gano.append("Aprende: supera a RANDOM en {} de {} instancias".format(len(c_rnd["+"]), c_rnd["n"]))
    if c_ga["+"]:
        v_ga = veredicto_p2(f_ga)
        cola = "y también en general" if v_ga == "mejor" else "aunque en general no es significativo ({} con Holm)".format(
            ptxt(f_ga["p_value_holm"]))
        gano.append("Mejora a GA en {} de {} instancias, {}".format(len(c_ga["+"]), c_ga["n"], cola))
    no.append("Se estanca: en la segunda mitad del presupuesto su brecha baja {} %, frente a {} % en PSO".format(
        num(red[H], 0), num(red["pso"], 0)))
    v_pso = veredicto_p2(f_pso)
    if v_pso == "peor":
        no.append("Al agotar las {} solicitudes, en general es peor que su padre PSO ({} con Holm)".format(
            entero(d["solicitudes"]), ptxt(f_pso["p_value_holm"])))
    elif v_pso == "sin":
        no.append("No supera a su padre PSO en general ({} con Holm)".format(ptxt(f_pso["p_value_holm"])))
    no.append("Queda {}.º de {} por rango medio; frente a GWO, SHO y WOA: {} victorias y {} derrotas por instancia".format(
        q3["puesto"], q3["k"], resto["+"], resto["-"]))
    return {"gano": gano, "no": no, "v_pso": v_pso, "conv": conv, "q3": q3}


def filas_objetivos(d, bf_total) -> list:
    """Objetivo, evidencia calculada y estado (los estados repiten la tabla de cumplimiento de la tesis)."""
    v = d["valid"]
    clase = v["clasificacion_descriptiva"].astype(str)
    estrecha, parcial = int(clase.str.contains("estrecha").sum()), int(clase.str.contains("parcial").sum())
    residuo = float(d["top10"].loc[d["top10"]["rank"] == 1, "max_balance_residual_mw"].abs().max())
    delta_bis = float(d["bisiesto"].iloc[0]["delta_LCOE_pct"])
    vi = d["viento"]
    base_v = vi[vi["serie"].astype(str).str.contains("50 m")].iloc[0]
    alt_v = vi[~vi["serie"].astype(str).str.contains("50 m")].iloc[0]
    delta_v = 100 * (float(alt_v["LCOE_W190"]) / float(base_v["LCOE_W190"]) - 1)
    sa = d["sens_agsr"].set_index("value")
    a0 = float(d["inst"].loc[d["codes"][0], "agsr_max"])
    a1 = float(sa.index.max())
    baja = 100 * (1 - float(sa.loc[a1, "best_lcoe_cny_per_kwh"]) / float(sa.loc[a0, "best_lcoe_cny_per_kwh"]))
    cuota = d["bf"].loc[d["codes"], "feasible_share"].astype(float)
    tot = totales_p1(d, list(CONFIRMATORIOS) + list(RESTO_CONTROL))
    q3 = p3(d)
    return [
        ("1. Analizar el modelo",
         "4 decisiones (1 continua y 3 de catálogo), LCOE como objetivo y cinco restricciones; C5 solo se verifica al cerrar el año",
         "Cumplido"),
        ("2. Implementar y verificar el simulador",
         "Residuo de balance {} MW; {} de {} indicadores de Li et al. con reproducción estrecha y {} parcial (error máx. {} %)".format(
             num(residuo, 0), estrecha, len(v), parcial, num(v["error_rel_pct"].abs().max(), 1)),
         "Cumplido; reproducción parcial"),
        ("3. Evaluar los supuestos",
         "Año bisiesto: {} % en el LCOE del mejor diseño; viento a 105 m: {} % en el LCOE de W190, por eso se mantiene 50 m; LCOH redefinido".format(
             num(delta_bis, 2), num(delta_v, 0)),
         "Cumplido, alcance acotado"),
        ("4. Formular instancias con óptimo exacto",
         "{} instancias y {} diseños enumerados; la región factible va del {} al {} del dominio".format(
             d["n_inst"], entero(bf_total), pct(cuota.min(), 1), pct(cuota.max(), 1)),
         "Cumplido"),
        ("5. Implementar y comparar metaheurísticas",
         "{} algoritmos y {} corridas de {} solicitudes, con un contrato de presupuesto que ninguno puede eludir".format(
             d["n_alg"], entero(d["corridas"]), entero(d["solicitudes"])),
         "Cumplido; relativo al presupuesto"),
        ("6. Caracterizar el desempeño",
         "P1: {} +, {} ≈ y {} − en {} contrastes; P2: {}; P3: PSO+GA {}.º de {}".format(
             tot["+"], tot["="], tot["-"], tot["n"], p2_compacto(d), q3["puesto"], q3["k"]),
         "Cumplido; solo efectos grandes"),
        ("7. Determinar la sensibilidad",
         "De AGSR {} a {}, el mejor LCOE de la malla base baja {} % y los diseños factibles pasan del {} al {}".format(
             num(a0, 2), num(a1, 2), num(baja, 0), pct(sa.loc[a0, "feasible_share"], 0), pct(sa.loc[a1, "feasible_share"], 0)),
         "Cumplido, alcance acotado"),
    ]


def lectura_ingenieria(d) -> dict:
    """Magnitudes físicas del óptimo de la instancia de referencia y cómo lo alcanzan los algoritmos."""
    c = d["codes"][0]
    o, inst = optimo_ing(d, c), d["inst"].loc[c]
    ren = float(o["total_renewable_mwh"])
    cmp_ = d["bf_cmp"]
    mejor = cmp_[(cmp_["instance"] == c) & (cmp_["algorithm"] != "fuerza_bruta")].iloc[0]
    q3 = p3(d)
    opt_todas = d["top10"][d["top10"]["rank"] == 1]
    ren_todas = opt_todas["total_renewable_mwh"].astype(float)
    return {
        "c": c, "o": o, "inst": inst, "ren": ren,
        "el": float(o["total_electrolyzer_load_mwh"]), "grid": float(o["total_grid_sales_mwh"]),
        "vert": float(o["total_curtailment_mwh"]),
        "mejor_alg": mejor["algorithm"], "mejor_gap": float(mejor["brecha_pct"]),
        "gap_h": float(resumen(d, c, H)["median_gap_pct"]),
        "lider": q3["mejor"], "gap_lider": float(resumen(d, c, q3["mejor"])["median_gap_pct"]),
        "mejor_es_h": int((cmp_[cmp_["algorithm"] != "fuerza_bruta"]["algorithm"] == H).sum()),
        "duraciones": sorted(set(opt_todas["battery_duration_h"].astype(float))),
        "vert_max": float((opt_todas["total_curtailment_mwh"].astype(float) / ren_todas).max()),
        "cf": (float(opt_todas["electrolyzer_cf"].min()), float(opt_todas["electrolyzer_cf"].max())),
        "lcoh": (float(opt_todas["lcoh_cny_per_kg"].min()), float(opt_todas["lcoh_cny_per_kg"].max())),
    }


def dibujar_ingenieria(slide, d) -> dict:
    q = lectura_ingenieria(d)
    o, inst, ren = q["o"], q["inst"], q["ren"]
    filas = [["Óptimo exacto de " + q["c"], "Valor"],
             ["Eólica", "{} MW".format(num(o["wind_mw"], 1))],
             ["Fotovoltaica", "{} MW".format(num(o["pv_mw"], 1))],
             ["Electrolizador", "{} MW ({} × {} MW)".format(num(o["electrolyzer_mw"], 0), int(o["n_electrolyzer_units"]),
                                                          num(inst["electrolyzer_unit_mw"], 0))],
             ["Batería", "{} MW × {} h ({} MWh)".format(num(o["battery_mw"], 0), num(o["battery_duration_h"], 0),
                                                       num(o["battery_mwh"], 0))],
             ["Energía renovable", "{} GWh/año".format(num(ren / 1000, 1))],
             ["   → electrólisis", "{} GWh ({})".format(num(q["el"] / 1000, 1), pct(q["el"] / ren, 1))],
             ["   → venta a la red", "{} GWh ({}; tope {})".format(num(q["grid"] / 1000, 1), pct(q["grid"] / ren, 1),
                                                                 num(inst["agsr_max"], 2))],
             ["   → vertida", pct(q["vert"] / ren, 1)]]
    t = fill_table(slide, "Table 5", filas, [1.7, 2.6], font_pt=10, row_height_in=0.29, top_in=1.1)
    shape_by_name(slide, "Table 5").width = Inches(4.3)
    for i in range(1, len(filas)):
        pintar_celda(t.cell(i, 0), bold=i <= 4 or i == 5)
    tarjetas = [(entero(float(o["total_h2_kg"]) / 1000) + " t", "de H₂ al año"),
                (pct(o["electrolyzer_cf"], 1), "factor de planta del electrolizador"),
                (num(o["lcoe_cny_per_kwh"], 4), "LCOE [CNY/kWh] · función objetivo"),
                (num(o["lcoh_cny_per_kg"], 2), "LCOH [CNY/kg] · indicador de la tesis")]
    w, h, gx, gy, x0, y0 = 2.17, 0.92, 0.16, 0.12, 5.0, 1.1
    for k, (valor, texto) in enumerate(tarjetas):
        fila, col = divmod(k, 2)
        x, y = x0 + col * (w + gx), y0 + fila * (h + gy)
        add_box(slide, x, y, w, h, [], fill=LIGHT, name=f"Ingenieria tarjeta {k + 1}")
        add_label(slide, x + 0.08, y + 0.07, w - 0.16, 0.45, [[valor, ""]], size=20, color=NAVY, align=PP_ALIGN.CENTER)
        add_label(slide, x + 0.08, y + 0.53, w - 0.16, 0.34, [texto], size=9, align=PP_ALIGN.CENTER, ajustar=True, minimo=8)
    add_label(slide, 5.0, 3.12, 4.5, 0.6, [
        ["Costo anualizado: ", "{} M CNY/año.".format(num(float(o["annualized_cost_cny"]) / 1e6, 1))],
        ["LCOH = costo anualizado / masa de H₂: ", "el artículo de referencia informa dos valores distintos para el mismo caso."]],
        size=9, ajustar=True, minimo=8)
    dur = enumerar([num(x, 0) for x in q["duraciones"]], "o")
    vert = "sin vertimiento" if q["vert_max"] == 0 else "vertimiento de hasta {}".format(pct(q["vert_max"], 1))
    add_label(slide, 0.5, 3.82, 9.0, 0.92, [
        ["¿Lo encuentran los algoritmos? ",
         "en {}, la mejor de todas las corridas es de {} y queda a {} % del óptimo de la malla (W es continua; la enumeración avanza de a {} MW). "
         "Pero la mejor corrida no describe a un algoritmo: la corrida mediana de PSO+GA queda a {} % y la de {}, a {} %.".format(
             q["c"], lab(q["mejor_alg"]), num(q["mejor_gap"], 4), num(d["bf"].loc[q["c"], "wind_step_mw"], 2),
             num(q["gap_h"], 2), lab(q["lider"]), num(q["gap_lider"], 2))],
        ["En las {} instancias: ".format(d["n_inst"]),
         "batería de {} h, {}, factor de planta del {} al {} y LCOH de {} a {} CNY/kg.".format(
             dur, vert, pct(q["cf"][0], 0), pct(q["cf"][1], 0), num(q["lcoh"][0], 2), num(q["lcoh"][1], 2))]],
        size=9.5, ajustar=True, minimo=8.5)
    return q


def lectura_instancias(d) -> dict:
    """Instancias ordenadas por escala (columnas) y límite de venta a red (filas), desde los CSV.

    En cada combinación va a la matriz la instancia con menos catálogos; las demás de esa celda
    (variantes de catálogo, como I3) se describen aparte frente a su instancia base.
    """
    inst, bf, codes = d["inst"], d["bf"], d["codes"]
    tab = inst.loc[codes].copy()
    tab["share"] = bf.loc[codes, "feasible_share"].astype(float)
    tab["evaluated"] = bf.loc[codes, "evaluated"].astype(float)
    escalas = sorted(set(tab["total_capacity_mw"].astype(float)))
    limites = sorted(set(tab["agsr_max"].astype(float)), reverse=True)        # el más holgado arriba
    celdas, variantes = {}, []
    for (ctot, agsr), g in tab.groupby(["total_capacity_mw", "agsr_max"]):
        g = g.sort_values("n_catalogs")
        base = g.index[0]
        celdas[(float(ctot), float(agsr))] = base
        variantes += [(c, base) for c in g.index[1:]]
    base_cat = tab.loc[[c for c in celdas.values()], "n_catalogs"].astype(int)
    chica = tab[tab["total_capacity_mw"].astype(float) == escalas[0]].index[0]
    grande = tab[tab["total_capacity_mw"].astype(float) == escalas[-1]].index[0]
    borde = int((bf.loc[codes, "optimum_agsr"].astype(float) >= 0.99 * tab["agsr_max"].astype(float)).sum())
    return {"tab": tab, "escalas": escalas, "limites": limites, "celdas": celdas, "variantes": variantes,
            "ref": codes[0], "chica": chica, "grande": grande, "borde": borde,
            "cat_lo": int(base_cat.min()), "cat_hi": int(base_cat.max()),
            "c_min": tab["share"].idxmin(), "c_max": tab["share"].idxmax()}


def frase_variante(q, var, base) -> str:
    t = q["tab"]
    a, b = t.loc[var], t.loc[base]
    durs = ", ".join(str(x).strip() for x in str(a["durations_h"]).split("/"))
    return ("{v} = {b} con catálogo fino: módulos de {u} MW (en vez de {ub}), batería en pasos de {bs} MW y duraciones de {du} h "
            "→ {cat} catálogos por W, {r}× los de {b}.").format(
        v=var, b=base, u=num(a["electrolyzer_unit_mw"], 1).replace(",0", ""), ub=num(b["electrolyzer_unit_mw"], 0),
        bs=num(a["battery_step_mw"], 1).replace(",0", ""), du=durs, cat=entero(a["n_catalogs"]),
        r=num(float(a["n_catalogs"]) / float(b["n_catalogs"]), 0))


def dibujar_instancias(slide, d) -> dict:
    """Matriz escala × límite de venta a red con la factibilidad de cada instancia, y qué provoca cada cambio."""
    q = lectura_instancias(d)
    t = q["tab"]
    gris = "6B7280"
    # ---- Matriz ---------------------------------------------------------------------
    x0, y0, w, h, g = 1.42, 1.58, 1.32, 0.8, 0.07
    ancho = len(q["escalas"]) * w + (len(q["escalas"]) - 1) * g
    add_label(slide, x0, 1.05, ancho, 0.24, ["Capacidad renovable total"], size=9, color=gris, italic=True, align=PP_ALIGN.CENTER)
    add_label(slide, 0.5, 1.3, 0.86, 0.24, ["Venta a red"], size=8.5, color=gris, italic=True, align=PP_ALIGN.CENTER)
    for j, ctot in enumerate(q["escalas"]):
        add_label(slide, x0 + j * (w + g), 1.3, w, 0.24, [[f"{num(ctot, 0)} MW", ""]], size=11, color=NAVY, align=PP_ALIGN.CENTER)
    for i, agsr in enumerate(q["limites"]):
        y = y0 + i * (h + g)
        add_label(slide, 0.5, y + h / 2 - 0.14, 0.86, 0.28, [[f"≤ {num(agsr, 2)}", ""]], size=11, color=NAVY, align=PP_ALIGN.CENTER)
        for j, ctot in enumerate(q["escalas"]):
            x = x0 + j * (w + g)
            code = q["celdas"].get((ctot, agsr))
            if code is None:
                add_box(slide, x, y, w, h, ["sin instancia"], fill="F8F9FB", color="B0B6C3", size=8.5, first_size=8.5,
                        bold_first=False, name=f"Instancia vacia {i}{j}")
                continue
            caja = add_box(slide, x, y, w, h, [], fill=LIGHT, name=f"Instancia {code}")
            if code == q["ref"]:
                caja.line.fill.solid()
                caja.line.color.rgb = RGBColor.from_string(NAVY)
                caja.line.width = Pt(1.75)
            add_label(slide, x + 0.08, y + 0.04, 0.6, 0.3, [[code, ""]], size=15, color=NAVY)
            extras = [v for v, b in q["variantes"] if b == code]
            if extras:
                add_box(slide, x + w - 0.62, y + 0.08, 0.54, 0.22, ["+ " + ", ".join(extras)], fill=BROWN, size=8.5,
                        first_size=8.5, name=f"Variante de {code}")
            share = float(t.loc[code, "share"])
            pista = w - 0.16
            add_box(slide, x + 0.08, y + 0.36, pista, 0.09, [], fill="D9DEE8", shape=MSO_SHAPE.RECTANGLE, name=f"Pista {code}")
            add_box(slide, x + 0.08, y + 0.36, max(pista * share, 0.02), 0.09, [], fill=BLUE, shape=MSO_SHAPE.RECTANGLE,
                    name=f"Factibles {code}")
            add_label(slide, x + 0.06, y + 0.46, w - 0.1, 0.32,
                      [[pct(share, 1), " factibles"], ["{} catálogos por W".format(entero(t.loc[code, "n_catalogs"]))]],
                      size=8, color=TEXT)
            for p in slide.shapes[-1].text_frame.paragraphs:
                p.space_after = Pt(0)
    # ---- Variantes de catálogo, bajo la matriz ---------------------------------------------
    y_var = y0 + len(q["limites"]) * (h + g) + 0.05
    for k, (var, base) in enumerate(q["variantes"][:1]):
        add_box(slide, 0.5, y_var, 5.05, 0.56, [], fill="F6E7DF", name=f"Variante {var}")
        add_label(slide, 0.62, y_var + 0.06, 4.85, 0.46, [frase_variante(q, var, base)], size=9.5, ajustar=True, minimo=8.5)
    # ---- Qué cambia y qué provoca ----------------------------------------------------------
    i_ch, i_gr = t.loc[q["chica"]], t.loc[q["grande"]]
    ev = t["evaluated"]
    add_box(slide, 5.8, 1.05, 3.7, 3.67, [], fill=LIGHT, name="Instancias que cambia")
    add_label(slide, 5.95, 1.12, 3.4, 0.3, [["Qué cambia y qué provoca", ""]], size=12, color=NAVY)
    add_label(slide, 5.95, 1.5, 3.42, 3.15, [
        ["Límite de venta a red (filas): ", "estrecha o ensancha la región factible, del {} en {} al {} en {}. El óptimo usa ese límite en {} de {} instancias.".format(
            pct(t.loc[q["c_min"], "share"], 1), q["c_min"], pct(t.loc[q["c_max"], "share"], 1), q["c_max"], q["borde"], len(t))],
        ["Escala (columnas): ", "el electrolizador va de {}–{} MW en {} a {}–{} MW en {}; los catálogos por W, de {} a {}.".format(
            num(i_ch["electrolyzer_min_mw"], 0), num(i_ch["electrolyzer_max_mw"], 0), q["chica"],
            num(i_gr["electrolyzer_min_mw"], 0), num(i_gr["electrolyzer_max_mw"], 0), q["grande"],
            entero(q["cat_lo"]), entero(q["cat_hi"]))],
        ["No cambia: ", "sitio, año meteorológico, costos, despacho y el presupuesto de {} solicitudes por corrida.".format(entero(d["solicitudes"]))],
        ["Óptimo exacto en todas: ", "entre {} M y {} M diseños enumerados por instancia.".format(num(ev.min() / 1e6, 1), num(ev.max() / 1e6, 1))]],
        size=11, ajustar=True, minimo=9)
    return q


def dibujar_banco_pruebas(slide, d, bf_total) -> None:
    """A la izquierda, el banco de pruebas en cifras; a la derecha, las tres preguntas con su prueba."""
    alfa, eps = d["alfa"], d["eps"]
    c0 = d["codes"][0]
    tarjetas = [(str(d["n_inst"]), "instancias, cada una con su óptimo exacto"),
                (entero(d["corridas"]), "corridas: {} algoritmos × {} instancias × {} réplicas".format(d["n_alg"], d["n_inst"], d["replicas"])),
                (entero(d["solicitudes"]), "solicitudes por corrida, las mismas para todos"),
                (num(bf_total / 1e6, 1) + " M", "diseños enumerados por fuerza bruta")]
    w, h, gx, gy, x0, y0 = 2.0, 0.98, 0.12, 0.12, 0.5, 1.12
    for k, (valor, texto) in enumerate(tarjetas):
        fila, col = divmod(k, 2)
        x, y = x0 + col * (w + gx), y0 + fila * (h + gy)
        add_box(slide, x, y, w, h, [], fill=LIGHT, name=f"Banco tarjeta {k + 1}")
        add_label(slide, x + 0.08, y + 0.06, w - 0.16, 0.46, [[valor, ""]], size=22, color=NAVY, align=PP_ALIGN.CENTER)
        add_label(slide, x + 0.08, y + 0.53, w - 0.16, 0.42, [texto], size=9, align=PP_ALIGN.CENTER, ajustar=True, minimo=8)
    rech, total = normalidad(d)
    add_label(slide, 0.5, 3.36, 4.12, 1.36, [
        ["Contrastes planificados: ", "PSO+GA frente a cada rival (confirmatorios: sus padres y RANDOM) y cada clásica frente a RANDOM."],
        ["Respuesta: ", "brecha al óptimo exacto de cada instancia, no al mejor resultado observado."]],
        size=9.5, ajustar=True, minimo=8.5)
    add_label(slide, 4.85, 1.1, 4.65, 0.3, [["Tres preguntas, tres pruebas", ""]], size=12, color=NAVY)
    filas = [(["P1 · En una instancia", "¿PSO+GA difiere del rival?"], ["Mann–Whitney", f"Â12 · Holm ({d['n_inst']} inst.)"]),
             (["P2 · En general", f"¿y sobre las {d['n_inst']} instancias?"], ["Wilcoxon", "pareado · Holm"]),
             ([f"P3 · Entre los {d['n_alg']}", "¿hay alguna diferencia?"], ["Friedman", "Iman–Davenport · Nemenyi"])]
    yq, hq, gq = 1.48, 0.74, 0.11
    for i, (pregunta, prueba) in enumerate(filas):
        y = yq + i * (hq + gq)
        add_box(slide, 4.85, y, 2.55, hq, pregunta, fill=NAVY, size=9, first_size=10.5, name=f"Banco P{i + 1} pregunta")
        add_arrow(slide, 7.41, y + hq / 2, 7.54, y + hq / 2, width=1.3)
        add_box(slide, 7.55, y, 1.95, hq, prueba, fill=BROWN, size=8.5, first_size=10.5, name=f"Banco P{i + 1} prueba")
    add_label(slide, 4.85, yq + 3 * hq + 2 * gq + 0.08, 4.65, 0.62, [
        ["Fijado a priori: ", f"bilateral, α = {alfa}; brechas ≤ ε = {eps} cuentan como 0. "
                              f"Pruebas de rangos: Shapiro–Wilk rechaza la normalidad en {rech} de {total} muestras."]],
        size=9, ajustar=True, minimo=8)


# --------------------------------------------------------------------------- construcción
def main(argv=None) -> None:
    global NOTAS_MODELO, FIGS_PRES
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--resultados", type=Path, default=RESULTS, help="carpeta con los CSV del experimento")
    parser.add_argument("--figuras", type=Path, default=FIGS_PRES, help="carpeta con las figuras pres_*.png")
    parser.add_argument("--salida", type=Path, default=DESTINO, help="archivo .pptx de salida")
    args = parser.parse_args(argv)
    FIGS_PRES = args.figuras

    d = cargar_datos(args.resultados)
    codes, bf, inst = d["codes"], d["bf"], d["inst"]
    etiqueta = {c: acentuar(inst.loc[c, "label"]) for c in codes}
    alfa, eps = d["alfa"], d["eps"]
    replicas, solicitudes = d["replicas"], d["solicitudes"]
    bf_total = int(bf.loc[codes, "evaluated"].sum())
    paso_w = num(bf.loc[codes, "wind_step_mw"].min(), 2)
    cuota = bf.loc[codes, "feasible_share"].astype(float)
    borde = int((bf.loc[codes, "optimum_agsr"].astype(float) >= 0.99 * inst.loc[codes, "agsr_max"].astype(float)).sum())
    # Costo de la enumeración frente al de una corrida: respuesta a «¿para qué metaheurísticas?»
    bf_seg = bf.loc[codes, "elapsed_s"].astype(float)
    bf_min_lo, bf_min_hi = entero(bf_seg.min() / 60), entero(bf_seg.max() / 60)
    seg_corrida = num(d["runs"]["elapsed_s"].median(), 1)
    ref_bf = bf.loc[codes[0]]
    dias_2d = entero(float(ref_bf["elapsed_s"]) * float(ref_bf["wind_values"]) / 86400)
    veces_lo = entero(bf.loc[codes, "evaluated"].min() / solicitudes)
    veces_hi = entero(bf.loc[codes, "evaluated"].max() / solicitudes)
    c0 = codes[0]
    i0 = inst.loc[c0]

    prs = Presentation(str(ORIGEN))
    orig = list(prs.slides)
    S = lambda n: orig[n - 1]
    NOTAS_MODELO = S(1).notes_slide

    def blanca():
        """Lámina con antetítulo, título y banda inferior, sin contenido (molde: la 23 del avance)."""
        s = duplicate_slide(prs, S(23))
        delete_shapes(s, ("Rounded Rectangle 5", "TextBox 6", "TextBox 7", "Rounded Rectangle 8", "TextBox 9", "TextBox 10"))
        return s

    def tabla():
        """Lámina con una tabla a todo el ancho y una caja de texto al pie (molde: la 26 del avance)."""
        return duplicate_slide(prs, S(26))

    # ----------------------------------------------------------- duplicados (antes de editar los moldes)
    s_hibrido, s_aporte = duplicate_slide(prs, S(23)), duplicate_slide(prs, S(23))
    s_modelo, s_dif, s_banco, s_ecuaciones = blanca(), blanca(), blanca(), blanca()
    s_pipe_alg, s_pipe_detalle = blanca(), blanca()
    s_protocolo, s_mapa = blanca(), blanca()
    s_instancias, s_ing, s_objetivos = tabla(), tabla(), tabla()
    s_justas = duplicate_slide(prs, S(5))
    s_conv, s_brecha, s_a12, s_p3, s_lectura = blanca(), blanca(), blanca(), blanca(), blanca()
    s_p1_tabla, s_p2 = tabla(), tabla()
    s_calidad = {c: tabla() for c in codes}
    s_resto, s_base = blanca(), blanca()
    s_rangos = tabla()

    # ======================================================================================
    # PORTADA E ÍNDICE
    # ======================================================================================
    # ==== 1. PORTADA
    s = S(1)
    set_text(s, "TextBox 7", [["Defensa de Proyecto de ", "Título"]])
    set_notes(s, "[0:20] Buenos días. Mi nombre es Luciano Oliva y presento mi proyecto de título. El trabajo compara "
                 f"{N_ALG} metaheurísticas, entre ellas un híbrido de PSO con operadores genéticos, en el dimensionamiento de un "
                 "sistema renovable que produce hidrógeno verde, usando instancias cuyo óptimo exacto conozco.")

    # ==== 2. ÍNDICE (5 bloques)
    s = S(2)
    filas = [("TextBox 8", "TextBox 9", "Contexto y problema", "Hidrógeno verde, intermitencia y el costo de dimensionar mal."),
             ("TextBox 13", "TextBox 14", "Modelo matemático", "Sistema, objetivo, restricciones, instancias y por qué no basta lo exacto."),
             ("TextBox 18", "TextBox 19", "Metaheurísticas e hibridación", "Siete competidores y el híbrido PSO+GA: qué corrige y cómo opera."),
             ("TextBox 23", "TextBox 24", "Resultados", "Convergencia, estabilidad, pruebas estadísticas y el óptimo en ingeniería."),
             ("TextBox 28", "TextBox 29", "Conclusiones", "Respuesta a cada objetivo, qué aportó la hibridación y trabajo futuro.")]
    for a, b, t, sub in filas:
        set_text(s, a, t)
        set_text(s, b, sub)
        encoger(shape_by_name(s, b), 0.57, 9.0)
    set_notes(s, "[0:20] Cinco bloques: el contexto y el problema; el modelo matemático; las metaheurísticas y el híbrido; "
                 "los resultados, que son el núcleo; y las conclusiones, donde respondo cada objetivo. Después del cierre hay "
                 "láminas de respaldo con las ecuaciones, los hiperparámetros y la sensibilidad.")

    # ======================================================================================
    # BLOQUE 1 · CONTEXTO Y PROBLEMA
    # ======================================================================================
    # ==== 3. CONTEXTO, COSTO DE DIMENSIONAR MAL Y PREGUNTA (ex 4)
    s = S(4)
    qd = dimensionar_mal(d)
    titulo(s, K1, "Hidrógeno verde con un recurso intermitente")
    set_text(s, "TextBox 6", "Hidrógeno verde con recurso variable")
    set_text(s, "TextBox 7", "Viento y sol alimentan un electrolizador, pero no coinciden en el tiempo: una batería suaviza la entrega y el excedente se vende a la red.")
    set_text(s, "TextBox 9", "Dimensionar mal cuesta")
    set_text(s, "TextBox 10", frase_dimensionar_mal(d))
    set_text(s, "TextBox 12", "El desafío es de búsqueda")
    set_text(s, "TextBox 13", "Cada diseño se evalúa simulando un año hora a hora: sin fórmula ni gradiente, es terreno de metaheurísticas.")
    for caja in ("TextBox 7", "TextBox 10", "TextBox 13"):
        encoger(shape_by_name(s, caja), 0.8, 9.5)
    set_text(s, "TextBox 15", "Pregunta de investigación")
    set_text(s, "TextBox 16", "¿Aporta algo hibridar PSO y GA?")
    set_text(s, "TextBox 17", [f"Con el mismo presupuesto, pequeño, de {PRESUPUESTO} solicitudes por corrida, ¿un híbrido PSO+GA llega al óptimo exacto con más fiabilidad que PSO, que GA y que la búsqueda aleatoria?",
                               f"Banco de pruebas: el sistema WPEB de Li et al. (2024), en {N_INST} instancias.",
                               "Foco: las metaheurísticas y cómo se comparan."])
    set_notes(s, "[1:20] El hidrógeno verde se produce por electrólisis con electricidad renovable. El viento y el sol son "
                 "intermitentes y no coinciden en el tiempo, así que el sistema combina eólica, fotovoltaica, un electrolizador "
                 "y una batería, y vende a la red lo que sobra, con un tope anual. Dimensionar es decidir cuánto instalar de "
                 f"cada componente, y equivocarse cuesta, pero no de forma simétrica: en {qd['c']}, con el electrolizador más "
                 f"chico que admite un diseño factible, {num(qd['e_lo'], 0)} megavatios, el mejor costo sube un {num(qd['sube_lo'], 1)} "
                 f"por ciento; con {num(qd['e_hi'], 0)} megavatios, apenas un {num(qd['sube_hi'], 1)}. Y aun en el óptimo el "
                 f"electrolizador trabaja al {pct(qd['cf'], 0).replace(' %', ' por ciento')} de su capacidad, porque el recurso es "
                 "intermitente. Lo que me interesa como informático es que cada diseño se evalúa simulando un año completo, "
                 "hora a hora: no hay fórmula ni gradiente. Por eso la pregunta de investigación es de método: con el mismo "
                 f"presupuesto pequeño de {PRESUPUESTO} solicitudes por corrida, ¿un híbrido de PSO y GA llega al óptimo exacto "
                 "con más fiabilidad que sus dos padres y que una búsqueda aleatoria? Por fiabilidad entiendo la distribución "
                 "de la brecha final en corridas independientes. El banco de pruebas es el sistema publicado por Li y "
                 "colaboradores en 2024.")

    # ==== 4. OBJETIVOS (ex 7)
    s = S(7)
    titulo(s, K1, "Objetivo general y objetivos específicos")
    set_text(s, "TextBox 6", "Desarrollar y validar un marco metodológico para implementar y comparar metaheurísticas, clásicas e híbridas, en el dimensionamiento óptimo de sistemas renovables con hidrógeno verde, sustentando las conclusiones en evidencia experimental replicada y auditable.")
    set_text(s, "TextBox 7", "El problema")
    set_text(s, "TextBox 8", ["1. Analizar el modelo: variables, objetivo y restricciones",
                              "2. Implementar y verificar el simulador",
                              "3. Evaluar críticamente sus supuestos",
                              "4. Formular instancias con su óptimo exacto"])
    set_text(s, "TextBox 9", "El método y la comparación")
    set_text(s, "TextBox 10", ["5. Implementar y comparar metaheurísticas clásicas y un híbrido PSO+GA, con presupuesto idéntico y frente a una línea base no informada"])
    set_text(s, "TextBox 11", "La evidencia")
    set_text(s, "TextBox 12", ["6. Caracterizar el desempeño con estadística descriptiva, contrastes planificados y tamaños de efecto",
                               "7. Determinar la sensibilidad a restricciones y supuestos de datos"])
    set_notes(s, "[0:50] El objetivo general es desarrollar y validar un marco metodológico para implementar y comparar "
                 "metaheurísticas, clásicas e híbridas, en este problema, con conclusiones sustentadas en evidencia replicada "
                 "y auditable. Los siete objetivos específicos se agrupan en tres. Los cuatro primeros construyen el problema: "
                 "analizar el modelo, implementar y verificar el simulador, evaluar sus supuestos y formular instancias con su "
                 "óptimo exacto. El quinto es la comparación de las metaheurísticas y el híbrido, con el mismo presupuesto y "
                 "frente a una línea base. Y los dos últimos son la evidencia: caracterizar el desempeño con estadística y medir "
                 "la sensibilidad. Al final respondo cada uno con su evidencia.")

    # ======================================================================================
    # BLOQUE 2 · MODELO MATEMÁTICO
    # ======================================================================================
    # ==== 5. EL SISTEMA Y SUS CUATRO DECISIONES (ex 9)
    s = S(9)
    titulo(s, K2, "El sistema y sus cuatro decisiones")
    set_text(s, "TextBox 7", "W (continua)")
    set_text(s, "TextBox 10", "P = Ctot − W")
    set_text(s, "TextBox 15", "nE módulos → H₂")
    set_text(s, "TextBox 18", "BP y duración k")
    set_text(s, "TextBox 21", "venta ≤ AGSRmáx")
    set_text(s, "TextBox 27", [["Despacho horario: ", "prioridad fija; la energía va primero al electrolizador, el excedente carga la batería y el resto se vende a la red."],
                               ["Cada simulación entrega: ", "LCOE, AGSR, H₂ producido y factor de planta."]])
    set_text(s, "TextBox 29", "Variables de decisión")
    set_text(s, "TextBox 30", "x = (W, nE, BP, k)")
    set_text(s, "TextBox 31", [["1 continua + 3 de catálogo", "  → {} catálogos por W".format(entero(i0["n_catalogs"]))]])
    set_text(s, "TextBox 32", f"Dominio en {c0}")
    durs = ", ".join(str(x).strip() for x in str(i0["durations_h"]).split("/"))
    set_text(s, "TextBox 33", [["W", " ", "∈ [0, {c}] MW eólica; la FV completa: P = {c} − W".format(c=num(i0["total_capacity_mw"], 0))],
                               ["nE", " ", "∈ {{{}, …, {}}} módulos de {} MW → E = {}–{} MW".format(
                                   int(i0["min_units"]), int(i0["max_units"]), num(i0["electrolyzer_unit_mw"], 0),
                                   num(i0["electrolyzer_min_mw"], 0), num(i0["electrolyzer_max_mw"], 0))],
                               ["BP", " ", "∈ {{0, {}, …, {}}} MW de potencia de batería".format(
                                   num(i0["battery_step_mw"], 0), num(i0["battery_max_mw"], 0))],
                               ["k", " ", "duración de la batería ∈ {{{}}} h".format(durs)]])
    encoger(shape_by_name(s, "TextBox 33"), 1.25, 9.0)
    set_notes(s, "[1:00] Este es el sistema. Una capacidad renovable total fija se reparte entre eólica y fotovoltaica; todo "
                 "llega a un bus que alimenta primero al electrolizador; el excedente carga la batería y el resto se vende a "
                 "la red. Las decisiones son cuatro: la capacidad eólica, que es continua, y con ella queda fijada la "
                 f"fotovoltaica; el número de módulos del electrolizador, de {num(i0['electrolyzer_unit_mw'], 0)} megavatios cada "
                 f"uno; la potencia de la batería, en pasos de {num(i0['battery_step_mw'], 0)}; y su duración, de una lista. Una "
                 f"continua y tres de catálogo: {entero(i0['n_catalogs'])} catálogos por cada valor de W. Cada simulación del año "
                 "entrega el costo, la fracción vendida a la red, el hidrógeno producido y el factor de planta.")

    # ==== 6. EL MODELO EN UNA VISTA (lámina en blanco + figura)
    s = s_modelo
    titulo(s, K2, "El modelo en una vista: minimizar el LCOE con cinco restricciones")
    add_fig(s, "pres_modelo.png", 0.5, 1.05)
    for x, cab, texto in ((0.5, "Confiabilidad sin LPSP",
                           "No hay una demanda que abastecer: la confiabilidad entra como balance exacto en cada hora (C1) y como tope anual de venta a la red (C5)."),
                          (5.1, "Caja negra",
                           "C1 y C4 los impone el despacho; C2 y C3, el dominio; C5 solo se conoce al terminar el año. Dos diseños se comparan por reglas de Deb: factibilidad y luego LCOE.")):
        add_box(s, x, 3.72, 4.4, 1.0, [], fill=LIGHT, name="Modelo tarjeta " + cab[:5])
        add_label(s, x + 0.15, 3.77, 4.1, 0.28, [[cab, ""]], size=11, color=NAVY)
        add_label(s, x + 0.15, 4.06, 4.1, 0.62, [texto], size=9.5, ajustar=True, minimo=8.5)
    set_notes(s, "[1:10] El modelo en una vista. Se minimiza el costo nivelado de la energía, el LCOE: el costo anualizado "
                 "del sistema dividido por la energía útil del año, la que va al electrolizador más la vendida. Las "
                 "restricciones son cinco. C1, el balance de potencia en cada hora. C2, la capacidad renovable total fija. C3, "
                 "el tamaño del electrolizador. C4, la operación: el estado de carga y la potencia de la batería, y la carga "
                 "mínima del electrolizador. Y C5, la venta anual a la red no puede superar un tope. Una aclaración: no uso "
                 "una probabilidad de pérdida de carga, porque no hay una demanda que abastecer; la confiabilidad entra como "
                 "balance exacto y como tope de venta. Lo importante para el optimizador es la columna de la derecha: C1 y C4 "
                 "las impone el despacho, C2 y C3 el dominio, pero C5 solo se sabe al terminar de simular el año. Es una caja "
                 "negra con una restricción que se verifica a posteriori, y dos diseños se comparan con las reglas de Deb: "
                 "primero factibilidad, después costo.")

    # ==== 7. OCHO INSTANCIAS: EN QUÉ SE DIFERENCIAN (lámina en blanco + formas)
    s = s_dif
    titulo(s, K2, "{} instancias: una variación por vez respecto de {}".format(d["n_inst"], c0))
    qi = dibujar_instancias(s, d)
    ti = qi["tab"]
    var_txt = ""
    if qi["variantes"]:
        var, base = qi["variantes"][0]
        var_txt = (f" Y {var} es {base} con catálogos más finos: el mismo sistema con un espacio discreto "
                   f"{num(float(ti.loc[var, 'n_catalogs']) / float(ti.loc[base, 'n_catalogs']), 0)} veces mayor.")
    set_notes(s, f"[1:00] Para comparar algoritmos no basta una instancia: armé {d['n_inst']}, todas variaciones de {c0}, "
                 f"la de referencia, con {num(ti.loc[c0, 'total_capacity_mw'], 0)} megavatios y un límite de venta a la red de "
                 f"{num(ti.loc[c0, 'agsr_max'], 2)}. La matriz las ordena por lo que cambia. Las filas cambian el límite de venta "
                 f"a la red, y con él la región factible: en {qi['c_max']}, el {pct(ti.loc[qi['c_max'], 'share'], 0).replace(' %', '')} "
                 f"por ciento de los diseños es factible; en {qi['c_min']}, solo el {pct(ti.loc[qi['c_min'], 'share'], 1).replace(' %', '')}. "
                 "Las columnas cambian la escala de la planta, y con ella el rango del electrolizador y el número de "
                 f"catálogos, de {entero(qi['cat_lo'])} a {entero(qi['cat_hi'])} por cada valor de W." + var_txt
                 + " Lo demás no cambia: sitio, año, costos, despacho y presupuesto. Así, si un algoritmo se comporta "
                 "distinto en una instancia, la causa está declarada. Y cada una tiene su óptimo exacto, que es lo que veremos "
                 "en la lámina siguiente.")

    # ==== 7. POR QUÉ NO BASTA UN MÉTODO EXACTO (ex 5)
    s = S(5)
    c_min, c_max = cuota.idxmin(), cuota.idxmax()
    titulo(s, K2, "Por qué no basta un método exacto")
    set_text(s, "TextBox 6", "8.760 h")
    set_text(s, "TextBox 7", "Evaluación costosa")
    set_text(s, "TextBox 8", "Cada diseño exige simular el año hora a hora: la batería acopla una hora con la siguiente. Sin gradiente, y con una variable continua junto a tres de catálogo.")
    set_text(s, "TextBox 10", pct(cuota.min(), 1))
    set_text(s, "TextBox 11", "Factibilidad estrecha")
    set_text(s, "TextBox 12", f"de los diseños cumple el límite de venta a red en {c_min}; en {c_max}, {pct(cuota.max(), 1)}. "
                              f"En {borde} de {len(codes)} instancias el óptimo usa más del 99 % de ese límite.")
    set_text(s, "TextBox 14", num(float(ref_bf["evaluated"]) / 1e6, 1) + " M")
    set_text(s, "TextBox 15", "La enumeración no escala")
    set_text(s, "TextBox 16", f"diseños en {c0}, y entre {bf_min_lo} y {bf_min_hi} min por instancia. Con una segunda variable continua, solo {c0} tomaría unos {dias_2d} días.")
    set_text(s, "TextBox 17", [["Fuerza bruta = regla de medir, no alternativa: ",
                                f"una corrida usa {solicitudes} solicitudes, entre {veces_lo} y {veces_hi} veces menos, y tarda unos {seg_corrida} s."]])
    encoger(shape_by_name(s, "TextBox 17"), 0.78, 10.0)
    set_notes(s, "[1:00] ¿Por qué no resolverlo de forma exacta? Primero, evaluar es caro: cada diseño exige simular las "
                 "8.760 horas, sin gradiente, y el dominio mezcla una variable continua con tres de catálogo. Segundo, la "
                 f"región factible es estrecha: en {c_min} solo {pct(cuota.min(), 1)} de los diseños cumple el límite de venta a "
                 f"la red, y en {borde} de las {len(codes)} instancias el óptimo queda pegado a ese límite. Tercero, la "
                 "enumeración no escala: aquí es posible solo porque hay una variable continua y catálogos pequeños, y aun así "
                 f"son unos {num(float(ref_bf['evaluated']) / 1e6, 1)} millones de diseños y entre {bf_min_lo} y {bf_min_hi} "
                 "minutos por instancia. Con una segunda variable continua, por ejemplo liberando la capacidad total, solo "
                 f"{c0} tomaría unos {dias_2d} días. Por eso uso la fuerza bruta como regla de medir, para conocer el óptimo, y "
                 f"no como alternativa: una corrida usa {solicitudes} solicitudes, entre {veces_lo} y {veces_hi} veces menos, y "
                 f"tarda unos {seg_corrida} segundos.")

    # ======================================================================================
    # BLOQUE 3 · METAHEURÍSTICAS E HIBRIDACIÓN
    # ======================================================================================
    # ==== 8. COMPETIDORES Y CONTRATO COMÚN (ex 12)
    s = S(12)
    titulo(s, K3, "Siete competidores bajo un mismo contrato")
    for caja, valor, leyenda in (("TextBox 5", str(N_ALG), "algoritmos en competencia"),
                                 ("TextBox 7", str(len(CLASICAS)), "metaheurísticas clásicas"),
                                 ("TextBox 9", "1", "híbrido: PSO+GA"),
                                 ("TextBox 11", "1", "línea base aleatoria"),
                                 ("TextBox 13", str(PRESUPUESTO), "solicitudes por corrida")):
        set_text(s, caja, valor)
        set_text(s, "TextBox " + str(int(caja.split()[1]) + 1), leyenda)
    set_text(s, "TextBox 15", "Los siete competidores")
    competidores = [("gwo", "Tres líderes guían la manada"), ("pso", "Memoria personal y social"),
                    ("ga", "Torneo, cruce BLX-α y mutación"), ("sho", "Agrupación dinámica de hienas"),
                    ("woa", "Cerco, exploración y espiral"), ("pso_ga", "PSO con inyección genética (híbrido)"),
                    ("random", "Línea base sin aprendizaje")]
    filas12 = [("Oval 16", "TextBox 17", "TextBox 18"), ("Oval 19", "TextBox 20", "TextBox 21"),
               ("Oval 22", "TextBox 23", "TextBox 24"), ("Oval 25", "TextBox 26", "TextBox 27"),
               ("Oval 28", "TextBox 29", "TextBox 30"), ("Oval 31", "TextBox 32", "TextBox 33")]
    filas12.append(tuple(clonar(s, nombre, nuevo=nombre + " bis").name for nombre in filas12[-1]))
    for k, ((oval, caja_nombre, caja_desc), (alg, desc)) in enumerate(zip(filas12, competidores)):
        y = 2.6 + 0.29 * k
        punto = shape_by_name(s, oval)
        punto.top = Inches(y + 0.04)
        punto.fill.solid()
        punto.fill.fore_color.rgb = RGBColor.from_string(COLOR_ALG[alg])
        for nombre, texto in ((caja_nombre, lab(alg)), (caja_desc, desc)):
            caja = shape_by_name(s, nombre)
            caja.top = Inches(y)
            set_paragraphs(caja, [texto])
    set_text(s, "TextBox 35", "El mismo contrato para todos")
    set_text(s, "TextBox 36", ["El mismo simulador y la misma función objetivo",
                               "La misma codificación del dominio mixto",
                               f"{PRESUPUESTO} solicitudes por corrida; los duplicados cuentan",
                               "Factibilidad por reglas de Deb, sin penalizaciones",
                               "Hiperparámetros canónicos, fijados a priori"])
    set_notes(s, "[1:00] El panorama de las metaheurísticas base. Son cinco clásicas de población: GWO, PSO, GA, SHO y WOA; "
                 "PSO y GA son los padres del híbrido. Y una búsqueda aleatoria, RANDOM, como línea base: sin ella no se "
                 "puede saber si un algoritmo aprende o solo muestrea. Los colores de esta lista son los de todos los gráficos. "
                 "Los siete trabajan bajo el mismo contrato: el mismo simulador, la misma codificación, "
                 f"{PRESUPUESTO} solicitudes por corrida contando los diseños repetidos, factibilidad por reglas de Deb e "
                 "hiperparámetros canónicos fijados antes de ver resultados. Lo único que cambia es el operador de búsqueda. "
                 "[Si preguntan por qué GWO, WOA y SHO, si se los ha criticado como metáforas sin novedad:] Es una crítica "
                 "conocida: Sörensen en 2015 y, en 2023, Camacho-Villalón, Dorigo y Stützle, que muestran que GWO y WOA "
                 "reutilizan ideas de PSO. Por eso no los incluyo por su metáfora, sino por sus mecanismos, y los evalúo con el "
                 "mismo presupuesto, la misma línea base y el óptimo exacto.")

    # ==== 9. EL HÍBRIDO 1/2: QUÉ DEBILIDAD CORRIGE (molde 23)
    s = s_hibrido
    titulo(s, K3, "El híbrido PSO+GA: qué debilidad pretende corregir")
    for nombre in ("Rounded Rectangle 5", "Rounded Rectangle 8"):
        shape_by_name(s, nombre).height = Inches(2.5)
    set_text(s, "TextBox 6", "PSO: explota rápido, pero se estanca")
    set_text(s, "TextBox 7", ["Memoria personal (pbest) y social (gbest): avanza rápido hacia lo mejor conocido",
                              "Debilidad: el enjambre se contrae y deja de generar candidatos lejanos",
                              f"Se conserva su bucle completo: {POB} partículas y constricción de Clerc–Kennedy"])
    set_text(s, "TextBox 9", "GA: explora, pero sin dirección")
    set_text(s, "TextBox 10", ["Torneo, cruce BLX-α y mutación gaussiana generan candidatos nuevos",
                               "Debilidad: no tiene una memoria direccional que acelere el avance",
                               "Se toman sus tres operadores, con los mismos valores del GA puro"])
    for nombre in ("TextBox 7", "TextBox 10"):
        caja = shape_by_name(s, nombre)
        caja.height = Inches(1.9)
        set_size(caja, 12)
        encoger(caja, 1.9, 10)
    pct_hijos = pct((ITER - 1) * HIJOS / PRESUPUESTO, 0)
    add_box(s, 0.5, 3.74, 9.0, 0.98, [], fill=BROWN, name="Hibrido franja")
    add_label(s, 0.7, 3.82, 8.6, 0.84, [
        ["Hipótesis de PSO+GA: ", f"en cada iteración, las {HIJOS} peores partículas se reemplazan por hijos del GA. El enjambre "
                                  f"sigue explotando y los hijos reinyectan diversidad: {pct_hijos} de las solicitudes son hijos y el resto sigue al enjambre."]],
        size=12, color="FFFFFF", ajustar=True, minimo=10)
    set_notes(s, "[1:10] ¿Por qué hibridar PSO y GA? Porque fallan de formas complementarias. PSO explota rápido: cada "
                 "partícula recuerda su mejor posición y la del enjambre, y avanza hacia ellas. Su debilidad es que el enjambre "
                 "se contrae alrededor de lo mejor conocido y deja de generar candidatos lejanos: se estanca. GA explora: el "
                 "cruce y la mutación generan candidatos nuevos, pero no tiene una memoria direccional que acelere el avance. "
                 "La hipótesis del híbrido es que inyectar diversidad estructurada dentro del enjambre corrige el estancamiento "
                 f"sin perder la velocidad. Concretamente, en cada iteración las {HIJOS} peores partículas se reemplazan por "
                 f"hijos del GA. Así se reparte el presupuesto: {pct_hijos.replace(' %', ' por ciento')} de las solicitudes son "
                 "hijos y el resto sigue al enjambre. Y ningún padre se modifica: mismos hiperparámetros que sus versiones "
                 "puras, así que frente a PSO la comparación funciona como una ablación en bloque, y la diferencia no puede "
                 "venir de un reajuste.")

    # ==== 10. EL HÍBRIDO 2/2: FLUJO (lámina en blanco + formas)
    s = s_pipe_alg
    titulo(s, K3, "Cómo opera PSO+GA en cada iteración")
    dibujar_pipeline_psoga(s)
    set_notes(s, "[1:20] El diagrama muestra en qué etapa actúa cada uno y qué información se pasan. Arriba, en azul, el "
                 f"bucle de PSO sin cambios: se inicializan {POB} partículas; se evalúa cada una decodificando el vector y "
                 "simulando el año, lo que cuenta una solicitud; se actualizan la memoria personal y la global; y las "
                 "partículas se mueven. Abajo, en marrón, lo que añade el híbrido: se toman las "
                 f"{HIJOS} partículas de peor mérito y se eligen padres por torneo sobre las mejores posiciones personales. Es "
                 "decir, el GA recibe del enjambre su memoria; cruza con BLX-alfa, muta con la gaussiana del GA y devuelve "
                 f"{HIJOS} hijos que reemplazan a las peores, con velocidad cero y sin memoria. Los hijos se evalúan al inicio "
                 f"de la iteración siguiente, dentro de las mismas {POB} solicitudes. El ciclo termina al completar exactamente "
                 f"{PRESUPUESTO} solicitudes, las mismas que el PSO puro, y un contrato de presupuesto impide pedir una más.")

    # ======================================================================================
    # BLOQUE 4 · RESULTADOS
    # ======================================================================================
    # ==== 11. PROTOCOLO EN 7 PASOS (lámina en blanco + formas)
    s = s_protocolo
    titulo(s, K4 + " · PROTOCOLO", "Siete pasos para separar el algoritmo del azar")
    dibujar_protocolo(s, d)
    set_notes(s, "[0:50] Antes de los resultados, cómo se compara. Sigo el protocolo de siete pasos de la guía de comparación "
                 "estadística de algoritmos estocásticos de mi profesor guía: diseñar, preguntar, explorar, elegir la prueba, "
                 "cuantificar con un tamaño de efecto, corregir por comparaciones múltiples con Holm y reportar todo, también lo "
                 f"no significativo. Las hipótesis, alfa {alfa} y la tolerancia de {eps} se fijaron antes de correr las "
                 "instancias nuevas, I5 a I8. Y los contrastes se planificaron en familias: el híbrido frente a cada rival, con "
                 "sus padres y RANDOM como contrastes confirmatorios.")

    # ==== 12. BANCO DE PRUEBAS Y TRES PREGUNTAS (lámina en blanco + formas)
    s = s_banco
    rech, total_norm = normalidad(d)
    titulo(s, K4 + " · DISEÑO", "Banco de pruebas: óptimo conocido y tres preguntas")
    dibujar_banco_pruebas(s, d, bf_total)
    set_notes(s, f"[1:00] El banco de pruebas son las {d['n_inst']} instancias que ya vimos, cada una con su óptimo exacto, "
                 "así que la variable de respuesta es la brecha a un valor conocido y no al mejor que se haya visto. Son {d['n_alg']} algoritmos por {d['n_inst']} instancias por {d['replicas']} réplicas: "
                 f"{entero(d['corridas'])} corridas, todas con {solicitudes} solicitudes. Y tres preguntas, cada una con su "
                 "prueba. P1: en una instancia, ¿el híbrido difiere del rival? Mann-Whitney, con el tamaño de efecto A12 y Holm. "
                 f"P2: ¿y en general, sobre las {d['n_inst']}? Wilcoxon pareado sobre las medianas. P3: ¿hay diferencias entre "
                 "los siete? Friedman con la corrección de Iman-Davenport y, si procede, la diferencia crítica de Nemenyi. Todas "
                 f"son pruebas de rangos, porque Shapiro-Wilk rechaza la normalidad en {rech} de {total_norm} muestras.")

    # ==== 13. CONVERGENCIA
    s = s_conv
    titulo(s, K4 + " · CONVERGENCIA", titulo_convergencia(d), dos_lineas=True)
    marca_provisional(s, d)
    add_fig(s, "pres_convergencia.png", 0.5, 1.08)
    conv = lectura_convergencia(d)
    red = conv["reduccion"]
    lider_mitad = enumerar([lab(a) for a in conv["lider_mitad"]])
    add_label(s, 0.5, 4.22, 9.0, 0.5, [
        ["Mediana e IQR ", f"de la brecha al óptimo exacto en {replicas} corridas por algoritmo. Brecha mediana final por instancia: "
                           + frase_brechas_finales(d, ("pso_ga", "pso", "ga", "random")) + "."],
        ["Rango medio de los siete: ", f"PSO+GA es 1.º entre {entero(conv['desde'])} y {entero(conv['hasta'])} solicitudes; "
                                       f"a {entero(conv['mitad'])} lidera {lider_mitad}; desde {entero(conv['estable'])}, "
                                       "ningún algoritmo se aparta más de un lugar de su puesto final."]],
        size=10, ajustar=True)
    g_h = brechas_medianas(d, H)
    set_notes(s, "[1:20] Primero, la convergencia. Cada panel es una instancia; el eje horizontal son las solicitudes "
                 "acumuladas, así que en cada punto todos han gastado lo mismo; el vertical es la brecha al óptimo exacto, la "
                 f"línea punteada en cero. Las curvas son la mediana de {replicas} corridas y la banda, el rango intercuartil. "
                 "PSO+GA va en marrón, sus padres PSO y GA en naranja y verde, y RANDOM en gris. Lo que muestran: si en cada "
                 "punto ordeno a los siete por su brecha mediana, PSO+GA es el primero entre "
                 f"{entero(conv['desde'])} y {entero(conv['hasta'])} solicitudes. Es el que converge más rápido, que es lo que "
                 f"buscaba la inyección. Pero después se estanca: a mitad del presupuesto ya lidera {lider_mitad}, y en la "
                 f"segunda mitad la brecha del híbrido baja solo un {num(red[H], 0)} por ciento, mientras GWO, SHO y WOA la "
                 f"reducen un {num(red['gwo'], 0)}, un {num(red['sho'], 0)} y un {num(red['woa'], 0)} por ciento. Al agotar las "
                 f"{solicitudes} solicitudes, la brecha mediana de PSO+GA va de {rango(g_h)} por ciento según la instancia. Esto "
                 "es descriptivo: las pruebas vienen después. [Si preguntan si con menos presupuesto ganaría el híbrido:] No se "
                 "puede concluir: GWO, WOA y SHO ajustan su paso de exploración a explotación al número de iteraciones, así que "
                 f"con menos presupuesto habrían explotado antes. El orden es relativo a {solicitudes} solicitudes.")

    # ==== 14. ESTABILIDAD: DISTRIBUCIÓN DE LA BRECHA DE LOS SIETE
    s = s_brecha
    est = estabilidad(d)
    m_est = est["m"]
    titulo(s, K4 + " · ESTABILIDAD", titulo_estabilidad(d), dos_lineas=True)
    marca_provisional(s, d)
    add_fig(s, "pres_brecha_siete.png", 0.5, 1.1)
    add_label(s, 0.5, 3.93, 9.0, 0.8, [
        ["Brecha mediana media: ", "; ".join("{} {} %".format(lab(a), num(m_est.loc[a, "median_gap_pct"], 2)) for a in est["o_med"]) + "."],
        ["IQR medio [pp]: ", "; ".join("{} {}".format(lab(a), num(m_est.loc[a, "iqr_pct"], 2)) for a in est["o_iqr"]) + "."],
        ["Cajas: ", f"{replicas} corridas por algoritmo e instancia, ordenadas por rango medio de Friedman (de mejor a peor)."]],
        size=9.5, ajustar=True, minimo=8.5)
    set_notes(s, f"[1:00] Como son algoritmos estocásticos, un resultado no basta: esta es la distribución de la brecha final "
                 f"en las {replicas} corridas, una caja por algoritmo en cada instancia, ordenados de izquierda a derecha por "
                 f"su rango medio. Las cajas más bajas son de {lab(est['o_med'][0])} y {lab(est['o_med'][1])}. Promediando sobre "
                 f"las instancias, PSO+GA es {est['p_med']}.º de {len(est['o_med'])} en brecha mediana, con "
                 f"{num(m_est.loc[H, 'median_gap_pct'], 2)} por ciento, y {est['p_iqr']}.º en dispersión, con un rango "
                 f"intercuartil medio de {num(m_est.loc[H, 'iqr_pct'], 2)} puntos. Es menos disperso que "
                 f"{enumerar([lab(a) for a in est['menos_que']])}, y más que {enumerar([lab(a) for a in est['mas_que']])}. "
                 "Y las brechas están acotadas en cero y son asimétricas: por eso todas las pruebas que siguen usan rangos.")

    # ==== 15. P1: TABLA +/≈/−
    s = s_p1_tabla
    n_p1 = max(conteo_p1(d, H, b)["n"] for b in CONFIRMATORIOS)
    rivales = list(CONFIRMATORIOS) + list(RESTO_CONTROL)
    tot = totales_p1(d, rivales)
    titulo(s, K4 + " · P1 · EN UNA INSTANCIA",
           "PSO+GA frente a sus seis rivales: {} +, {} ≈ y {} − en {} contrastes".format(tot["+"], tot["="], tot["-"], tot["n"]), dos_lineas=True)
    marca_provisional(s, d)
    papel = {"pso": "PSO (padre)", "ga": "GA (padre)", "random": "RANDOM (base)"}
    filas = [["PSO+GA frente a"] + codes + ["+ / ≈ / −"]]
    for b in rivales:
        f = filas_p1(d, H, b)
        c = conteo_p1(d, H, b)
        celdas = ["{} {}".format(SIMB.get(str(f.loc[i, "simbolo"]).strip(), "?"), num(f.loc[i, "a12"], 2)) if i in f.index else "--"
                  for i in codes]
        filas.append([papel.get(b, lab(b))] + celdas + ["{} / {} / {}".format(len(c["+"]), len(c["="]), len(c["-"]))])
    ancho_inst = 6.1 / max(len(codes), 1)
    t = fill_table(s, "Table 5", filas, [1.75] + [ancho_inst] * len(codes) + [1.15], font_pt=10.5, row_height_in=0.33, top_in=1.12)
    for i, b in enumerate(rivales, 1):
        f = filas_p1(d, H, b)
        for j, code in enumerate(codes, 1):
            simbolo = str(f.loc[code, "simbolo"]).strip() if code in f.index else "="
            pintar_celda(t.cell(i, j), fill={"+": VERDE_SUAVE, "-": ROJO_SUAVE}.get(simbolo, "FFFFFF"),
                         bold=simbolo != "=", align=PP_ALIGN.CENTER)
        pintar_celda(t.cell(i, len(codes) + 1), fill=GRIS_SUAVE, bold=True, align=PP_ALIGN.CENTER)
    caja = shape_by_name(s, "TextBox 6")
    caja.top = Inches(1.12 + 0.33 * len(filas) + 0.14)
    set_paragraphs(caja, [f"Cada celda: símbolo y Â12 (> 0,5: PSO+GA obtiene menor LCOE). «+» PSO+GA significativamente mejor, «−» significativamente peor, «≈» sin evidencia de diferencia (Mann–Whitney, Holm sobre las {n_p1} instancias de cada par, α = {alfa}).",
                          "Significativo no es lo mismo que relevante: " + frase_magnitud(d, rivales),
                          "Las tres primeras filas son los contrastes confirmatorios; GWO, SHO y WOA completan la familia de control."])
    encoger(caja, 4.72 - (1.12 + 0.33 * len(filas) + 0.14), 9.0)
    set_notes(s, "[1:10] Ahora las pruebas. Primera pregunta: en una instancia, ¿PSO+GA difiere del rival? Cada celda es una "
                 "instancia: un más significa que PSO+GA es significativamente mejor; un menos, significativamente peor; y el "
                 "aproximado, que no hay evidencia de diferencia; el número es el tamaño de efecto A12. En total, PSO+GA suma "
                 f"{tot['+']} más, {tot['=']} aproximados y {tot['-']} menos en {tot['n']} contrastes. Las tres primeras filas son "
                 "las confirmatorias: " + voz_p1_grupo(d, CONFIRMATORIOS) + " Frente al resto: " + voz_p1_grupo(d, RESTO_CONTROL)
                 + " Y una precaución: significativo no es lo mismo que relevante; en unidades del problema, " + frase_magnitud(d, rivales))

    # ==== 16. P2: EN GENERAL
    s = s_p2
    titulo(s, K4 + " · P2 · EN GENERAL", titulo_p2(d), dos_lineas=True)
    marca_provisional(s, d)
    filas = [["PSO+GA frente a", "Medianas: gana–empata–pierde", "Wilcoxon p", "p Holm", "p brecha relativa", "p signos", "HL pareado [pp]", "Lectura"]]
    veredictos = []
    for b in rivales:
        f = fila_p2(d, H, b)
        v = veredicto_p2(f)
        veredictos.append(v)
        if f is None:
            filas.append([papel.get(b, lab(b))] + ["--"] * 7)
            continue
        filas.append([papel.get(b, lab(b)), "{}–{}–{}".format(int(f["gana_mediana"]), int(f["empata_mediana"]), int(f["pierde_mediana"])),
                      pvalor(f["p_value"]), pvalor(f["p_value_holm"]), pvalor(f["p_value_relativa"]), pvalor(f["p_value_signos"]),
                      num(f["hl_pareado_gap_pp"], 2), {"mejor": "PSO+GA mejor", "peor": "PSO+GA peor", "sin": "sin evidencia"}.get(v, "--")])
    t = fill_table(s, "Table 5", filas, [1.5, 1.45, 0.95, 0.85, 1.0, 0.85, 1.0, 1.4], font_pt=10, row_height_in=0.3, top_in=1.12)
    t.rows[0].height = Inches(0.44)
    for i, v in enumerate(veredictos, 1):
        for j in range(1, len(filas[0])):
            pintar_celda(t.cell(i, j), align=PP_ALIGN.CENTER)
        pintar_celda(t.cell(i, len(filas[0]) - 1), fill={"mejor": VERDE_SUAVE, "peor": ROJO_SUAVE}.get(v, GRIS_SUAVE), bold=v in ("mejor", "peor"))
    y_pie = 1.12 + 0.44 + 0.3 * (len(filas) - 1) + 0.14
    caja = shape_by_name(s, "TextBox 6")
    caja.top = Inches(y_pie)
    pi = potencia(d, "instancias")
    set_paragraphs(caja, [f"Unidad de análisis: la instancia (una mediana por algoritmo, pareadas). Wilcoxon de rangos con signo, Holm dentro de la familia de control, α = {alfa}. HL < 0: menor brecha de PSO+GA.",
                          "Robustez: " + frase_robustez(d),
                          "Potencia: " + frase_potencia(d) + " «Sin evidencia de diferencia» no significa «iguales»."])
    encoger(caja, 4.74 - y_pie, 8.5)
    set_notes(s, "[1:00] Segunda pregunta: ¿y en general? La tabla pequeña de valores p. Aquí la unidad de análisis es la "
                 "instancia: una mediana por algoritmo, comparadas de forma pareada con Wilcoxon y corregidas con Holm. "
                 + voz_p2_grupo(d, CONFIRMATORIOS) + " " + voz_robustez(d) + " Y con la potencia a la vista: "
                 + frase_potencia_breve(d) + " Por eso, donde no hay significancia, la lectura es «sin evidencia de "
                 "diferencia», no «son iguales». Esta tabla es la que descarta que la diferencia con PSO sea suerte.")

    # ==== 17. P3: FRIEDMAN Y DIFERENCIA CRÍTICA
    s = s_p3
    q3 = p3(d)
    titulo(s, K4 + " · P3 · ENTRE LOS SIETE", titulo_p3(d), dos_lineas=True)
    marca_provisional(s, d)
    add_fig(s, "pres_diferencia_critica.png", 0.5, 1.1)
    add_box(s, 0.5, 3.5, 4.4, 1.2, [], fill=LIGHT, name="P3 tarjeta contraste")
    add_label(s, 0.65, 3.56, 4.1, 1.1, [
        ["Rangos: ", f"por brecha mediana en {q3['n']} instancias (1 = mejor)."],
        ["Friedman: ", frase_friedman(d) + ". ", "Iman–Davenport: ", frase_iman(d) + "."],
        [f"Decisión (α = {alfa}): ", frase_decision_p3(d)]], size=10, ajustar=True)
    add_box(s, 5.1, 3.5, 4.4, 1.2, [], fill=LIGHT, name="P3 tarjeta lectura")
    add_label(s, 5.25, 3.56, 4.1, 1.1, [
        ["PSO+GA: ", frase_puesto(d)],
        ["Post-hoc de Nemenyi: ", frase_posthoc(d)]], size=10, ajustar=True)
    set_notes(s, f"[1:00] Tercera pregunta: ¿hay diferencias entre los {q3['k']}? En cada instancia se ordenan por su brecha "
                 f"mediana y se promedian los rangos sobre las {q3['n']} instancias. Friedman da "
                 + frase_friedman(d).replace("χ²", "ji cuadrado") + "; con la corrección de Iman-Davenport, " + frase_iman(d)
                 + ". Entonces, " + frase_decision_p3(d)
                 + (" En el post-hoc de Nemenyi, " + frase_posthoc(d) if q3["procede"]
                    else " Por eso el diagrama queda como una descripción de los rangos medios, no como un contraste.")
                 + " Las barras negras unen algoritmos cuyos rangos difieren menos que la diferencia crítica. En cuanto al "
                 "híbrido: " + frase_puesto(d))

    # ==== 18. LECTURA: USO DEL PRESUPUESTO
    s = s_lectura
    qdup = lectura_duplicados(d)
    titulo(s, K4 + " · USO DEL PRESUPUESTO", titulo_duplicados(d), dos_lineas=True)
    marca_provisional(s, d)
    add_fig(s, "pres_duplicados.png", 0.5, 1.15)
    medias = qdup["medias"]
    hijos_total = (ITER - 1) * HIJOS
    # Sensibilidad: el mismo protocolo cortando a todos en los diseños únicos del GA.
    fila_u = lambda df, a, b: df[(df["algoritmo_a"] == a) & (df["algoritmo_b"] == b)].iloc[0]
    ga_rnd, ga_rnd_u = fila_u(d["p2"], "ga", "random"), fila_u(d["p2_unicos"], "ga", "random")
    pso_u = fila_u(d["p2_unicos"], H, "pso")
    puesto_ga_u = int(d["ranks_unicos"].index[d["ranks_unicos"]["algorithm"] == "ga"][0]) + 1
    n_alg_u = len(d["ranks_unicos"])
    add_label(s, 6.05, 1.2, 3.45, 3.45, [
        ["Qué se mide: ", "solicitudes que repiten un diseño ya evaluado; cuentan contra el presupuesto y no aportan información."],
        ["Duplicados (media entre instancias): ", "; ".join("{} {} %".format(lab(a), num(medias[a], 1)) for a in ("pso_ga", "pso", "ga", "random") if a in medias.index) + "."],
        ["PSO+GA frente a PSO: ", f"duplica más que su padre en {qdup['h_mas_que_pso']} de {qdup['n']} instancias."],
        ["Por diseño: ", f"{hijos_total} de las {PRESUPUESTO} solicitudes de PSO+GA ({pct(hijos_total / PRESUPUESTO, 0)}) son hijos del GA."],
        ["A igual nº de diseños únicos: ", f"GA sigue {puesto_ga_u}.º de {n_alg_u}; supera a RANDOM en "
                                          f"{entero(ga_rnd_u['mejor_significativo'])} instancias en vez de {entero(ga_rnd['mejor_significativo'])}."]],
          size=10, ajustar=True, minimo=9.0)
    set_notes(s, "[0:50] Para interpretar lo anterior miré cómo gasta cada algoritmo su presupuesto. Una solicitud duplicada "
                 "es un diseño que ya se había evaluado: cuenta contra el presupuesto y no aporta información nueva. "
                 f"El que más repite es {lab(qdup['mas'])}, con {num(medias[qdup['mas']], 1)} por ciento de sus solicitudes; "
                 f"PSO+GA repite {num(medias.get(H, float('nan')), 1)} por ciento y PSO, {num(medias.get('pso', float('nan')), 1)}: "
                 f"el híbrido duplica más que su padre en {qdup['h_mas_que_pso']} de {qdup['n']} instancias. Esa es parte del "
                 "costo de la inyección: los hijos a veces repiten diseños del enjambre. ¿Cambian las conclusiones si solo "
                 "cuento diseños distintos? Repetí el protocolo cortando a cada algoritmo en los diseños únicos del GA: el GA "
                 f"sigue {puesto_ga_u}.º de {n_alg_u}, y la desventaja del híbrido frente a PSO queda en p ajustado "
                 f"{num(pso_u['p_value_holm'], 3)}, por encima de alfa: no es una diferencia robusta.")

    # ==== 19. EL ÓPTIMO EN TÉRMINOS DE INGENIERÍA
    s = s_ing
    titulo(s, K4 + " · INGENIERÍA", f"Qué significa el óptimo de {c0} en términos de ingeniería")
    marca_provisional(s, d)
    delete_shapes(s, ("TextBox 6",))
    qi = dibujar_ingenieria(s, d)
    oi, ren_i = qi["o"], qi["ren"]
    set_notes(s, f"[1:10] Traduzco el óptimo a ingeniería, para la instancia de referencia. El diseño óptimo instala "
                 f"{num(oi['wind_mw'], 1)} megavatios eólicos y {num(oi['pv_mw'], 1)} fotovoltaicos, un electrolizador de "
                 f"{num(oi['electrolyzer_mw'], 0)} megavatios, {int(oi['n_electrolyzer_units'])} módulos, y una batería pequeña de "
                 f"{num(oi['battery_mw'], 0)} megavatios por {num(oi['battery_duration_h'], 0)} hora. De los "
                 f"{num(ren_i / 1000, 0)} gigavatios hora renovables del año, el {pct(qi['el'] / ren_i, 0).replace(' %', '')} por ciento "
                 f"va a electrólisis y el {pct(qi['grid'] / ren_i, 0).replace(' %', '')} por ciento se vende a la red: justo el tope, "
                 "porque esa restricción está activa. El electrolizador trabaja al "
                 f"{pct(oi['electrolyzer_cf'], 0).replace(' %', '')} por ciento de su capacidad y produce unas "
                 f"{entero(float(oi['total_h2_kg']) / 1000)} toneladas de hidrógeno al año. El LCOE es "
                 f"{num(oi['lcoe_cny_per_kwh'], 3)} yuanes por kilovatio hora, y el kilo de hidrógeno cuesta "
                 f"{num(oi['lcoh_cny_per_kg'], 1)} yuanes con un indicador definido en la tesis, porque el artículo informa "
                 "valores inconsistentes. ¿Lo encuentran los algoritmos? La mejor de todas las corridas en "
                 f"{c0} es de {lab(qi['mejor_alg'])} y empata con el óptimo; de hecho, PSO+GA firma la mejor corrida en "
                 f"{qi['mejor_es_h']} de {d['n_inst']} instancias. Pero la mejor corrida no describe a un algoritmo: su corrida "
                 f"mediana queda a {num(qi['gap_h'], 2)} por ciento y la de {lab(qi['lider'])}, a {num(qi['gap_lider'], 2)}.")

    # ======================================================================================
    # BLOQUE 5 · CONCLUSIONES
    # ======================================================================================
    # ==== 20. RESPUESTA A CADA OBJETIVO (molde 26)
    s = s_objetivos
    titulo(s, K5, "Respuesta a cada objetivo específico")
    marca_provisional(s, d)
    filas_o = filas_objetivos(d, bf_total)
    filas = [["Objetivo", "Evidencia", "Estado"]] + [list(f) for f in filas_o]
    t = fill_table(s, "Table 5", filas, [2.15, 5.35, 1.5], font_pt=9, row_height_in=0.42, top_in=1.05)
    t.rows[0].height = Inches(0.28)
    for i in range(1, len(filas)):
        pintar_celda(t.cell(i, 0), bold=True)
        pintar_celda(t.cell(i, 1), align=PP_ALIGN.LEFT)
        estado = filas[i][2]
        pintar_celda(t.cell(i, 2), fill=VERDE_SUAVE if estado == "Cumplido" else GRIS_SUAVE, align=PP_ALIGN.CENTER)
    y_pie = 1.05 + 0.28 + 0.42 * (len(filas) - 1) + 0.06
    caja = shape_by_name(s, "TextBox 6")
    caja.top = Inches(y_pie)
    set_paragraphs(caja, [[ "Objetivo general: el marco se valida por tres vías independientes: pruebas deterministas del simulador, "
                            "reproducción parcial de un caso publicado y el óptimo exacto contra el que se mide cada corrida."]])
    encoger(caja, 4.78 - y_pie, 8.5)
    set_notes(s, "[1:20] Respondo cada objetivo. Uno: el modelo quedó analizado, con cuatro decisiones, el LCOE como objetivo "
                 "y cinco restricciones. Dos: el simulador está verificado; reproduce de forma estrecha la mayoría de los "
                 "indicadores publicados y de forma parcial el resto, así que hablo de una reproducción parcial y trazable. "
                 "Tres: los supuestos se evaluaron, con un alcance acotado en la variabilidad del recurso. Cuatro: "
                 f"{d['n_inst']} instancias con su óptimo exacto. Cinco: {d['n_alg']} algoritmos y {entero(d['corridas'])} corridas "
                 "bajo un contrato de presupuesto; el orden que obtengo es relativo a ese presupuesto. Seis: el desempeño "
                 "quedó caracterizado con el protocolo de siete pasos; con ocho instancias, en general solo se detectan efectos "
                 "grandes. Y siete: la sensibilidad muestra que el límite de venta a la red es la restricción que más pesa. "
                 "El objetivo general se cumple porque el marco se valida por tres vías independientes: las pruebas del "
                 "simulador, la reproducción de un caso publicado y el óptimo exacto contra el que se mide cada corrida.")

    # ==== 21. QUÉ APORTÓ LA HIBRIDACIÓN Y TRABAJO FUTURO (molde 23)
    s = s_aporte
    bh = balance_hibridacion(d)
    titulo(s, K5, "Qué aportó la hibridación y qué queda por hacer")
    for nombre in ("Rounded Rectangle 5", "Rounded Rectangle 8"):
        shape_by_name(s, nombre).height = Inches(3.6)
    set_text(s, "TextBox 6", "Qué ganó y qué no ganó PSO+GA")
    set_text(s, "TextBox 7", ["✓ " + x for x in bh["gano"]] + ["✗ " + x for x in bh["no"]]
             + ["→ La inyección no es gratuita: redistribuye un presupuesto fijo entre enjambre y recombinación"])
    shape_by_name(s, "TextBox 7").height = Inches(3.0)
    encoger(shape_by_name(s, "TextBox 7"), 3.0, 9.0)
    set_text(s, "TextBox 9", "Trabajo futuro")
    set_text(s, "TextBox 10", ["Inyección adaptativa: activar el GA solo cuando el enjambre se estanca, con ablación del número de hijos y de su memoria",
                               "Varios presupuestos y más instancias, años y sitios, para ganar potencia estadística",
                               "Formulación multiobjetivo, con capacidad renovable libre y demanda de hidrógeno"])
    encoger(shape_by_name(s, "TextBox 10"), 2.45, 9.0)
    set_notes(s, "[1:00] ¿En qué ganó concretamente la hibridación? " + ". ".join(bh["gano"]) + ". ¿En qué no? "
                 + ". ".join(bh["no"]) + ". La lectura es que la inyección genética hace lo que se esperaba al principio, "
                 "acelerar, pero no corrige el estancamiento: con un presupuesto fijo, cada hijo del GA es una evaluación que el "
                 "enjambre no usa para afinar. De ahí sale el trabajo futuro más directo: activar la inyección solo cuando el "
                 "enjambre se estanca, y medir cuántos hijos convienen. Además, repetir el estudio con varios presupuestos y "
                 "más instancias para ganar potencia, y llevar el problema a una formulación multiobjetivo.")

    # ==== 22. CIERRE (ex 25)
    s = S(25)
    sintesis = "Un híbrido medido contra un óptimo conocido, con el mismo presupuesto que sus padres y las pruebas fijadas a priori"
    if bh["conv"]["desde"] is not None and bh["v_pso"] in ("peor", "sin"):
        sintesis += ": la inyección genética acelera la convergencia, pero no supera a PSO al agotar el presupuesto."
    else:
        sintesis += "."
    set_text(s, "TextBox 4", sintesis)
    encoger(shape_by_name(s, "TextBox 4"), 1.3, 14)
    set_text(s, "TextBox 5", "Gracias. ¿Preguntas?")
    set_notes(s, "[0:20] En síntesis: un híbrido medido contra un óptimo conocido, con el mismo presupuesto que sus padres y "
                 "con las pruebas fijadas a priori; la inyección genética acelera la convergencia, pero no basta para superar "
                 "a su padre al final, y el marco permite decirlo con evidencia. Muchas gracias; quedo atento a sus preguntas.")

    # ======================================================================================
    # RESPALDO
    # ======================================================================================
    # ==== R1. ECUACIONES DEL MODELO
    s = s_ecuaciones
    titulo(s, "RESPALDO · MODELO", "Ecuaciones del modelo: costos, hidrógeno, batería y despacho")
    add_fig(s, "pres_ecuaciones.png", 0.5, 1.05)
    set_notes(s, "[RESPALDO] Usar si preguntan por el detalle del modelo: NPC con reemplazos y operación descontados, "
                 "factor de recuperación de capital, LCOE como función objetivo, producción de hidrógeno y LCOH como indicador "
                 "secundario, dinámica de la batería y despacho con prioridad fija, sin compras a la red.")

    # ==== R2. HIPERPARÁMETROS DE LOS SIETE (ex 27)
    s = S(27)
    titulo(s, "RESPALDO · CONFIGURACIÓN", "Configuración de los siete algoritmos")
    filas = [["Código", "Familia", "Configuración"]]
    for _, r in d["hyper"].iterrows():
        filas.append([lab(r["codigo"]), acentuar(r["familia"]), acentuar(r["hiperparametros"])])
    fill_table(s, "Table 5", filas, [1.0, 1.9, 6.1], font_pt=9.5, row_height_in=0.3)
    set_text(s, "TextBox 6", [f"Población {POB} × {ITER} iteraciones = {PRESUPUESTO} solicitudes por corrida · semillas de réplica {SEMILLAS} · flujo aleatorio propio por algoritmo y réplica · sin ajuste posterior.",
                              f"PSO+GA: {HIJOS} hijos por iteración, sin memoria; PSO y operadores del GA con los mismos valores que sus versiones puras."])
    set_notes(s, "[RESPALDO] Usar si preguntan por hiperparámetros. Valores canónicos de la literatura; nada se reajusta para el híbrido.")

    # ==== R3–R4. SENSIBILIDAD Y SUPUESTOS (ex 29, 30: intactas)
    for n in (29, 30):
        s = S(n)
        ajustar_titulo(s)
        set_notes(s, s.notes_slide.notes_text_frame.text if s.has_notes_slide else "[RESPALDO]")

    # ==== R5. UNA ITERACIÓN EN DETALLE
    s = s_pipe_detalle
    titulo(s, "RESPALDO · EL HÍBRIDO EN DETALLE", "Cuándo actúa PSO y cuándo actúa GA")
    dibujar_detalle_psoga(s)
    set_notes(s, "[RESPALDO] Usar si preguntan cuándo actúa cada uno. Dentro de una iteración, primero PSO: se evalúan las "
                 f"{POB} partículas, se actualizan las memorias y las {POB} se mueven. Solo entonces actúa GA, sobre las {HIJOS} "
                 "de peor mérito. Los hijos se evalúan en la iteración siguiente. En toda la corrida, de las "
                 f"{PRESUPUESTO} solicitudes, {POB} son la población inicial, {(ITER - 1) * (POB - HIJOS)} son posiciones movidas "
                 f"por el PSO y {(ITER - 1) * HIJOS} son hijos del GA.")

    # ==== R6. OCHO INSTANCIAS Y ÓPTIMO EXACTO (molde 26)
    s = s_instancias
    titulo(s, "RESPALDO · INSTANCIAS", "Ocho instancias, cada una con su óptimo exacto")
    que_cambia = {"I1": "referencia: 200 MW, AGSR ≤ 0,20", "I2": "límite de venta a red a la mitad",
                  "I3": "catálogos más finos", "I4": "planta de 300 MW", "I5": "planta de 100 MW",
                  "I6": "100 MW y límite a la mitad", "I7": "300 MW y límite a la mitad", "I8": "límite de venta a red relajado"}
    filas = [["Inst.", "Qué cambia", "Ctot [MW]", "AGSRmáx", "Catálogos", "Diseños enumerados", "Factibles", "Óptimo [CNY/kWh]"]]
    for c in codes:
        filas.append([c, que_cambia.get(c, str(etiqueta[c])), num(inst.loc[c, "total_capacity_mw"], 0), num(inst.loc[c, "agsr_max"], 2),
                      entero(bf.loc[c, "catalogs"]), entero(bf.loc[c, "evaluated"]), pct(bf.loc[c, "feasible_share"], 1),
                      num(bf.loc[c, "optimum_lcoe_cny_per_kwh"], 5)])
    fill_table(s, "Table 5", filas, [0.5, 2.55, 0.8, 1.0, 1.0, 1.3, 0.9, 0.95], font_pt=10, row_height_in=0.29, top_in=1.08)
    caja = shape_by_name(s, "TextBox 6")
    caja.top = Inches(1.08 + 0.29 * len(filas) + 0.2)
    set_paragraphs(caja, [f"Óptimo exacto por fuerza bruta: todos los catálogos sobre W cada {paso_w} MW, {entero(bf_total)} diseños simulados en total. "
                          "La brecha de cada corrida se mide contra un valor conocido, no contra el mejor resultado observado.",
                          "Una variación por vez respecto de I1: límite de venta a red (I2, I8), finura de los catálogos (I3), escala (I4, I5) y sus combinaciones (I6, I7)."])
    set_notes(s, "[RESPALDO] Usar si preguntan por las instancias o por la fuerza bruta. [Si preguntan para qué metaheurísticas "
                 "si la fuerza bruta resuelve cada instancia] La enumeración es el instrumento de medida, no la alternativa: es "
                 "posible aquí porque hay una sola variable continua y catálogos pequeños, y aun así toma entre "
                 f"{bf_min_lo} y {bf_min_hi} minutos por instancia; con una segunda variable continua, solo {c0} tardaría unos "
                 f"{dias_2d} días.")

    # ==== R7. CONDICIONES JUSTAS (molde 5)
    s = s_justas
    titulo(s, "RESPALDO · CONDICIONES", "Mismo presupuesto y mismas reglas para todos")
    set_text(s, "TextBox 6", str(PRESUPUESTO))
    set_text(s, "TextBox 7", "solicitudes por corrida")
    set_text(s, "TextBox 8", f"Las mismas para los {N_ALG}: {POB} individuos × {ITER} iteraciones. Los diseños duplicados también cuentan, y un contrato rechaza la solicitud {PRESUPUESTO + 1}.")
    set_text(s, "TextBox 10", f"R = {R_DISENO}")
    set_text(s, "TextBox 11", "réplicas por celda")
    set_text(s, "TextBox 12", f"Semillas {SEMILLAS}. Cada algoritmo usa su propio flujo aleatorio: dentro de una instancia las muestras son independientes; entre instancias, pareadas.")
    set_text(s, "TextBox 14", "A priori")
    set_text(s, "TextBox 15", "parámetros y reglas")
    set_text(s, "TextBox 16", "Hiperparámetros canónicos, sin reajuste para el híbrido. Factibilidad por reglas de Deb, igual para todos.")
    total_corridas = N_ALG * N_INST * R_DISENO
    set_text(s, "TextBox 17", [["En total: ", f"{N_ALG} algoritmos × {N_INST} instancias × {R_DISENO} réplicas = {entero(total_corridas)} corridas y {entero(total_corridas * PRESUPUESTO)} simulaciones anuales."]])
    set_notes(s, "[RESPALDO] Usar si preguntan por la equidad de la comparación: mismo presupuesto contando duplicados, "
                 "semillas fijas con flujo propio por algoritmo, parámetros y reglas fijados a priori.")

    # ==== R8. HIPÓTESIS Y MAPA DE DECISIÓN
    s = s_mapa
    titulo(s, "RESPALDO · PRUEBAS", "Tres preguntas, tres pruebas: el mapa de decisión")
    dibujar_mapa_decision(s, d)
    set_notes(s, "[RESPALDO] Usar si preguntan por qué cada prueba. H0: misma distribución de brecha; H1: difieren, en "
                 f"contraste bilateral con alfa {alfa}. P1: dos algoritmos, muestras independientes, Mann-Whitney. P2: dos "
                 "algoritmos sobre las instancias, pareado, Wilcoxon. P3: tres o más algoritmos, Friedman con Iman-Davenport.")

    # ==== R9. P1: Â12 DE LOS CONFIRMATORIOS
    s = s_a12
    titulo(s, "RESPALDO · P1 · TAMAÑO DE EFECTO", titulo_p1(d), dos_lineas=True)
    marca_provisional(s, d)
    add_fig(s, "pres_a12_foco.png", 0.5, 1.12)
    ancho_panel = 9.0 * 0.94 / 3.14          # geometría de fig_a12 con tres paneles
    for k, b in enumerate(CONFIRMATORIOS):
        add_label(s, 0.5 + 9.0 * 0.05 + k * ancho_panel * 1.07, 3.76, ancho_panel, 0.26,
                  [frase_p1(d, b, sujeto=False)], size=10.5, color=COLOR_ALG[b], align=PP_ALIGN.CENTER, ajustar=True)
    add_label(s, 0.5, 4.1, 9.0, 0.6, [
        ["Cómo leerlo: ", f"Â12 > 0,5 significa que PSO+GA obtiene menor LCOE. Marcador lleno: significativo tras Holm sobre las {n_p1} instancias del par (+ o −); "
                          "vacío: sin evidencia de diferencia (≈). Banda gris: efecto despreciable."],
        ["Prueba: ", f"Mann–Whitney bilateral, α = {alfa}, {replicas} corridas por algoritmo; brechas ≤ {eps} cuentan como 0."]],
        size=9.5, ajustar=True)
    set_notes(s, "[RESPALDO] Usar si preguntan por los intervalos del tamaño de efecto. " + voz_p1_grupo(d, ("random", "ga", "pso")))

    # ==== R10. PSO+GA FRENTE A GWO, SHO Y WOA
    s = s_resto
    tot_r = totales_p1(d, RESTO_CONTROL)
    titulo(s, "RESPALDO · P1 Y P2", "PSO+GA frente a GWO, SHO y WOA: {} +, {} ≈ y {} − por instancia".format(tot_r["+"], tot_r["="], tot_r["-"]), dos_lineas=True)
    marca_provisional(s, d)
    add_fig(s, "pres_a12_control_resto.png", 0.5, 1.12)
    for k, b in enumerate(RESTO_CONTROL):
        add_label(s, 0.5 + 9.0 * 0.05 + k * ancho_panel * 1.07, 3.76, ancho_panel, 0.26,
                  [frase_p1(d, b, sujeto=False)], size=10.5, color=COLOR_ALG[b], align=PP_ALIGN.CENTER, ajustar=True)
    add_label(s, 0.5, 4.1, 9.0, 0.62, [["En general (Wilcoxon, Holm): ", "; ".join(
        "frente a {}, {} ({})".format(lab(b), LECTURA_P2[veredicto_p2(fila_p2(d, H, b))].format(a="PSO+GA"),
                                      "p Holm = " + pvalor(fila_p2(d, H, b)["p_value_holm"]) if fila_p2(d, H, b) is not None else "sin datos")
        for b in RESTO_CONTROL) + "."],
        ["Lectura: ", "contrastes de la familia de control que no son confirmatorios; misma prueba y misma corrección que en el cuerpo."]],
        size=9.5, ajustar=True)
    set_notes(s, "[RESPALDO] Usar si preguntan por el híbrido frente a los otros clásicos. Por instancia: "
                 + voz_p1_grupo(d, RESTO_CONTROL) + " En general: " + voz_p2_grupo(d, RESTO_CONTROL)
                 + " " + respuesta_recorte(d))

    # ==== R11. CADA CLÁSICA FRENTE A RANDOM
    s = s_base
    n_aprenden = [a for a in CLASICAS if veredicto_p2(fila_p2(d, a, "random")) == "mejor"]
    titulo(s, "RESPALDO · LÍNEA BASE", "Frente a RANDOM, en general: {} de {} clásicas con ventaja significativa".format(len(n_aprenden), len(CLASICAS)), dos_lineas=True)
    marca_provisional(s, d)
    add_fig(s, "pres_a12_linea_base.png", 0.5, 1.12)
    ancho5 = 9.0 * 0.94 / 5.28               # geometría de fig_a12 con cinco paneles
    for k, a in enumerate(CLASICAS):
        c = conteo_p1(d, a, "random")
        add_label(s, 0.5 + 9.0 * 0.05 + k * ancho5 * 1.07, 3.76, ancho5, 0.26,
                  ["+ {} · ≈ {} · − {}".format(len(c["+"]), len(c["="]), len(c["-"]))], size=10.5, color=COLOR_ALG[a], align=PP_ALIGN.CENTER)
    add_label(s, 0.5, 4.1, 9.0, 0.62, [["En general (Wilcoxon, Holm en la familia «línea base»): ", "; ".join(
        "{} {}".format(lab(a), "p = " + pvalor(fila_p2(d, a, "random")["p_value_holm"]) if fila_p2(d, a, "random") is not None else "sin datos")
        for a in CLASICAS) + "."],
        ["Lectura: ", "«+» la metaheurística es significativamente mejor que la búsqueda aleatoria en esa instancia; «≈» sin evidencia de diferencia."]],
        size=9.5, ajustar=True)
    set_notes(s, "[RESPALDO] Usar si preguntan si las clásicas aprenden. Familia «línea base»: cada clásica frente a RANDOM. "
                 + voz_base_grupo(d))

    # ==== R12. RANGOS POR INSTANCIA (molde 26)
    s = s_rangos
    titulo(s, "RESPALDO · P3", "Rangos por instancia del contraste de Friedman")
    marca_provisional(s, d)
    cols_rango = [c for c in codes if "rank_" + c in d["ranks"].columns]
    filas = [["Algoritmo"] + cols_rango + ["Rango medio"]]
    for _, r in d["ranks"].iterrows():
        filas.append([lab(r["algorithm"])] + [num(r["rank_" + c], 1).replace(",0", "") for c in cols_rango] + [num(r["mean_rank"], 2)])
    t = fill_table(s, "Table 5", filas, [1.5] + [6.2 / max(len(cols_rango), 1)] * len(cols_rango) + [1.3], font_pt=10.5, row_height_in=0.31)
    for i, (_, r) in enumerate(d["ranks"].iterrows(), 1):
        if r["algorithm"] == H:
            for j in range(len(filas[0])):
                pintar_celda(t.cell(i, j), fill=GRIS_SUAVE, bold=True)
    set_text(s, "TextBox 6", f"Rango de cada algoritmo por brecha mediana (con tolerancia ε = {eps}) en cada instancia; 1 = mejor, los empates comparten rango. "
                             f"Friedman: {frase_friedman(d)}. Iman–Davenport: {frase_iman(d)}. Diferencia crítica de Nemenyi: {num(q3['cd'], 2)}.")
    set_notes(s, "[RESPALDO] Usar si preguntan de dónde sale el diagrama de diferencia crítica: son los rangos por instancia sobre la brecha mediana.")

    # ==== R13. VALIDACIÓN DEL MODELO CONTRA LI ET AL. (ex 11)
    s = S(11)
    set_text(s, "TextBox 3", "RESPALDO · VALIDACIÓN DEL MODELO")
    ajustar_titulo(s)
    set_notes(s, "[RESPALDO] Usar si preguntan por el simulador. Reconstrucción del modelo de Li et al. (2024) contrastada con "
                 "sus indicadores publicados; es una reproducción parcial, no una equivalencia, y es el mismo simulador para "
                 "los siete algoritmos, las ocho instancias y la fuerza bruta.")

    # ==== R14. OPERACIÓN DE TRES DÍAS (ex 10)
    s = S(10)
    set_text(s, "TextBox 3", "RESPALDO · OPERACIÓN")
    ajustar_titulo(s)
    set_notes(s, "[RESPALDO] Usar si preguntan cómo opera un diseño: tres días de mayo de un diseño de la instancia de referencia, del estudio de avance.")

    # ==== R15. PARÁMETROS DEL ESCENARIO (ex 31: intacta)
    s = S(31)
    ajustar_titulo(s)
    set_notes(s, s.notes_slide.notes_text_frame.text if s.has_notes_slide else "[RESPALDO]")

    # ==== R16–R23. CALIDAD FINAL POR INSTANCIA (molde 26)
    for c in codes:
        s = s_calidad[c]
        titulo(s, "RESPALDO · CALIDAD FINAL", f"Calidad final en {c} ({etiqueta[c]})")
        marca_provisional(s, d)
        rk = d["sum"][d["sum"]["instance"] == c].sort_values("ranking_descriptivo")
        filas = [["Algoritmo", "Mediana", "IQR", "Mejor", "Peor", "Brecha med. %", "≤ 0,1 %", "≤ 0,5 %", "≤ 1 %"]]
        for _, r in rk.iterrows():
            filas.append([lab(r["algorithm"]), num(r["median"], 6), num(r["iqr"], 6), num(r["best"], 6), num(r["worst"], 6),
                          num(r["median_gap_pct"], 3), pct(r["success_0.1pct"], 0), pct(r["success_0.5pct"], 0), pct(r["success_1.0pct"], 0)])
        fill_table(s, "Table 5", filas, [1.1, 1.0, 1.0, 1.0, 1.0, 1.1, 0.9, 0.9, 0.9], font_pt=10, row_height_in=0.3)
        o = bf.loc[c]
        corridas_c = int(rk["runs"].max()) if len(rk) else 0
        set_text(s, "TextBox 6", f"LCOE en CNY/kWh. Brecha respecto del óptimo exacto de {c} ({num(o['optimum_lcoe_cny_per_kwh'], 6)}; "
                                 f"W = {num(o['optimum_wind_mw'], 2)} MW, E = {num(o['optimum_electrolyzer_mw'], 1)} MW, B = {num(o['optimum_battery_mw'], 1)} MW × {num(o['optimum_battery_duration_h'], 0)} h). "
                                 f"{corridas_c} corridas por algoritmo; factibles, como mínimo, {int(rk['feasible_runs'].min()) if len(rk) else 0} de {corridas_c}. "
                                 "Las tres últimas columnas son la fracción de corridas a menos de esa brecha.")
        set_notes(s, f"[RESPALDO] Usar si preguntan por valores exactos en {c}. Mediana, IQR, mejor, peor, brecha mediana al "
                     f"óptimo exacto y tasas de éxito de los {len(rk)} algoritmos, ordenados por mediana.")

    # ======================================================================================
    # ORDEN FINAL
    # ======================================================================================
    cuerpo = [S(1), S(2),
              S(4), S(7),
              S(9), s_modelo, s_dif, S(5),
              S(12), s_hibrido, s_pipe_alg,
              s_protocolo, s_banco, s_conv, s_brecha, s_p1_tabla, s_p2, s_p3, s_lectura, s_ing,
              s_objetivos, s_aporte, S(25)]
    respaldo = ([s_ecuaciones, S(27), S(29), S(30), s_pipe_detalle,
                 s_instancias, s_justas, s_mapa, s_a12, s_resto, s_base, s_rangos,
                 S(11), S(10), S(31)] + [s_calidad[c] for c in codes])
    reorder_and_prune(prs, cuerpo + respaldo)

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    try:
        prs.save(str(args.salida))
    except PermissionError:
        raise SystemExit(f"No se pudo escribir {args.salida.name}: está abierto en PowerPoint. Ciérrelo y vuelva a ejecutar.")

    # ---- Esquema y tiempos (las notas del cuerpo empiezan con [m:ss]) --------------------
    total = 0
    for n, slide in enumerate(cuerpo + respaldo, 1):
        nota = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
        m = re.match(r"\[(\d+):(\d\d)\]", nota)
        total += int(m.group(1)) * 60 + int(m.group(2)) if m else 0
        etiqueta_t = m.group(0) if m else "[resp.]"
        textos = [sh.text_frame.text for sh in slide.shapes if sh.has_text_frame and sh.name in ("TextBox 4", "TextBox 5", "TextBox 8")]
        nombre = next((t for t in textos if len(t) > 3), textos[0] if textos else "")
        print(f"{n:>2} {etiqueta_t:>8}  {nombre[:95]}")
    print("{} -> {} láminas de cuerpo ({}:{:02d} min) + {} de respaldo".format(
        args.salida, len(cuerpo), total // 60, total % 60, len(respaldo)))
    if d["provisional"]:
        print("AVISO:", d["aviso"], "- las láminas de resultados llevan la marca; vuelva a ejecutar con la corrida completa.")


if __name__ == "__main__":
    main()
