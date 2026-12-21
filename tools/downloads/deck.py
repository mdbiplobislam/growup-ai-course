"""Build a day's slide deck (PPTX) from the lesson's own text.

Slides: cover · today's goal · agenda · one slide per lesson part (its
sub-headings or key lines, plus its main table where there is one) ·
the five key points · today's Job Sheet · next day.
"""
import io
import os
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from PIL import Image

import lesson as L
from office import FONT, SITE

NAVY = RGBColor(0x0E, 0x0F, 0x22)
CARD = RGBColor(0x1C, 0x1E, 0x3B)
CARD2 = RGBColor(0x24, 0x26, 0x4A)
TEXT = RGBColor(0xF3, 0xF3, 0xFF)
MUTE = RGBColor(0xB4, 0xB4, 0xD2)
B1 = RGBColor(0x7C, 0x74, 0xFF)
B2 = RGBColor(0xB0, 0x7C, 0xFF)
B3 = RGBColor(0x3F, 0xD4, 0xC6)
W, H = Inches(13.333), Inches(7.5)
FIG_CACHE = os.environ.get('FIG_CACHE', '/tmp/figcache')

# Pictures the site shows one part early (the masterclass block sits at the
# end of the part before). In the slides they go with the part they explain.
PICTURE_PART = {
    'assets/img/day23/d23-03-s2.webp': 3,
    'assets/img/day23/d23-04-s3.webp': 4,
    'assets/img/day23/d23-06-s5.webp': 6,
    'assets/img/day23/d23-07-s6.webp': 7,
}

SKIP = ('রেফারেন্স', 'প্রম্পট লাইব্রেরি', 'আজকের ল্যাব', 'পাঁচটা কথা', 'পর্যালোচনা চেকলিস্ট',
        'আজকের Job Sheet', 'দ্রুত যাচাই', 'Phase 1 সমাপ্তি', 'হাতে-কলমে ওয়ার্কফ্লো', 'সম্পূর্ণ উদাহরণ')


def _set_font(run, size, bold=False, color=TEXT):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    for tag in ('a:cs', 'a:ea'):
        el = rpr.find(qn(tag))
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        el.set('typeface', FONT)
    return run


def _bg(slide):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = NAVY


def _box(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    s.shadow.inherit = False
    return s


def _text(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT):
    """paras: [(text, size, bold, color)] or [[(run,size,bold,color),...]]"""
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        runs = p if isinstance(p, list) else [p]
        for t, size, bold, color in runs:
            run = _set_font(para.add_run(), size, bold, color)
            run.text = t
        para.space_after = Pt(runs[0][1] * 0.45)
    return tb


def _accent(slide):
    # gradient-like top bar in three brand colours
    seg = W // 3
    for i, c in enumerate((B1, B2, B3)):
        _box(slide, seg * i, 0, seg + Emu(2), Inches(0.09), fill=c)


def _footer(slide, day, n):
    _text(slide, Inches(0.6), Inches(7.0), Inches(9), Inches(0.35),
          [('GrowUp AI · Day %s' % day, 10, False, MUTE)])
    _text(slide, Inches(11.6), Inches(7.0), Inches(1.2), Inches(0.35),
          [(L.bn(n), 10, False, MUTE)], align=PP_ALIGN.RIGHT)


def _fit(texts, base, minimum, budget):
    total = sum(len(t) for t in texts) + 30 * len(texts)
    size = base
    while size > minimum and total * (size / base) ** 2 > budget:
        size -= 1
    return size


def _clip(t, n=150):
    t = t.strip()
    if len(t) <= n:
        return t
    cut = t[:n]
    for sep in ('। ', '— ', ': ', '; ', ', '):
        i = cut.rfind(sep)
        if i > n * 0.5:
            return cut[:i + (1 if sep[0] in '।' else 0)].rstrip(' —:;,') + ('' if sep[0] == '।' else ' …')
    return cut.rsplit(' ', 1)[0] + ' …'


class Deck:
    def __init__(self, day, title, group):
        self.day = '%02d' % int(day)
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = W, H
        self.blank = self.prs.slide_layouts[6]
        self.n = 0
        self.title = title
        self.group = group

    def slide(self):
        s = self.prs.slides.add_slide(self.blank)
        _bg(s)
        _accent(s)
        self.n += 1
        if self.n > 1:
            _footer(s, self.day, self.n)
        return s

    def cover(self, goal=''):
        s = self.slide()
        _box(s, Inches(0.6), Inches(1.2), Inches(0.12), Inches(3.2), fill=B1)
        _text(s, Inches(1.0), Inches(1.15), Inches(11), Inches(0.5),
              [('%s %s · Day %s' % (self.group.get('emoji', ''), self.group.get('title', ''), self.day), 16, True, B3)])
        _text(s, Inches(1.0), Inches(1.75), Inches(11.4), Inches(2.4),
              [(self.title, 40 if len(self.title) < 40 else 32, True, TEXT)], anchor=MSO_ANCHOR.TOP)
        if goal:
            _text(s, Inches(1.0), Inches(4.5), Inches(11.2), Inches(1.4),
                  [('আজকের লক্ষ্য', 13, True, B2), (_clip(goal, 220), 16, False, MUTE)])
        _text(s, Inches(1.0), Inches(6.35), Inches(11.4), Inches(0.5),
              [('AI Based Basic Technology Training · GrowUp AI · প্রশিক্ষক: Md Biplob', 12, False, MUTE)])

    def heading(self, s, kicker, title):
        _text(s, Inches(0.6), Inches(0.42), Inches(12), Inches(0.4), [(kicker, 13, True, B3)])
        _text(s, Inches(0.6), Inches(0.8), Inches(12.1), Inches(1.0),
              [(title, 30 if len(title) < 45 else 24, True, TEXT)])

    def bullets(self, kicker, title, items, numbered=False, limit=7):
        s = self.slide()
        self.heading(s, kicker, title)
        items = [_clip(i) for i in items if i][:limit]
        two = len(items) > 7
        rows = (len(items) + 1) // 2 if two else len(items)
        col_w = Inches(5.6) if two else Inches(11.5)
        size = _fit(items, 22, 13, 1700) if not two else _fit(items, 17, 12, 1500)
        avail = Inches(4.85)
        per = int(avail / max(rows, 1))
        for i, it in enumerate(items):
            col, row = (i // rows, i % rows) if two else (0, i)
            x = Inches(0.6) + col * Inches(6.15)
            y = Inches(1.95) + row * per
            _box(s, x, y + Inches(0.06), Inches(0.42), Inches(0.42), fill=CARD2, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            _text(s, x, y + Inches(0.06), Inches(0.42), Inches(0.42),
                  [(L.bn(i + 1) if numbered else '•', 13, True, B3)], anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
            _text(s, x + Inches(0.6), y, col_w - Inches(0.1), per, [(it, size, False, TEXT)])
        return s

    def table(self, kicker, title, headers, rows):
        s = self.slide()
        self.heading(s, kicker, title)
        rows = rows[:10]
        ncol = len(headers)
        nrow = len(rows) + 1
        x, y, w = Inches(0.6), Inches(1.95), Inches(12.1)
        h = min(Inches(0.55) * nrow, Inches(4.9))
        gt = s.shapes.add_table(nrow, ncol, x, y, w, h).table
        longest = max([len(c) for r in rows for c in r] + [1])
        size = 15 if longest < 40 and nrow <= 6 else 13 if longest < 70 and nrow <= 8 else 11
        for c in range(ncol):
            cell = gt.cell(0, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = B1
            cell.text_frame.paragraphs[0].text = ''
            _set_font(cell.text_frame.paragraphs[0].add_run(), size, True, TEXT)
            cell.text_frame.paragraphs[0].runs[0].text = headers[c] or ' '
        for r, row in enumerate(rows, 1):
            for c in range(ncol):
                cell = gt.cell(r, c)
                cell.fill.solid()
                cell.fill.fore_color.rgb = CARD if r % 2 else CARD2
                cell.text_frame.word_wrap = True
                p = cell.text_frame.paragraphs[0]
                _set_font(p.add_run(), size, c == 0, TEXT if c else B3)
                p.runs[0].text = _clip(row[c] if c < len(row) else '', 120) or ' '
        return s

    def points(self, kicker, title, pairs):
        """Up to five items, each a bold line with one explaining line under it."""
        s = self.slide()
        self.heading(s, kicker, title)
        pairs = [(_clip(h, 90), _clip(d, 150)) for h, d in pairs if h][:5]
        per = int(Inches(4.85) / max(len(pairs), 1))
        hs = 22 if len(pairs) <= 3 else 19
        ds = 16 if len(pairs) <= 3 else 14
        for i, (h, d) in enumerate(pairs):
            y = Inches(1.95) + i * per
            _box(s, Inches(0.6), y + Inches(0.06), Inches(0.42), Inches(0.42), fill=CARD2, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            _text(s, Inches(0.6), y + Inches(0.06), Inches(0.42), Inches(0.42),
                  [(L.bn(i + 1), 13, True, B3)], anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.CENTER)
            paras = [(h, hs, True, TEXT)]
            if d:
                paras.append((d, ds, False, MUTE))
            _text(s, Inches(1.2), y, Inches(11.5), per, paras)
        return s

    def picture(self, kicker, title, path, caption=''):
        img = _image(path)
        if img is None:
            return None
        s = self.slide()
        self.heading(s, kicker, title)
        data, (pw, ph) = img
        box_w, box_h = Inches(12.1), Inches(4.35 if caption else 4.85)
        scale = min(box_w / pw, box_h / ph)
        w, h = int(pw * scale), int(ph * scale)
        x = int((W - w) / 2)
        s.shapes.add_picture(io.BytesIO(data), x, Inches(1.9), w, h)
        if caption:
            _text(s, Inches(0.6), Inches(1.9) + h + Inches(0.08), Inches(12.1), Inches(0.6),
                  [(_clip(caption, 190), 12, False, MUTE)], align=PP_ALIGN.CENTER)
        return s

    def closing(self, nxt):
        s = self.slide()
        self.heading(s, 'পরের ধাপ', 'আগামীকাল')
        _text(s, Inches(0.6), Inches(2.0), Inches(12), Inches(2.6),
              [(_clip(nxt, 260) if nxt else 'পরের দিনের পাঠ কোর্স সাইটে খুলুন।', 22, False, TEXT)])
        _text(s, Inches(0.6), Inches(5.2), Inches(12), Inches(1.0),
              [('পুরো পাঠ, কুইজ ও Job Sheet জমা: কোর্স সাইট', 14, True, B2), (SITE, 14, False, MUTE)])

    def save(self, path):
        self.prs.save(path)


def _image(src):
    """(bytes, (w, h)) for a lesson picture; SVG diagrams come from the
    pre-rendered PNGs in FIG_CACHE (see render_svgs.js)."""
    root = L.ROOT
    if src.endswith('.svg'):
        day_dir = os.path.basename(os.path.dirname(src))
        path = os.path.join(FIG_CACHE, day_dir, os.path.splitext(os.path.basename(src))[0] + '.png')
    else:
        path = os.path.join(root, src)
    if not os.path.exists(path):
        print('  ! picture missing:', path)
        return None
    im = Image.open(path)
    if im.mode in ('RGBA', 'LA', 'P') and not src.endswith('.svg'):
        im = im.convert('RGB')
    if im.width > 1800:
        im = im.resize((1800, int(im.height * 1800 / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    if src.endswith('.svg'):
        im.save(buf, 'PNG', optimize=True)
    else:
        im.convert('RGB').save(buf, 'JPEG', quality=82, optimize=True)
    return buf.getvalue(), im.size


def part_pairs(body):
    for items in (L.h3_items(body), L.lead_items(body)):
        items = [(h, d) for h, d in items if h and h not in ('প্রম্পট', 'প্রম্পট লাইব্রেরি')]
        if 2 <= len(items) <= 5 and all(d for _, d in items):
            return items
    return None


def part_lines(body):
    subs = [t for t in L.h3s(body) if t and t not in ('প্রম্পট', 'প্রম্পট লাইব্রেরি')]
    leads = L.bold_leads(body)
    if 3 <= len(subs) <= 7:
        return subs
    if len(leads) >= 2:
        return leads
    if len(subs) >= 2:
        return subs
    items = L.list_items(body)
    if len(items) >= 2:
        return items
    return L.first_sentences(body, 3)


def build(day, out_path):
    d = L.load(day)
    c = d['content']
    deck = Deck(day, d['title'], d.get('group', {}))
    deck.cover(L.field(c, 'আজকের লক্ষ্য'))
    pics = {}
    for i, lst in L.images(day).items():
        for src, alt in lst:
            pics.setdefault(PICTURE_PART.get(src, i), []).append((src, alt))
    allsecs = list(enumerate(L.sections(c)))
    parts = [(i, t, b) for i, (t, b) in allsecs if t and not any(k in t for k in SKIP)]
    deck.bullets('আজকের পথ', 'আজ আমরা যা শিখব', [L.strip_num(L.plain(t)) for _, t, _ in parts], numbered=True, limit=14)
    shown = set()
    n = 0
    for i, t, body in [(i, t, b) for i, (t, b) in allsecs if t]:
        name = L.strip_num(L.plain(t))
        skipped = any(k in t for k in SKIP)
        if not skipped:
            n += 1
            kicker = 'অংশ %s' % L.bn(n)
            pairs = None if 'শুরুর কথা' in t else part_pairs(body)
            if pairs:
                deck.points(kicker, name, pairs)
            else:
                lines = part_lines(body)
                if 'শুরুর কথা' in t:
                    lines = L.bold_leads(body)[:4]
                    if len(lines) < 2:
                        lines = L.first_sentences(body, 3) + lines
                deck.bullets(kicker, name, lines)
        else:
            kicker = 'ছবিতে'
        for src, alt in pics.get(i, []) + (pics.get(0, []) if i == 1 else []):
            if src in shown:
                continue
            shown.add(src)
            deck.picture(kicker + ' · ছবি' if not skipped else kicker, name, src, alt)
        if not skipped:
            tbs = [tb for tb in L.tables(body) if 2 <= len(tb[0]) <= 5 and 2 <= len(tb[1]) <= 10
                   and any(h.strip() for h in tb[0])]
            if tbs:
                hd, rows = tbs[0]
                deck.table(kicker + ' · ছক', name, hd, rows)
    pts, nxt = L.five_points(c)
    if pts:
        deck.bullets('মনে রাখুন', 'আজকের পাঁচটা কথা', pts, numbered=True)
    js = L.job_sheet(c)
    if js and js['steps']:
        deck.bullets('আজকের কাজ', js['title'], [s[0] for s in js['steps']], numbered=True, limit=10)
    deck.closing(nxt)
    deck.save(out_path)
    return deck.n
