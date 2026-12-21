"""Read a day's lesson markdown (data/days/NN.json) into simple parts.

Used by build.py to make each day's slide deck and Job Sheet workbook
from the lesson's own words, so the downloads always match the lesson.
"""
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BN = '০১২৩৪৫৬৭৮৯'


def bn(n):
    return ''.join(BN[int(c)] if c.isdigit() else c for c in str(n))


def load(day):
    k = '%02d' % int(day)
    with open(os.path.join(ROOT, 'data', 'days', k + '.json'), encoding='utf-8') as f:
        d = json.load(f)
    return d


def plain(s):
    """Markdown/HTML inline -> plain text."""
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', s)
    s = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', s)
    s = s.replace('**', '').replace('__', '')
    s = re.sub(r'(?<![\w*])\*([^*\n]+)\*(?!\*)', r'\1', s)
    s = s.replace('`', '')
    s = s.replace('&amp;', '&').replace('&#x27;', "'").replace('&quot;', '"')
    return re.sub(r'\s+', ' ', s).strip()


NUM = re.compile(r'^\s*([০-৯0-9]{1,2})[.।)]\s*')
SUBNUM = re.compile(r'^\s*[০-৯0-9]{1,2}\.[০-৯0-9]{1,2}\s*')


def strip_num(t):
    return NUM.sub('', SUBNUM.sub('', t)).strip()


def sections(content):
    """[(h2 title, body)] in order. Text before the first h2 is ('', body)."""
    out = []
    cur_t, cur = '', []
    in_code = False
    for line in content.split('\n'):
        if line.strip().startswith('```'):
            in_code = not in_code
        if not in_code and line.startswith('## '):
            out.append((cur_t, '\n'.join(cur)))
            cur_t, cur = line[3:].strip(), []
        else:
            cur.append(line)
    out.append((cur_t, '\n'.join(cur)))
    return out


def no_code(body):
    return re.sub(r'```.*?```', '', body, flags=re.S)


def h3s(body):
    return [strip_num(plain(m)) for m in re.findall(r'^### (.+)$', no_code(body), re.M)]


def tables(body):
    """Markdown tables in a body -> [(headers, rows)]."""
    res = []
    lines = no_code(body).split('\n')
    i = 0
    while i < len(lines):
        if lines[i].startswith('|'):
            block = []
            while i < len(lines) and lines[i].startswith('|'):
                block.append(lines[i])
                i += 1
            rows = [[plain(c) for c in r.strip().strip('|').split('|')] for r in block
                    if not re.match(r'^\|[\s:|-]+\|?\s*$', r.strip())]
            if rows:
                res.append((rows[0], rows[1:]))
        else:
            i += 1
    return res


def list_items(body):
    items = []
    for m in re.finditer(r'^\s*(?:[-*]|[০-৯0-9]{1,2}[.)])\s+(.+)$', no_code(body), re.M):
        t = plain(m.group(1))
        if t and not t.startswith('[ ]'):
            items.append(t)
    return items


def bold_leads(body):
    """Paragraphs that open with a bold phrase: '**ধাপ ১ — সমস্যা সংজ্ঞায়ন।** ...' -> 'ধাপ ১ — সমস্যা সংজ্ঞায়ন'."""
    out = []
    for m in re.finditer(r'^\*\*([^*\n]{3,90})\*\*', no_code(body), re.M):
        t = plain(m.group(1)).rstrip('।:.').strip()
        if t:
            out.append(t)
    return out


def first_sentences(body, n=2):
    paras = [plain(p) for p in no_code(body).split('\n\n')]
    paras = [p for p in paras if p and not p.startswith('|') and not p.startswith('#') and p != '---']
    text = ' '.join(paras[:2])
    parts = re.split(r'(?<=[।?!])\s+', text)
    return [p for p in parts[:n] if p]


def field(content, label):
    """'**আজকের লক্ষ্য (PDF):** ...' -> text."""
    m = re.search(r'^\*\*' + re.escape(label) + r'[^*]*\*\*\s*(.+)$', content, re.M)
    return plain(m.group(1)) if m else ''


def job_sheet(content):
    """Job Sheet title, steps, success criteria and homework, as written in the lesson."""
    m = re.search(r'^\*\*(Job Sheet[^*]*)\*\*:?\s*$', content, re.M) or \
        re.search(r'^\*\*(Job Sheet[^*]*?):?\*\*', content, re.M)
    sec_title = ''
    if not m:
        # Day 17: '## ৮. আজকের Job Sheet — JS-17 (মূল্যায়ন)' with '**ধাপ:**'
        m = re.search(r'^## (?:[০-৯0-9]+\.\s*)?আজকের (Job Sheet[^\n]*)$', content, re.M)
        if not m:
            return None
        sec_title = m.group(1)
    title = plain(sec_title or m.group(1)).rstrip(':').strip()
    rest = content[m.end():]
    steps = []
    intro = ''
    inline = plain(rest.split('\n', 1)[0]).lstrip(':').strip()
    if inline:
        rest = rest.split('\n', 1)[1] if '\n' in rest else ''
        if not re.match(r'^\s*\n*\s*[০-৯0-9]{1,2}[.)]\s', rest):
            if '—' in inline:
                intro, after = inline.split('—', 1)
                for part in re.split(r',\s*(?:এবং\s+)?|\s+এবং\s+', after):
                    if part.strip():
                        steps.append([part.strip().rstrip('।')])
            else:
                steps.append([inline])
            inline = ''
        else:
            intro = inline
    cur = None
    started = False
    for line in ([] if steps else rest.split('\n')):
        mm = re.match(r'^([০-৯0-9]{1,2})[.)]\s+(.+)$', line)
        if mm:
            started = True
            cur = [plain(mm.group(2))]
            steps.append(cur)
            continue
        if not started:
            if line.startswith('## '):
                break
            continue
        if line.startswith('   ') or line.startswith('\t'):
            sub = plain(re.sub(r'^\s*[-*]\s*', '', line))
            if sub and cur is not None:
                cur.append(sub.replace('[ ] ', '☐ '))
            continue
        if line.strip() == '':
            continue
        break
    crit = ''
    mc = re.search(r'^\*\*সফলতার মানদণ্ড:?\*\*:?\s*(.+)$', rest, re.M)
    if mc and (rest.find('\n## ') < 0 or mc.start() < rest.find('\n## ')):
        crit = plain(mc.group(1))
    hw = ''
    mh = re.search(r'^\*\*হোমওয়ার্ক[^*]*\*\*\s*(.+)$', content, re.M)
    if mh:
        hw = plain(mh.group(1))
    return {'title': title, 'intro': intro.strip().rstrip('—').strip(), 'steps': steps, 'criteria': [c.strip() for c in crit.split('·') if c.strip()],
            'homework': hw}


def five_points(content):
    for t, body in sections(content):
        if 'পাঁচটা কথা' in t:
            items = []
            for m in re.finditer(r'^\s*[০-৯0-9]{1,2}[.)]\s+(.+)$', no_code(body), re.M):
                items.append(plain(m.group(1)))
            nxt = ''
            mn = re.search(r'^\*\*আগামীকাল:?\*\*:?\s*(.+)$', body, re.M)
            if mn:
                nxt = plain(mn.group(1))
            return items, nxt
    return [], ''


def lesson_table(day, header_has, nth=0):
    """Find a table in a day's lesson whose header row contains every string in header_has."""
    d = load(day)
    found = []
    for _, body in sections(d['content']):
        for h, rows in tables(body):
            joined = ' | '.join(h)
            if all(x in joined for x in (header_has if isinstance(header_has, (list, tuple)) else [header_has])):
                found.append((h, rows))
    if len(found) <= nth:
        raise KeyError('Day %s has no table with %r' % (day, header_has))
    return found[nth]


def _short(t):
    """The first phrase of a list item: up to its first full stop, colon or dash."""
    return re.split(r'\s*(?:[।:—]|\.\s)', t.strip(), 1)[0].strip(' "“”')


def h3_items(body):
    """[(sub-heading, its first sentence)]"""
    out = []
    parts = re.split(r'^### (.+)$', no_code(body), flags=re.M)
    for i in range(1, len(parts), 2):
        head = strip_num(plain(parts[i]))
        items = list_items(parts[i + 1])
        sent = first_sentences(parts[i + 1], 1)
        if items and (not sent or len(items) >= 3):
            detail = ' · '.join(_short(t) for t in items[:4])
        else:
            detail = sent[0] if sent else ''
        out.append((head, detail))
    return out


def lead_items(body):
    """[(bold lead, the rest of its first sentence, or the list under it)]"""
    out = []
    text = no_code(body)
    ms = list(re.finditer(r'^\*\*([^*\n]{3,90})\*\*[ :।.]*([^\n]*)$', text, re.M))
    for j, m in enumerate(ms):
        head = plain(m.group(1)).rstrip('।:.').strip()
        rest = plain(m.group(2))
        rest = re.split(r'(?<=[।?!])\s+', rest)[0] if rest else ''
        if not rest:
            end = ms[j + 1].start() if j + 1 < len(ms) else len(text)
            under = text[m.end():end]
            items = list_items(under)
            if items:
                rest = ' · '.join(_short(t) for t in items[:4])
            else:
                sent = first_sentences(under, 1)
                rest = sent[0] if sent else ''
        if head:
            out.append((head, rest))
    return out


def images(day):
    """{section index: [(path, alt)]} for pictures in the lesson and its masterclass blocks.
    Section 0 is the text before the first '## ' heading, as in cms.js."""
    k = '%02d' % int(day)
    res = {}
    for i, (_, body) in enumerate(sections(load(day)['content'])):
        for src, alt in re.findall(r'<img src="(assets/img/[^"]+)" alt="([^"]*)"', body):
            res.setdefault(i, []).append((src, alt))
    p = os.path.join(ROOT, 'data', 'ins', k + '.json')
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            ins = json.load(f).get('ins', {})
        for sid, blocks in ins.items():
            m = re.match(r'%s-s(\d+)$' % k, sid)
            if not m:
                continue
            for b in blocks:
                dd = b.get('data') or {}
                if b.get('type') == 'image' and str(dd.get('src', '')).startswith('assets/img/'):
                    res.setdefault(int(m.group(1)), []).append((dd['src'], plain(dd.get('caption', '') or '')))
            s = json.dumps(blocks, ensure_ascii=False)
            for src, rest in re.findall(r'src=\\"(assets/img/[^\\"]+)\\"([^>]*)', s):
                alt = re.search(r'alt=\\"([^\\"]*)\\"', rest)
                res.setdefault(int(m.group(1)), []).append((src, alt.group(1) if alt else ''))
    return res
