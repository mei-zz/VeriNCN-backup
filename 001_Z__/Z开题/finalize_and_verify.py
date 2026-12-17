# -*- coding: utf-8 -*-
"""Format TOC styles, update Word fields, and verify pure Word formatting and page count."""

import os
import zipfile
import xml.etree.ElementTree as ET
import win32com.client

DOCX_PATH = r"E:\Z\Z开题\基于时序路径信息的未见关系链路预测方法研究_修订定稿.docx"
REPORT_PATH = r"E:\Z\Z开题\verify_report.txt"


def update_word_and_collect_stats():
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(os.path.abspath(DOCX_PATH))

        # Format native Word TOC styles (TOC 1 & TOC 2) cleanly
        for style_name, bold, indent_pt, after_pt in [
            ("TOC 1", True, 0, 3),
            ("TOC 2", False, 24, 1.5),
        ]:
            try:
                st = doc.Styles(style_name)
                st.Font.NameFarEast = "宋体"
                st.Font.NameAscii = "Times New Roman"
                st.Font.NameOther = "Times New Roman"
                st.Font.Size = 12
                st.Font.Bold = -1 if bold else 0
                st.ParagraphFormat.LeftIndent = indent_pt
                st.ParagraphFormat.LineSpacingRule = 1  # wdLineSpace1pt5
                st.ParagraphFormat.SpaceBefore = 0
                st.ParagraphFormat.SpaceAfter = after_pt
            except Exception:
                pass

        doc.Repaginate()
        if doc.TablesOfContents.Count >= 1:
            doc.TablesOfContents(1).Update()
        doc.Fields.Update()
        doc.Repaginate()

        pages = doc.ComputeStatistics(2)  # wdStatisticPages
        words = doc.ComputeStatistics(0)  # wdStatisticWords
        chars = doc.ComputeStatistics(3)  # wdStatisticCharacters

        # Check TOC page boundaries and Chapter 1 start page using Word Information(3) = wdActiveEndPageNumber
        toc_start_pg, toc_end_pg, toc_text = None, None, ""
        if doc.TablesOfContents.Count >= 1:
            rng_toc = doc.TablesOfContents(1).Range
            toc_text = rng_toc.Text.strip()
            rng_s = rng_toc.Duplicate
            rng_s.Collapse(1)  # wdCollapseStart
            toc_start_pg = rng_s.Information(3)
            rng_e = rng_toc.Duplicate
            rng_e.Collapse(0)  # wdCollapseEnd
            toc_end_pg = rng_e.Information(3)

        # Find H1 start pages via Word COM Paragraphs
        h1_pages = []
        for p in doc.Paragraphs:
            txt = p.Range.Text.strip()
            if txt.startswith(("一、", "二、", "三、", "四、", "五、", "六、", "七、", "八、")) and len(txt) < 30:
                pg = p.Range.Information(3)
                h1_pages.append((pg, txt))

        doc.Save()
        doc.Close(False)
        return pages, words, chars, toc_start_pg, toc_end_pg, toc_text, h1_pages
    finally:
        word.Quit()


def verify_xml():
    with zipfile.ZipFile(DOCX_PATH, "r") as z:
        xml = z.read("word/document.xml").decode("utf-8")
        media = [n for n in z.namelist() if n.startswith("word/media/")]
    omath = xml.count("<m:oMath>")
    omathpara = xml.count("<m:oMathPara>")
    dollar = xml.count("$")

    root = ET.fromstring(xml)
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    tbls = root.findall(f".//{W}tbl")
    eq_tables = 0
    data_tables = 0
    for t in tbls:
        rows = t.findall(f"{W}tr")
        if len(rows) == 1 and len(rows[0].findall(f"{W}tc")) == 3:
            eq_tables += 1
        elif len(rows) > 1 and len(rows) != 11:
            data_tables += 1

    return len(media), omath, omathpara, dollar, eq_tables, data_tables


if __name__ == "__main__":
    pages, words, chars, toc_s, toc_e, toc_txt, h1_pages = update_word_and_collect_stats()
    n_media, omath, omathpara, dollar, eq_tables, data_tables = verify_xml()

    lines = [
        f"WORD_STATS: pages={pages}, words={words}, chars={chars}",
        f"TOC_PAGES: start={toc_s}, end={toc_e}",
        f"XML_CHECK: media={n_media}, oMath={omath}, oMathPara={omathpara}, literal_dollar={dollar}, eq_tables={eq_tables}, data_tables={data_tables}",
        "H1_LOCATIONS:"
    ]
    for pg, title in h1_pages:
        lines.append(f"  Page {pg:02d}: {title}")
    lines.append("TOC_CONTENT:")
    for line in toc_txt.splitlines():
        if line.strip():
            lines.append(f"  {line.strip()}")

    with open(REPORT_PATH, "w", encoding="utf-8") as fo:
        fo.write("\n".join(lines))

    print(f"WORD_PAGES={pages}, TOC=({toc_s}->{toc_e}), OMath={omath}, EqTables={eq_tables}, DataTables={data_tables}, Media={n_media}, Dollar={dollar}")
