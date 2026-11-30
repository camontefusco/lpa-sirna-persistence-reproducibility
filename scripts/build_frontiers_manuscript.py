#!/usr/bin/env python3
"""Create a separate Frontiers draft without modifying EJCP text or data.

Use the official retained template. Preserve opaque template parts byte-for-byte.
This is a private author-review artifact, never an upload or public release.
"""
import argparse
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from build_manuscript_docx import inline, table

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'outputs/manuscript/frontiers'
TEMPLATE = ROOT/'templates/frontiers_official_template.docx'
TITLE = 'How long does Lp(a) lowering last? A reproducible analysis of how observation windows and thresholds shape persistence estimates for siRNA therapies'
KEYWORDS = 'RNA therapeutics; small interfering RNA; lipoprotein(a); data curation; reproducibility; pharmacodynamics; sensitivity analysis'
LABELS = {
    1:'Koren et al., 2022',2:'Sohn et al., 2022',3:'Nissen et al., 2023',
    4:'Nissen et al., 2024',5:'Nissen et al., 2025',6:"O’Donoghue et al., 2024",
    7:'Liu et al., 2025',8:'Kronenberg et al., 2022',9:'Parikh et al., 2026',
    10:'Wu et al., 2026',11:'Hu et al., 2026',12:'Fok et al., 2026',
    13:'Koschinsky et al., 2024',14:'Sarraju et al., 2026',15:'Nissen et al., 2026'}
# First six names verified against Europe PMC on 22 November 2026;
# Parikh and Sarraju verified against Crossref. No invented author expansion.
AUTHORS = {
    1:'Koren, M. J., Moriarty, P. M., Baum, S. J., Neutel, J., Hernandez-Illas, M., Weintraub, H. S., et al.',
    2:'Sohn, W., Winkle, P., Neutel, J., Wu, Y., Jabari, F., Terrio, C., et al.',
    3:'Nissen, S. E., Linnebjerg, H., Shen, X., Wolski, K., Ma, X., Lim, S., et al.',
    4:'Nissen, S. E., Wolski, K., Watts, G. F., Koren, M. J., Fok, H., Nicholls, S. J., et al.',
    5:'Nissen, S. E., Ni, W., Shen, X., Wang, Q., Navar, A. M., Nicholls, S. J., et al.',
    6:'O’Donoghue, M. L., Rosenson, R. S., López, J. A. G., Lepor, N. E., Baum, S. J., Stout, E., et al.',
    7:'Liu, S., Wang, X., Hu, J., Zhao, C., and Qin, X.',
    8:'Kronenberg, F., Mora, S., Stroes, E. S. G., Ference, B. A., Arsenault, B. J., Berglund, L., et al.',
    9:'Parikh, N., Shafi, N., Kachhadia, M., Doshi, N., Singh, S., Baddepudi, S., et al.',
    10:'Wu, A. X., Wang, X. J., Zhao, C., Hu, J. Q., Li, J. W., Xu, Y., et al.',
    11:'Hu, J., Wang, J., Zhang, H., Jiang, Y., Deng, L., Long, E., et al.',
    12:'Fok, H., Harada-Shiba, M., Rider, D., Owada, Y., and Rambaran, C.',
    13:'Koschinsky, M. L., Bajaj, A., Boffa, M. B., Dixon, D. L., Ferdinand, K. C., Gidding, S. S., et al.',
    14:'Sarraju, A., Du, X., Zhou, L., Laffin, L. J., Wolski, K., Gu, Y., et al.',
    15:'Nissen, S. E., Navar, A. M., Krege, J. H., Ni, W., St. John, J., Nicholls, S. J., et al.'}

ABSTRACT = (
    'Pharmacodynamic persistence means how long a drug effect remains evident after a dose. '
    'For Lp(a)-lowering siRNA therapies, published estimates depend on when blood samples '
    'are taken and how the response is summarised. I analysed selected single-dose results '
    'for olpasiran, lepodisiran and zerlasiran using a reproducible workflow. '
    'Means read approximately from figures were kept separate from tabulated medians. '
    'Thirteen dose groups contributed response curves. Twelve covered days 15 to 225, '
    'the common period used to calculate time-averaged lowering. I also recorded peak '
    'and final responses and whether lowering fell below specified reference levels. '
    'Further checks varied the visits, curve shape, assumptions between measurements '
    'and reporting precision. Time-averaged reductions were approximately 86.1% and 88.0% for '
    'olpasiran 75 mg in Japanese and non-Japanese cohorts and 95.8% for olpasiran 225 mg '
    '(digitized means); 93.8% and 96.7% for lepodisiran 304 and 608 mg; and 76.7% and 80.2% '
    'for zerlasiran 300 and 600 mg (table medians). Zerlasiran crossing brackets spanned '
    '30 to 60 days. Which dose appeared to last longer depended on the threshold and '
    'follow-up period. A small difference across full follow-up could reverse under '
    'rounding alone. The workflow identifies missing recovery observations and wide '
    'sampling gaps that may matter for trial planning and pharmacodynamic modelling. '
    'It does not rank products, estimate individual response duration or establish dosing intervals.'
)


def citations(text):
    def replace(match):
        numbers = []
        for item in match[1].split(','):
            bounds = re.split('[–-]', item.strip())
            numbers.extend(range(int(bounds[0]), int(bounds[-1])+1))
        numbers=sorted(set(numbers),key=lambda n:(int(LABELS[n].rsplit(', ',1)[1]),LABELS[n].casefold()))
        return '('+'; '.join(LABELS[n] for n in numbers)+')'
    return re.sub(r'\[(\d+(?:[–,-]\d+)*)\]', replace, text)


def plain_punctuation(text):
    """Remove typographic dashes without changing minus signs or numeric values."""
    return text.replace('–','-').replace('—',', ')


def transformed():
    original = (ROOT/'manuscript_draft.md').read_text()
    text = original.split('## Introduction\n',1)[1].split('## References\n',1)[0]
    intro, rest = text.split('## Methods\n',1)
    intro = re.sub(r'^### .*\n\n', '', intro, flags=re.M)
    intro = (
        'Published response curves can inform research on RNA therapies, but their use '
        'depends on the source data and length of follow-up. This study examines how '
        'those choices affect estimates of sustained Lp(a) lowering.\n\n'+intro)
    text = '## Introduction\n\n'+intro+'## Materials and methods\n\n'+rest
    text = text.replace('Online Resource 1', 'Supplementary Material 1').replace('`ESM_1.pdf`', '`frontiers_supplementary_author_review.docx`')
    # Rejoin source line wraps, not actual paragraph boundaries or table rows.
    text = re.sub(r'(?<=\w)\n(?=[a-z])',' ',text)
    text = text.replace('The counts refer to active cohorts', 'The counts in Table 1 refer to active cohorts')
    text = text.replace('in the private reproducibility package.', 'in the public reproducibility release.')
    text = text.replace('Sohn Figure 3', 'Figure 3 of Sohn et al.')
    text = text.replace('Olpasiran Figure 3 showed', 'Figure 3 of Sohn et al. showed')
    text = text.replace('Sohn et al. Figure 3', 'Figure 3 of Sohn et al.')
    text = text.replace('not favorable effects (Table 1', 'not favorable effects (Supplementary Table S1; Table 1')
    text = text.replace('Table 3 places eligible cohorts', 'Supplementary Table S2 provides the full common-window inventory. Table 3 places eligible cohorts')
    text = text.replace("Zerlasiran's last downward-crossing brackets span", "Supplementary Table S3 provides the unrounded threshold calculations. Zerlasiran's last downward-crossing brackets span")
    text = text.replace('LPA-encoded', '*LPA*-encoded').replace('LPA-targeting', '*LPA*-targeting')
    text = text.replace('**Acknowledgments:** None.',
        '**Acknowledgments:** OpenAI Codex (OpenAI; https://openai.com/codex/) assisted '
        'with planning, coding, source checks, drafting, editing, formatting and figure '
        'preparation under author direction. This was substantive assistance, not only '
        'copy editing. The author reviewed source material and remains responsible for '
        'accuracy and final approval. Retained project-session metadata records '
        '`gpt-5.6-luna`, `gpt-6-sol` and `gpt-6.1-sol` during October–November 2026. '
        'These identifiers are reported as logged; underlying build versions and '
        'artifact-level attribution were not recovered. No independent extraction '
        'is claimed. The methods describe the use and limitations of this assistance.')
    # Separate Frontiers declarations rather than retaining an MDPI-style label block.
    text = text.replace('## Statements and Declarations\n\n','')
    headings = {'Supplementary Materials':'Supplementary material', 'Funding':'Funding',
        'Institutional Review Board Statement':'Ethics statement',
        'Data Availability Statement':'Data availability statement',
        'Declaration of generative AI':'Generative AI statement',
        'Conflicts of Interest':'Conflict of interest', 'Acknowledgments':'Acknowledgments',
        'Author contributions':'Author contributions'}
    for old,new in headings.items():
        text=text.replace('**'+old+':** ', '## '+new+'\n\n')
    text = text.replace('Carlos Victor Montefusco-Pereira conceived and directed', 'CVMP (Carlos Victor Montefusco-Pereira) conceived and directed')
    text = text.replace('publicly available in release v1.0.0 at',
                        'publicly available in release v1.0.0 (Montefusco, 2026) at')
    addition = (
        '### What the analysis added\n\n'
        'The proposed contribution was achieved as an analysis of the selected sources. '
        'First, the workflow separated missing follow-up from observed recovery: 12 of '
        '13 groups supported the full common period, while lepodisiran 4 mg remained '
        'unavailable for that calculation (Table 3; Figure 2). Second, it showed why '
        'a crossing day should accompany its observed interval: zerlasiran brackets '
        'spanned 30 to 60 days (Table 2; Figure S1). Third, it demonstrated that the '
        'apparent dose ordering was not a single property of the curve. Zerlasiran '
        '300 mg crossed later at thresholds of 40 to 55%, while 600 mg crossed later '
        'at 60 to 95% (Table S8). The small full-follow-up difference of 0.52 '
        'percentage points could also reverse under rounding alone. These results '
        'address the interpretation gap by showing where a persistence claim depends '
        'on its definition and available measurements.\n\n'
        'The code, source records and decision tree make those choices inspectable '
        'and reproducible. They do not resolve participant variability or establish '
        'that the workflow is unique in the literature. No external validation, '
        'comparison against another workflow or improvement in trial design was '
        'demonstrated. The achieved contribution is a documented, quantitative '
        'assessment of these data limitations, not a new biological explanation '
        'or a clinically validated persistence model.\n\n')
    addition += ('The separate controlled synthetic evaluation confirms specified calculation '
                 'behaviour and demonstrates sampling and precision failures (Supplementary '
                 'Material 2). It does not establish clinical utility.\n\n')
    text = text.replace('### Practical questions and uses\n',addition+'### Practical questions and uses\n')
    text = citations(text)
    # Avoid nested parentheses after numeric-to-Harvard conversion.
    text = re.sub(r'\((Supplementary Table S1; Table 1) \(([^()]*)\)\)',r'(\1; \2)',text)
    # Author-date references, using the verified first six names.
    refs=[]
    for line in original.split('## References\n',1)[1].splitlines():
        if not re.match(r'\d+\. ',line): continue
        n=int(line.split('.',1)[0])
        m=re.search(r'\((\d{4})\) (.*)',line)
        refs.append(AUTHORS[n]+' ('+m[1]+'). '+m[2])
    # Cite the dataset using the author credit retained in the frozen release.
    refs.append('Montefusco, C. (2026). Lp(a) siRNA aggregate response analysis '
        '[Data set and software]. Version 1.0.0. GitHub. '
        'https://github.com/camontefusco/lpa-sirna-persistence-reproducibility/releases/tag/v1.0.0. '
        'Commit 6fe7dee2567d495879c454452aaf27c71dbf3465. '
        'Release credited to Carlos Montefusco, the same author now publishing as '
        'Carlos Victor Montefusco-Pereira.')
    refs.sort(key=reference_key)
    # Pull editable tables to the end, retaining all original cell strings.
    tables=[]
    lines=text.splitlines(); kept=[]; i=0
    while i<len(lines):
        if lines[i].startswith('**Table '):
            block=[lines[i]]; i+=1
            while i<len(lines) and (not lines[i].strip() or lines[i].startswith('|')):
                block.append(lines[i]); i+=1
            tables.append('\n'.join(block).strip()); continue
        kept.append(lines[i]);i+=1
    text='\n'.join(kept)
    # Move figure legends to the end, adjacent to review copies of figures.
    start=text.index('## Figure legend\n')
    end=text.index('\n## ',start+3)
    legends=text[start:end].replace('## Figure legend','## Figure legends')
    text=text[:start]+text[end:]
    text += '\n\n## References\n\n'+'\n\n'.join(refs)
    text += '\n\n## Tables\n\n'+'\n\n'.join(tables)+'\n\n'+legends+'\n'
    return plain_punctuation(text)


def reference_key(entry):
    """Alphabetical first author, then chronological years for that author."""
    year=re.search(r'\((\d{4})\)',entry)
    return (entry.split(',',1)[0].casefold(),int(year[1]) if year else 0,entry.casefold())


def body_count(text):
    body=text.split('## Introduction\n',1)[1].split('## Supplementary material\n',1)[0]
    return len(' '.join(line for line in body.splitlines() if not line.startswith(('#','|','**Figure','**Table'))).split())


def write_docx(text, count):
    doc=Document(TEMPLATE)
    before_section=doc.sections[0]._sectPr.xml
    # Original instruction body slots are editable; preserve section furniture.
    for child in list(doc._element.body):
        if child.tag!=qn('w:sectPr'): doc._element.body.remove(child)
    p=doc.add_paragraph(TITLE,'Title')
    doc.add_paragraph('Carlos Victor Montefusco-Pereira¹,²*','Author List')
    doc.add_paragraph('¹ Independent Researcher in Data Science and AI for Pharmaceutical Industry, Berlin, Germany.')
    doc.add_paragraph('² Member of Brazil-Africa Group for Scientific Research and Writing (GPEC), Portuguese-Speaking African Countries (PALOPs); Federal University of Ceará (UFC), Fortaleza, Brazil. Membership affiliation, not a claim of employment.')
    doc.add_paragraph('* Correspondence: Carlos Victor Montefusco-Pereira; cmontefusco@gmail.com\nORCID: 0000-0003-4167-4653')
    doc.add_paragraph(f'Original Research | Main-text word count: {count:,} (whitespace estimate; table cells excluded)\nMain figures: 3 | Main tables: 3 | Language: British English')
    doc.add_paragraph('Keywords: '+KEYWORDS,'Author List')
    doc.add_paragraph('Abstract','Author List'); doc.add_paragraph(ABSTRACT)
    lines=text.splitlines(); i=0; table_number=0
    figure_names=['single_dose_pd_curves.png','decision_tree.png','window_visit_sensitivity_composite.png']
    while i<len(lines):
        line=lines[i].strip()
        if not line: i+=1;continue
        if line.startswith('## '):
            p=doc.add_paragraph(line[3:],'Heading 1')
            p.paragraph_format.keep_with_next=True
            if line in ('## Tables','## Figure legends'):p.paragraph_format.page_break_before=True
        elif line.startswith('### '):
            p=doc.add_paragraph(line[4:],'Heading 2');p.paragraph_format.keep_with_next=True
        elif line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                if not re.fullmatch(r'[|:\-\s]+',lines[i]): rows.append([v.strip() for v in lines[i].strip('|').split('|')])
                i+=1
            table_number+=1;table(doc,rows,table_number);continue
        else:
            p=doc.add_paragraph(style='Caption' if line.startswith(('**Table','**Figure')) else 'Normal')
            inline(p,line)
            if line.startswith(('**Table','**Figure')):p.paragraph_format.keep_with_next=True
            if line.startswith('**Figure'):
                n=int(re.search(r'Figure (\d+)',line)[1])
                if n>1:p.paragraph_format.page_break_before=True
                image_paragraph=doc.add_paragraph()
                image_paragraph.alignment=WD_ALIGN_PARAGRAPH.CENTER
                image_paragraph.paragraph_format.space_after=0
                # Portrait Figure 1 must fit with its caption; full-resolution
                # originals remain separate upload files, never resampled here.
                pic=image_paragraph.add_run().add_picture(str(ROOT/'outputs/figures'/figure_names[n-1]),width=Inches(5.1 if n==1 else 6.35))
                pic._inline.docPr.set('descr',{
                    1:'Three panels show separate single-dose olpasiran approximate means, lepodisiran medians and zerlasiran medians over reported study days.',
                    2:'Decision tree separates source availability, approximate figure reading, table transcription, threshold status and supported integration windows.',
                    3:'Six panels compare time-averaged reductions across observation windows and changes after removing one visit; ranges are not confidence intervals.'}[n])
            if 't1 + (R1 − T)/(R1 − R2) × (t2 − t1)' in line:
                eq=doc.add_paragraph();math=OxmlElement('m:oMath');r=OxmlElement('m:r');t=OxmlElement('m:t')
                t.text='t_cross = t1 + ((R1 − T)/(R1 − R2)) × (t2 − t1)';r.append(t);math.append(r);eq._p.append(math)
        i+=1
    for p in doc.paragraphs:
        p.paragraph_format.line_spacing=1
        for run in p.runs:
            if p.style.name in ('Title','Heading 1','Heading 2','Author List'):run.font.color.rgb=RGBColor(0,0,0)
    doc.core_properties.title=TITLE;doc.core_properties.author='Carlos Victor Montefusco-Pereira'
    assert before_section==doc.sections[0]._sectPr.xml
    memory=io.BytesIO();doc.save(memory)
    replacement=zipfile.ZipFile(io.BytesIO(memory.getvalue()))
    editable={'word/document.xml','word/_rels/document.xml.rels','docProps/core.xml','[Content_Types].xml'}
    output=OUT/'frontiers_manuscript_author_review.docx'
    with zipfile.ZipFile(TEMPLATE) as source,zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as target:
        for name in source.namelist():target.writestr(name,replacement.read(name) if name in editable else source.read(name))
        for name in replacement.namelist():
            if name not in source.namelist():target.writestr(name,replacement.read(name))
    with zipfile.ZipFile(TEMPLATE) as source,zipfile.ZipFile(output) as target:
        for name in source.namelist():
            if name not in editable:assert source.read(name)==target.read(name),name
    check=Document(output)
    assert len(check.tables)==3 and len(check.inline_shapes)==3
    assert len(check._element.xpath('.//m:oMath'))>=1
    return output


def supplementary():
    """Build the Frontiers supplement from text and tables, not an old DOCX."""
    source=ROOT/'outputs/manuscript/ejcp_supplementary_draft.md'
    text=source.read_text()
    old_title=(ROOT/'manuscript_draft.md').read_text().splitlines()[0].lstrip('# ')
    changes={'Carlos Montefusco':'Carlos Victor Montefusco-Pereira',
             '[Nissen 2023]':'(Nissen et al., 2023)',
             'Reduction is the negative of percentage change from baseline.':
             'Pharmacodynamic persistence here means how long Lp(a) lowering remains evident after a single dose in a published cohort mean or median. It is not drug residence in the body, treatment adherence or an individual response duration. Threshold status, crossing brackets and time-averaged reduction describe different aspects of that effect; a time-averaged percentage is not a duration in days. Reduction is the negative of percentage change from baseline.',
             'Berlin, Germany.':'Berlin, Germany.',
             'Fortaleza, Brazil.':'Fortaleza, Brazil.',
             'No download URL or permanent archive identifier has been assigned.':
             'Numerical inputs, derived results and numerical scripts are publicly available in release v1.0.0: https://github.com/camontefusco/lpa-sirna-persistence-reproducibility/releases/tag/v1.0.0. This supplementary document is not part of that computational release.',
             'Online Resource 1 Supplementary methods and results':'Supplementary Material 1 Methods and results',
             old_title:TITLE,'European Journal of Clinical Pharmacology':'Frontiers in Bioinformatics'}
    for old,new in changes.items():text=text.replace(old,new)
    references=transformed().split('## References\n',1)[1].split('## Tables\n',1)[0]
    source_refs=[p.strip() for p in references.split('\n\n') if any(doi in p for doi in
        ('10.1038/s41591-021-01634-w','10.1016/j.clinthera.2022.07.008',
         '10.1001/jama.2023.21835','10.1001/jama.2024.4504'))]
    audit=(ROOT/'step2_source_audit_2026-11-30.md').read_text()
    audit=audit.split('## Original-source transcription check\n',1)[1].split('## Reproduction and retained files\n',1)[0]
    text+='\n\n## Additional source audit\n\n'+audit
    text=text.replace('A nonblinded AI visual recheck of the supplied original figure differed',
                      'An earlier nonblinded AI visual recheck, recorded on 23 October 2026, differed')
    text=text.replace('Coordinates and provenance are in olpasiran_ai_visual_recheck_2026-10-23.md.',
                      'Coordinates and provenance are in olpasiran_ai_visual_recheck_2026-10-23.md. '
                      'The additional source audit below reports a separate later extraction method; '
                      'its results must not be combined with these earlier visual-check values.')
    text+='\n\n## Source references\n\n'+'\n\n'.join(source_refs)+'\n'
    text=plain_punctuation(text)
    # The Frontiers text is one directory deeper than the intermediate draft.
    text=text.replace('(../figures/', '(../../figures/')
    target_md=OUT/'frontiers_supplementary_draft.md'
    target_md.write_text(text)
    target_docx=OUT/'frontiers_supplementary_author_review.docx'
    from build_supplementary_docx import build
    build(target_md, target_docx, 'Carlos Victor Montefusco-Pereira')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
    text=transformed();count=body_count(text)
    assert count<12000 and len(ABSTRACT.split())<350
    complete='# '+TITLE+'\n\n## Abstract\n\n'+ABSTRACT+'\n\n**Keywords:** '+KEYWORDS+'\n\n'+text
    path=OUT/'frontiers_manuscript_draft.md'
    if args.check:
        assert path.read_text()==complete,'Frontiers draft is stale'
        assert not re.search(r'\[\d+(?:[–,-]\d+)*\]',complete)
        source=(ROOT/'manuscript_draft.md').read_text()
        assert re.findall(r'^\|.*$',plain_punctuation(source),re.M)==re.findall(r'^\|.*$',complete,re.M),'Table cells changed beyond punctuation'
        assert re.search(r'## Introduction\n(.*?)## Materials and methods',complete,re.S)
        assert '### ' not in complete.split('## Introduction\n')[1].split('## Materials and methods')[0]
        print(f'PASS: {count} main-text words; {len(ABSTRACT.split())} abstract words; source tables unchanged; author-date citations')
        return
    OUT.mkdir(parents=True,exist_ok=True);path.write_text(complete)
    docx=write_docx(text,count)
    supplementary()
    print(docx);print(f'Main-text word estimate: {count}; abstract: {len(ABSTRACT.split())}')


if __name__=='__main__':main()
