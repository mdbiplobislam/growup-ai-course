"""Small helpers for making the course's PPTX, DOCX and XLSX files.

Colours follow the site's "Aurora" design (assets/theme.css):
brand1 #7C74FF, brand2 #B07CFF, brand3 #3FD4C6 on navy #14152B.
Text uses Hind Siliguri, the site's font (Google Docs/Sheets/Slides have it;
other apps fall back to their own Bangla font).
"""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

FONT = 'Hind Siliguri'
NAVY = '14152B'
NAVY2 = '1C1E3B'
INK = '17172E'
MUTED = '50507A'
B1 = '5248E0'   # light-theme brand1 (readable on white)
B1D = '7C74FF'  # dark-theme brand1
B2 = 'B07CFF'
B3 = '3FD4C6'
B3D = '0B8F84'
SOFT = 'F2F1FB'
LINE = 'D9D6F5'
SITE = 'https://mdbiplobislam.github.io/growup-ai-course/'
COURSE = 'AI Based Basic Technology Training · GrowUp AI'


# ---------------------------------------------------------------- DOCX
def _font_run(run, size=None, bold=None, color=None):
    run.font.name = FONT
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), FONT)
    if size:
        run.font.size = Pt(size)
        szcs = OxmlElement('w:szCs')
        szcs.set(qn('w:val'), str(int(size * 2)))
        rpr.append(szcs)
    if bold is not None:
        run.font.bold = bold
        if bold:
            rpr.append(OxmlElement('w:bCs'))
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return run


def new_doc(title, kicker='', subtitle=''):
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    sec.left_margin = sec.right_margin = Cm(2.0)
    sec.top_margin, sec.bottom_margin = Cm(1.8), Cm(1.8)
    st = doc.styles['Normal']
    st.font.name = FONT
    st.font.size = Pt(11)
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), FONT)
    st.paragraph_format.space_after = Pt(4)
    st.paragraph_format.line_spacing = 1.25
    # footer
    fp = sec.footer.paragraphs[0]
    _font_run(fp.add_run(COURSE + ' · ' + SITE), 8, color=MUTED)
    if kicker:
        p = doc.add_paragraph()
        _font_run(p.add_run(kicker), 9, True, B1)
        p.paragraph_format.space_after = Pt(0)
    p = doc.add_paragraph()
    _font_run(p.add_run(title), 20, True, INK)
    p.paragraph_format.space_after = Pt(2)
    if subtitle:
        p = doc.add_paragraph()
        _font_run(p.add_run(subtitle), 10.5, False, MUTED)
    bar(doc)
    return doc


def bar(doc, color=B1):
    p = doc.add_paragraph()
    ppr = p._p.get_or_add_pPr()
    bdr = OxmlElement('w:pBdr')
    b = OxmlElement('w:bottom')
    b.set(qn('w:val'), 'single')
    b.set(qn('w:sz'), '12')
    b.set(qn('w:color'), color)
    bdr.append(b)
    ppr.append(bdr)
    p.paragraph_format.space_after = Pt(8)


def h(doc, text, size=13.5, color=B1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    _font_run(p.add_run(text), size, True, color)
    return p


def para(doc, text, size=11, bold=False, color=INK, italic=False):
    p = doc.add_paragraph()
    r = _font_run(p.add_run(text), size, bold, color)
    r.italic = italic
    return p


def note(doc, text):
    return para(doc, text, 9.5, False, MUTED)


def bullets(doc, items, mark='•', size=11):
    for it in items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.6)
        p.paragraph_format.first_line_indent = Cm(-0.5)
        p.paragraph_format.space_after = Pt(2)
        _font_run(p.add_run(mark + '  '), size, True, B1)
        _font_run(p.add_run(it), size, False, INK)


def _shade(cell, hexcolor):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:color'), 'auto')
    sh.set(qn('w:fill'), hexcolor)
    tcpr.append(sh)


def _cell_text(cell, text, size=10, bold=False, color=INK):
    cell.text = ''
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    _font_run(p.add_run(text), size, bold, color)


def table(doc, headers, rows, widths=None, blank_rows=0, size=10):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, hd in enumerate(headers):
        c = t.rows[0].cells[i]
        _cell_text(c, hd, size, True, 'FFFFFF')
        _shade(c, B1)
    for r in rows:
        cells = t.add_row().cells
        for i, v in enumerate(r):
            _cell_text(cells[i], v, size)
    for _ in range(blank_rows):
        cells = t.add_row().cells
        for c in cells:
            _cell_text(c, ' ', size)
            _shade(c, 'FBFBFF')
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def answer_box(doc, lines=4, hint=''):
    t = doc.add_table(rows=1, cols=1)
    t.style = 'Table Grid'
    trpr = t.rows[0]._tr.get_or_add_trPr()
    trpr.append(OxmlElement('w:cantSplit'))
    c = t.rows[0].cells[0]
    _shade(c, 'FBFBFF')
    c.text = ''
    p = c.paragraphs[0]
    if hint:
        _font_run(p.add_run(hint), 9, False, '8A8AA8')
    for _ in range(max(lines - 1, 0)):
        c.add_paragraph()
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def fields(doc, labels):
    t = doc.add_table(rows=1, cols=len(labels))
    t.style = 'Table Grid'
    for i, lb in enumerate(labels):
        c = t.rows[0].cells[i]
        _cell_text(c, lb + ':', 9.5, True, MUTED)
        c.add_paragraph()
        _shade(c, 'FBFBFF')
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def checklist(doc, items, size=10.5):
    bullets(doc, items, '☐', size)


# ---------------------------------------------------------------- XLSX
THIN = Side(style='thin', color=LINE)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def xfont(size=11, bold=False, color=INK, italic=False):
    return Font(name=FONT, size=size, bold=bold, color=color, italic=italic)


def new_book():
    wb = Workbook()
    wb.remove(wb.active)
    return wb


def sheet(wb, name, title, intro='', headers=(), rows=(), widths=None, blank=10,
          formulas=None, example=False, lists=None, number_cols=None, notes=None):
    """A sheet with a title, a one-line how-to, a header row, rows and blank rows.
    formulas: {col_index: '=...{r}...'} filled on every data row (r = row number).
    lists: {col_index: ['A','B']} adds a dropdown to that column.
    Returns (ws, first_data_row, last_data_row)."""
    ws = wb.create_sheet(name[:31])
    ws.sheet_view.showGridLines = False
    ncol = max(len(headers), 1)
    ws['A1'] = title
    ws['A1'].font = xfont(15, True, B1)
    ws.row_dimensions[1].height = 26
    r = 2
    if intro:
        ws.cell(row=2, column=1, value=intro).font = xfont(10, False, MUTED)
        ws.cell(row=2, column=1).alignment = Alignment(wrap_text=True, vertical='top')
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=max(ncol, 4))
        ws.row_dimensions[2].height = 30 if len(intro) < 120 else 48
        r = 3
    hr = r + 1
    for i, hd in enumerate(headers, 1):
        c = ws.cell(row=hr, column=i, value=hd)
        c.font = xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=B1)
        c.alignment = Alignment(wrap_text=True, vertical='center')
        c.border = BOX
    ws.row_dimensions[hr].height = 30
    first = hr + 1
    rr = first
    for row in rows:
        for i, v in enumerate(row, 1):
            c = ws.cell(row=rr, column=i, value=v)
            c.font = xfont(10.5, False, MUTED if example else INK, italic=example)
            c.alignment = Alignment(wrap_text=True, vertical='top')
            c.border = BOX
        rr += 1
    for _ in range(blank):
        for i in range(1, ncol + 1):
            c = ws.cell(row=rr, column=i)
            c.fill = PatternFill('solid', fgColor='FBFBFF')
            c.border = BOX
            c.font = xfont(10.5)
            c.alignment = Alignment(wrap_text=True, vertical='top')
        rr += 1
    last = rr - 1
    if formulas:
        for col, f in formulas.items():
            for row_i in range(first, last + 1):
                c = ws.cell(row=row_i, column=col, value=f.format(r=row_i))
                c.fill = PatternFill('solid', fgColor='EEF9F7')
                c.font = xfont(10.5, True, B3D)
                c.border = BOX
    if number_cols:
        for col, fmt in number_cols.items():
            for row_i in range(first, last + 1):
                ws.cell(row=row_i, column=col).number_format = fmt
    if lists:
        for col, opts in lists.items():
            dv = DataValidation(type='list', formula1='"' + ','.join(opts) + '"', allow_blank=True)
            ws.add_data_validation(dv)
            L = get_column_letter(col)
            dv.add('%s%d:%s%d' % (L, first, L, last))
    widths = widths or [22] * ncol
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(row=first, column=1)
    if notes:
        nr = last + 2
        for n in notes:
            ws.cell(row=nr, column=1, value=n).font = xfont(10, False, MUTED)
            nr += 1
    return ws, first, last


def label_value(ws, start_row, pairs, label_w=None):
    """Two-column 'label | value' block (value cells may hold formulas)."""
    r = start_row
    for lab, val, *fmt in pairs:
        a = ws.cell(row=r, column=1, value=lab)
        a.font = xfont(11, True, INK)
        a.fill = PatternFill('solid', fgColor=SOFT)
        a.border = BOX
        b = ws.cell(row=r, column=2, value=val)
        b.border = BOX
        if isinstance(val, str) and val.startswith('='):
            b.font = xfont(11, True, B3D)
            b.fill = PatternFill('solid', fgColor='EEF9F7')
        else:
            b.font = xfont(11)
            b.fill = PatternFill('solid', fgColor='FBFBFF')
        if fmt:
            b.number_format = fmt[0]
        r += 1
    return r


def readme(wb, title, lines):
    ws = wb.create_sheet('কীভাবে ব্যবহার', 0)
    ws.sheet_view.showGridLines = False
    ws.column_dimensions['A'].width = 100
    ws['A1'] = title
    ws['A1'].font = xfont(16, True, B1)
    ws.row_dimensions[1].height = 28
    r = 3
    for ln in lines:
        c = ws.cell(row=r, column=1, value=ln)
        c.font = xfont(11, ln.startswith('•') is False and ln.endswith(':'), INK)
        c.alignment = Alignment(wrap_text=True, vertical='top')
        r += 1
    ws.cell(row=r + 1, column=1, value=COURSE).font = xfont(9, False, MUTED)
    return ws
