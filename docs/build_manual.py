#!/usr/bin/env python3
"""Compilador editorial reproducible del Manual Maestro Tang Primer 20K Dock.

Compila docs/manual_src/01_*.md .. 07_*.md + assets/ hacia:
  1. docs/Manual_Maestro_TangPrimer20K_Dock.html (autocontenido e interactivo)
  2. docs/Manual_Maestro_TangPrimer20K_Dock.pdf  (WeasyPrint o Chrome/Chromium headless)

Sin dependencias de red ni paquetes obligatorios de terceros.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

DOCS_DIR = Path(__file__).resolve().parent
ROOT_DIR = DOCS_DIR.parent
SRC_DIR = DOCS_DIR / "manual_src"
ASSETS_DIR = SRC_DIR / "assets"
MERMAID_CACHE_DIR = ASSETS_DIR / "mermaid_cache"
MERMAID_JS_LOCAL = ROOT_DIR / ".rag_cache" / "mermaid.min.js"
THEME_CSS = ASSETS_DIR / "manual_theme.css"
COVER_SVG = ASSETS_DIR / "cover_emblem.svg"

OUT_HTML = DOCS_DIR / "Manual_Maestro_TangPrimer20K_Dock.html"
OUT_PDF = DOCS_DIR / "Manual_Maestro_TangPrimer20K_Dock.pdf"

FORCE_MERMAID = False
MERMAID_FIG_COUNTER = 0

MERMAID_THEME_CONFIG = (
    "mermaid.initialize({"
    "startOnLoad:true,"
    "securityLevel:'loose',"
    "theme:'base',"
    "flowchart:{htmlLabels:false,useMaxWidth:true,curve:'basis',padding:22,nodeSpacing:30,rankSpacing:42,subGraphTitleMargin:{top:6,bottom:10}},"
    "themeVariables:{"
    "primaryColor:'#FAF6F8',"
    "primaryBorderColor:'#6C1D45',"
    "primaryTextColor:'#2D2D2D',"
    "lineColor:'#6C1D45',"
    "secondaryColor:'#F3E8EE',"
    "tertiaryColor:'#FFFFFF',"
    "clusterBkg:'#FAF6F8',"
    "clusterBorder:'#6C1D45',"
    "fontFamily:'-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica Neue, Arial, sans-serif',"
    "fontSize:'13px'"
    "}"
    "});"
)

MANUAL_TITLE = "Manual Técnico Maestro"
MANUAL_SUBTITLE = (
    "Sipeed Tang Primer 20K Dock — FPGA Gowin GW2A-LV18PG256C8/I7: "
    "Arquitectura, Entorno Dual (Gowin EDA / OSS CAD Suite), Síntesis RTL, "
    "Restricciones, Depuración y Prácticas de Laboratorio"
)
MANUAL_VERSION = "Edición 1.0 — Revisión Técnica"
MANUAL_DATE = dt.date.today().isoformat()


@dataclass
class TocEntry:
    level: int  # 1, 2, 3
    number: str
    title: str
    anchor: str


@dataclass
class ChapterData:
    index: int
    filename: str
    title: str
    anchor: str
    body_html: str
    headings: List[TocEntry] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Iconos SVG inline para callouts (sin dependencias externas)
# ---------------------------------------------------------------------------
CALLOUT_META = {
    "NOTE": (
        "note",
        "Nota Técnica",
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/>'
        '<line x1="12" y1="8" x2="12.01" y2="8"/></svg>',
    ),
    "TIP": (
        "tip",
        "Recomendación",
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M9 18h6"/><path d="M10 22h4"/>'
        '<path d="M12 2a7 7 0 0 0-4 12.7c.6.5 1 1.2 1 2V17h6v-.3c0-.8.4-1.5 1-2A7 7 0 0 0 12 2z"/></svg>',
    ),
    "IMPORTANT": (
        "important",
        "Importante",
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<polygon points="12 2 15 8 22 9 17 14 18 21 12 17.5 6 21 7 14 2 9 9 8 12 2"/></svg>',
    ),
    "WARNING": (
        "warning",
        "Advertencia",
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
        '<line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    ),
    "CAUTION": (
        "caution",
        "Precaución Crítica",
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<polygon points="7.86 2 16.14 2 22 7.86 22 16.14 16.14 22 7.86 22 2 16.14 2 7.86 7.86 2"/>'
        '<line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
    ),
}


def slugify(text: str) -> str:
    plain = re.sub(r"`([^`]+)`", r"\1", text)
    plain = re.sub(r"[*_~]+", "", plain)
    plain = unicodedata.normalize("NFKD", plain)
    plain = "".join(ch for ch in plain if not unicodedata.combining(ch))
    plain = re.sub(r"[^a-zA-Z0-9]+", "-", plain).strip("-").lower()
    return plain or "seccion"


def strip_md_inline(text: str) -> str:
    t = re.sub(r"`([^`]+)`", r"\1", text)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"\*\*\*([^*]+)\*\*\*", r"\1", t)
    t = re.sub(r"\*\*([\s\S]+?)\*\*", r"\1", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\1", t)
    return t.strip()


def strip_existing_number(title: str) -> str:
    """Evita duplicar numeración si el encabezado ya inicia con '1. ' o '2.3 '."""
    return re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", title).strip()


# ---------------------------------------------------------------------------
# Resaltado de sintaxis ligero (clases .tok-* de manual_theme.css)
# ---------------------------------------------------------------------------
def _highlight_with_regex(code: str, rules: List[Tuple[str, Optional[str]]]) -> str:
    master = re.compile("|".join(f"(?P<G{i}>{pat})" for i, (pat, _) in enumerate(rules)), re.MULTILINE)
    out: List[str] = []
    pos = 0
    for m in master.finditer(code):
        if m.start() > pos:
            out.append(html.escape(code[pos : m.start()]))
        grp_idx = int(m.lastgroup[1:])  # type: ignore[index]
        cls = rules[grp_idx][1]
        esc = html.escape(m.group(0))
        if cls:
            out.append(f'<span class="{cls}">{esc}</span>')
        else:
            out.append(esc)
        pos = m.end()
    if pos < len(code):
        out.append(html.escape(code[pos:]))
    return "".join(out)


VERILOG_RULES = [
    (r"//[^\n]*", "tok-com"),
    (r"/\*[\s\S]*?\*/", "tok-com"),
    (r'"(?:\\.|[^"\\])*"', "tok-str"),
    (r"`[a-zA-Z_]\w*", "tok-attr"),
    (r"\b\d*'[bBoOdDhH][0-9a-fA-FxXzZ_]+\b|\b\d+(?:_\d+)*\b", "tok-num"),
    (r"\b(?:module|endmodule|input|output|inout|wire|reg|logic|localparam|parameter|integer|"
     r"always|begin|end|if|else|case|casex|casez|endcase|default|posedge|negedge|or|and|"
     r"assign|generate|endgenerate|genvar|for|initial|task|endtask|function|endfunction)\b", "tok-kw"),
    (r"\b(?:signed|unsigned|real|time|event|supply0|supply1)\b", "tok-type"),
    (r"\$[a-zA-Z_]\w*", "tok-fn"),
    (r"\(\*[\s\S]*?\*\)", "tok-attr"),
    (r"[<=!>&|~^+\-*/?:]+", "tok-op"),
]

VHDL_RULES = [
    (r"--[^\n]*", "tok-com"),
    (r'"(?:[^"]|"")*"', "tok-str"),
    (r"'(?:0|1|Z|X|U|-|L|H|W)'", "tok-num"),
    (r"\b\d+(?:_\d+)*(?:#[0-9a-fA-F_]+#)?\b", "tok-num"),
    (r"\b(?:library|use|entity|is|port|generic|end|architecture|of|begin|signal|constant|"
     r"variable|type|subtype|process|if|then|elsif|else|case|when|others|for|loop|generate|"
     r"in|out|inout|buffer|map|component|rising_edge|falling_edge|downto|to|and|or|not|xor|xnor)\b", "tok-kw"),
    (r"\b(?:std_logic|std_logic_vector|unsigned|signed|integer|natural|positive|boolean|bit|bit_vector|all)\b", "tok-type"),
    (r"[a-zA-Z_]\w*(?=\s*\()", "tok-fn"),
    (r"<=|:=|=>|/=|>=|<=|[+\-*/=&|]", "tok-op"),
]

TCL_RULES = [
    (r"#[^\n]*", "tok-com"),
    (r"//[^\n]*", "tok-com"),
    (r'"(?:\\.|[^"\\])*"', "tok-str"),
    (r"\b(?:IO_LOC|IO_PORT|INS_LOC|CLOCK_LOC|NET_LOC|GROUP|GRP_LOC|USE_VREF_DRIVER|"
     r"create_clock|create_generated_clock|set_clock_groups|set_input_delay|set_output_delay|"
     r"set_false_path|set_multicycle_path|set_max_delay|set_min_delay|set_clock_uncertainty|"
     r"set_clock_latency|report_timing|get_ports|get_pins|get_clocks|get_nets|all_inputs|all_outputs)\b", "tok-kw"),
    (r"\b(?:IO_TYPE|PULL_MODE|DRIVE|SLEW_RATE|OPEN_DRAIN|HYSTERESIS|PCI_CLAMP|VREF|"
     r"Diff_RESISTOR|BANK_VCCIO|exclusive)\b", "tok-attr"),
    (r"\b(?:LVCMOS33|LVCMOS25|LVCMOS18|LVCMOS15|LVCMOS12|LVTTL33|LVDS25|SSTL15|NONE|UP|DOWN|KEEPER|FAST|SLOW|ON|OFF)\b", "tok-type"),
    (r"-[a-zA-Z_][\w-]*", "tok-fn"),
    (r"\b\d+(?:\.\d+)?\b", "tok-num"),
]

BASH_RULES = [
    (r"#[^\n]*", "tok-com"),
    (r'"(?:\\.|[^"\\])*"', "tok-str"),
    (r"'[^']*'", "tok-str"),
    (r"\$\{?[A-Za-z_]\w*\}?", "tok-attr"),
    (r"\b(?:sudo|export|source|cd|ls|mkdir|rm|cp|mv|echo|cat|chmod|git|python3|uv|brew|pacman|"
     r"yosys|nextpnr-himbaechel|gowin_pack|openFPGALoader|iverilog|vvp|ghdl|gtkwave|make|udevadm|"
     r"usbipd|if|then|else|fi|for|do|done|grep|find|lsusb|dmesg)\b", "tok-kw"),
    (r"--?[a-zA-Z0-9_-]+", "tok-fn"),
    (r"\b\d+(?:\.\d+)?\b", "tok-num"),
]

MAKEFILE_RULES = [
    (r"#[^\n]*", "tok-com"),
    (r"\$\([^)]+\)|\$[@<^?*]", "tok-attr"),
    (r"^[A-Za-z0-9_.-]+(?=\s*:(?!=))", "tok-fn"),
    (r"^[A-Za-z_][A-Za-z0-9_]*(?=\s*(?:\?|:|\+)?=)", "tok-type"),
    (r"\b(?:ifeq|ifneq|ifdef|ifndef|else|endif|include|\.PHONY|export|override)\b", "tok-kw"),
    (r'"(?:\\.|[^"\\])*"', "tok-str"),
    (r"'[^']*'", "tok-str"),
]


def highlight_code(code: str, lang: str) -> str:
    l = lang.lower().strip()
    if l in ("verilog", "v", "systemverilog", "sv"):
        return _highlight_with_regex(code, VERILOG_RULES)
    if l in ("vhdl", "vhd"):
        return _highlight_with_regex(code, VHDL_RULES)
    if l in ("tcl", "cst", "sdc"):
        return _highlight_with_regex(code, TCL_RULES)
    if l in ("bash", "sh", "zsh", "shell"):
        return _highlight_with_regex(code, BASH_RULES)
    if l in ("makefile", "make"):
        return _highlight_with_regex(code, MAKEFILE_RULES)
    return html.escape(code)


def display_lang_label(lang: str) -> str:
    mapping = {
        "verilog": "Verilog-2001",
        "vhdl": "VHDL-93",
        "tcl": "CST / SDC / Tcl",
        "cst": "Gowin CST",
        "sdc": "Timing SDC",
        "bash": "Shell / Bash",
        "sh": "Shell",
        "makefile": "Makefile",
        "text": "Diagrama / Texto",
        "": "Código",
    }
    return mapping.get(lang.lower().strip(), lang.upper())


# ---------------------------------------------------------------------------
# Formateo inline Markdown
# ---------------------------------------------------------------------------
def _format_table_code(raw: str, in_header: bool) -> str:
    """Etiqueta código inline dentro de tablas para proteger tokens cortos y permitir cortes limpios en rutas largas."""
    esc = html.escape(raw)
    if in_header:
        return f'<code class="code-nowrap">{esc}</code>'
    has_space = " " in raw
    has_slash = "/" in raw
    is_date = bool(re.match(r"^\d{4}-\d{2}-\d{2}$", raw))
    if (is_date or (not has_space and not has_slash and len(raw) <= 16)):
        return f'<code class="code-nowrap">{esc}</code>'
    # Insertar puntos de corte discretos (<wbr>) tras '/' y tras '_' en tokens muy largos sin espacios
    esc_wbr = esc.replace("/", "/<wbr>")
    if not has_space and len(raw) > 22:
        esc_wbr = esc_wbr.replace("_", "_<wbr>")
    return f'<code class="code-wrap">{esc_wbr}</code>'


def render_inline(text: str, in_table: bool = False, in_header: bool = False) -> str:
    # Proteger fragmentos de código inline primero
    code_slots: List[str] = []

    def _save_code(m: re.Match) -> str:
        idx = len(code_slots)
        raw = m.group(1)
        if in_table:
            code_slots.append(_format_table_code(raw, in_header=in_header))
        else:
            code_slots.append(f"<code>{html.escape(raw)}</code>")
        return f"\x00CODE{idx}\x00"

    work = re.sub(r"`([^`]+)`", _save_code, text)
    work = html.escape(work, quote=False)

    # En encabezados de tabla, mantener unidos paréntesis con tokens cortos ej. (`2022-09-05`), (`GW2A-18`)
    if in_header:
        work = re.sub(r"\((\x00CODE\d+\x00)\)", r'<span class="nowrap-group">(\1)</span>', work)

    # Enlaces Markdown [texto](url)
    def _render_link(m: re.Match) -> str:
        label = m.group(1)
        url = html.escape(m.group(2), quote=True)
        extra = ' target="_blank" rel="noopener noreferrer"' if url.startswith(("http://", "https://")) else ""
        return f'<a href="{url}"{extra}>{label}</a>'

    work = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", _render_link, work)

    # Negrita + cursiva, negrita, cursiva, tachado
    work = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", work)
    work = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", work)
    work = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", work)
    work = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", work)

    for idx, snippet in enumerate(code_slots):
        work = work.replace(f"\x00CODE{idx}\x00", snippet)
    return work


# ---------------------------------------------------------------------------
# Conversor Markdown a HTML por bloques
# ---------------------------------------------------------------------------
def _split_table_row(line: str) -> List[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    # Respetar \| escapado y | dentro de `código inline`
    cells: List[str] = []
    buf: List[str] = []
    in_code = False
    i = 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s) and s[i + 1] in ("|", "`"):
            buf.append(s[i + 1])
            i += 2
            continue
        if s[i] == "`":
            in_code = not in_code
            buf.append(s[i])
            i += 1
            continue
        if s[i] == "|" and not in_code:
            cells.append("".join(buf).strip())
            buf = []
            i += 1
            continue
        buf.append(s[i])
        i += 1
    cells.append("".join(buf).strip())
    return cells


def _is_table_sep(line: str) -> bool:
    s = line.strip()
    if "|" not in s and "-" not in s:
        return False
    cells = _split_table_row(s)
    if not cells:
        return False
    return all(bool(re.match(r"^:?-{1,}:?$", c.strip())) for c in cells)


def _table_alignments(sep_line: str) -> List[str]:
    aligns: List[str] = []
    for c in _split_table_row(sep_line):
        c = c.strip()
        if c.startswith(":") and c.endswith(":"):
            aligns.append("center")
        elif c.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    return aligns


def _clean_mermaid_svg(svg_raw: str) -> str:
    """Ajusta el SVG generado por Mermaid para escalado responsivo limpio en HTML y PDF."""
    svg = svg_raw.strip()
    # Garantizar atributo width="100%" y quitar anchos máximos rígidos de Mermaid
    def _fix_svg_tag(m: re.Match) -> str:
        tag = m.group(0)
        tag = re.sub(r'\swidth="[^"]*"', "", tag)
        tag = re.sub(r'\sheight="[^"]*"', "", tag)
        tag = re.sub(r'\sstyle="[^"]*max-width:[^"]*"', "", tag)
        return tag[:-1] + ' width="100%" style="max-width:100%;height:auto;">'

    svg = re.sub(r"<svg\b[^>]*>", _fix_svg_tag, svg, count=1)
    return svg


def render_mermaid_to_svg(code: str) -> str:
    """Pre-renderiza un diagrama Mermaid a SVG vectorial embebido con caché persistente."""
    MERMAID_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256((code.strip() + "\n" + MERMAID_THEME_CONFIG).encode("utf-8")).hexdigest()[:12]
    cache_path = MERMAID_CACHE_DIR / f"{digest}.svg"

    if cache_path.exists() and not FORCE_MERMAID:
        cached = cache_path.read_text(encoding="utf-8")
        if "<svg" in cached and "</svg>" in cached:
            print(f"    [Mermaid] Cache hit: {cache_path.name}")
            return cached

    # 1. Intentar mmdc si está instalado localmente
    mmdc_bin = shutil.which("mmdc")
    if mmdc_bin:
        with tempfile.TemporaryDirectory(prefix="tang_mmdc_") as tmp_dir:
            in_mmd = Path(tmp_dir) / "diagram.mmd"
            out_svg = Path(tmp_dir) / "diagram.svg"
            in_mmd.write_text(code, encoding="utf-8")
            res = subprocess.run(
                [mmdc_bin, "-i", str(in_mmd), "-o", str(out_svg), "-b", "transparent"],
                capture_output=True,
                text=True,
                check=False,
            )
            if res.returncode == 0 and out_svg.exists():
                svg_clean = _clean_mermaid_svg(out_svg.read_text(encoding="utf-8"))
                cache_path.write_text(svg_clean, encoding="utf-8")
                print(f"    [Mermaid] Renderizado con mmdc -> {cache_path.name}")
                return svg_clean

    # 2. Renderizar con Chrome/Chromium headless + mermaid.min.js local
    chrome_bin = find_chrome()
    if not chrome_bin:
        raise RuntimeError(
            "No se encontró mmdc ni Chrome/Chromium para pre-renderizar diagramas Mermaid."
        )
    if not MERMAID_JS_LOCAL.exists():
        raise RuntimeError(
            f"Falta {MERMAID_JS_LOCAL} y no existe caché SVG en {cache_path}. "
            "Descargue mermaid.min.js a .rag_cache/mermaid.min.js."
        )

    mermaid_uri = MERMAID_JS_LOCAL.resolve().as_uri()
    escaped_code = html.escape(code.strip())
    render_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<style>body {{ margin: 0; padding: 16px; background: #FAF6F8; }}</style>
<script src="{mermaid_uri}"></script>
<script>{MERMAID_THEME_CONFIG}</script>
</head>
<body>
<div class="mermaid">
{escaped_code}
</div>
</body>
</html>
"""
    with tempfile.TemporaryDirectory(prefix="tang_mermaid_chrome_") as tmp_dir:
        tmp_html = Path(tmp_dir) / "render.html"
        profile_dir = Path(tmp_dir) / "profile"
        profile_dir.mkdir()
        tmp_html.write_text(render_html, encoding="utf-8")
        cmd = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-crash-reporter",
            "--disable-dev-shm-usage",
            "--allow-file-access-from-files",
            f"--user-data-dir={profile_dir}",
            "--virtual-time-budget=8000",
            "--dump-dom",
            tmp_html.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"Error ejecutando Chrome headless para Mermaid: {res.stderr.strip()[:400]}")

    m_svg = re.search(r"(<svg\b[^>]*id=\"mermaid-[^\"]*\"[\s\S]*?</svg>)", res.stdout)
    if not m_svg:
        m_svg = re.search(r"(<svg\b[\s\S]*?</svg>)", res.stdout)
    if not m_svg:
        raise RuntimeError(
            "Chrome headless no devolvió un <svg> de Mermaid válido. "
            f"Salida parcial: {res.stdout[:400]}"
        )
    svg_clean = _clean_mermaid_svg(m_svg.group(1))
    cache_path.write_text(svg_clean, encoding="utf-8")
    print(f"    [Mermaid] Renderizado SVG con Chrome headless -> {cache_path.name} ({len(svg_clean):,} bytes)")
    return svg_clean


def _maybe_badge(cell_md: str, col_header: str = "") -> Optional[str]:
    """Aplica badges visuales a etiquetas de estado/severidad (incluyendo celdas mixtas como D-02)."""
    raw = cell_md.strip()
    upper_plain = raw.strip("*` ").upper()
    hdr_u = col_header.strip().upper()

    if raw in ("✅", "PASS", "`PASS`", "**PASS**", "RESUELTO", "**RESUELTO**"):
        return f'<span class="badge-ok">{render_inline(raw)}</span>'
    if raw in ("WARN", "`WARN`", "**WARN**", "MEDIA", "**MEDIA**"):
        return f'<span class="badge-warn">{render_inline(raw)}</span>'
    if raw in ("FIX", "`FIX`", "**FIX**", "BAJA", "**BAJA**"):
        return f'<span class="badge-info">{render_inline(raw)}</span>'
    if upper_plain in ("DNP/OMITIDO", "ERROR ELÉCTRICO", "INCONSISTENTE", "ALTA"):
        return f'<span class="badge-err">{render_inline(raw)}</span>'

    # Celda compuesta en columna de Severidad/Estado (ej. D-02: **RESUELTO** *(01_blink)* / **ALTA** *(UART_HELLO)*)
    if "SEVERIDAD" in hdr_u or "ESTADO" in hdr_u:
        if any(tok in raw.upper() for tok in ("RESUELTO", "ALTA", "MEDIA", "BAJA")):
            html_cell = render_inline(raw)
            html_cell = re.sub(
                r"<strong>RESUELTO</strong>",
                '<span class="badge-ok">RESUELTO</span>',
                html_cell,
            )
            html_cell = re.sub(
                r"<strong>ALTA</strong>",
                '<span class="badge-err">ALTA</span>',
                html_cell,
            )
            html_cell = re.sub(
                r"<strong>MEDIA</strong>",
                '<span class="badge-warn">MEDIA</span>',
                html_cell,
            )
            html_cell = re.sub(
                r"<strong>BAJA</strong>",
                '<span class="badge-info">BAJA</span>',
                html_cell,
            )
            return html_cell
    return None


def parse_markdown_chapter(
    md_text: str,
    chapter_idx: int,
    seen_ids: set[str],
) -> Tuple[str, str, List[TocEntry]]:
    lines = md_text.splitlines()
    out: List[str] = []
    headings: List[TocEntry] = []
    chapter_title = f"Capítulo {chapter_idx}"
    chapter_anchor = f"cap-{chapter_idx:02d}"

    h2_num = 0
    h3_num = 0

    def unique_id(base: str) -> str:
        cand = base
        n = 2
        while cand in seen_ids:
            cand = f"{base}-{n}"
            n += 1
        seen_ids.add(cand)
        return cand

    i = 0
    total = len(lines)

    while i < total:
        line = lines[i]
        stripped = line.strip()

        # Línea vacía
        if not stripped:
            i += 1
            continue

        # Bloque de código cercado ```lang (tratamiento vectorial nativo para mermaid)
        m_fence = re.match(r"^```([a-zA-Z0-9_+-]*)\s*$", stripped)
        if m_fence:
            lang = m_fence.group(1)
            code_lines: List[str] = []
            i += 1
            while i < total and not re.match(r"^```\s*$", lines[i].strip()):
                code_lines.append(lines[i])
                i += 1
            if i < total:
                i += 1  # consumir cierre ```
            code_raw = "\n".join(code_lines)
            if lang.lower().strip() == "mermaid":
                global MERMAID_FIG_COUNTER
                MERMAID_FIG_COUNTER += 1
                svg_markup = render_mermaid_to_svg(code_raw)
                cap_title = headings[-1].title if headings else f"Diagrama {MERMAID_FIG_COUNTER}"
                out.append(
                    f'<figure class="mermaid-figure">'
                    f'{svg_markup}'
                    f'<figcaption>Figura {MERMAID_FIG_COUNTER}: {html.escape(cap_title)}</figcaption>'
                    f'</figure>'
                )
                continue
            highlighted = highlight_code(code_raw, lang)
            lang_label = display_lang_label(lang)
            code_cls = f'language-{html.escape(lang)}' if lang else "language-text"
            out.append(
                f'<div class="code-block">'
                f'<div class="code-header">'
                f'<span class="code-lang">{html.escape(lang_label)}</span>'
                f'<button type="button" class="copy-btn" onclick="copyCode(this)">Copiar</button>'
                f'</div>'
                f'<pre><code class="{code_cls}">{highlighted}</code></pre>'
                f'</div>'
            )
            continue

        # Encabezados # .. ####
        m_h = re.match(r"^(#{1,4})\s+(.+?)\s*#*\s*$", line)
        if m_h:
            lvl = len(m_h.group(1))
            raw_title = m_h.group(2).strip()
            clean_title = strip_existing_number(strip_md_inline(raw_title))
            display_inline = strip_existing_number(raw_title)

            if lvl == 1:
                chapter_title = clean_title
                chapter_anchor = unique_id(f"cap-{chapter_idx:02d}-{slugify(clean_title)}")
                num_str = f"{chapter_idx}"
                out.append(
                    f'<h1 id="{chapter_anchor}">'
                    f'<span class="chapter-kicker">Capítulo {chapter_idx:02d}</span>'
                    f'{render_inline(display_inline)}'
                    f'</h1>'
                )
                headings.append(TocEntry(1, num_str, clean_title, chapter_anchor))
                h2_num = 0
                h3_num = 0
            elif lvl == 2:
                h2_num += 1
                h3_num = 0
                num_str = f"{chapter_idx}.{h2_num}"
                anc = unique_id(f"sec-{chapter_idx}-{h2_num}-{slugify(clean_title)}")
                out.append(f'<h2 id="{anc}"><span class="sec-num">{num_str}</span> {render_inline(display_inline)}</h2>')
                headings.append(TocEntry(2, num_str, clean_title, anc))
            elif lvl == 3:
                h3_num += 1
                num_str = f"{chapter_idx}.{h2_num}.{h3_num}"
                anc = unique_id(f"sec-{chapter_idx}-{h2_num}-{h3_num}-{slugify(clean_title)}")
                out.append(f'<h3 id="{anc}"><span class="sec-num">{num_str}</span> {render_inline(display_inline)}</h3>')
                headings.append(TocEntry(3, num_str, clean_title, anc))
            else:
                anc = unique_id(f"h4-{slugify(clean_title)}")
                out.append(f'<h4 id="{anc}">{render_inline(raw_title)}</h4>')
            i += 1
            continue

        # Regla horizontal
        if re.match(r"^(?:---+|\*\*\*+|___+)\s*$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Cita / Alerta GFM (> [!NOTE] ...)
        if stripped.startswith(">"):
            bq_lines: List[str] = []
            while i < total and lines[i].lstrip().startswith(">"):
                bq_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            first_bq = bq_lines[0].strip() if bq_lines else ""
            m_alert = re.match(r"^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$", first_bq, re.IGNORECASE)
            if m_alert:
                key = m_alert.group(1).upper()
                cls, label, icon = CALLOUT_META[key]
                rest_first = m_alert.group(2).strip()
                inner_lines = ([rest_first] if rest_first else []) + bq_lines[1:]
                inner_html = _render_inner_blocks(inner_lines)
                out.append(
                    f'<div class="callout {cls}" role="note">'
                    f'<div class="callout-title">{icon}<span>{label}</span></div>'
                    f'<div class="callout-body">{inner_html}</div>'
                    f'</div>'
                )
            else:
                inner_html = _render_inner_blocks(bq_lines)
                out.append(f"<blockquote>{inner_html}</blockquote>")
            continue

        # Tabla GFM
        if "|" in line and i + 1 < total and _is_table_sep(lines[i + 1]):
            headers = _split_table_row(line)
            aligns = _table_alignments(lines[i + 1])
            i += 2
            rows: List[List[str]] = []
            while i < total and lines[i].strip() and "|" in lines[i]:
                rows.append(_split_table_row(lines[i]))
                i += 1

            # Detectar columnas compactas y tablas densas globalmente
            col_max = [len(strip_md_inline(h)) for h in headers]
            for r in rows:
                for c in range(len(headers)):
                    val = strip_md_inline(r[c]) if c < len(r) else ""
                    if len(val) > col_max[c]:
                        col_max[c] = len(val)

            compact_hdr0 = {
                "ID", "#", "REF.", "REF", "BANCO", "PIN", "PIN FPGA",
                "SEÑAL", "SEÑAL .CST", "COMANDO", "CÓDIGO", "ARCHIVO", "CAP.",
                "MODO", "VERSIÓN", "POSICIÓN", "PREFIJO", "ATRIBUTO",
                "EXTENSIÓN", "PRIMITIVA", "GRUPO", "TÉRMINO / ACRÓNIMO",
                "TÉRMINO CONSULTADO",
            }
            compact_hdr_any = {
                "PIN", "PIN FPGA", "DIRECCIÓN", "FECHA", "PÁGINA", ".CST",
                "UNIDADES", "MÍNIMO", "NOMINAL", "MÁXIMO", "PULL-UP PCB",
            }
            compact_cols = [False] * len(headers)
            for c, h in enumerate(headers):
                h_plain = strip_md_inline(h).upper()
                if c == 0 and h_plain in compact_hdr0 and col_max[0] <= 18:
                    compact_cols[c] = True
                elif (
                    c > 0
                    and len(headers) <= 7
                    and h_plain in compact_hdr_any
                    and col_max[c] <= 14
                    and len(h_plain) <= 14
                ):
                    compact_cols[c] = True

            th_parts: List[str] = []
            for c, h in enumerate(headers):
                th_cls = ' class="col-compact"' if compact_cols[c] else ""
                al_h = aligns[c] if c < len(aligns) else "left"
                th_parts.append(
                    f'<th{th_cls} style="text-align:{al_h}">'
                    f'{render_inline(h, in_table=True, in_header=True)}</th>'
                )
            thead = "".join(th_parts)
            tbody_rows: List[str] = []
            for r in rows:
                tds: List[str] = []
                for c in range(len(headers)):
                    cell = r[c] if c < len(r) else ""
                    al = aligns[c] if c < len(aligns) else "left"
                    badged = _maybe_badge(cell, headers[c])
                    content = badged if badged is not None else render_inline(cell, in_table=True)
                    td_cls = ' class="col-compact"' if compact_cols[c] else ""
                    tds.append(f'<td{td_cls} style="text-align:{al}">{content}</td>')
                tbody_rows.append(f"<tr>{''.join(tds)}</tr>")

            table_classes: List[str] = []
            first_hdr = strip_md_inline(headers[0]).upper() if headers else ""
            if first_hdr in ("ID", "#"):
                table_classes.append("table-id-col")
            if len(headers) >= 8:
                table_classes.append("table-dense")
            table_cls = f' class="{" ".join(table_classes)}"' if table_classes else ""

            out.append(
                f'<div class="table-wrap"><table{table_cls}><thead><tr>{thead}</tr></thead>'
                f'<tbody>{"".join(tbody_rows)}</tbody></table></div>'
            )
            continue

        # Listas (soporta anidadas simples y bloques ``` cercados indentados)
        if re.match(r"^\s*(?:[-*+]|\d+\.)\s+", line):
            list_lines: List[str] = []
            in_list_fence = False
            while i < total:
                cur = lines[i]
                if in_list_fence:
                    list_lines.append(cur)
                    if re.match(r"^\s*```\s*$", cur):
                        in_list_fence = False
                    i += 1
                    continue
                if not cur.strip():
                    if i + 1 < total and re.match(r"^(?:\s*(?:[-*+]|\d+\.)\s+|\s{2,}\S)", lines[i + 1]):
                        list_lines.append("")
                        i += 1
                        continue
                    break
                if re.match(r"^\s*```", cur):
                    in_list_fence = True
                    list_lines.append(cur)
                    i += 1
                    continue
                if re.match(r"^\s*(?:[-*+]|\d+\.)\s+", cur) or re.match(r"^\s{2,}\S", cur):
                    list_lines.append(cur)
                    i += 1
                else:
                    break
            out.append(_render_list(list_lines))
            continue

        # Párrafo normal
        para_lines: List[str] = []
        while i < total:
            cur = lines[i]
            cs = cur.strip()
            if not cs:
                break
            if (
                cs.startswith("```")
                or re.match(r"^#{1,4}\s+", cur)
                or cs.startswith(">")
                or re.match(r"^(?:---+|\*\*\*+|___+)\s*$", cs)
                or re.match(r"^\s*(?:[-*+]|\d+\.)\s+", cur)
                or ("|" in cur and i + 1 < total and _is_table_sep(lines[i + 1]))
            ):
                break
            para_lines.append(cs)
            i += 1
        if para_lines:
            out.append(f"<p>{render_inline(' '.join(para_lines))}</p>")

    return "\n".join(out), chapter_title, chapter_anchor, headings


def parse_chapter(md_text: str, chapter_idx: int, seen_ids: set[str]) -> ChapterData:
    body_html, title, anchor, headings = parse_markdown_chapter(md_text, chapter_idx, seen_ids)
    return ChapterData(
        index=chapter_idx,
        filename="",
        title=title,
        anchor=anchor,
        body_html=body_html,
        headings=headings,
    )


def _render_inner_blocks(lines: List[str]) -> str:
    """Renderiza párrafos y listas dentro de callouts o blockquotes."""
    html_parts: List[str] = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        if re.match(r"^\s*(?:[-*+]|\d+\.)\s+", line):
            sub: List[str] = []
            while i < n and (
                re.match(r"^\s*(?:[-*+]|\d+\.)\s+", lines[i])
                or (lines[i].startswith("  ") and lines[i].strip())
            ):
                sub.append(lines[i])
                i += 1
            html_parts.append(_render_list(sub))
            continue
        # Bloque de código dentro de callout
        m_f = re.match(r"^```([a-zA-Z0-9_+-]*)\s*$", s)
        if m_f:
            lang = m_f.group(1)
            code_l: List[str] = []
            i += 1
            while i < n and not re.match(r"^```\s*$", lines[i].strip()):
                code_l.append(lines[i])
                i += 1
            if i < n:
                i += 1
            html_parts.append(
                f'<pre><code>{highlight_code(chr(10).join(code_l), lang)}</code></pre>'
            )
            continue
        p: List[str] = []
        while i < n and lines[i].strip() and not re.match(r"^\s*(?:[-*+]|\d+\.)\s+", lines[i]) and not lines[i].strip().startswith("```"):
            p.append(lines[i].strip())
            i += 1
        if p:
            html_parts.append(f"<p>{render_inline(' '.join(p))}</p>")
    return "\n".join(html_parts)


def _render_list(lines: List[str]) -> str:
    """Convierte listas Markdown con soporte de anidamiento y bloques ``` cercados."""
    items: List[Tuple[int, str, str, List[str]]] = []  # (indent, tag, content, extra_html_blocks)
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        m_fence = re.match(r"^(\s*)```([a-zA-Z0-9_+-]*)\s*$", line)
        if m_fence and items:
            base_ind = len(m_fence.group(1))
            lang = m_fence.group(2)
            code_l: List[str] = []
            i += 1
            while i < n and not re.match(r"^\s*```\s*$", lines[i]):
                cl = lines[i]
                if cl.startswith(" " * base_ind):
                    cl = cl[base_ind:]
                code_l.append(cl)
                i += 1
            if i < n:
                i += 1
            highlighted = highlight_code("\n".join(code_l), lang)
            lang_label = display_lang_label(lang)
            code_cls = f"language-{html.escape(lang)}" if lang else "language-text"
            block_html = (
                f'<div class="code-block">'
                f'<div class="code-header">'
                f'<span class="code-lang">{html.escape(lang_label)}</span>'
                f'<button type="button" class="copy-btn" onclick="copyCode(this)">Copiar</button>'
                f'</div>'
                f'<pre><code class="{code_cls}">{highlighted}</code></pre>'
                f'</div>'
            )
            items[-1][3].append(block_html)
            continue
        m = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", line)
        if m:
            indent = len(m.group(1).expandtabs(2))
            tag = "ol" if m.group(2)[0].isdigit() else "ul"
            items.append((indent, tag, m.group(3).strip(), []))
        elif items:
            ind, tg, txt, extras = items[-1]
            if extras:
                extras.append(f"<p>{render_inline(line.strip())}</p>")
            else:
                items[-1] = (ind, tg, f"{txt} {line.strip()}", extras)
        i += 1

    if not items:
        return ""

    out: List[str] = []
    stack: List[Tuple[int, str]] = []  # (indent, tag)

    for ind, tag, txt, extras in items:
        item_html = render_inline(txt) + "".join(extras)
        if not stack:
            out.append(f"<{tag}><li>{item_html}")
            stack.append((ind, tag))
            continue

        top_ind, top_tag = stack[-1]
        if ind > top_ind + 1:
            out.append(f"<{tag}><li>{item_html}")
            stack.append((ind, tag))
        elif ind >= top_ind - 1 and tag == top_tag:
            out.append(f"</li><li>{item_html}")
        else:
            while stack and ind < stack[-1][0] - 1:
                _, closed_tag = stack.pop()
                out.append(f"</li></{closed_tag}>")
            if stack and stack[-1][1] != tag:
                _, closed_tag = stack.pop()
                out.append(f"</li></{closed_tag}><{tag}><li>{item_html}")
                stack.append((ind, tag))
            elif stack:
                out.append(f"</li><li>{item_html}")
            else:
                out.append(f"<{tag}><li>{item_html}")
                stack.append((ind, tag))

    while stack:
        _, closed_tag = stack.pop()
        out.append(f"</li></{closed_tag}>")

    return "".join(out)


# ---------------------------------------------------------------------------
# Construcción del documento HTML completo autocontenido
# ---------------------------------------------------------------------------
def build_html(chapters: List[ChapterData], css_text: str, emblem_svg: str) -> str:
    # Navegación lateral
    nav_items: List[str] = [
        '<li class="lvl-1"><a class="nav-link lvl-1" href="#portada">Portada</a></li>',
        '<li class="lvl-1"><a class="nav-link lvl-1" href="#indice">Índice General</a></li>',
    ]
    toc_items: List[str] = []

    for ch in chapters:
        for h in ch.headings:
            label = html.escape(h.title)
            num = html.escape(h.number)
            if h.level == 1:
                nav_items.append(
                    f'<li class="lvl-1"><a class="nav-link lvl-1" href="#{h.anchor}">'
                    f'{num}. {label}</a></li>'
                )
                toc_items.append(
                    f'<li class="toc-item toc-lvl-1">'
                    f'<a href="#{h.anchor}"><span class="toc-num">{num}.</span> {label}</a></li>'
                )
            elif h.level == 2:
                nav_items.append(
                    f'<li class="lvl-2"><a class="nav-link lvl-2" href="#{h.anchor}">'
                    f'{num} {label}</a></li>'
                )
                toc_items.append(
                    f'<li class="toc-item toc-lvl-2">'
                    f'<a href="#{h.anchor}"><span class="toc-num">{num}</span> {label}</a></li>'
                )
            elif h.level == 3:
                nav_items.append(
                    f'<li class="lvl-3"><a class="nav-link lvl-3" href="#{h.anchor}">'
                    f'{num} {label}</a></li>'
                )

    chapters_html = "\n".join(
        f'<article class="chapter" id="{ch.anchor}-wrap" data-chapter="{ch.index}">\n'
        f'<div class="chapter-body">\n{ch.body_html}\n</div>\n'
        f'</article>'
        for ch in chapters
    )

    js = r"""
(function () {
  const sidebar = document.getElementById("sidebar");
  const toggleBtn = document.getElementById("mobileToggle");
  const searchInput = document.getElementById("sidebarSearch");
  const navLinks = Array.from(document.querySelectorAll(".nav-link"));

  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });
  }

  navLinks.forEach((link) => {
    link.addEventListener("click", () => {
      if (window.innerWidth <= 960 && sidebar) {
        sidebar.classList.remove("open");
      }
    });
  });

  if (searchInput) {
    const items = Array.from(document.querySelectorAll("#navList li"));
    searchInput.addEventListener("input", () => {
      const q = searchInput.value.trim().toLowerCase();
      items.forEach((li) => {
        const txt = li.textContent.toLowerCase();
        li.style.display = !q || txt.includes(q) ? "" : "none";
      });
    });
  }

  const headings = Array.from(document.querySelectorAll("h1[id], h2[id], h3[id], #portada, #indice"));
  const linkById = new Map();
  navLinks.forEach((a) => {
    const href = a.getAttribute("href");
    if (href && href.startsWith("#")) linkById.set(href.slice(1), a);
  });

  if ("IntersectionObserver" in window && headings.length) {
    const obs = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (!visible.length) return;
        const id = visible[0].target.id;
        const target = linkById.get(id);
        if (target) {
          navLinks.forEach((l) => l.classList.remove("active"));
          target.classList.add("active");
        }
      },
      { rootMargin: "-10% 0px -75% 0px", threshold: 0 }
    );
    headings.forEach((h) => obs.observe(h));
  }
})();

function copyCode(btn) {
  const block = btn.closest(".code-block");
  if (!block) return;
  const code = block.querySelector("code");
  if (!code) return;
  const text = code.innerText;
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(() => {
      const prev = btn.textContent;
      btn.textContent = "Copiado";
      setTimeout(() => (btn.textContent = prev), 1400);
    });
  } else {
    const ta = document.createElement("textarea");
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    document.body.removeChild(ta);
    const prev = btn.textContent;
    btn.textContent = "Copiado";
    setTimeout(() => (btn.textContent = prev), 1400);
  }
}
"""

    extra_tweaks = """
/* Ajustes complementarios de renderizado generados por build_manual.py */
.chapter-body { padding: 2.2rem 2.6rem 2.6rem; }
.chapter-kicker {
  display: block;
  font-size: 0.74rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--guinda-primary);
  margin-bottom: 0.35rem;
}
.sec-num {
  color: var(--guinda-primary);
  font-weight: 700;
  margin-right: 0.3rem;
}
.toc-list { list-style: none; margin: 0; padding: 0; }
.toc-page { padding: 2.6rem 3rem; }
.cover-footer {
  padding: 1.4rem 3rem;
  border-top: 1px solid var(--border);
  background: var(--surface);
  font-size: 0.8rem;
  color: var(--text-muted);
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
}
.cover-meta-card .meta-value {
  font-size: 0.94rem;
  font-weight: 600;
  color: var(--text-dark);
}
@media print {
  .chapter-body { padding: 0; }
  .toc-page { padding: 0; }
  .toc-title { margin-bottom: 0.9rem !important; font-size: 1.55rem !important; }
  .toc-item { padding: 0.14rem 0 !important; line-height: 1.28 !important; }
  .toc-lvl-1 { margin-top: 0.5rem !important; padding-top: 0.22rem !important; font-size: 0.88rem !important; }
  .toc-lvl-2 { font-size: 0.78rem !important; padding-left: 1.2rem !important; }
  .cover-page { min-height: 100vh !important; justify-content: space-between !important; }
  .cover-banner {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    justify-content: space-between !important;
    gap: 1.6rem !important;
    padding: 4rem 2.8rem 3.4rem !important;
  }
  .cover-emblem { width: 175px !important; height: 175px !important; flex: 0 0 175px !important; }
  .cover-title { font-size: 2.3rem !important; }
  .cover-meta-grid {
    display: grid !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: 1rem !important;
    padding: 2.6rem 2.8rem !important;
  }
  .cover-footer { padding: 1.3rem 2.8rem !important; }
  /* Compactar ligeramente tablas en PDF respetando table-dense y col-compact de manual_theme.css */
  .table-wrap { overflow: visible !important; }
  table { font-size: 7.0pt; table-layout: auto !important; }
  th, td {
    word-break: normal;
    overflow-wrap: break-word;
    hyphens: none;
  }
  .code-block pre { font-size: 7.0pt !important; line-height: 1.36 !important; }
}
"""

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(MANUAL_TITLE)} — Sipeed Tang Primer 20K Dock</title>
  <style>
{css_text}
{extra_tweaks}
  </style>
</head>
<body>
  <button type="button" class="mobile-toggle" id="mobileToggle" aria-label="Abrir navegación">☰ Índice</button>

  <div class="app-shell">
    <aside class="sidebar" id="sidebar" aria-label="Navegación del manual">
      <div class="sidebar-header">
        <div class="brand-title">Tang Primer 20K Dock</div>
        <div class="brand-sub">GW2A-LV18PG256C8/I7 · Manual Maestro</div>
      </div>
      <div class="sidebar-search">
        <input type="search" id="sidebarSearch" placeholder="Filtrar capítulos o secciones..." aria-label="Filtrar índice">
      </div>
      <ul class="nav-list" id="navList">
        {"".join(nav_items)}
      </ul>
      <div class="sidebar-actions">
        <button type="button" onclick="window.print()">Imprimir / PDF</button>
        <button type="button" class="secondary" onclick="window.scrollTo({{top:0,behavior:'smooth'}})">Inicio</button>
      </div>
    </aside>

    <main class="main-content">
      <!-- PORTADA EDITORIAL -->
      <section class="cover-page" id="portada">
        <div class="cover-banner">
          <div>
            <span class="cover-kicker">Documentación Técnica de Ingeniería · FPGA Gowin</span>
            <h1 class="cover-title">{html.escape(MANUAL_TITLE)}</h1>
            <p class="cover-subtitle">{html.escape(MANUAL_SUBTITLE)}</p>
          </div>
          <div class="cover-emblem" aria-label="Emblema FPGA PG256">
            {emblem_svg}
          </div>
        </div>

        <div class="cover-meta-grid">
          <div class="cover-meta-card">
            <div class="meta-label">Dispositivo FPGA</div>
            <div class="meta-value">Gowin GW2A-LV18PG256C8/I7 (Arora 20K)</div>
          </div>
          <div class="cover-meta-card">
            <div class="meta-label">Tarjeta Base Auditada</div>
            <div class="meta-value">Sipeed Tang Primer 20K Dock (Rev. 3708 / 3709 / 3711 / 3713)</div>
          </div>
          <div class="cover-meta-card">
            <div class="meta-label">Entorno de Síntesis Dual</div>
            <div class="meta-value">Gowin EDA (Standard/Education) + OSS CAD Suite</div>
          </div>
          <div class="cover-meta-card">
            <div class="meta-label">Plataformas Soportadas</div>
            <div class="meta-value">Omarchy Linux · macOS · Windows 11</div>
          </div>
          <div class="cover-meta-card">
            <div class="meta-label">Trazabilidad Documental</div>
            <div class="meta-value">17 Manuales Oficiales (SUG/UG/TN/3713/3709) + iBOM + 21 .cst</div>
          </div>
          <div class="cover-meta-card">
            <div class="meta-label">Versión y Fecha de Compilación</div>
            <div class="meta-value">{html.escape(MANUAL_VERSION)} · {MANUAL_DATE}</div>
          </div>
        </div>

        <div class="cover-footer">
          <span>Compilado con <code>docs/build_manual.py</code> · Contenido verificable y trazable</span>
          <span>ESCOM-IPN · Referencia Académica y de Laboratorio Digital</span>
        </div>
      </section>

      <!-- ÍNDICE ESTRUCTURADO -->
      <section class="toc-page" id="indice">
        <h2 class="toc-title">Índice General</h2>
        <ul class="toc-list">
          {"".join(toc_items)}
        </ul>
      </section>

      <!-- CAPÍTULOS -->
      {chapters_html}
    </main>
  </div>

  <script>
{js}
  </script>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Generación PDF: WeasyPrint con respaldo automático Chrome/Chromium headless
# ---------------------------------------------------------------------------
def find_chrome() -> Optional[str]:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome"),
        shutil.which("google-chrome-stable"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return str(c)
    return None


def build_pdf(html_path: Path, pdf_path: Path) -> str:
    # 1. Intentar WeasyPrint
    try:
        import weasyprint  # type: ignore

        weasyprint.HTML(filename=str(html_path), base_url=str(html_path.parent)).write_pdf(str(pdf_path))
        return f"WeasyPrint ({getattr(weasyprint, '__version__', 'desconocida')})"
    except Exception as exc:
        print(f"[INFO] WeasyPrint no disponible ({type(exc).__name__}: {exc}). Intentando Chrome/Chromium headless...")

    # 2. Respaldo Chrome/Chromium headless
    chrome_bin = find_chrome()
    if not chrome_bin:
        raise RuntimeError(
            "No se encontró ni WeasyPrint funcional ni un binario de Chrome/Chromium/Edge "
            "para generar el PDF."
        )

    import tempfile

    file_url = html_path.resolve().as_uri()
    with tempfile.TemporaryDirectory(prefix="tang_manual_chrome_") as tmp_dir:
        cmd = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-crash-reporter",
            "--disable-dev-shm-usage",
            f"--user-data-dir={tmp_dir}",
            "--no-pdf-header-footer",
            "--print-to-pdf-no-header",
            f"--print-to-pdf={pdf_path.resolve()}",
            file_url,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0 or not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise RuntimeError(
            f"Fallo Chrome headless (rc={res.returncode}): {res.stderr.strip()[:500]}"
        )
    return f"Chrome/Chromium headless ({chrome_bin})"


def main() -> None:
    global FORCE_MERMAID, MERMAID_FIG_COUNTER
    FORCE_MERMAID = "--force-mermaid" in sys.argv[1:]
    MERMAID_FIG_COUNTER = 0

    md_files = sorted(SRC_DIR.glob("[0-9][0-9]_*.md"))
    if not md_files:
        raise SystemExit(f"No se encontraron capítulos Markdown en {SRC_DIR}")
    if not THEME_CSS.exists():
        raise SystemExit(f"Falta hoja de estilos: {THEME_CSS}")

    css_text = THEME_CSS.read_text(encoding="utf-8")
    emblem_svg = COVER_SVG.read_text(encoding="utf-8") if COVER_SVG.exists() else ""

    seen_ids: set[str] = {"portada", "indice"}
    chapters: List[ChapterData] = []
    total_headings = 0

    for idx, md_path in enumerate(md_files, start=1):
        md_text = md_path.read_text(encoding="utf-8")
        ch = parse_chapter(md_text, idx, seen_ids)
        ch.filename = md_path.name
        chapters.append(ch)
        total_headings += len(ch.headings)
        print(f"  [Cap {idx:02d}] {md_path.name:<48} -> {len(ch.headings):>3} encabezados | '{ch.title}'")

    full_html = build_html(chapters, css_text, emblem_svg)
    OUT_HTML.write_text(full_html, encoding="utf-8")
    print(f"\n[OK] HTML generado: {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")

    engine = build_pdf(OUT_HTML, OUT_PDF)
    print(f"[OK] PDF generado : {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")
    print(f"[OK] Motor PDF    : {engine}")
    print(f"[OK] Resumen      : {len(chapters)} capítulos | {total_headings} encabezados indexados")


if __name__ == "__main__":
    main()
