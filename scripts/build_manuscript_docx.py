#!/usr/bin/env python3
"""Build the editable author-review manuscript from the canonical Markdown."""

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "manuscript" / "ejcp_manuscript_author_review.docx"


def inline(paragraph, text):
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"\1 (\2)", text)
    for part in re.split(r"(\*\*.*?\*\*|\*[^*]+\*|`[^`]+`)", text):
        run = paragraph.add_run(part.strip("*`") if part.startswith(("*", "`")) else part)
        run.bold = part.startswith("**")
        run.italic = part.startswith("*") and not part.startswith("**")


def table(doc, rows, number):
    widths = {1: [1.55, 0.85, 1.35, 1.70, 1.25],
              2: [0.85, 0.7, 2.65, 1.05, 1.45],
              3: [2.65, 1.45, 1.35, 1.25]}[number]
    grid = doc.add_table(rows=0, cols=len(rows[0]))
    grid.alignment = WD_TABLE_ALIGNMENT.CENTER
    grid.autofit = False
    for col, width in zip(grid.columns, widths):
        col.width = Inches(width)
    for idx, values in enumerate(rows):
        cells = grid.add_row().cells
        for j, (cell, value, width) in enumerate(zip(cells, values, widths)):
            cell.width = Inches(width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 or number == 1 else WD_ALIGN_PARAGRAPH.CENTER
            inline(p, value)
            for run in p.runs:
                run.font.size = Pt(9.5)
                run.bold = idx == 0
            if number in (2, 3) and idx < len(rows) - 1:
                p.paragraph_format.keep_with_next = True
            props = cell._tc.get_or_add_tcPr()
            borders = OxmlElement("w:tcBorders")
            for edge in ("top", "left", "bottom", "right"):
                item = OxmlElement(f"w:{edge}")
                for key, val in {"val": "single", "sz": "4", "color": "D9D9D9"}.items():
                    item.set(qn(f"w:{key}"), val)
                borders.append(item)
            props.append(borders)
            margins = OxmlElement("w:tcMar")
            for edge in ("top", "left", "bottom", "right"):
                item = OxmlElement(f"w:{edge}")
                item.set(qn("w:w"), "85")
                item.set(qn("w:type"), "dxa")
                margins.append(item)
            props.append(margins)
            if idx == 0:
                shade = OxmlElement("w:shd")
                shade.set(qn("w:fill"), "EEEEEE")
                props.append(shade)
        rowprops = grid.rows[-1]._tr.get_or_add_trPr()
        rowprops.append(OxmlElement("w:cantSplit"))
        if idx == 0:
            rowprops.append(OxmlElement("w:tblHeader"))
    doc.add_paragraph().paragraph_format.space_after = Pt(3)


def main():
    source = (ROOT / "manuscript_draft.md").read_text()
    lines = source.splitlines()
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = Inches(0.65)
    section.left_margin = section.right_margin = Inches(0.7)
    for name in ("Normal", "Title", "Heading 1", "Heading 2", "Caption"):
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.color.rgb = RGBColor(0, 0, 0)
        fonts = style._element.get_or_add_rPr().rFonts
        fonts.set(qn("w:ascii"), "Times New Roman")
        fonts.set(qn("w:hAnsi"), "Times New Roman")
        for attr in ("asciiTheme", "hAnsiTheme"):
            fonts.attrib.pop(qn(f"w:{attr}"), None)
    for border in doc.styles.element.xpath(".//w:pBdr"):
        border.getparent().remove(border)
    normal = doc.styles["Normal"]
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)
    for name, size in (("Title", 17), ("Heading 1", 13), ("Heading 2", 11)):
        doc.styles[name].font.size = Pt(size)
        doc.styles[name].font.bold = True
    doc.styles["Caption"].font.size = Pt(10)
    doc.styles["Caption"].font.italic = False
    doc.core_properties.title = lines[0].lstrip("# ")
    doc.core_properties.author = ""
    title = doc.add_paragraph(lines[0].lstrip("# "), "Title")
    border = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "nil")
    border.append(bottom)
    title._p.get_or_add_pPr().append(border)
    doc.add_paragraph("Author: Carlos Montefusco")
    doc.add_paragraph("1. Independent Researcher in Data Science and AI for Pharmaceutical Industry; "
                      "Berlin, Germany; cmontefusco@gmail.com.")
    doc.add_paragraph("2. Member of Brazil-Africa Group for Scientific Research and Writing (GPEC), "
                      "Portuguese-Speaking African Countries (PALOPs); Federal University of Ceará (UFC), "
                      "Fortaleza, Brazil.")
    doc.add_paragraph("Corresponding author: Carlos Montefusco; cmontefusco@gmail.com")
    doc.add_paragraph("ORCID: https://orcid.org/0000-0003-4167-4653")
    doc.add_page_break()
    start = next(i for i, line in enumerate(lines) if line.startswith("## Structured abstract"))
    legend_start = next(i for i, line in enumerate(lines) if line == '## Figure legend')
    legends = [line for line in lines[legend_start + 1:] if line.startswith('**Figure ')]
    def add_figures():
        for number, (filename, width) in enumerate((("single_dose_pd_curves.png", 6.4), ("decision_tree.png", 6.7), ("window_visit_sensitivity_composite.png", 6.7)), 1):
            caption = doc.add_paragraph(style='Caption')
            # Start on a new page without a standalone break paragraph that
            # can spill onto an otherwise empty page after a full text page.
            caption.paragraph_format.page_break_before = True
            text = re.sub(r'^\*\*Figure (\d+)\.\*\*', r'**Fig. \1**', legends[number - 1])
            text = text.rstrip('.') + ('; sources: [2–4]' if number in (1, 3) else '; sources: [1–4]')
            inline(caption, text)
            caption.paragraph_format.keep_with_next = True
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            picture = p.add_run().add_picture(str(ROOT/'outputs/figures'/filename), width=Inches(width))
            picture._inline.docPr.set('descr', {1:'Single-dose cohort Lp(a) trajectories',
                2:'Source selection and analysis decision tree; exploratory olpasiran with sole-author review and no independent second reader',
                3:'Six-panel window and visit-deletion sensitivity'}[number])
    table_number = 0
    mode = "body"
    idx = start
    while idx < len(lines):
        line = lines[idx].strip()
        if not line:
            idx += 1
            continue
        if line == "## Figure legend":
            mode = "legends"
            idx += 1
            continue
        if line.startswith("## ") and mode == "legends":
            mode = "body"
        if mode == "legends":
            idx += 1
            continue
        if line.startswith("## "):
            heading = line[3:]
            if heading.startswith("Structured abstract"):
                heading = "Abstract"
            elif heading == "Primary sources":
                heading = "References"
            if heading == "Introduction":
                doc.add_page_break()
            if heading == 'Discussion':
                add_figures()
                doc.add_page_break()
            doc.add_paragraph(heading, "Heading 1")
        elif line.startswith("### "):
            doc.add_paragraph(line[4:], "Heading 2")
        elif line.startswith("| "):
            rows = []
            while idx < len(lines) and lines[idx].strip().startswith("|"):
                value = lines[idx].strip()
                if not re.fullmatch(r"[|:\-\s]+", value):
                    rows.append([v.strip() for v in value.strip("|").split("|")])
                idx += 1
            table_number += 1
            table(doc, rows, table_number)
            continue
        else:
            text = line
            while idx + 1 < len(lines) and lines[idx + 1].strip() and not lines[idx + 1].startswith(("#", "|", "**Table", "**Figure")) and not re.match(r"\d+\. ", lines[idx + 1]):
                idx += 1
                text += " " + lines[idx].strip()
            p = doc.add_paragraph(style="Caption" if text.startswith("**Table") else "Normal")
            inline(p, text)
            if text.startswith("**Table"):
                p.paragraph_format.keep_with_next = True
        idx += 1
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    footer._p.append(fld)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
