# -*- coding: utf-8 -*-
"""Reusable DOCX building blocks for the enterprise user manual."""
from __future__ import annotations

import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Emu

FONT_CN = "微软雅黑"
FONT_EN = "Segoe UI"
FONT_MONO = "Consolas"

NAVY = "16223C"
BLUE = "1A73E8"
BLUE_D = "1557B0"
TEXT = "1F2937"
GREY = "6B7280"
LGREY = "9AA4B2"
BORDER = "D8E1EC"
ZEBRA = "F6F9FC"

INK_INFO = ("1A73E8", "EAF2FE")
INK_TIP = ("059669", "ECFDF5")
INK_NOTE = ("B45309", "FFFBEB")
INK_WARN = ("DC2626", "FEF2F2")


# --------------------------------------------------------------------- fonts
def _set_run_fonts(run, ascii_font=FONT_CN, ea_font=FONT_CN):
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), ascii_font)
    rFonts.set(qn("w:hAnsi"), ascii_font)
    rFonts.set(qn("w:eastAsia"), ea_font)
    rFonts.set(qn("w:cs"), ascii_font)


def style_font(style, size=None, bold=None, color=None, ascii_font=FONT_CN,
               ea_font=FONT_CN):
    f = style.font
    if size is not None:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if color is not None:
        f.color.rgb = RGBColor.from_string(color)
    f.name = ascii_font
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), ascii_font)
    rFonts.set(qn("w:hAnsi"), ascii_font)
    rFonts.set(qn("w:eastAsia"), ea_font)
    rFonts.set(qn("w:cs"), ascii_font)


def set_lang(style, lang="zh-CN"):
    rPr = style.element.get_or_add_rPr()
    el = rPr.find(qn("w:lang"))
    if el is None:
        el = OxmlElement("w:lang")
        rPr.append(el)
    el.set(qn("w:val"), "en-GB")
    el.set(qn("w:eastAsia"), lang)


# ------------------------------------------------------------------ paragraphs
def shade_paragraph(paragraph, fill):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def paragraph_border(paragraph, edge="bottom", size=6, color=BLUE, space=2,
                     val="single"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is None:
        pBdr = OxmlElement("w:pBdr")
        pPr.append(pBdr)
    el = OxmlElement(f"w:{edge}")
    el.set(qn("w:val"), val)
    el.set(qn("w:sz"), str(size))
    el.set(qn("w:space"), str(space))
    el.set(qn("w:color"), color)
    pBdr.append(el)


def keep_with_next(paragraph, on=True):
    paragraph.paragraph_format.keep_with_next = on


TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")


def rich(paragraph, text, size=None, color=None, bold=False,
         font_cn=FONT_CN):
    """Add text with **bold** and `inline code` support (nestable)."""

    def add_plain(chunk, is_bold):
        r = paragraph.add_run(chunk)
        _set_run_fonts(r, FONT_CN, font_cn)
        if size is not None:
            r.font.size = Pt(size)
        if color is not None:
            r.font.color.rgb = RGBColor.from_string(color)
        if is_bold:
            r.bold = True

    def add_code(chunk, is_bold):
        r = paragraph.add_run(chunk)
        _set_run_fonts(r, FONT_MONO, font_cn)
        r.font.size = Pt((size or 10.5) - 1.2)
        r.font.color.rgb = RGBColor.from_string("0F4C81")
        if is_bold:
            r.bold = True
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "EEF3F9")
        r._element.get_or_add_rPr().append(shd)

    def emit(chunk, is_bold):
        for sub in re.split(r"(`[^`]+`)", chunk):
            if not sub:
                continue
            if sub.startswith("`") and sub.endswith("`") and len(sub) > 2:
                add_code(sub[1:-1], is_bold)
            else:
                add_plain(sub, is_bold)

    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            emit(part[2:-2], True)
        else:
            emit(part, bold)


def field(paragraph, instr, placeholder="1", size=None, color=None):
    run = paragraph.add_run()
    _set_run_fonts(run)
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    r = run._r
    fc1 = OxmlElement("w:fldChar")
    fc1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = f" {instr} "
    fc2 = OxmlElement("w:fldChar")
    fc2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = placeholder
    fc3 = OxmlElement("w:fldChar")
    fc3.set(qn("w:fldCharType"), "end")
    r.append(fc1)
    r.append(it)
    r.append(fc2)
    r.append(t)
    r.append(fc3)


# --------------------------------------------------------------------- table
def cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def cell_margins(table, top=50, bottom=50, left=90, right=90):
    tblPr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for edge, val in (("top", top), ("left", left), ("bottom", bottom),
                      ("right", right)):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)


def table_borders(table, color=BORDER, size=4):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(size))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def table_no_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)


def row_repeat(row, on=True):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true" if on else "false")
    trPr.append(el)


def row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def set_col_widths(table, widths_cm):
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for row in table.rows:
        for i, w in enumerate(widths_cm):
            if i < len(row.cells):
                row.cells[i].width = Cm(w)
    for i, w in enumerate(widths_cm):
        if i < len(table.columns):
            table.columns[i].width = Cm(w)


def set_table_indent(table, cm=0.0):
    tblPr = table._tbl.tblPr
    ind = OxmlElement("w:tblInd")
    ind.set(qn("w:w"), str(int(cm * 567)))
    ind.set(qn("w:type"), "dxa")
    tblPr.append(ind)


# ------------------------------------------------------------------ numbering
def page_number_type(section, fmt="decimal", start=1):
    sectPr = section._sectPr
    el = sectPr.find(qn("w:pgNumType"))
    if el is None:
        el = OxmlElement("w:pgNumType")
        anchor = None
        for tag in ("w:cols", "w:formProt", "w:vAlign", "w:noEndnote",
                    "w:titlePg", "w:textDirection", "w:bidi", "w:rtlGutter",
                    "w:docGrid"):
            anchor = sectPr.find(qn(tag))
            if anchor is not None:
                break
        if anchor is not None:
            anchor.addprevious(el)
        else:
            sectPr.append(el)
    el.set(qn("w:fmt"), fmt)
    el.set(qn("w:start"), str(start))


def update_fields_on_open(document):
    settings = document.settings.element
    el = OxmlElement("w:updateFields")
    el.set(qn("w:val"), "true")
    settings.append(el)


def page_break(document):
    from docx.enum.text import WD_BREAK
    p = document.add_paragraph()
    p.add_run().add_break(WD_BREAK.PAGE)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.space_before = Pt(0)


# ------------------------------------------------------------------- builder
class Manual:
    def __init__(self, assets_dir):
        self.doc = Document()
        self.assets = assets_dir
        # Header/footer wording is language-specific; callers can override it
        # before creating the first section.
        self.header_title = "智慧企业信息展示系统 · 使用手册"
        self.header_version = "V1.0"
        self.footer_text = "内部资料 · 注意保密"
        self.page_prefix = "第 "
        self.page_mid = " 页 / 共 "
        self.page_suffix = " 页"
        self.table_label = "表"
        self.figure_label = "图"
        self.code_label = "代码清单"
        self.tbl_no = 0
        self.fig_no = 0
        self.code_no = 0
        self.chapter = 0
        self._setup_document()

    # ------------------------------------------------------------- document
    def _setup_document(self):
        d = self.doc
        s = d.sections[0]
        s.page_width = Cm(21.0)
        s.page_height = Cm(29.7)
        s.top_margin = Cm(2.54)
        s.bottom_margin = Cm(2.2)
        s.left_margin = Cm(2.5)
        s.right_margin = Cm(2.5)
        s.header_distance = Cm(1.4)
        s.footer_distance = Cm(1.1)

        styles = d.styles
        normal = styles["Normal"]
        style_font(normal, 10.5, False, TEXT)
        set_lang(normal)
        pf = normal.paragraph_format
        pf.line_spacing = 1.5
        pf.space_before = Pt(0)
        pf.space_after = Pt(5)
        pf.widow_control = True
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        h1 = styles["Heading 1"]
        style_font(h1, 18, True, NAVY)
        h1.paragraph_format.space_before = Pt(6)
        h1.paragraph_format.space_after = Pt(14)
        h1.paragraph_format.keep_with_next = True
        h1.paragraph_format.line_spacing = 1.15
        h1.paragraph_format.page_break_before = True

        h2 = styles["Heading 2"]
        style_font(h2, 13.5, True, BLUE_D)
        h2.paragraph_format.space_before = Pt(14)
        h2.paragraph_format.space_after = Pt(6)
        h2.paragraph_format.keep_with_next = True
        h2.paragraph_format.line_spacing = 1.2

        h3 = styles["Heading 3"]
        style_font(h3, 11, True, NAVY)
        h3.paragraph_format.space_before = Pt(10)
        h3.paragraph_format.space_after = Pt(4)
        h3.paragraph_format.keep_with_next = True
        h3.paragraph_format.line_spacing = 1.2

        # custom front-matter title
        from docx.enum.style import WD_STYLE_TYPE
        if "Front Title" not in [st.name for st in styles]:
            ft = styles.add_style("Front Title", WD_STYLE_TYPE.PARAGRAPH)
        else:
            ft = styles["Front Title"]
        ft.base_style = styles["Normal"]
        style_font(ft, 18, True, NAVY)
        ft.paragraph_format.space_before = Pt(0)
        ft.paragraph_format.space_after = Pt(16)
        ft.paragraph_format.keep_with_next = True
        ft.paragraph_format.line_spacing = 1.1

        # caption styles
        if "Fig Caption" not in [st.name for st in styles]:
            cap = styles.add_style("Fig Caption", WD_STYLE_TYPE.PARAGRAPH)
        else:
            cap = styles["Fig Caption"]
        cap.base_style = styles["Normal"]
        style_font(cap, 9, False, GREY)
        cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(5)
        cap.paragraph_format.space_after = Pt(12)
        cap.paragraph_format.line_spacing = 1.15

        if "Tbl Caption" not in [st.name for st in styles]:
            tcap = styles.add_style("Tbl Caption", WD_STYLE_TYPE.PARAGRAPH)
        else:
            tcap = styles["Tbl Caption"]
        tcap.base_style = styles["Normal"]
        style_font(tcap, 9, False, "334155")
        tcap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        tcap.paragraph_format.space_before = Pt(10)
        tcap.paragraph_format.space_after = Pt(4)
        tcap.paragraph_format.line_spacing = 1.15
        tcap.paragraph_format.keep_with_next = True

        # Word's built-in "toc 1"/"toc 2" styles are formatted after the
        # field update in finalize (localised names differ per Word UI).

        # core properties
        cp = d.core_properties
        cp.title = "智慧企业信息展示系统 使用手册"
        cp.subject = "数字标牌系统 · 网络设定、部署配置与操作指南"
        cp.author = "项目交付组"
        cp.category = "用户手册 / 运维手册"
        cp.comments = "适用于 Smart Enterprise Information Display v1.3.0"
        cp.language = "zh-CN"
        cp.keywords = "数字标牌; 使用手册; 部署; 运维; 企业内网"

    # ------------------------------------------------------------- headings
    def front_title(self, text):
        p = self.doc.add_paragraph(text, style="Front Title")
        paragraph_border(p, "bottom", 10, BLUE, 8)
        return p

    def h1(self, text, page_break=True):
        self.chapter += 1
        self.tbl_no = 0
        self.fig_no = 0
        self.code_no = 0
        p = self.doc.add_paragraph(text, style="Heading 1")
        p.paragraph_format.page_break_before = page_break
        paragraph_border(p, "bottom", 12, BLUE, 6)
        return p

    def gap(self, cm):
        p = self.doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = Cm(cm)
        r = p.add_run("")
        r.font.size = Pt(1)
        return p

    def h2(self, text):
        return self.doc.add_paragraph(text, style="Heading 2")

    def appendix(self, text, label):
        self.chapter = label
        self.tbl_no = 0
        self.fig_no = 0
        self.code_no = 0
        p = self.doc.add_paragraph(text, style="Heading 1")
        p.paragraph_format.page_break_before = True
        paragraph_border(p, "bottom", 12, BLUE, 6)
        return p

    def h3(self, text):
        return self.doc.add_paragraph(text, style="Heading 3")

    # ----------------------------------------------------------------- text
    def p(self, text, indent=True, space_after=None, size=None, color=None,
          align=None):
        p = self.doc.add_paragraph()
        if indent:
            p.paragraph_format.first_line_indent = Pt(21)
        if space_after is not None:
            p.paragraph_format.space_after = Pt(space_after)
        if align == "center":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rich(p, text, size=size, color=color)
        return p

    def lead(self, title, text):
        """Bold lead-in paragraph."""
        p = self.doc.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(21)
        r = p.add_run(title)
        _set_run_fonts(r)
        r.bold = True
        r.font.color.rgb = RGBColor.from_string(NAVY)
        rich(p, text)
        return p

    def bullets(self, items, symbol="•", indent_cm=0.9, hang_cm=0.45,
                size=None):
        for item in items:
            p = self.doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(indent_cm)
            pf.first_line_indent = Cm(-hang_cm)
            pf.space_after = Pt(3)
            pf.line_spacing = 1.45
            r = p.add_run(symbol + " ")
            _set_run_fonts(r)
            r.font.color.rgb = RGBColor.from_string(BLUE)
            r.bold = True
            if size:
                r.font.size = Pt(size)
            rich(p, item, size=size)

    def steps(self, items, size=None):
        for i, item in enumerate(items, 1):
            p = self.doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(1.0)
            pf.first_line_indent = Cm(-1.0)
            pf.space_after = Pt(4)
            pf.line_spacing = 1.45
            r = p.add_run(f"{i:02d}  ")
            _set_run_fonts(r, FONT_EN, FONT_EN)
            r.bold = True
            r.font.color.rgb = RGBColor.from_string(BLUE)
            if size:
                r.font.size = Pt(size)
            rich(p, item, size=size)

    def note(self, kind, title, text):
        color, fill = {
            "info": INK_INFO, "tip": INK_TIP, "note": INK_NOTE,
            "warn": INK_WARN,
        }[kind]
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        table_no_borders(t)
        row_cant_split(t.rows[0])
        set_col_widths(t, [15.6])
        cell = t.cell(0, 0)
        cell_shading(cell, fill)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        tcPr = cell._tc.get_or_add_tcPr()
        borders = OxmlElement("w:tcBorders")
        el = OxmlElement("w:left")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "24")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
        tcPr.append(borders)
        cell_margins(t, 110, 110, 200, 160)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.4
        r = p.add_run(title)
        _set_run_fonts(r)
        r.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor.from_string(color)
        gap = p.add_run("　")
        _set_run_fonts(gap)
        gap.font.size = Pt(10)
        rich(p, text, size=10, color=None)
        self.spacer(4)
        return t

    def spacer(self, pt=6):
        p = self.doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1
        for r in p.runs:
            r.font.size = Pt(1)
        p.add_run("").font.size = Pt(pt / 2)

    # ---------------------------------------------------------------- table
    def table(self, headers, rows, widths, caption=None, font=9,
              first_col_bold=False, zebra=True, align_center=None,
              header_fill=NAVY, kind="data", numbered=True):
        if caption:
            self.tbl_no += 1
            label = (f"{self.table_label} {self.chapter}-{self.tbl_no}　{caption}"
                     if numbered else caption)
            self.doc.add_paragraph(label, style="Tbl Caption")
        n_cols = len(headers) if headers else len(rows[0])
        t = self.doc.add_table(rows=0, cols=n_cols)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        table_borders(t)
        cell_margins(t, 55, 55, 90, 90)
        set_col_widths(t, widths)

        if headers:
            row = t.add_row()
            row_cant_split(row)
            row_repeat(row)
            for i, h in enumerate(headers):
                c = row.cells[i]
                c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                cell_shading(c, header_fill)
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.line_spacing = 1.2
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(str(h))
                _set_run_fonts(r)
                r.bold = True
                r.font.size = Pt(font)
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

        keep_rows = len(rows) <= 9
        if keep_rows:
            for cell in t.rows[0].cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True
        for ri, data in enumerate(rows):
            row = t.add_row()
            row_cant_split(row)
            if keep_rows and ri < len(rows) - 1:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        p.paragraph_format.keep_with_next = True
            for i, val in enumerate(data):
                c = row.cells[i]
                c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                if zebra and ri % 2 == 1:
                    cell_shading(c, ZEBRA)
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.line_spacing = 1.28
                if align_center and i in align_center:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                else:
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                rich(p, str(val), size=font)
                if first_col_bold and i == 0:
                    for r in p.runs:
                        r.bold = True
        self.spacer(6)
        return t

    def kv_table(self, pairs, widths=(3.6, 12.0), font=9.5):
        t = self.doc.add_table(rows=0, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        table_borders(t)
        cell_margins(t, 60, 60, 110, 110)
        set_col_widths(t, list(widths))
        for k, v in pairs:
            row = t.add_row()
            row_cant_split(row)
            c0, c1 = row.cells
            cell_shading(c0, "F1F5F9")
            c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c0.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.3
            r = p.add_run(k)
            _set_run_fonts(r)
            r.bold = True
            r.font.size = Pt(font)
            r.font.color.rgb = RGBColor.from_string("334155")
            p1 = c1.paragraphs[0]
            p1.paragraph_format.space_after = Pt(0)
            p1.paragraph_format.line_spacing = 1.3
            p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
            rich(p1, v, size=font)
        self.spacer(6)
        return t

    # ----------------------------------------------------------------- code
    def code(self, text, caption=None, size=8.5):
        if caption:
            self.code_no += 1
            self.doc.add_paragraph(
                f"{self.code_label} {self.chapter}-{self.code_no}　{caption}",
                style="Tbl Caption")
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = p.paragraph_format
        pf.left_indent = Cm(0.25)
        pf.space_before = Pt(2)
        pf.space_after = Pt(8)
        pf.line_spacing = 1.18
        pf.keep_together = len(text.strip("\n").split("\n")) <= 22
        shade_paragraph(p, "F7F9FC")
        paragraph_border(p, "left", 18, BLUE, 8)
        paragraph_border(p, "top", 4, BORDER, 4)
        paragraph_border(p, "bottom", 4, BORDER, 4)
        paragraph_border(p, "right", 4, BORDER, 4)
        lines = text.strip("\n").split("\n")
        for i, line in enumerate(lines):
            r = p.add_run(line if line else " ")
            _set_run_fonts(r, FONT_MONO, FONT_CN)
            r.font.size = Pt(size)
            r.font.color.rgb = RGBColor.from_string("1F2937")
            if i < len(lines) - 1:
                r.add_break()
        return p

    # --------------------------------------------------------------- figure
    def figure(self, filename, caption, width_cm=15.6):
        path = os.path.join(self.assets, filename)
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(path, width=Cm(width_cm))
        self.fig_no += 1
        self.doc.add_paragraph(
            f"{self.figure_label} {self.chapter}-{self.fig_no}　{caption}", style="Fig Caption")

    def toc(self):
        p = self.doc.add_paragraph()
        p.paragraph_format.space_after = Pt(10)
        r = p.add_run()
        fc1 = OxmlElement("w:fldChar")
        fc1.set(qn("w:fldCharType"), "begin")
        it = OxmlElement("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = ' TOC \\o "1-2" \\h \\z \\u '
        fc2 = OxmlElement("w:fldChar")
        fc2.set(qn("w:fldCharType"), "separate")
        t = OxmlElement("w:t")
        t.text = "目录将在打开文档时自动生成，若未显示请按 Ctrl+A 后 F9 更新域。"
        fc3 = OxmlElement("w:fldChar")
        fc3.set(qn("w:fldCharType"), "end")
        r._r.append(fc1)
        r._r.append(it)
        r._r.append(fc2)
        r._r.append(t)
        r._r.append(fc3)

    # ------------------------------------------------------------- sections
    def new_section(self, fmt="decimal", start=1, header=True, footer=True):
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.54)
        sec.bottom_margin = Cm(2.2)
        sec.left_margin = Cm(2.5)
        sec.right_margin = Cm(2.5)
        sec.header_distance = Cm(1.4)
        sec.footer_distance = Cm(1.1)
        if fmt:
            page_number_type(sec, fmt, start)
        self._build_header(sec, header)
        self._build_footer(sec, footer)
        return sec

    def _clear_story(self, story):
        for p in list(story.paragraphs):
            p._element.getparent().remove(p._element)
        story.add_paragraph()

    def _build_header(self, section, enabled):
        header = section.header
        header.is_linked_to_previous = False
        for p in list(header.paragraphs):
            p._element.getparent().remove(p._element)
        p = header.add_paragraph()
        pf = p.paragraph_format
        pf.space_after = Pt(0)
        pf.tab_stops.clear_all()
        pf.tab_stops.add_tab_stop(Cm(16.0), WD_TAB_ALIGNMENT.RIGHT)
        if not enabled:
            return
        r = p.add_run(self.header_title)
        _set_run_fonts(r)
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor.from_string("8A94A6")
        r = p.add_run("\t" + self.header_version)
        _set_run_fonts(r)
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor.from_string("8A94A6")
        paragraph_border(p, "bottom", 4, "D8E1EC", 4)

    def _build_footer(self, section, enabled):
        footer = section.footer
        footer.is_linked_to_previous = False
        for p in list(footer.paragraphs):
            p._element.getparent().remove(p._element)
        p = footer.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.tab_stops.clear_all()
        pf.tab_stops.add_tab_stop(Cm(8.0), WD_TAB_ALIGNMENT.CENTER)
        pf.tab_stops.add_tab_stop(Cm(16.0), WD_TAB_ALIGNMENT.RIGHT)
        paragraph_border(p, "top", 4, "E2E8F0", 4)
        if not enabled:
            return
        r = p.add_run(self.footer_text)
        _set_run_fonts(r)
        r.font.size = Pt(8)
        r.font.color.rgb = RGBColor.from_string("8A94A6")
        r = p.add_run("\t")
        r = p.add_run(self.page_prefix)
        _set_run_fonts(r)
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor.from_string("44506B")
        field(p, "PAGE", "1", size=8.5, color="44506B")
        r = p.add_run(self.page_mid)
        _set_run_fonts(r)
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor.from_string("44506B")
        field(p, "SECTIONPAGES", "1", size=8.5, color="44506B")
        r = p.add_run(self.page_suffix)
        _set_run_fonts(r)
        r.font.size = Pt(8.5)
        r.font.color.rgb = RGBColor.from_string("44506B")

    def save(self, path):
        self.doc.save(path)
        return path
