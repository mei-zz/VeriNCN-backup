# -*- coding: utf-8 -*-
"""Build complete, formatted NCHU Master's Thesis Proposal (.docx) with native Word OMML equations."""

import os
import re
import copy
import subprocess
import tempfile
import zipfile
from lxml import etree

import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

from references_data import REFERENCES

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"

FIG_DIR = r"E:\Z\Z开题\figures"
OUT_DOCX = r"E:\Z\Z开题\基于时序路径信息的未见关系链路预测方法研究_修订定稿.docx"

# ==============================================================================
# 1. Batch LaTeX -> Word OMML Compiler via Pandoc
# ==============================================================================

class MathCompiler:
    def __init__(self):
        self.inline_exprs = {}   # tex -> key
        self.display_exprs = []  # list of (key, tex)

    def reg_inline(self, tex: str) -> str:
        tex = tex.strip()
        if tex not in self.inline_exprs:
            key = f"INL_{len(self.inline_exprs):04d}"
            self.inline_exprs[tex] = key
        return self.inline_exprs[tex]

    def reg_display(self, tex: str) -> str:
        key = f"DSP_{len(self.display_exprs):04d}"
        self.display_exprs.append((key, tex.strip()))
        return key

    def compile_all(self):
        """Convert all registered inline and display LaTeX expressions to OMML using one Pandoc call."""
        lines = []
        for tex, key in self.inline_exprs.items():
            lines.append(f"{key}::: ${tex}$")
            lines.append("")
        for key, tex in self.display_exprs:
            lines.append(f"{key}_MARKER")
            lines.append("")
            lines.append("$$")
            lines.append(tex)
            lines.append("$$")
            lines.append("")

        with tempfile.TemporaryDirectory() as td:
            md_path = os.path.join(td, "eqs.md")
            dx_path = os.path.join(td, "eqs.docx")
            with open(md_path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
            subprocess.run(["pandoc", md_path, "-o", dx_path], check=True)
            with zipfile.ZipFile(dx_path, "r") as z:
                root = etree.fromstring(z.read("word/document.xml"))

        body = root.find(f"{{{W_NS}}}body")
        paras = body.findall(f"{{{W_NS}}}p")

        inline_omml = {}
        display_omml = {}

        idx = 0
        while idx < len(paras):
            p = paras[idx]
            txt = "".join(p.itertext())
            if txt.startswith("INL_"):
                key = txt.split(":::", 1)[0].strip()
                om = p.find(f".//{{{M_NS}}}oMath")
                if om is None:
                    raise RuntimeError(f"Failed to compile inline math {key}")
                inline_omml[key] = copy.deepcopy(om)
            elif txt.startswith("DSP_") and txt.strip().endswith("_MARKER"):
                key = txt.strip().replace("_MARKER", "")
                if idx + 1 < len(paras):
                    next_p = paras[idx + 1]
                    omp = next_p.find(f"{{{M_NS}}}oMathPara")
                    if omp is None:
                        om = next_p.find(f".//{{{M_NS}}}oMath")
                        if om is None:
                            raise RuntimeError(f"Failed to compile display math {key}")
                        omp = om
                    display_omml[key] = copy.deepcopy(omp)
                    idx += 1
            idx += 1

        if len(inline_omml) != len(self.inline_exprs):
            raise RuntimeError(f"Inline mismatch: {len(inline_omml)} != {len(self.inline_exprs)}")
        if len(display_omml) != len(self.display_exprs):
            raise RuntimeError(f"Display mismatch: {len(display_omml)} != {len(self.display_exprs)}")

        print(f"Pandoc compiled {len(inline_omml)} inline and {len(display_omml)} display OMML expressions.")
        return inline_omml, display_omml


# ==============================================================================
# 2. Citation Manager (Auto-ordered on first appearance)
# ==============================================================================

class CitationManager:
    def __init__(self, ref_db):
        self.ref_db = ref_db
        self.order = []
        self.key_to_num = {}

    def cite(self, keys_str: str) -> str:
        raw_keys = [k.strip().lstrip("@") for k in keys_str.split(",") if k.strip()]
        nums = []
        for k in raw_keys:
            if k not in self.ref_db:
                raise KeyError(f"Unknown citation key: {k}")
            if k not in self.key_to_num:
                self.order.append(k)
                self.key_to_num[k] = len(self.order)
            nums.append(self.key_to_num[k])
        nums = sorted(set(nums))
        # Format ranges nicely: [6,7,8,9] -> [6–9], [1,2] -> [1,2]
        parts = []
        i = 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                j += 1
            if j - i >= 2:
                parts.append(f"{nums[i]}–{nums[j]}")
            elif j - i == 1:
                parts.append(f"{nums[i]},{nums[j]}")
            else:
                parts.append(str(nums[i]))
            i = j + 1
        return "[" + ",".join(parts) + "]"


# ==============================================================================
# 3. Document Styling & XML Helpers
# ==============================================================================

def set_run_font(run, cn_font="宋体", en_font="Times New Roman", size_pt=12.0,
                 bold=False, italic=False, superscript=False, color=None):
    run.font.name = en_font
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if superscript:
        run.font.superscript = True
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), en_font)
    rFonts.set(qn("w:hAnsi"), en_font)
    rFonts.set(qn("w:cs"), en_font)
    rFonts.set(qn("w:eastAsia"), cn_font)


def set_para_outline_lvl(para, lvl: int):
    pPr = para._element.get_or_add_pPr()
    ol = pPr.find(qn("w:outlineLvl"))
    if ol is None:
        ol = OxmlElement("w:outlineLvl")
        pPr.append(ol)
    ol.set(qn("w:val"), str(lvl))


def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for edge, spec in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        if spec is None:
            continue
        el = OxmlElement(f"w:{edge}")
        val, sz, color = spec
        el.set(qn("w:val"), val)
        if sz is not None:
            el.set(qn("w:sz"), str(sz))
        if color is not None:
            el.set(qn("w:color"), color)
        tcBorders.append(el)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def add_page_number_footer(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    for fld_xml in [
        f'<w:r {nsdecls("w")}><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="宋体" w:hAnsi="Times New Roman"/><w:sz w:val="18"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r>',
        f'<w:r {nsdecls("w")}><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="宋体" w:hAnsi="Times New Roman"/><w:sz w:val="18"/></w:rPr><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>',
        f'<w:r {nsdecls("w")}><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="宋体" w:hAnsi="Times New Roman"/><w:sz w:val="18"/></w:rPr><w:fldChar w:fldCharType="separate"/></w:r>',
        f'<w:r {nsdecls("w")}><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="宋体" w:hAnsi="Times New Roman"/><w:sz w:val="18"/></w:rPr><w:t>1</w:t></w:r>',
        f'<w:r {nsdecls("w")}><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="宋体" w:hAnsi="Times New Roman"/><w:sz w:val="18"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r>',
    ]:
        p._element.append(parse_xml(fld_xml))

    sectPr = section._sectPr
    pgNum = sectPr.find(qn("w:pgNumType"))
    if pgNum is None:
        pgNum = OxmlElement("w:pgNumType")
        sectPr.append(pgNum)
    pgNum.set(qn("w:start"), "1")


def add_toc_field(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    for xml_str in [
        f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="begin"/></w:r>',
        f'<w:r {nsdecls("w")}><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>',
        f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="separate"/></w:r>',
        f'<w:r {nsdecls("w")}><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="宋体" w:hAnsi="Times New Roman"/><w:sz w:val="24"/></w:rPr><w:t>（目录将在 Word 中自动更新页码）</w:t></w:r>',
        f'<w:r {nsdecls("w")}><w:fldChar w:fldCharType="end"/></w:r>',
    ]:
        p._element.append(parse_xml(xml_str))


# ==============================================================================
# 4. Content Blocks & Rich Inline Renderer
# ==============================================================================

TOKEN_RE = re.compile(r"(\[cite:[^\]]+\]|\$[^$]+\$|\*\*[^*]+\*\*)")


class ProposalBuilder:
    def __init__(self):
        self.mc = MathCompiler()
        self.cm = CitationManager(REFERENCES)
        self.items = []  # structured operations

    def _preprocess_text(self, text: str) -> str:
        # Pre-register inline math and resolve citation keys in exact reading order
        def repl(m):
            tok = m.group(0)
            if tok.startswith("[cite:") and tok.endswith("]"):
                keys = tok[6:-1]
                num_str = self.cm.cite(keys)
                return f"[[CITE:{num_str}]]"
            elif tok.startswith("$") and tok.endswith("$"):
                tex = tok[1:-1]
                key = self.mc.reg_inline(tex)
                return f"[[MATH:{key}]]"
            elif tok.startswith("**") and tok.endswith("**"):
                return f"[[BOLD:{tok[2:-2]}]]"
            return tok

        return TOKEN_RE.sub(repl, text)

    def h1(self, title: str):
        self.items.append(("h1", title))

    def h2(self, title: str):
        self.items.append(("h2", title))

    def h3(self, title: str):
        self.items.append(("h3", title))

    def p(self, text: str):
        self.items.append(("p", self._preprocess_text(text)))

    def bullet(self, lead_bold: str, text: str):
        lead = self._preprocess_text(lead_bold)
        body = self._preprocess_text(text)
        self.items.append(("bullet", lead, body))

    def eq(self, tex: str, eq_num: int):
        key = self.mc.reg_display(tex)
        self.items.append(("eq", key, eq_num))

    def fig(self, filename: str, caption: str, width_cm: float = 13.0):
        self.items.append(("fig", filename, caption, width_cm))

    def table(self, caption: str, headers: list, rows: list, col_widths_cm: list):
        proc_headers = [self._preprocess_text(h) for h in headers]
        proc_rows = [[self._preprocess_text(c) for c in r] for r in rows]
        self.items.append(("table", caption, proc_headers, proc_rows, col_widths_cm))

    def _render_rich(self, para, text: str, cn_font="宋体", en_font="Times New Roman",
                     size_pt=12.0, default_bold=False):
        part_re = re.compile(r"(\[\[CITE:[^\]]+\]\]|\[\[MATH:[^\]]+\]\]|\[\[BOLD:[^\]]+\]\])")
        parts = part_re.split(text)
        for part in parts:
            if not part:
                continue
            if part.startswith("[[CITE:") and part.endswith("]]"):
                val = part[7:-2]
                r = para.add_run(val)
                set_run_font(r, cn_font=cn_font, en_font=en_font, size_pt=size_pt,
                             bold=default_bold, superscript=True)
            elif part.startswith("[[MATH:") and part.endswith("]]"):
                key = part[7:-2]
                om = copy.deepcopy(self.inline_omml[key])
                para._element.append(om)
            elif part.startswith("[[BOLD:") and part.endswith("]]"):
                val = part[7:-2]
                r = para.add_run(val)
                set_run_font(r, cn_font=cn_font, en_font=en_font, size_pt=size_pt, bold=True)
            else:
                r = para.add_run(part)
                set_run_font(r, cn_font=cn_font, en_font=en_font, size_pt=size_pt, bold=default_bold)

    def build_docx(self, out_path: str):
        self.inline_omml, self.display_omml = self.mc.compile_all()

        doc = docx.Document()
        # Configure Section 0 (Cover) matching Zhou Jiangnan (21.0 x 29.7 cm, 2.54/3.17 margins)
        s0 = doc.sections[0]
        s0.page_width = Cm(21.0)
        s0.page_height = Cm(29.7)
        s0.top_margin = Cm(2.54)
        s0.bottom_margin = Cm(2.54)
        s0.left_margin = Cm(3.17)
        s0.right_margin = Cm(3.17)
        s0.header_distance = Cm(1.5)
        s0.footer_distance = Cm(1.75)

        # Build Cover Table (11 rows x 2 cols, mirroring Zhou Jiangnan)
        tbl = doc.add_table(rows=11, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False

        # Set table zero borders globally first
        tblPr = tbl._tbl.tblPr
        tblBorders = parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
            '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
            '</w:tblBorders>'
        )
        tblPr.append(tblBorders)

        row_heights = [Cm(4.2), Cm(2.3), Cm(5.1), Cm(1.2), Cm(1.2), Cm(1.2),
                       Cm(1.2), Cm(1.2), Cm(1.2), Cm(1.2), Cm(3.2)]
        col_w = [Cm(4.8), Cm(9.8)]

        for ri, h in enumerate(row_heights):
            row = tbl.rows[ri]
            row.height = h
            set_row_cant_split(row)
            for ci, w in enumerate(col_w):
                cell = row.cells[ci]
                cell.width = w
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        # Merge rows 0, 1, 2, 10 across 2 columns
        for ri in [0, 1, 2, 10]:
            tbl.cell(ri, 0).merge(tbl.cell(ri, 1))

        # Row 0: University logo
        c0 = tbl.cell(0, 0)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.add_run().add_picture(os.path.join(FIG_DIR, "logo.jpeg"), width=Cm(6.8))

        # Row 1: 硕士学位论文开题报告
        p1 = tbl.cell(1, 0).paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = p1.add_run("硕士学位论文开题报告")
        set_run_font(r1, cn_font="黑体", en_font="Times New Roman", size_pt=22.0, bold=True)

        # Row 2: Title
        p2 = tbl.cell(2, 0).paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.line_spacing = 1.35
        r2 = p2.add_run("基于时序路径信息的未见关系链路预测方法研究")
        set_run_font(r2, cn_font="宋体", en_font="Times New Roman", size_pt=20.0, bold=True)

        # Rows 3..9: Student info (Mentor intentionally left blank as in user's draft)
        meta_rows = [
            ("学    号：", "2504081200002"),
            ("姓    名：", "曾亦蓉"),
            ("导    师：", ""),
            ("学    院：", "信息工程学院"),
            ("专    业：", "计算机科学与技术"),
            ("研究方向：", "复杂网络与时序图机器学习"),
            ("日    期：", "2026年11月"),
        ]
        for idx_m, (k_txt, v_txt) in enumerate(meta_rows):
            ri = 3 + idx_m
            pk = tbl.cell(ri, 0).paragraphs[0]
            pk.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            rk = pk.add_run(k_txt)
            set_run_font(rk, cn_font="宋体", en_font="Times New Roman", size_pt=15.0, bold=True)

            vc = tbl.cell(ri, 1)
            set_cell_borders(vc, bottom=("single", 6, "000000"))
            pv = vc.paragraphs[0]
            pv.alignment = WD_ALIGN_PARAGRAPH.CENTER
            rv = pv.add_run(v_txt)
            set_run_font(rv, cn_font="宋体", en_font="Times New Roman", size_pt=15.0, bold=True)

        # Row 10: Graduate school
        p10 = tbl.cell(10, 0).paragraphs[0]
        p10.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r10 = p10.add_run("南昌航空大学研究生院制")
        set_run_font(r10, cn_font="宋体", en_font="Times New Roman", size_pt=15.0, bold=False)

        # Section 1: TOC Page (no page number)
        s1 = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
        s1.page_width = Cm(21.0)
        s1.page_height = Cm(29.7)
        s1.top_margin = Cm(2.54)
        s1.bottom_margin = Cm(2.54)
        s1.left_margin = Cm(3.17)
        s1.right_margin = Cm(3.17)
        s1.header_distance = Cm(1.5)
        s1.footer_distance = Cm(1.75)
        s1.footer.is_linked_to_previous = False

        ptoc_title = doc.add_paragraph()
        ptoc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        ptoc_title.paragraph_format.space_before = Pt(6)
        ptoc_title.paragraph_format.space_after = Pt(12)
        rtoc = ptoc_title.add_run("目    录")
        set_run_font(rtoc, cn_font="黑体", en_font="Times New Roman", size_pt=16.0, bold=True)

        add_toc_field(doc)

        # Section 2: Main Body (Arabic page numbers starting from 1)
        s2 = doc.add_section(docx.enum.section.WD_SECTION.NEW_PAGE)
        s2.page_width = Cm(21.0)
        s2.page_height = Cm(29.7)
        s2.top_margin = Cm(2.54)
        s2.bottom_margin = Cm(2.54)
        s2.left_margin = Cm(3.17)
        s2.right_margin = Cm(3.17)
        s2.header_distance = Cm(1.5)
        s2.footer_distance = Cm(1.75)
        add_page_number_footer(s2)

        # Render all structured items
        for item in self.items:
            kind = item[0]
            if kind == "h1":
                p = doc.add_paragraph()
                p.paragraph_format.line_spacing = 1.35
                p.paragraph_format.space_before = Pt(9)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.keep_with_next = True
                set_para_outline_lvl(p, 0)
                r = p.add_run(item[1])
                set_run_font(r, cn_font="黑体", en_font="Times New Roman", size_pt=14.0, bold=True)

            elif kind == "h2":
                p = doc.add_paragraph()
                p.paragraph_format.line_spacing = 1.35
                p.paragraph_format.space_before = Pt(5)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.keep_with_next = True
                set_para_outline_lvl(p, 1)
                r = p.add_run(item[1])
                set_run_font(r, cn_font="黑体", en_font="Times New Roman", size_pt=12.0, bold=True)

            elif kind == "h3":
                p = doc.add_paragraph()
                p.paragraph_format.line_spacing = 1.35
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.keep_with_next = True
                set_para_outline_lvl(p, 2)
                r = p.add_run(item[1])
                set_run_font(r, cn_font="宋体", en_font="Times New Roman", size_pt=12.0, bold=True)

            elif kind == "p":
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.first_line_indent = Pt(24)
                p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
                p.paragraph_format.line_spacing = Pt(18)
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                self._render_rich(p, item[1], size_pt=12.0)

            elif kind == "bullet":
                _, lead, body = item
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.first_line_indent = Pt(24)
                p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
                p.paragraph_format.line_spacing = Pt(18)
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                self._render_rich(p, lead, size_pt=12.0, default_bold=True)
                self._render_rich(p, body, size_pt=12.0, default_bold=False)

            elif kind == "eq":
                _, key, eq_num = item
                etbl = doc.add_table(rows=1, cols=3)
                etbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                etbl.autofit = False
                etbl._tbl.tblPr.append(parse_xml(
                    f'<w:tblBorders {nsdecls("w")}>'
                    '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
                    '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
                    '</w:tblBorders>'
                ))
                set_row_cant_split(etbl.rows[0])
                widths = [Cm(1.6), Cm(11.46), Cm(1.6)]
                for ci, w in enumerate(widths):
                    cell = etbl.rows[0].cells[ci]
                    cell.width = w
                    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                    set_cell_margins(cell, top=20, bottom=20, left=20, right=20)

                pm = etbl.rows[0].cells[1].paragraphs[0]
                pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pm.paragraph_format.space_before = Pt(0)
                pm.paragraph_format.space_after = Pt(0)
                omp = copy.deepcopy(self.display_omml[key])
                pm._element.append(omp)

                pn = etbl.rows[0].cells[2].paragraphs[0]
                pn.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                pn.paragraph_format.space_before = Pt(0)
                pn.paragraph_format.space_after = Pt(0)
                rn = pn.add_run(f"({eq_num})")
                set_run_font(rn, cn_font="宋体", en_font="Times New Roman", size_pt=12.0)

            elif kind == "fig":
                _, fname, cap, w_cm = item
                pf = doc.add_paragraph()
                pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pf.paragraph_format.space_before = Pt(4)
                pf.paragraph_format.space_after = Pt(1)
                pf.paragraph_format.keep_with_next = True
                pf.add_run().add_picture(os.path.join(FIG_DIR, fname), width=Cm(min(w_cm, 11.8)))

                pc = doc.add_paragraph()
                pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pc.paragraph_format.space_before = Pt(0)
                pc.paragraph_format.space_after = Pt(4)
                rc = pc.add_run(cap)
                set_run_font(rc, cn_font="黑体", en_font="Times New Roman", size_pt=10.5, bold=False)

            elif kind == "table":
                _, cap, headers, rows, col_w = item
                pc = doc.add_paragraph()
                pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pc.paragraph_format.space_before = Pt(4)
                pc.paragraph_format.space_after = Pt(2)
                pc.paragraph_format.keep_with_next = True
                rc = pc.add_run(cap)
                set_run_font(rc, cn_font="黑体", en_font="Times New Roman", size_pt=10.5, bold=False)

                tt = doc.add_table(rows=1 + len(rows), cols=len(headers))
                tt.alignment = WD_TABLE_ALIGNMENT.CENTER
                tt.autofit = False
                tt._tbl.tblPr.append(parse_xml(
                    f'<w:tblBorders {nsdecls("w")}>'
                    '<w:top w:val="single" w:sz="12" w:color="000000"/>'
                    '<w:bottom w:val="single" w:sz="12" w:color="000000"/>'
                    '<w:left w:val="none"/><w:right w:val="none"/>'
                    '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
                    '</w:tblBorders>'
                ))

                # Header row
                set_row_header(tt.rows[0])
                set_row_cant_split(tt.rows[0])
                for ci, h_txt in enumerate(headers):
                    c = tt.rows[0].cells[ci]
                    c.width = Cm(col_w[ci])
                    c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                    set_cell_margins(c, top=32, bottom=32, left=60, right=60)
                    set_cell_borders(c, top=("single", 12, "000000"), bottom=("single", 6, "000000"))
                    p = c.paragraphs[0]
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.line_spacing = 1.1
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(0)
                    self._render_rich(p, h_txt, cn_font="黑体", size_pt=9.0, default_bold=True)

                for ri, row_data in enumerate(rows):
                    row = tt.rows[1 + ri]
                    set_row_cant_split(row)
                    is_last = (ri == len(rows) - 1)
                    for ci, cell_txt in enumerate(row_data):
                        c = row.cells[ci]
                        c.width = Cm(col_w[ci])
                        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                        set_cell_margins(c, top=30, bottom=30, left=60, right=60)
                        if is_last:
                            set_cell_borders(c, bottom=("single", 12, "000000"))
                        else:
                            set_cell_borders(c, bottom=("single", 4, "D9E2EC"))
                        p = c.paragraphs[0]
                        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if ci > 0 and len(cell_txt) > 12 else WD_ALIGN_PARAGRAPH.CENTER
                        p.paragraph_format.line_spacing = 1.1
                        p.paragraph_format.space_before = Pt(0)
                        p.paragraph_format.space_after = Pt(0)
                        self._render_rich(p, cell_txt, cn_font="宋体", size_pt=9.0)

                ps = doc.add_paragraph()
                ps.paragraph_format.space_before = Pt(0)
                ps.paragraph_format.space_after = Pt(2)

        # Render ordered references in Chapter 8
        for idx_r, key in enumerate(self.cm.order, start=1):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Pt(22)
            p.paragraph_format.first_line_indent = Pt(-22)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            p.paragraph_format.line_spacing = Pt(14)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0.5)
            r = p.add_run(f"[{idx_r}]\t{REFERENCES[key]}")
            set_run_font(r, cn_font="宋体", en_font="Times New Roman", size_pt=9.5)

        # Check all references were cited
        uncited = set(REFERENCES.keys()) - set(self.cm.order)
        if uncited:
            raise RuntimeError(f"Uncited references found: {uncited}")

        doc.save(out_path)
        print(f"Saved proposal docx: {out_path} (total citations={len(self.cm.order)})")


# ==============================================================================
# 5. Full Proposal Content (Tightly Focused on Title & Unseen-Link Path Research)
# ==============================================================================

def populate_proposal(b: ProposalBuilder):
    # -------------------- Chapter 1 --------------------
    b.h1("一、选题依据")
    b.p(
        "在电子商务推荐、科研合作、社交网络演化、位置服务及金融风控等实际系统中，"
        "实体间的动态交互可自然抽象为连续时间时序图（Continuous-Time Temporal Graph）[cite:kazemi,longa]。"
        "与按固定间隔切片的离散快照不同，连续时间时序图以带精确时间戳的事件流记录交互轨迹，"
        "完整保留了系统在细粒度时间维度上的因果次序与演化节律[cite:zou2025]。"
        "在此类网络上，未来链路预测作为图机器学习的核心基础任务[cite:liben,lu2011]，旨在严格依据预测时刻前的历史交互推断未来可能建立的实体关联。"
    )
    b.p(
        "从演化机理与信息复用性来看，连续时间未来链路预测混合了三类性质不同的查询：第一类为重复关系预测（节点对在预测前已有直接交互）；"
        "第二类为已出现节点间的未见关系预测（两端实体均已在历史中出现，但预测时刻前从未发生过直接交互）；"
        "第三类为新节点关系预测（至少一端为从未出现的冷启动节点）[cite:edgebank,tgbseq]。"
        "本课题聚焦于第二类未见关系预测，在建模与评测中将其严格限定为已有节点间的首次直接连边，并将冷启动新节点单独分组统计以免混淆，如图 1 所示。"
    )
    b.fig("fig1_task_evolution.png", "图 1  连续时间时序图的严格因果边界与三类样本演化划分示意图", width_cm=11.8)
    b.p(
        "未见关系链路预测的核心难点在于目标节点对之间缺乏可直接复用的历史交互，导致依赖历史频次或记忆回放的方法（如 EdgeBank[cite:edgebank]）完全失效[cite:tgbseq]。"
        "然而，间接演化线索仍蕴含于历史事件流中：源节点近期接触的中间对象、目标节点邻域轨迹、两端间的局部短路径拓扑及各跳事件发生的先后次序，往往共同构成新关系孕育的因果传导前兆[cite:paranjape,caw]。"
        "例如，在本地生活推荐中，用户短时间内依次浏览前置品类商户并经共同偏好群体的交叉消费轨迹指向候选商户，已形成具有明确方向性的消费迁移前兆；"
        "在科研合作网络中，两位未曾直接合作的学者亦常经共同合作者在递增时序中逐步建立学术交集。"
    )
    b.p("然而，现有主流时序图预测模型在未见关系场景下仍存在三方面共性局限：")
    b.bullet(
        "（1）评测偏差掩盖下的序列推理短板：",
        "Poursafaei 等人[cite:edgebank]与 Huang 等人[cite:tgb]指出高频重复边与偏易随机负采样会严重掩盖模型真实泛化能力；"
        "Yi 等人构建的 TGB-Seq 基准[cite:tgbseq]进一步揭示，削减重复边后主流时序图神经网络在复杂序列动态主导的未见关系上性能显著受限。"
    )
    b.bullet(
        "（2）拓扑接近度、新近度与事件先后次序严重耦合：",
        "Fei 等人[cite:timeppr]证明历史图上的时间衰减个性化 PageRank（Time-Decayed PPR）无需训练参数即可匹敌复杂深度模型，说明多跳结构接近度已具极强基线能力；"
        "而 CRAFT[cite:craft]、TAMI[cite:tami]等候选感知模型主要依赖源历史与目标直接匹配或直接边历史聚合，尚未在严格剥离路径结构与整体新近度混杂影响后，检验逐跳事件顺序的纯增量贡献。"
    )
    b.bullet(
        "（3）路径证据稀疏度差异缺乏自适应调节机制：",
        "不同未见节点对拥有的有效时间递增路径覆盖率差异悬殊。若不区分证据充分性而施加统一修正，在稀疏或无序历史下极易引入噪声，破坏强基础评分器的稳健排序。"
    )
    b.p(
        "为此，本课题开展“基于时序路径信息的未见关系链路预测方法研究”，围绕“结构对齐下的纯事件顺序增量验证”与“路径证据可靠性自适应调节”两大科学问题："
        "构造共享相同拓扑路径、事件实例与整体新近度的有序/无序双路对齐表征，在冻结 CRAFT 基础评分与时间衰减 PPR 控制向量对齐的约束下提取纯顺序残差；"
        "并基于严格递增实例覆盖比例设计单调门控与零证据安全回退机制，系统界定该时序机制在不同稀疏度与时间窗口下的有效边界。"
    )

    # -------------------- Chapter 2 --------------------
    b.h1("二、国内外研究现状")
    b.p(
        "近年来，时序图链路预测逐步从离散快照演化到连续时间流式建模、局部时序路径游走、结构接近性重估及候选感知交叉匹配。"
        "技术演进脉络与本课题定位如图 2 所示，以下按四大方向梳理进展并剖析局限。"
    )
    b.fig("fig2_literature_map.png", "图 2  连续时间时序图链路预测技术演进脉络与本课题研究定位图", width_cm=11.8)

    b.h2("2.1 时序图神经网络与链路预测范式演进")
    b.p(
        "早期动态图研究采用离散快照范式，如 DySAT[cite:dysat]与 EvolveGCN[cite:evolvegcn]，但切片过程会损失细粒度时间戳与先后次序[cite:kazemi,longa]。"
        "为此，连续时间动态图（CTDG）模型直接面向事件流学习[cite:zou2025]：JODIE[cite:jodie]与 DyRep[cite:dyrep]分别通过耦合循环网络与时序点过程刻画交互轨迹；"
        "TGAT[cite:tgat]引入连续时间核编码与邻域自注意力；TGN[cite:tgn]融合消息传递、节点记忆与图聚合形成流式经典范式；APAN[cite:apan]通过异步传播降低了在线延迟。"
        "国内方面，刘琳岚等人[cite:liu2024]结合时序图卷积捕捉动态局部演化，何玉林等人[cite:he2025]利用图加权移动平均与多粒度时空注意力融合短中长期动态特征。"
    )
    b.p(
        "近期研究进一步转向轻量化与频域/多尺度序列建模：GraphMixer[cite:graphmixer]以简单多层感知机时间混合器实现高效预测；"
        "DyGFormer[cite:dygformer]通过序列分块与邻居共现编码捕获长程依赖；FreeDyG[cite:freedyg]在频域提取周期交互模式；"
        "王天行等人提出的 DualScale[cite:wang2026]利用频率感知因果 Transformer 协同建模局部与全局依赖。"
        "与此同时，EdgeBank[cite:edgebank]、TGB[cite:tgb]与 TGB-Seq[cite:tgbseq]基准先后指出重现偏差问题，证实上述“单节点独立表征”模型在面对无直接历史边的未见关系时仍缺乏显式多跳因果推理能力。"
    )

    b.h2("2.2 结构接近性与时间路径建模")
    b.p(
        "在缺乏直接历史连边时，局部多跳路径与相对位置结构成为核心依据[cite:du2024]。静态图中的 SEAL[cite:seal]、NBFNet[cite:nbfnet]与 RED-GNN[cite:redgnn]率先证明了封闭子图与路径聚合在链路预测中的优越性。"
        "迁移至时序图后，Paranjape 等人[cite:paranjape]建立了时序网络模体计数理论；CAW[cite:caw]通过向历史回溯采样因果匿名游走捕获诱导路径模式；"
        "NAT[cite:nat]构造字典式联合邻域缓存以高效提取共同邻居；PINT[cite:pint]从理论上证明游走计数相对特征可严格提升时序图网络表达力；"
        "TPNet[cite:tpnet]将相对位置统一为带时间衰减的游走矩阵投影；Sandfelder 等人[cite:motifsig]则将局部短时序模体签名线性融入编码器。"
        "另一方面，EAGLE[cite:eagle]与 Time-PPR[cite:timeppr]表明仅利用近期交互与历史图时间衰减 PPR 即可匹敌复杂深度模型并解释部分未见关系形成。"
        "这要求后续路径研究必须严格剥离拓扑接近性与整体新近度的混杂影响，才能独立验证事件顺序本身的有效性[cite:timeppr]。"
    )

    b.h2("2.3 候选感知预测与自适应路由机制")
    b.p(
        "为克服双塔内积解码难以按目标自适应筛选历史的局限，候选感知范式成为新热点。CRAFT[cite:craft]摒弃记忆更新与图聚合，通过节点标识与目标感知交叉注意力直接匹配候选与源近期历史，在未见关系上表现突出；"
        "TAMI[cite:tami]针对交互异质性设计对数时间编码（LTE）与边历史聚合（LHA）；MambaTG[cite:mambatg]采用状态空间模型建模候选兼容性。"
        "但 CRAFT 缺少连接两端中间路径的逐跳时序建模，TAMI 的 LHA 在未见关系上亦缺乏直接历史边输入。"
        "此外，静态图中的 Link-MoE[cite:linkmoe]揭示不同局部特征的节点对对信息源需求各异，这启发本课题针对未见关系路径证据的稀疏度差异设计自适应门控与安全回退机制。"
    )

    b.h2("2.4 现有研究评述与代表性方法对比")
    b.p("表 1 从五个关键维度对比了代表性国内外方法与本课题拟定方案。")
    b.table(
        "表 1  国内外代表性时序图链路预测方法多维对比",
        ["代表方法 / 文献", "核心机制分类", "候选感知", "间接多跳路径", "事件顺序隔离", "证据自适应回退"],
        [
            ["TGAT [cite:tgat] / TGN [cite:tgn]", "连续时间聚合 / 节点记忆", "否（双塔内积）", "隐式多层聚合", "否（邻域加权混杂）", "否"],
            ["GraphMixer [cite:graphmixer] / DyGFormer [cite:dygformer]", "MLP 混合 / 分块序列编码", "部分（共现编码）", "否（一跳序列为主）", "否（节点级混杂）", "否"],
            ["CAW [cite:caw] / PINT [cite:pint]", "因果匿名游走 / 计数表达", "是（游走共现）", "是（随机游走采样）", "耦合（无同实例无序对照）", "否"],
            ["TPNet [cite:tpnet]", "时间衰减游走矩阵投影", "是（相对位置）", "是（随机投影游走）", "耦合（融合新近度与计数）", "否"],
            ["EAGLE [cite:eagle] / Time-PPR [cite:timeppr]", "近邻 + 时间衰减 PPR", "是（成对接近度）", "是（随机游走稳态）", "否（仅单调衰减累加）", "否"],
            ["CRAFT [cite:craft] / MambaTG [cite:mambatg]", "目标交叉注意力 / 状态空间", "是（强目标匹配）", "否（缺显式中间路径）", "否（源序列直接对齐）", "否"],
            ["TAMI [cite:tami]", "对数时间编码 + 边历史聚合", "是（节点对历史）", "否（未见关系缺直接边）", "否（直接边时间编码）", "否"],
            ["**本课题拟定方法**", "**双路有序路径 + 对齐残差门控**", "**是（解耦基础分）**", "**是（统一预算短路径）**", "**是（同实例有序/无序对照）**", "**是（递增比例门控）**"],
        ],
        [3.6, 2.8, 1.9, 2.1, 2.3, 1.96]
    )
    b.p(
        "综上所述，面向“已出现节点间未见关系链路预测”这一细分且极具挑战的任务，现有研究仍存在三点关键缺口："
        "第一，缺乏在严格锁定拓扑路径、事件实例与整体新近度统计前提下的纯事件顺序增量检验，难以回答在强候选感知模型（CRAFT）"
        "与强结构基线（时间衰减 PPR）之上，逐跳事件发生次序本身是否具备独立且稳定的排序判别力；"
        "第二，现有候选感知与节点对增强模型未能充分挖掘连接两端节点的二跳/三跳局部短路径中逐跳时间间隔与单调递增传导信号；"
        "第三，针对未见关系中普遍存在的路径证据分布极端不均现象，缺少单调可靠的证据门控与零证据自动回退机制。这三点共同构成了本课题研究的出发点与核心突破方向。"
    )

    # -------------------- Chapter 3 --------------------
    b.h1("三、预期目标")
    b.p(
        "围绕连续时间时序图中已出现节点间未见关系链路预测面临的直接历史缺失、拓扑新近度与顺序信号混杂以及路径证据分布不均等核心挑战，"
        "本课题设定以下四项具体预期研究目标："
    )
    b.bullet(
        "（1）构建候选相关的时间有序路径与无序对照双路对齐表示方法：",
        "面向预测时刻前两端已出现但无直接交互的节点对，设计兼容普通有向图与二部交互图的确定性预算局部短路径与事件实例检索算法，"
        "并将特征空间解耦为跳位无关的共同特征与跳位敏感的顺序特征，在严格保证拓扑路径集与底层时间戳多重集完全一致的前提下，"
        "规范处理同一时间戳事件并列与缺失跳槽位问题，形成可直接用于对照消融的可解释路径表征。"
    )
    b.bullet(
        "（2）建立结构对齐的时间顺序增量学习方法：",
        "采用候选感知基础评分器（以冻结的 CRAFT 为首要基础模型，并可扩展至其他基线 logits）与参数共享顺序残差评分器解耦的两阶段范式，"
        "引入融合时间衰减 PPR、两端历史度与保留路径数的结构控制向量作为对齐条件，在等模型容量约束下提取纯时间顺序残差并优化成对排序损失，"
        "力争在保持已见/总体预测能力的同时，显著提升未见关系组及时间衰减 PPR 与基础匹配分均相近的难分候选子集上的 MRR 与 Hits@1/10 指标。"
    )
    b.bullet(
        "（3）设计路径证据可靠性驱动的条件性预测与安全回退机制：",
        "以预算实例集中严格递增事件实例的覆盖比例作为可观测可靠性度量，构建非负斜率单调可学习门控与二值递增证据掩码，"
        "实现高证据覆盖候选的精准顺序修正与零递增证据/无连通路径候选向基础评分器的严格安全回退，"
        "并在不同路径覆盖率、历史交互稀疏度、观测时间窗口长度与负采样难度下系统界定该时序顺序机制的有效边界与计算开销。"
    )
    b.bullet(
        "（4）形成规范化科研产出与高水平学术成果：",
        "完成模块化的实验代码库、严格防泄漏未见关系分组评测脚本与消融分析报告；高质量完成硕士学位论文撰写并通过答辩；"
        "依托本课题研究成果在国内外高水平学术会议或中文核心及以上期刊发表（或录用）学术论文 1–2 篇。"
    )

    # -------------------- Chapter 4 --------------------
    b.h1("四、研究的主要内容")
    b.p(
        "紧扣“时间有序路径表示—结构对齐顺序增量学习—证据可靠性条件性预测”的总体逻辑链条，本课题将研究内容划分为三个层层递进的核心技术模块，"
        "从科学问题映射、关键技术设计到验证目标的总体研究框架如图 3 所示。"
    )
    b.fig("fig3_research_framework.png", "图 3  课题总体研究框架与三项关键技术映射图", width_cm=14.4)
    b.p(
        "在正式展开各模块研究之前，首先给出本课题的严格问题形式化定义。设连续时间时序图在演化过程中产生带时间戳的交互事件流，"
        "每条交互记录表示为三元组 $e_i = (u_i, v_i, \\tau_i)$，其中 $u_i, v_i \\in \\mathcal{V}$ 为交互两端实体节点，$\\tau_i \\in \\mathbb{R}_{\\ge 0}$ 为交互发生时刻。"
        "给定预测时刻 $t$ 下的任意候选查询 $(u, v, t)$，预测模型唯一允许读取的严格因果可见历史集合 $\\mathcal{H}_t$ 及基于历史直接交互次数 $c_{uv}(t)$ 的查询划分形式化定义为："
    )
    b.eq(
        r"\mathcal{H}_t = \left\{ e_i=(u_i,v_i,\tau_i) \;\middle|\; \tau_i < t \right\}, \quad "
        r"(u,v,t) \in \begin{cases} "
        r"\mathcal{Q}_{\mathrm{rep}}, & c_{uv}(t) > 0 \\ "
        r"\mathcal{Q}_{\mathrm{unseen}}, & c_{uv}(t) = 0 \;\land\; u,v \in \mathcal{V}(\mathcal{H}_t) \\ "
        r"\mathcal{Q}_{\mathrm{new}}, & u \notin \mathcal{V}(\mathcal{H}_t) \;\lor\; v \notin \mathcal{V}(\mathcal{H}_t) "
        r"\end{cases}",
        1
    )
    b.p(
        "其中，$\\mathcal{V}(\\mathcal{H}_t)$ 表示在 $t$ 时刻之前至少参与过一次历史交互的已出现节点集合，"
        "$c_{uv}(t) = |\\{(u_i, v_i, \\tau_i) \\in \\mathcal{H}_t : (u_i, v_i) = (u, v)\\}|$（对于无向/二部交互对称统计无序对）。"
        "本课题核心聚焦于未见关系分组 $\\mathcal{Q}_{\\mathrm{unseen}}$ 的排序增强，并在全流程中严格禁止读取任何 $\\tau_i \\ge t$ 的未来边或后验标签信息。"
    )

    b.h2("4.1 候选相关的时间有序路径表示方法")
    b.p("本部分研究从严格可见历史 $\\mathcal{H}_t$ 中检索候选相关短路径并构造可严格对照的双路对齐表示：")
    b.bullet(
        "（1）多图类型适配的局部短路径检索与预算控制：",
        "兼容普通有向图（2/3 跳简单路径）与二部交互图（异类节点交替 3 跳路径），"
        "按近邻上限、保留路径数、跳数升序与最大时间戳降序实施确定性预算筛选，消除随机采样波动。"
    )
    b.bullet(
        "（2）递增判定前置的共享历史事件实例采样与并列规范：",
        "在“是否递增”判定前沿每跳提取最近交互并通过有限笛卡尔积裁剪生成多跳实例集合，"
        "从构造上确保有序与无序支路共享完全一致的实例集合；明确同时间戳并列判定，将严格递增界定为逐跳时间戳严格递增且早于 $t$。"
    )
    b.bullet(
        "（3）结构与顺序解耦的双路特征设计与两级分层池化：",
        "将实例特征拆分为跳位无关的共同特征（跳数、端点/中间度与整体新近度统计）与跳位敏感的顺序特征（逐跳新近度、有符号时间间隔与递增指示器），"
        "将顺序槽位置零形成等维无序对照，并采用“路径内实例均值—路径间均值”两级池化抑制高频路径规模偏差。"
    )

    b.h2("4.2 结构对齐的时间顺序增量学习方法")
    b.p("针对强基线联合训练易掩盖纯顺序归因的难点，本部分重点研究结构对齐下的纯顺序残差学习：")
    b.bullet(
        "（1）基础评分器与顺序残差模块的完全解耦：",
        "在训练集充分拟合候选感知基础评分器（如 CRAFT）并依验证集冻结其参数，统一提取 Sigmoid 前 logits 作为基础分，避免基础表征漂移。"
    )
    b.bullet(
        "（2）融合时间衰减 PPR 的结构控制向量与参数共享残差网络：",
        "构造包含对数历史度、有效路径数与时间衰减 PPR 的结构控制向量，分别与有序/无序路径表征拼接后输入参数共享的两层 MLP 评分器，"
        "以两路输出差值提取纯顺序残差，确保等容量对比且无顺序差异时残差恒为零。"
    )
    b.bullet(
        "（3）面向排序与难分样本的成对对比优化：",
        "在同查询正负候选间构建成对二元交叉熵排序损失，仅更新共享评分器与门控参数，重点提升时间衰减 PPR 与基础分相近难分样本的排序分辨力。"
    )

    b.h2("4.3 路径证据可靠性驱动的条件性预测方法")
    b.p("针对不同未见节点对有效时序路径覆盖率差异巨大的问题，本部分研究自适应门控与安全回退：")
    b.bullet(
        "（1）严格递增路径证据覆盖度量化：",
        "统计预算实例集中满足严格时间递增条件的实例数及其覆盖比例，作为局部时序因果证据可靠性的可观测度量。"
    )
    b.bullet(
        "（2）单调门控调节与零证据安全回退机制：",
        "设计非负斜率约束的线性-Sigmoid 单调门控函数动态调节残差权重；当无连通路径或严格递增实例数为零时，通过二值掩码严格回退至冻结基础分。"
    )

    # -------------------- Chapter 5 --------------------
    b.h1("五、研究方案")
    b.h2("5.1 总体技术方案与严格防泄漏数据接口")
    b.p(
        "围绕上述研究内容，本课题设计的面向未见关系链路预测的时序路径增量方法总体技术架构如图 4 所示。"
        "系统严格遵循连续时间流式预测的因果边界协议：在处理测试或验证时间流中的任一时间戳批次时，"
        "先将处于同一批查询中的所有正负候选节点对统一送入预测流水线完成打分与排序；待当前批次全部查询评测完毕后，"
        "再将本批次真实发生的观测事件写入动态邻接索引表与时间衰减 PPR 状态向量中，确保推理过程绝对零未来信息泄漏。"
    )
    b.fig("fig4_system_architecture.png", "图 4  面向未见关系的时序路径增量预测总体技术方案架构图", width_cm=14.4)
    b.p(
        "对于给定的待预测候选三元组 $(u, v, t)$，首先通过冻结的候选感知基础评分器 $f_{\\mathrm{base}}^{\\mathrm{frozen}}$（首轮选用 CRAFT[cite:craft]）"
        "基于可见历史 $\\mathcal{H}_t$ 计算未经过 Sigmoid 压缩的原始逻辑得分（logits）$s_0(u, v, t)$："
    )
    b.eq(r"s_0(u, v, t) = f_{\mathrm{base}}^{\mathrm{frozen}}(u, v, \mathcal{H}_t)", 2)
    b.p(
        "与此同时，历史图结构统计模块针对时间窗口内的历史交互边计算指数时间衰减边权 $w_{\\lambda}(e_i; t)$ 并构造行归一化历史转移概率矩阵 $\\mathbf{P}_t$："
    )
    b.eq(r"w_{\lambda}(e_i; t) = \exp\!\big(-\lambda (t - \tau_i)\big), \quad [\mathbf{P}_t]_{x, y} = \frac{\sum_{e_i=(x,y,\tau_i)\in\mathcal{H}_t} w_{\lambda}(e_i; t)}{\sum_{z\in\mathcal{V}} \sum_{e_j=(x,z,\tau_j)\in\mathcal{H}_t} w_{\lambda}(e_j; t) + \varepsilon}", 3)
    b.p(
        "其中 $\\lambda > 0$ 为时间衰减速率超参数，$\\varepsilon$ 为防止孤立节点除零的数值稳定常数。参照时间衰减 PPR 基线方法[cite:timeppr,eagle]，"
        "以源节点 $u$ 的独热指示向量 $\\mathbf{e}_u$ 为重启分布、以 $\\alpha \\in (0, 1)$ 为重启概率，通过稀疏幂迭代求解时序结构接近度向量 $\\boldsymbol{\pi}_u(t)$："
    )
    b.eq(r"\boldsymbol{\pi}_u(t) = \alpha \mathbf{e}_u + (1 - \alpha)\, \boldsymbol{\pi}_u(t) \mathbf{P}_t, \quad \pi_{u \to v}(t) = [\boldsymbol{\pi}_u(t)]_v", 4)
    b.p(
        "结合局部路径检索得到的候选有效结构路径集合 $\\mathcal{P}_{uv}(t)$，以及预测时刻前源、目标节点的历史交互度 $d_u(t)$ 与 $d_v(t)$，"
        "构造维度固定且与事件先后次序完全无关的结构控制向量 $\\mathbf{b}_{uv}(t) \\in \\mathbb{R}^4$："
    )
    b.eq(r"\mathbf{b}_{uv}(t) = \Big[\log\big(1 + d_u(t)\big),\;\; \log\big(1 + d_v(t)\big),\;\; \log\big(1 + |\mathcal{P}_{uv}(t)|\big),\;\; \pi_{u \to v}(t)\Big]^{\top}", 5)

    b.h2("5.2 候选短路径检索与有序／无序对齐表示")
    b.h3("5.2.1 多图类型局部短路径检索与预算控制")
    b.p(
        "为实现毫秒级确定性在线检索，数据索引层在内存中分别为每个节点维护按时间戳升序排列的历史邻居事件列表，并为每条曾出现过的有向或无向边维护时间戳有序事件列表。"
        "给定查询 $(u, v, t)$，利用二分查找定位严格早于 $t$ 的索引上界，从源节点 $u$ 与目标节点 $v$ 各自检索最近发生交互的至多 $K_1$ 个互异邻居集合 $\\mathcal{N}_{K_1}(u, t)$ 与 $\\mathcal{N}_{K_1}(v, t)$。"
        "针对普通有向图，两跳简单路径 $u \\to a \\to v$ 通过出邻域与入邻域交集直接构造，三跳简单路径 $u \\to a \\to b \\to v$ 通过检查中间节点对 $(a, b)$ 在 $t$ 前是否存在历史交互生成（强制路径节点互异以排除自环与重复回跳）；"
        "针对 GoogleLocal 与 Wikipedia 等二部交互图，沿历史交互边双向索引并严格约束用户节点与对象节点交替出现，从而使异类节点对 $(u, v)$ 统一通过三跳简单路径 $u \\to i_1 \\to u_1 \\to v$ 建模。"
    )
    b.p(
        "在确定性预算筛选方面，对于所有候选简单路径，优先按路径跳数 $k \\in \\{2, 3\\}$ 升序排列；跳数相同时按路径各跳最近历史交互中的最大时间戳降序排列；"
        "若仍存在并列，则按中间节点序列编号字典序升序确定性打破平局，最终截断保留至多 $K_p$ 条结构路径构成集合 $\\mathcal{P}_{uv}(t)$。"
        "随后，对每条保留路径 $p \\in \\mathcal{P}_{uv}(t)$，在每一跳边上提取早于 $t$ 的最近 $L$ 次交互事件，取各跳交互的有限笛卡尔积（至多枚举 $L^3 = 27$ 个时间组合），"
        "再按实例内部最大时间戳降序、时间戳总和降序及事件编号升序筛选保留至多 $J$ 个事件实例构成路径实例子集 $\\mathcal{E}(p)$，"
        "由此得到该候选节点对共享的预算事件实例总集合 $\\mathcal{E}_{uv}(t)$："
    )
    b.eq(r"\mathcal{E}_{uv}(t) = \bigcup_{p \in \mathcal{P}_{uv}(t)} \mathcal{E}(p), \quad |\mathcal{P}_{uv}(t)| \le K_p, \quad |\mathcal{E}(p)| \le J", 6)
    b.p(
        "首轮实验拟设默认预算参数为 $(K_1=32,\; K_p=64,\; L=3,\; J=8)$，并在验证集上进一步开展邻域与路径预算敏感性调优。"
        "当候选节点对在局部预算内不存在任何连通路径（即 $\\mathcal{P}_{uv}(t) = \\emptyset, \\mathcal{E}_{uv}(t) = \\emptyset$）时，直接输出零向量。"
    )

    b.h3("5.2.2 双路特征解耦、分层池化与数值对照示例")
    b.p(
        "对于共享集合 $\\mathcal{E}_{uv}(t)$ 中的任意一条 $k$ 跳事件实例 $\\mathbf{e} = (e^{(1)}, \\dots, e^{(k)})$（记各跳发生时间戳为 $\\tau_1, \\dots, \\tau_k < t$），"
        "将其特征精确解耦为“跳位无关共同特征”与“跳位敏感顺序特征”。其中，共同特征向量 $\\mathbf{a}(\\mathbf{e}) \\in \\mathbb{R}^7$ 仅依赖路径静态拓扑与时间戳多重集的整体新近度统计，"
        "对路径上各跳发生次序的任意置换保持严格不变："
    )
    b.eq(r"\mathbf{a}(\mathbf{e}) = \Big[k,\;\; \tilde{d}_u,\;\; \tilde{d}_v,\;\; \bar{d}_{\mathrm{mid}}(p),\;\; \log\!\big(1 + t - \max_{1\le j \le k}\tau_j\big),\;\; \log\!\big(1 + t - \min_{1\le j \le k}\tau_j\big),\;\; \frac{1}{k}\sum_{j=1}^k \log(1 + t - \tau_j)\Big]^{\top}", 7)
    b.p(
        "式中 $\\tilde{d}_u, \\tilde{d}_v$ 为端点对数历史度，$\\bar{d}_{\\mathrm{mid}}(p)$ 为中间节点平均对数历史度。与之对应，顺序特征向量 $\\mathbf{h}(\\mathbf{e}) \\in \\mathbb{R}^6$ "
        "显式编码逐跳时间位置、相邻跳有符号时间间隔以及严格递增传导模式："
    )
    b.eq(r"\mathbf{h}(\mathbf{e}) = \Big[\log(1+t-\tau_1),\; \log(1+t-\tau_2),\; \tilde{\delta}_3,\; \phi(\tau_2-\tau_1),\; \phi(\tau_3-\tau_2),\; I(\mathbf{e})\Big]^{\top}", 8)
    b.p(
        "其中 $\\phi(\\delta) = \\operatorname{sign}(\\delta)\\log(1+|\\delta|)$ 为带符号对数时间间隔编码函数（保留因果前后方向的同时抑制极端时间跨度方差），"
        "严格递增指示器定义为 $I(\\mathbf{e}) = \\mathbb{I}[\\tau_1 < \\tau_2 < \\dots < \\tau_k < t]$（当任两跳时间戳相等即出现并发并列时，严格不满足“$\\tau_j < \\tau_{j+1}$”，故 $I(\\mathbf{e})=0$）。"
        "对于两跳路径（$k=2$），第三跳槽位 $\\tilde{\\delta}_3$ 与 $\\phi(\\tau_3-\\tau_2)$ 统一补零，模型依靠 $\\mathbf{a}(\\mathbf{e})$ 中的跳数维度 $k$ 显式区分两跳与三跳结构。"
        "所有连续数值维度均依据训练集样本均值与标准差执行标准化。"
    )
    b.p(
        "基于上述定义，同一事件实例 $\\mathbf{e}$ 的有序输入向量 $\\mathbf{x}_{\\mathrm{ord}}(\\mathbf{e})$ 与等维无序对照输入向量 $\\mathbf{x}_{\\mathrm{unord}}(\\mathbf{e})$ 构造为："
    )
    b.eq(r"\mathbf{x}_{\mathrm{ord}}(\mathbf{e}) = \big[\mathbf{a}(\mathbf{e});\; \mathbf{h}(\mathbf{e})\big] \in \mathbb{R}^{13}, \quad \mathbf{x}_{\mathrm{unord}}(\mathbf{e}) = \big[\mathbf{a}(\mathbf{e});\; \mathbf{0}_{6}\big] \in \mathbb{R}^{13}", 9)
    b.p(
        "在聚合阶段，为避免少数交互极高频路径因实例化数量多而淹没其余路径的演化信号，采用“路径内实例平均—路径间全局平均”的两级分层池化（空集时置 $\\mathbf{0}$）："
    )
    b.eq(r"\mathbf{z}_{\mathrm{ord}}(u,v,t) = \frac{1}{|\mathcal{P}_{uv}(t)|} \sum_{p \in \mathcal{P}_{uv}(t)} \left( \frac{1}{|\mathcal{E}(p)|} \sum_{\mathbf{e} \in \mathcal{E}(p)} \mathbf{x}_{\mathrm{ord}}(\mathbf{e}) \right), \quad "
        r"\mathbf{z}_{\mathrm{unord}}(u,v,t) = \frac{1}{|\mathcal{P}_{uv}(t)|} \sum_{p \in \mathcal{P}_{uv}(t)} \left( \frac{1}{|\mathcal{E}(p)|} \sum_{\mathbf{e} \in \mathcal{E}(p)} \mathbf{x}_{\mathrm{unord}}(\mathbf{e}) \right)", 10)
    b.fig("fig5_path_retrieval_example.png", "图 5  多图类型局部短路径检索流水线及有序/无序双路特征数值对比示例", width_cm=14.4)
    b.p(
        "图 5（b）给出了同一三跳拓扑 $u \\to a \\to b \\to v$（设 $t=5$）下两组事件实例的直观对比：路径 A 时间序列为 $(1, 2, 3)$，路径 B 为 $(1, 3, 2)$。"
        "二者拥有完全相同的拓扑节点、相同的最大/最小/平均整体新近度统计，故在无序表征 $\\mathbf{x}_{\\mathrm{unord}}$ 下完全不可区分；"
        "唯有在保留逐跳特征的有序表征 $\\mathbf{x}_{\\mathrm{ord}}$ 中，路径 A 的相邻间隔为 $(+1, +1)$ 且 $I_A=1$，而路径 B 出现逆序间隔 $(+2, -1)$ 且 $I_B=0$，"
        "从而使模型能够纯粹基于事件先后次序进行判别。表 2 汇总了本模块全部检索预算参数与各部分特征维度的设计明细。"
    )
    b.table(
        "表 2  局部短路径检索预算参数与双路特征／结构控制向量明细",
        ["模块组件", "变量 / 参数符号", "维度 / 默认配置", "核心作用与防混杂约束"],
        [
            ["局部邻域与路径预算", "$K_1,\; K_p,\; L,\; J$", "$32,\; 64,\; 3,\; 8$", "限制检索复杂度；递增判定前置以锁定共享实例集"],
            ["共同特征向量", "$\\mathbf{a}(\\mathbf{e})$", "$7$ 维", "编码跳数、端点/中间节点度与整体新近度多重集统计"],
            ["顺序特征向量", "$\\mathbf{h}(\\mathbf{e})$", "$6$ 维", "编码逐跳新近度、有符号间隔 $\\phi(\\Delta\\tau)$ 与递增指示 $I(\\mathbf{e})$"],
            ["结构控制向量", "$\\mathbf{b}_{uv}(t)$", "$4$ 维", "注入时间衰减 PPR $\\pi_{u\\to v}(t)$、两端度与保留路径数对齐条件"],
            ["证据可靠性统计", "$N_+,\; \\rho_{uv}(t),\; m_{uv}(t)$", "标量 / 二值", "统计严格递增实例比例，驱动单调门控与零证据安全回退"],
        ],
        [3.2, 3.0, 2.5, 5.96]
    )

    b.h2("5.3 结构对齐顺序残差评分与证据门控训练")
    b.p(
        "得到对齐表征 $\\mathbf{z}_{\\mathrm{ord}}, \\mathbf{z}_{\\mathrm{unord}}$ 与结构控制向量 $\\mathbf{b}$ 后，设计参数共享的两层多层感知机评分器 $F_{\\theta}$（隐藏层采用 ReLU 激活函数及 Dropout 正则化），"
        "分别对拼接特征 $[\\mathbf{z}_{\\mathrm{ord}}; \\mathbf{b}]$ 与 $[\\mathbf{z}_{\\mathrm{unord}}; \\mathbf{b}]$ 进行前向打分，并将两路差值定义为纯时间顺序残差 $r_{uv}(t)$："
    )
    b.eq(r"F_{\theta}(\mathbf{z}, \mathbf{b}) = \mathbf{w}_2^{\top}\operatorname{ReLU}\!\big(\mathbf{W}_1[\mathbf{z};\, \mathbf{b}] + \mathbf{c}_1\big) + c_2, \quad "
         r"r_{uv}(t) = F_{\theta}\!\big(\mathbf{z}_{\mathrm{ord}}(u,v,t),\, \mathbf{b}_{uv}(t)\big) - F_{\theta}\!\big(\mathbf{z}_{\mathrm{unord}}(u,v,t),\, \mathbf{b}_{uv}(t)\big)", 11)
    b.p(
        "式（11）的共享差分架构具有严格的消偏性质：由于 $\\mathbf{z}_{\\mathrm{ord}}$ 与 $\\mathbf{z}_{\\mathrm{unord}}$ 在共同特征槽位 $\\mathbf{a}$ 及控制向量 $\\mathbf{b}$ 上完全相同且共享全部网络权重 $\\theta$，"
        "如果某一候选节点对的顺序信息对预测无效（或当 $\\mathbf{z}_{\\mathrm{ord}} = \\mathbf{z}_{\\mathrm{unord}}$ 时），顺序残差自动退化为零，不会因为附加多层感知机参数而带来虚假容量增益。"
    )
    b.p(
        "进一步地，为依据路径证据充分程度动态控制顺序残差的融合幅度，统计共享实例集 $\\mathcal{E}_{uv}(t)$ 中严格时间递增的实例数 $N_+(u,v,t)$ 与证据覆盖比例 $\\rho_{uv}(t)$："
    )
    b.eq(r"N_+(u,v,t) = \sum_{\mathbf{e} \in \mathcal{E}_{uv}(t)} I(\mathbf{e}), \quad "
         r"\rho_{uv}(t) = \begin{cases} \dfrac{N_+(u,v,t)}{|\mathcal{E}_{uv}(t)|}, & |\mathcal{E}_{uv}(t)| > 0 \\ 0, & |\mathcal{E}_{uv}(t)| = 0 \end{cases}", 12)
    b.p(
        "在此基础上构造零证据二值安全掩码 $m_{uv}(t)$ 与单调不减可靠性门控权重 $g_{uv}(t)$："
    )
    b.eq(r"m_{uv}(t) = \mathbb{I}\!\big[N_+(u,v,t) > 0\big], \quad "
         r"g_{uv}(t) = \sigma\!\Big(\operatorname{Softplus}(\tilde{w}) \cdot \rho_{uv}(t) + c_g\Big)", 13)
    b.p(
        "其中 $\\operatorname{Softplus}(\\tilde{w}) = \\log(1 + e^{\\tilde{w}}) > 0$ 确保门控权重随有效递增证据比例 $\\rho_{uv}(t)$ 严格单调递增，$c_g \\in \\mathbb{R}$ 为可学习偏置项，$\\sigma(\\cdot)$ 为 Sigmoid 函数。"
        "最终候选预测排序得分 $s(u, v, t)$ 定义为冻结基础分与门控顺序残差的条件融合："
    )
    b.eq(r"s(u, v, t) = s_0(u, v, t) + m_{uv}(t) \cdot g_{uv}(t) \cdot r_{uv}(t)", 14)
    b.p(
        "图 6 展示了参数共享残差提取架构及门控函数随覆盖比例的变化特性。当候选不存在任何严格递增路径证据（$N_+=0$）时，$m_{uv}(t)=0$ 强制令修正项归零，得分严格安全回退至 $s_0(u,v,t)$。"
    )
    b.fig("fig6_residual_gating.png", "图 6  结构对齐参数共享残差消偏与递增证据比例单调门控机制", width_cm=14.4)
    b.p(
        "在参数优化阶段，基础模型参数全量冻结，仅联合优化共享评分器参数 $\\theta$ 与门控参数 $(\\tilde{w}, c_g)$。"
        "针对训练批次中的每个正样本事件 $(u_j, v_j^+, t_j)$，在同类型合法目标集中采样负样本 $v_j^-$（严格剔除在 $t_j$ 时刻已发生交互的正目标），"
        "所有历史路径特征与结构控制向量严格基于 $t_j$ 之前的可见历史 $\\mathcal{H}_{t_j}$ 构造，采用带 $L_2$ 权重衰减正则的成对排序二元交叉熵损失优化："
    )
    b.eq(r"\mathcal{L}(\theta, \tilde{w}, c_g) = -\frac{1}{B} \sum_{j=1}^{B} \log \sigma\!\big(s(u_j, v_j^+, t_j) - s(u_j, v_j^-, t_j)\big) + \eta \|\theta\|_2^2", 15)
    b.p(
        "其中 $B$ 为训练批次大小，$\\eta$ 为正则化系数。训练中引入按验证集未见关系 MRR 的早停机制（Early Stopping）并保存最优模型参数用于测试集评估。"
    )

    b.h2("5.4 实验方案与对照验证设计")
    b.h3("5.4.1 实验数据集与严格评测协议")
    b.p(
        "主实验选取面向复杂序列动态与未见关系泛化的权威基准数据集 TGB-Seq[cite:tgbseq] 中的 GoogleLocal 二部用户-商户交互网络"
        "（该数据集几乎不含重复直接交互，能够纯粹、无遮蔽地检验模型在未见关系上的序列推理能力），"
        "同时补充选取经典的 Wikipedia 连续时间交互图作为真实重复边与未见关系共存的对照基准[cite:tgn,tgb]，"
        "并在后续泛化验证中进一步拓展至 TGB-Seq 的 YouTube 与 Flickr 等不同稀疏度网络。数据集客观属性与评测配置如表 3 所示。"
    )
    b.table(
        "表 3  实验数据集统计属性与未见关系分组评测协议",
        ["数据集名称", "图结构类型", "重复边特征", "负样本评测协议", "核心观测重点"],
        [
            ["GoogleLocal (TGB-Seq)", "二部交互时序图（三跳交替）", "重复交互比例极低（接近零重复）", "官方时间切分 + 每查询固定 100 负样本", "纯粹检验未见关系排序 MRR 与时间顺序增益"],
            ["Wikipedia (CTDG)", "二部编辑交互图（三跳交替）", "重复边与未见边并存", "标准时间切分 + 固定多负候选评测集", "检验未见/重复分组互不退化及并列时间戳处理"],
            ["Flickr / YouTube (扩展)", "有向同构 / 异构社交演化图", "多跳局部传导结构丰富", "官方 TGB-Seq 固定负候选评测协议", "验证有向 2/3 跳检索在稀疏度变化下的泛化边界"],
        ],
        [3.1, 3.0, 2.7, 3.1, 2.76]
    )
    b.p(
        "所有基线模型与消融变体均在完全一致的时间切分、固定负候选集、历史可见边界及平局排名规则下运行。"
        "依据式（1）将测试查询严格划分为 $\\mathcal{Q}_{\\mathrm{rep}}, \\mathcal{Q}_{\\mathrm{unseen}}, \\mathcal{Q}_{\\mathrm{new}}$ 三组（样本数为零的分组记为不适用）。"
        "对于每条未见关系查询 $q = (u, v^+, t) \\in \\mathcal{Q}_{\\mathrm{unseen}}$ 及其对应的负候选集合 $\\mathcal{N}_q$，"
        "核心评价指标 $\\mathrm{MRR}_{\\mathrm{unseen}}$ 与 $\\mathrm{Hits}@K$ 按乐观/悲观平均排名（Average Tie-breaking Rank $\\mathrm{rank}_q$）严格定义如下："
    )
    b.eq(r"\mathrm{MRR}_{\mathrm{unseen}} = \frac{1}{|\mathcal{Q}_{\mathrm{unseen}}|} \sum_{q \in \mathcal{Q}_{\mathrm{unseen}}} \frac{1}{\mathrm{rank}_q}, \quad "
         r"\mathrm{Hits}@K = \frac{1}{|\mathcal{Q}_{\mathrm{unseen}}|} \sum_{q \in \mathcal{Q}_{\mathrm{unseen}}} \mathbb{I}\!\big[\mathrm{rank}_q \le K\big]", 16)
    b.p(
        "其中 $K \\in \\{1, 10\\}$。此外，在固定负采样协议下补充统计总体 MRR、AP 与 AUC 指标，以确保结果与其他公开基准文献完全可比。"
    )

    b.h3("5.4.2 对比基线、三组对照消融与难分样本诊断")
    b.p(
        "横向对比基线涵盖四大技术流派的代表性方法：（1）经典连续时间图神经网络 TGN[cite:tgn]、TGAT[cite:tgat]、GraphMixer[cite:graphmixer] 与 DyGFormer[cite:dygformer]；"
        "（2）时序游走与结构强基线 TPNet[cite:tpnet]、EAGLE[cite:eagle] 及无参数时间衰减 PPR[cite:timeppr]；"
        "（3）候选感知与异质交互方法 CRAFT[cite:craft]、TAMI[cite:tami] 与 MambaTG[cite:mambatg]；"
        "（4）启发式静态/记忆基准 EdgeBank[cite:edgebank]。为避免混合建模归因模糊，表 4 系统设计了三组严格控制变量的对照消融实验及两项深度诊断分析。"
    )
    b.table(
        "表 4  三组核心对照消融与难分样本诊断实验设计方案",
        ["实验组别", "检验的核心科学问题", "控制条件与对照配置", "核心观测与判别指标"],
        [
            ["对照实验一\n（路径信息增量）", "局部短路径与结构控制先验在强基础模型之上是否提供有效增益", "冻结 CRAFT 对比“CRAFT + 无序路径评分头”；增设同参数量“CRAFT + 纯控制向量 b 评分头”隔离容量变化", "未见关系组 MRR、Hits@1/10 及路径覆盖率分层增益"],
            ["对照实验二\n（纯事件顺序增量）", "锁定拓扑路径、事件实例与整体新近度后，逐跳先后次序是否具独立贡献", "“CRAFT + 有序评分头”对比等容量“CRAFT + 无序评分头”（共享实例集 $\\mathcal{E}$、控制向量 $\\mathbf{b}$ 与掩码 $m$）", "官方未见组 MRR 差值、配对胜率及难分诊断集排序排名"],
            ["对照实验三\n（证据门控有效性）", "依据递增实例比例 $\\rho$ 自适应调节修正能否兼顾高精度与低证据稳健性", "冻结同一顺序残差模型并固定掩码 $m$，对比“验证集固定全局权重”与“单调可学习门控 $g(\\rho)$”", "按 $\\rho$ 分桶的 MRR 提升曲线、低证据桶回退安全率"],
            ["深度诊断分析\n（难分集与鲁棒性）", "在时间衰减 PPR 与基础分失效边界处顺序信号的作用及计算开销", "筛选相同可见状态下 PPR 差与 $s_0$ 差均小于验证阈值的难分负候选子集；跨 3+ 随机种子及不同回溯窗口评测", "难分集 MRR、跨种子均值±标准差、检索时延与显存峰值"],
        ],
        [2.6, 3.8, 4.4, 3.86]
    )

    b.h2("5.5 可行性分析与风险应对预案")
    b.p(
        "在理论与工程可行性方面，本课题具备扎实的前期基础与可复现条件：第一，所选基准数据集 TGB-Seq 与 Wikipedia 均已开源并提供规范的时间切分与评估接口，"
        "基础评分器 CRAFT、TPNet、TAMI 及时间衰减 PPR 均存在成熟的公开源码，便于快速搭建公平的对照试验平台；"
        "第二，局部短路径索引基于时间戳升序静态数组与二分查找构建，通过严格限定近邻采样上限 $K_1=32$、路径数 $K_p=64$ 与单跳事件数 $L=3$，"
        "单条查询的候选路径检索复杂度被限定在可控常数级别，完全满足百万级事件流数据集的训练与流式评测效率需求。"
    )
    b.p(
        "针对研究实施过程中可能面临的边界风险，制定以下三项预案："
        "（1）若在部分极度稀疏的数据集中，所有未见查询中严格递增路径证据覆盖率整体偏低，则在报告全量未见组指标的同时，"
        "严格区分“具备严格递增路径证据子群（$N_+>0$）”与“零证据子群（$N_+=0$）”开展分层剖析，科学界定方法的有效作用边界而非强行调参；"
        "（2）若可学习门控参数 $(\\tilde{w}, c_g)$ 在极短时间窗口或小样本验证集上出现轻度过拟合波动，则采用验证集网格标定的固定残差权重或分段阶跃门控作为稳健替代方案；"
        "（3）若在超高平均度图上执行三跳笛卡尔积筛选时耗时上升，则优先利用预先计算的时间衰减 PPR 得分对一跳候选中间邻居进行前向剪枝并适当下调 $(K_p, J)$ 预算，"
        "在不破坏同实例对照前提下实现精度与推理吞吐的最优权衡。"
    )

    # -------------------- Chapter 6 --------------------
    b.h1("六、拟解决的关键问题与创新点")
    b.h2("6.1 拟解决的关键问题")
    b.bullet(
        "（1）直接历史缺失与时间并列下的局部时序路径精确表征问题：",
        "如何在无直接历史边且存在并发并列交互时，检索候选相关短路径并构造锁定拓扑与整体新近度、同时隔离逐跳发生顺序的对齐表征。"
    )
    b.bullet(
        "（2）强基线之上的纯时间顺序增量归因与学习问题：",
        "如何在时间衰减 PPR 与 CRAFT 等强基线之上，通过冻结基础分、结构控制向量与参数共享差分彻底隔离容量与拓扑混杂，独立学习纯顺序增量。"
    )
    b.bullet(
        "（3）路径证据稀疏度不均条件下的自适应融合与回退问题：",
        "如何依据严格递增实例覆盖比例构造单调门控与零证据掩码，避免稀疏及无序历史引入过度修正噪声。"
    )

    b.h2("6.2 本课题的创新点")
    b.bullet(
        "（1）候选相关的时间有序路径双路对齐表示方法：",
        "设计递增判定前置的统一预算共享实例检索与共同/顺序特征解耦机制，在锁定拓扑路径与时间戳多重集的前提下精准隔离并量化逐跳事件顺序。"
    )
    b.bullet(
        "（2）结构对齐的时间顺序增量学习机制：",
        "将冻结候选感知基础评分器、时间衰减 PPR 控制向量与参数共享残差评分器解耦融合，有效提升结构及基础分相近难分候选的排序分辨力。"
    )
    b.bullet(
        "（3）路径证据可靠性驱动的条件性预测与安全回退方法：",
        "以严格递增实例覆盖比例驱动非负斜率单调门控并在零证据下自动回退，显著增强不同历史稀疏度与时间窗口下的泛化稳健性。"
    )

    # -------------------- Chapter 7 --------------------
    b.h1("七、研究计划进度")
    b.p(
        "根据硕士学位论文总体时间安排及研究任务的技术依赖关系，本课题研究工作自 2026 年 9 月启动至 2028 年 3 月完成答辩，"
        "共划分为五个阶段推进，具体阶段任务、起止时间与预期考核成果如表 5 及图 7 所示。"
    )
    b.table(
        "表 5  研究计划进度与阶段性考核成果安排表",
        ["研究阶段", "起止时间", "核心研究与工程任务", "阶段性考核成果"],
        [
            ["阶段一\n文献调研与开题", "2026年09月 – 2026年11月", "系统调研连续时间图神经网络、时间路径建模、结构接近性基线及未见关系评估基准，明确科学问题与技术方案", "形成文献综述与实验路线，完成开题报告定稿与开题答辩"],
            ["阶段二\n环境搭建与基线复现", "2026年12月 – 2027年03月", "搭建多卡实验环境；复现 CRAFT、TPNet、TAMI、Time-PPR 等核心基线；完成 GoogleLocal 与 Wikipedia 分组统计与路径覆盖分析", "完成基线复现报告与未见关系路径覆盖率基线数据台账"],
            ["阶段三\n核心算法与对照消融", "2027年04月 – 2027年08月", "实现有序/无序双路路径索引与表示、结构对齐残差评分器及递增比例单调门控；完成三组核心对照消融与难分候选诊断实验", "形成完整方法代码库及三组核心消融实验分析报告"],
            ["阶段四\n泛化扩展与论文投稿", "2027年09月 – 2027年12月", "开展跨数据集、跨时间窗口、跨随机种子鲁棒性与检索效率测试；系统凝练理论解释与实验图表，撰写并投稿学术论文", "完成 1–2 篇高水平学术论文撰写并投稿核心期刊或顶会"],
            ["阶段五\n学位论文撰写与答辩", "2028年01月 – 2028年03月", "全面整理研究生阶段理论推导与实验成果，完成硕士学位论文初稿撰写、同行评阅修改、格式审查、盲审及答辩准备", "提交硕士学位论文终稿，顺利通过硕士学位论文答辩"],
        ],
        [2.4, 3.0, 5.4, 3.86]
    )
    b.fig("fig7_gantt.png", "图 7  硕士学位论文分阶段研究计划进度甘特图（2026年09月 – 2028年03月）", width_cm=14.4)

    # -------------------- Chapter 8 --------------------
    b.h1("八、主要参考文献")


if __name__ == "__main__":
    builder = ProposalBuilder()
    populate_proposal(builder)
    builder.build_docx(OUT_DOCX)
