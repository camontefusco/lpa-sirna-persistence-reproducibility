#!/usr/bin/env python3
"""Create an editable supplementary Word draft from checked Markdown tables."""
import argparse
import re
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'outputs/manuscript/ejcp_supplementary_draft.md'
OUT = ROOT/'outputs/manuscript/ejcp_supplementary_author_review.docx'


def add_text(p, text):
    p.add_run(text.replace('`', ''))


def make_table(doc, rows, number):
    widths = {1: [1.15,1.0,2.4,2.35], 2: [2.55,1.0,1.85,1.5],
              3: [.65,.8,2.95,1.2,1.3], 4: [2.1,.85,1.1,1.3,1.55],
              5: [2.25,1.1,1.2,1.1,1.25], 6: [1.75,.9,1.0,.95,.65,1.65],
              7: [.8,2.8,1.6,1.7], 8: [1.2,1.9,1.9,1.9],
              9: [2.3,1.1,1.2,1.15,1.15],
              10: [1.6,1.5,3.8], 11: [2.4,2.7,1.8]}[number]
    grid = doc.add_table(rows=0, cols=len(widths))
    grid.alignment = WD_TABLE_ALIGNMENT.CENTER
    grid.autofit = False
    for column, width in zip(grid.columns,widths): column.width = Inches(width)
    for i, values in enumerate(rows):
        row = grid.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        if i == 0: row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        for j,(cell, value, width) in enumerate(zip(row.cells,values,widths)):
            cell.width = Inches(width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2 if number == 6 else 4)
            p.paragraph_format.space_after = Pt(2 if number == 6 else 4)
            p.paragraph_format.line_spacing = 1
            p.paragraph_format.keep_with_next = i == 0
            p.alignment = (WD_ALIGN_PARAGRAPH.CENTER if number > 1 and j > 0
                           else WD_ALIGN_PARAGRAPH.LEFT)
            run = p.add_run(value)
            run.font.size = Pt(10)
            run.bold = i == 0
            props = cell._tc.get_or_add_tcPr()
            borders = OxmlElement('w:tcBorders')
            for edge in ('top','bottom','left','right'):
                element = OxmlElement('w:'+edge)
                for key,val in {'val':'single','sz':'4','color':'D9D9D9'}.items():
                    element.set(qn('w:'+key),val)
                borders.append(element)
            props.append(borders)
            if i == 0:
                shade = OxmlElement('w:shd')
                shade.set(qn('w:fill'),'EEEEEE')
                props.append(shade)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def build(source=SOURCE, out=OUT, author='Carlos Montefusco'):
    source, out = Path(source), Path(out)
    lines = source.read_text(encoding='utf-8').splitlines()
    doc = Document()
    section = doc.sections[0]
    section.page_width,section.page_height = Inches(8.5),Inches(11)
    section.left_margin = section.right_margin = Inches(.8)
    section.top_margin = section.bottom_margin = Inches(.7)
    for name,size in (('Normal',11),('Title',17),('Heading 1',13)):
        style = doc.styles[name]
        style.font.name = 'Times New Roman'
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0,0,0)
        fonts = style._element.get_or_add_rPr().rFonts
        fonts.set(qn('w:ascii'),'Times New Roman')
        fonts.set(qn('w:hAnsi'),'Times New Roman')
        for key in ('asciiTheme','hAnsiTheme'):
            fonts.attrib.pop(qn('w:'+key),None)
    for border in doc.styles.element.xpath('.//w:pBdr'):
        border.getparent().remove(border)
    doc.styles['Normal'].paragraph_format.space_after = Pt(7)
    doc.styles['Normal'].paragraph_format.line_spacing = 1.1
    doc.core_properties.title = lines[0].lstrip('# ')
    doc.core_properties.author = author
    index, count = 0,0
    while index < len(lines):
        line = lines[index].strip()
        if not line:
            index += 1
            continue
        if line.startswith('# '): doc.add_paragraph(line[2:],'Title')
        elif line.startswith('## '):
            p = doc.add_paragraph(line[3:],'Heading 1')
            if line.startswith(('## Table S', '## Supplementary Figure', '## Reproduction')):
                p.paragraph_format.page_break_before = True
        elif line.startswith('!['):
            match = re.fullmatch(r'!\[(.*?)\]\((.*?)\)', line)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            picture = p.add_run().add_picture(str(source.parent/match[2]), width=Inches(6.8))
            picture._inline.docPr.set('descr', match[1])
        elif line.startswith('|'):
            rows=[]
            while index < len(lines) and lines[index].startswith('|'):
                cells=[c.strip() for c in lines[index].strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',c) for c in cells): rows.append(cells)
                index += 1
            count += 1
            make_table(doc,rows,count)
            continue
        else:
            p = doc.add_paragraph()
            add_text(p,line)
            if index+2 < len(lines) and lines[index+2].startswith('!['):
                p.paragraph_format.keep_with_next = True
        index += 1
    expected_tables = 11 if '## Additional source audit' in source.read_text() else 9
    assert count == expected_tables
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'), 'PAGE')
    footer._p.append(field)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out)
    # Native Word cell content must exactly match the canonical Markdown.
    reopened=Document(out)
    blocks=re.findall(r'(?m)^\|.*(?:\n\|.*)+',source.read_text(encoding='utf-8'))
    assert len(reopened.tables) == len(blocks) == expected_tables
    for block,grid in zip(blocks,reopened.tables):
        rows=[[v.strip() for v in line.strip('|').split('|')] for line in block.splitlines()]
        rows=[r for r in rows if not all(re.fullmatch(r':?-+:?',v) for v in r)]
        assert rows == [[c.text for c in r.cells] for r in grid.rows]
    assert len(reopened.inline_shapes) == 3
    print(f'Wrote {out}; {expected_tables} native tables match Markdown cell for cell; three figures')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=SOURCE)
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('--author', default='Carlos Montefusco')
    args = parser.parse_args()
    build(args.source, args.out, args.author)


if __name__ == '__main__': main()
