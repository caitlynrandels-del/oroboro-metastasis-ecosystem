# Block model -> DOCX (python-docx) -> PDF (LibreOffice), plus full-text Markdown and plain text.
import os, re, subprocess, shutil
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
B = []                     # blocks
REFS = {}; ORDER = []
def ref(key, text): REFS[key] = text
def C(*keys):
    for k in keys:
        assert k in REFS, k
        if k not in ORDER: ORDER.append(k)
    ns = sorted(ORDER.index(k) + 1 for k in keys); out = []; i = 0
    while i < len(ns):
        j = i
        while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1: j += 1
        out.append(f'{ns[i]}–{ns[j]}' if j - i >= 2 else ','.join(str(v) for v in ns[i:j + 1])); i = j + 1
    return '[' + ','.join(out) + ']'
FIGN = [0]; TABN = [0]
def h1(t): B.append(('h1', t))
def h2(t): B.append(('h2', t))
def p(t): B.append(('p', t))
def bl(items): B.append(('bl', items))
def fig(path, cap):
    FIGN[0] += 1; B.append(('fig', path, f'Figure {FIGN[0]}. {cap}')); return FIGN[0]
def tab(cap, head, rows, widths=None):
    TABN[0] += 1; B.append(('tab', f'Table {TABN[0]}. {cap}', head, rows, widths)); return TABN[0]
def strip_md(s): return s.replace('**', '').replace('*', '')
def add_runs(par, text, size=None, italic=False):
    for k, seg in enumerate(re.split(r'(\*\*[^*]+\*\*)', text)):
        if not seg: continue
        bold = seg.startswith('**') and seg.endswith('**'); seg = seg.strip('*') if bold else seg
        r = par.add_run(seg); r.bold = bold; r.italic = italic
        if size: r.font.size = Pt(size)
def render_docx(path, title, author, meta):
    d = Document(); st = d.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    for s in d.sections: s.left_margin = s.right_margin = Inches(1); s.top_margin = s.bottom_margin = Inches(0.9)
    for hs, sz in [('Heading 1', 13), ('Heading 2', 11)]:
        h = d.styles[hs]; h.font.name = 'Times New Roman'; h.font.size = Pt(sz); h.font.bold = True; h.font.color.rgb = RGBColor(0, 0, 0)
        for a in ('w:eastAsia', 'w:ascii', 'w:hAnsi'): h.element.rPr.rFonts.set(qn(a), 'Times New Roman')
        h.paragraph_format.space_before = Pt(10); h.paragraph_format.space_after = Pt(3); h.paragraph_format.keep_with_next = True
    fp = d.sections[0].footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER; r = fp.add_run(); r.font.size = Pt(9)
    for tag, txt in [('begin', None), (None, 'PAGE'), ('end', None)]:
        if tag: e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), tag); r._r.append(e)
        else: e = OxmlElement('w:instrText'); e.text = txt; r._r.append(e)
    t = d.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER; rr = t.add_run(title); rr.bold = True; rr.font.size = Pt(15)
    a = d.add_paragraph(); a.alignment = WD_ALIGN_PARAGRAPH.CENTER; a.add_run(author).font.size = Pt(11)
    for m in meta:
        q = d.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER; add_runs(q, m, 9.5, italic=True)
    for b in B:
        if b[0] == 'h1': d.add_heading(b[1], level=1)
        elif b[0] == 'h2': d.add_heading(b[1], level=2)
        elif b[0] == 'p':
            q = d.add_paragraph(); q.paragraph_format.space_after = Pt(5); q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; add_runs(q, b[1])
        elif b[0] == 'bl':
            for it in b[1]:
                q = d.add_paragraph(style='List Bullet'); q.paragraph_format.space_after = Pt(2); add_runs(q, it)
        elif b[0] == 'fig':
            q = d.add_paragraph(); q.alignment = WD_ALIGN_PARAGRAPH.CENTER; q.paragraph_format.keep_with_next = True
            q.add_run().add_picture(b[1], width=Inches(6.4))
            c = d.add_paragraph(); c.paragraph_format.space_after = Pt(8); add_runs(c, b[2], 9)
        elif b[0] == 'tab':
            c = d.add_paragraph(); c.paragraph_format.keep_with_next = True; add_runs(c, b[1], 9.5)
            tb = d.add_table(rows=1 + len(b[3]), cols=len(b[2])); tb.style = 'Table Grid'; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, row in enumerate([b[2]] + b[3]):
                for j, v in enumerate(row):
                    cell = tb.cell(i, j); cell.text = ''; pp = cell.paragraphs[0]; rr = pp.add_run(strip_md(str(v))); rr.font.size = Pt(8.5); rr.bold = (i == 0)
            d.add_paragraph().paragraph_format.space_after = Pt(4)
        elif b[0] == 'refs':
            for i, k in enumerate(ORDER):
                q = d.add_paragraph(); q.paragraph_format.space_after = Pt(2); q.paragraph_format.left_indent = Inches(0.3); q.paragraph_format.first_line_indent = Inches(-0.3)
                rr = q.add_run(f'{i + 1}. {REFS[k]}'); rr.font.size = Pt(9)
    d.save(path)
def to_pdf(docx, outdir):
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', outdir, docx], check=True, capture_output=True, timeout=300)
def md_table(head, rows):
    esc = lambda v: str(v).replace('|', '\\|')
    return '| ' + ' | '.join(map(esc, head)) + ' |\n|' + '---|' * len(head) + '\n' + '\n'.join('| ' + ' | '.join(map(esc, r)) + ' |' for r in rows)
def render_md(title, author, meta, figrel):
    out = [f'# {title}', '', author, ''] + [f'*{strip_md(m)}*  ' for m in meta] + ['']
    for b in B:
        if b[0] == 'h1': out += [f'## {b[1]}', '']
        elif b[0] == 'h2': out += [f'### {b[1]}', '']
        elif b[0] == 'p': out += [b[1], '']
        elif b[0] == 'bl': out += [f'- {it}' for it in b[1]] + ['']
        elif b[0] == 'fig': out += [f'![{strip_md(b[2]).split(".")[0]}]({figrel(b[1])})', '', f'*{strip_md(b[2])}*', '']
        elif b[0] == 'tab': out += [f'**{strip_md(b[1])}**', '', md_table(b[2], b[3]), '']
        elif b[0] == 'refs': out += [f'{i + 1}. {REFS[k]}' for i, k in enumerate(ORDER)] + ['']
    return '\n'.join(out)
def render_txt(title, author, meta, width=100):
    import textwrap
    W = lambda s, ind='': textwrap.fill(strip_md(s), width, initial_indent=ind, subsequent_indent=' ' * len(ind))
    out = [title.upper(), '', author, ''] + [W(m) for m in meta] + ['']
    for b in B:
        if b[0] == 'h1': out += ['', b[1].upper(), '=' * min(width, len(b[1])), '']
        elif b[0] == 'h2': out += [b[1], '-' * min(width, len(b[1])), '']
        elif b[0] == 'p': out += [W(b[1]), '']
        elif b[0] == 'bl': out += [W(it, '  - ') for it in b[1]] + ['']
        elif b[0] == 'fig': out += [W(f'[{strip_md(b[2])}] (image file: {os.path.basename(b[1])})'), '']
        elif b[0] == 'tab':
            out += [W(b[1]), '']; rows = [b[2]] + b[3]; rows = [[strip_md(str(v)) for v in r] for r in rows]
            w = [max(len(r[j]) for r in rows) for j in range(len(rows[0]))]
            for i, r in enumerate(rows):
                out.append('  ' + ' | '.join(v.ljust(w[j]) for j, v in enumerate(r)))
                if i == 0: out.append('  ' + '-+-'.join('-' * x for x in w))
            out.append('')
        elif b[0] == 'refs': out += [W(f'{i + 1}. {REFS[k]}', '') for i, k in enumerate(ORDER)] + ['']
    return '\n'.join(out)
PERSONA = []  # wording check list kept on the project computer (not published)
def persona_scan(text):
    hits = []
    for pat in PERSONA:
        for m in re.finditer(pat, text, flags=re.I): hits.append((pat, text[max(0, m.start() - 40): m.end() + 40].replace('\n', ' ')))
    return hits
