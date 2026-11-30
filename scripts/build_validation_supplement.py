#!/usr/bin/env python3
"""Build a separate editable synthetic-validation supplement from generated text."""
from pathlib import Path
import re
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from build_supplementary_docx import make_table

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/validation/simulation'


def main():
    source=OUT/'synthetic_validation_report.md'
    lines=source.read_text().splitlines()
    audit=ROOT/'outputs/validation/simulation/posthoc_reference_audit.json'
    if not audit.exists():
        raise RuntimeError('Run audit_simulation_reference.py before building the validation supplement')
    import json
    results=json.loads(audit.read_text())
    addition=[
        '## Additional numerical reference check',
        'This post-hoc check used midpoint integration with 10,000 subdivisions per continuous '
        'segment and iterative bisection, rather than the analytic reference formulas. '
        'Curve definitions and sampling code remained shared, so this was not a fully independent implementation.',
        f"All {results['analytic_integrals_checked']} reference averages agreed within 1e-6 percentage points; "
        f"all {results['analytic_roots_checked']} evaluated roots agreed within 1e-9 days. "
        f"All {results['stored_csv_rows_verified']} stored CSV records matched regenerated values. "
        'Repeated in-memory builds were identical.',
        f"Across {results['supported_exact_rounded_pairs']} supported exact/rounded pairs, the maximum "
        f"rounding-only average change was {results['maximum_rounding_only_average_change_pp']:.4f} "
        'percentage points. This concerns the same sampled trajectory; it does not bound sparse-sampling error.',
        'Run python scripts/audit_simulation_reference.py after the simulation runner. '
        'The numerical audit uses only the Python standard library and existing project modules.',
    ]
    position=next(i for i,line in enumerate(lines) if line.startswith('## Figure V1'))
    lines[position:position]=addition
    doc=Document()
    section=doc.sections[0]
    section.page_width,section.page_height=Inches(8.5),Inches(11)
    section.left_margin=section.right_margin=Inches(.8)
    section.top_margin=section.bottom_margin=Inches(.7)
    for name,size in (('Normal',11),('Title',16),('Heading 1',13)):
        style=doc.styles[name]
        style.font.name='Times New Roman'
        style.font.size=Pt(size)
        style.font.color.rgb=RGBColor(0,0,0)
        fonts=style._element.get_or_add_rPr().rFonts
        fonts.set(qn('w:ascii'),'Times New Roman')
        fonts.set(qn('w:hAnsi'),'Times New Roman')
        for key in ('asciiTheme','hAnsiTheme'):
            fonts.attrib.pop(qn('w:'+key),None)
    for border in doc.styles.element.xpath('.//w:pBdr'):
        border.getparent().remove(border)
    doc.styles['Normal'].paragraph_format.space_after=Pt(7)
    doc.styles['Normal'].paragraph_format.line_spacing=1.1
    doc.core_properties.author='Carlos Victor Montefusco-Pereira'
    doc.core_properties.title='Controlled workflow validation'
    index=0
    while index<len(lines):
        line=lines[index].strip()
        if line.startswith('# '):doc.add_paragraph(line[2:],'Title')
        elif line.startswith('## '):
            p=doc.add_paragraph(line[3:],'Heading 1')
            if 'Figure V1' in line:p.paragraph_format.page_break_before=True
        elif line.startswith('|'):
            rows=[]
            while index<len(lines) and lines[index].startswith('|'):
                cells=[c.strip() for c in lines[index].strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?',c) for c in cells):rows.append(cells)
                index+=1
            make_table(doc,rows,9)
            continue
        elif line.startswith('!['):
            p=doc.add_paragraph()
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            shape=p.add_run().add_picture(str(OUT/'synthetic_validation.png'),width=Inches(6.8))
            shape._inline.docPr.set('descr','Synthetic sampling and reporting precision diagnostics, not clinical data')
        elif line:doc.add_paragraph(line)
        index+=1
    target=OUT/'frontiers_supplementary_validation.docx'
    doc.save(target)
    reopened=Document(target)
    assert len(reopened.tables)==1 and len(reopened.inline_shapes)==1
    assert len(reopened.tables[0].rows)==9
    print(target)


if __name__=='__main__':main()
