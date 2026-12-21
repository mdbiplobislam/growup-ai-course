"""Day-specific templates, sheets and sample data.

Every column name, step and reference table is taken from the lesson
(lesson.lesson_table / bold_leads), so a template always matches what the
learner reads on the site. Sample data is invented and marked as such.
Each function returns a list of (filename, title, description).
"""
import csv
import datetime as dt
import random
import re

from openpyxl.styles import Alignment, PatternFill
from openpyxl.utils import get_column_letter

import lesson as L
import office as O

T = {}   # day -> function


def day(n):
    def deco(f):
        T[n] = f
        return f
    return deco


def lt(d, *h, nth=0):
    return L.lesson_table(d, list(h), nth)


def sec_body(d, key):
    for t, b in L.sections(L.load(d)['content']):
        if key in t:
            return b
    raise KeyError((d, key))


def num(s):
    """'৭.৩' / '৩০%' -> float"""
    s = str(s).translate(str.maketrans('০১২৩৪৫৬৭৮৯', '0123456789')).replace('%', '').replace(',', '')
    try:
        return float(s)
    except ValueError:
        return s


def bnum(s):
    return str(s).translate(str.maketrans('০১২৩৪৫৬৭৮৯', '0123456789'))


SAMPLE = 'নমুনা ডেটা কাল্পনিক — শুধু অনুশীলনের জন্য। নিজের কাজে নিজের বাস্তব তথ্য বসান।'
BDT = '#,##0'


# ------------------------------------------------------------------ Day 02
@day(2)
def d02(out):
    wb = O.new_book()
    O.readme(wb, 'Day 02 — AI Assistant তুলনা ও শব্দ-নোটবুক', [
        'এই ফাইলে দুটো শিট:',
        '• "JS-02 তুলনা" — পাঁচটা AI Assistant-এ একই prompt চালিয়ে তুলনামূলক টেবিল (Job Sheet JS-02)।',
        '• "শব্দ-নোটবুক" — Day 02-এর Basic English ল্যাবে যে নোটবুক শুরু করবেন। সারা কোর্সে চালিয়ে যান।',
        'Google Sheets-এ খুলতে: Drive-এ আপলোড করে "Open with Google Sheets"। মোবাইলে Sheets অ্যাপে খুলুন।'])
    tools = []
    for t, b in L.sections(L.load(2)['content']):
        if 'AI Assistant — কে কোন' in t:
            tools = [re.split(r'\s+—\s+', x)[0] for x in L.h3s(b)][:5]
    prompt = ('Explain the difference between Supervised and Unsupervised machine learning using one example '
              'from a Bangladeshi grocery shop. Answer in Bangla, maximum 100 words.')
    ws, f, l = O.sheet(wb, 'JS-02 তুলনা', 'পাঁচটা AI Assistant — একই prompt, তুলনা',
                       'Prompt: ' + prompt,
                       ['টুলের নাম', 'উত্তরের দৈর্ঘ্য (শব্দ)', 'ভাষার মান (১–৫)', 'তথ্যের নির্ভুলতা (১–৫)',
                        'আপনার রেটিং (৫-এ)', 'যা ভালো লাগল / যা ভুল'],
                       [[t, '', '', '', '', ''] for t in tools], [26, 16, 14, 16, 14, 40], blank=0,
                       lists={3: list('12345'), 4: list('12345'), 5: list('12345')})
    r = l + 2
    ws.cell(row=r, column=1, value='কোন কাজে কোন টুল বেছে নেবেন ও কেন (২ লাইন):').font = O.xfont(11, True)
    ws.merge_cells(start_row=r + 1, start_column=1, end_row=r + 3, end_column=6)
    ws.cell(row=r + 1, column=1).fill = PatternFill('solid', fgColor='FBFBFF')
    words = []
    for n in range(1, 51):
        c = L.load(n)['content']
        for m in re.finditer(r'Basic English[^\n]*?—\s*([^\n।]+)', c):
            seg = m.group(1)
            seg = seg.split('। ')[0]
            for w in re.split(r',\s*', re.sub(r'\([^)]*\)', '', seg)):
                w = L.plain(w).strip(' .')
                if re.fullmatch(r'[A-Za-z][A-Za-z \-&]{1,30}', w):
                    words.append([w, '', '', 'Day %02d' % n])
    O.sheet(wb, 'শব্দ-নোটবুক', 'আমার ইংরেজি শব্দ-নোটবুক',
            'কোর্সের Basic English ল্যাবের শব্দগুলো আগেই বসানো আছে — বাংলা অর্থ ও নিজের উদাহরণ বাক্য লিখুন। নতুন শব্দ নিচে যোগ করুন।',
            ['ইংরেজি শব্দ', 'বাংলা অর্থ', 'আমার উদাহরণ বাক্য', 'কোন দিনে'], words, [24, 26, 56, 12], blank=40)
    wb.save(out('Day02-AI-Assistant-Comparison-and-Word-Notebook.xlsx'))
    return [('Day02-AI-Assistant-Comparison-and-Word-Notebook.xlsx', 'AI Assistant তুলনা ও শব্দ-নোটবুক',
             'JS-02-এর তুলনার ছক, আর সারা কোর্সের ইংরেজি শব্দ-নোটবুক — ল্যাবের শব্দ আগেই বসানো')]


# ------------------------------------------------------------------ Day 03
@day(3)
def d03(out):
    wb = O.new_book()
    days = ['শনিবার', 'রবিবার', 'সোমবার', 'মঙ্গলবার', 'বুধবার', 'বৃহস্পতিবার', 'শুক্রবার']
    O.sheet(wb, '৭ দিনের ক্যালেন্ডার', '৭ দিনের সোশ্যাল কনটেন্ট ক্যালেন্ডার',
            'JS-03 ও হোমওয়ার্কের জন্য। AI দিয়ে খসড়া বানান, তারপর প্রতিটা পোস্টে নিজে অন্তত ৩টা পরিবর্তন করে "আমার পরিবর্তন" কলামে লিখুন।',
            ['দিন', 'তারিখ', 'প্ল্যাটফর্ম', 'কনটেন্টের ধরন', 'বিষয় / হুক', 'ক্যাপশনের খসড়া', 'CTA', 'আমার ৩টি পরিবর্তন', 'অবস্থা'],
            [[d] + [''] * 8 for d in days], [13, 12, 14, 16, 26, 40, 18, 30, 12], blank=0,
            lists={3: ['Facebook', 'Instagram', 'LinkedIn', 'WhatsApp', 'YouTube'],
                   4: ['ছবি', 'ভিডিও/রিল', 'ক্যারোসেল', 'টেক্সট', 'স্টোরি'],
                   9: ['খসড়া', 'সম্পাদিত', 'প্রকাশিত']})
    O.sheet(wb, 'মালিকের প্রতিক্রিয়া', 'হোমওয়ার্ক — ব্যবসার মালিকের প্রতিক্রিয়া',
            'ক্যালেন্ডারটা এলাকার একটা ছোট ব্যবসার মালিককে দেখান। তিনি কী বললেন, ১০০ শব্দে লিখুন।',
            ['ব্যবসার নাম ও ধরন', 'তারিখ', 'তিনি কী পছন্দ করলেন', 'তিনি কী বদলাতে বললেন', 'আমার শিক্ষা'],
            [], [24, 12, 34, 34, 34], blank=3)
    wb.save(out('Day03-7-Day-Social-Content-Calendar.xlsx'))
    return [('Day03-7-Day-Social-Content-Calendar.xlsx', '৭ দিনের সোশ্যাল কনটেন্ট ক্যালেন্ডার',
             'প্ল্যাটফর্ম ও ধরনের ড্রপডাউনসহ ক্যালেন্ডার, আর মালিকের প্রতিক্রিয়া লেখার শিট')]


# ------------------------------------------------------------------ Day 04
@day(4)
def d04(out):
    wb = O.new_book()
    ws = wb.create_sheet('মাসিক বাজেট')
    ws.sheet_view.showGridLines = False
    ws['A1'] = 'মাসিক বাজেট — 50/30/20 নিয়ম (BDT)'
    ws['A1'].font = O.xfont(15, True, O.B1)
    ws['A2'] = 'সাদা ঘরে নিজের সংখ্যা বসান। সবুজ ঘর নিজে হিসাব করে — AI-এর বাজেটের সাথে মিলিয়ে দেখুন (JS-04 ধাপ ৩)।'
    ws['A2'].font = O.xfont(10, False, O.MUTED)
    ws.column_dimensions['A'].width = 34
    for c in 'BCDE':
        ws.column_dimensions[c].width = 18
    O.label_value(ws, 4, [('মাসিক আয়', 30000, O.BDT if hasattr(O, 'BDT') else '#,##0')])
    hdr = ['খরচের খাত', 'টাকা', 'ধরন', 'আয়ের %']
    for i, hd in enumerate(hdr, 1):
        c = ws.cell(row=6, column=i, value=hd)
        c.font = O.xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B1)
    items = [('বাসা ভাড়া (house rent)', 'প্রয়োজন (Needs)'), ('খাবার (food)', 'প্রয়োজন (Needs)'),
             ('যাতায়াত (transport)', 'প্রয়োজন (Needs)'), ('মোবাইল ও ইন্টারনেট', 'প্রয়োজন (Needs)'),
             ('বিদ্যুৎ/গ্যাস/পানি', 'প্রয়োজন (Needs)'), ('শিক্ষা/চিকিৎসা', 'প্রয়োজন (Needs)'),
             ('বাইরে খাওয়া/বিনোদন', 'ইচ্ছা (Wants)'), ('কেনাকাটা', 'ইচ্ছা (Wants)'),
             ('অন্যান্য (others)', 'ইচ্ছা (Wants)'), ('সঞ্চয়', 'সঞ্চয় (Savings)')]
    from openpyxl.worksheet.datavalidation import DataValidation
    dv = DataValidation(type='list', formula1='"প্রয়োজন (Needs),ইচ্ছা (Wants),সঞ্চয় (Savings)"')
    ws.add_data_validation(dv)
    for i, (name, kind) in enumerate(items, 7):
        ws.cell(row=i, column=1, value=name).font = O.xfont(11)
        b = ws.cell(row=i, column=2, value=0)
        b.number_format = '#,##0'
        b.fill = PatternFill('solid', fgColor='FBFBFF')
        ws.cell(row=i, column=3, value=kind)
        dv.add('C%d' % i)
        d = ws.cell(row=i, column=4, value='=IF($B$4>0,B%d/$B$4,0)' % i)
        d.number_format = '0%'
        for col in range(1, 5):
            ws.cell(row=i, column=col).border = O.BOX
    last = 6 + len(items)
    r = last + 2
    ws.cell(row=r, column=1, value='ভাগ').font = O.xfont(11, True)
    for i, hd in enumerate(['ভাগ', 'আমার খরচ', 'লক্ষ্য', 'পার্থক্য', 'অবস্থা'], 1):
        c = ws.cell(row=r, column=i, value=hd)
        c.font = O.xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B3D)
    for j, (k, pct) in enumerate([('প্রয়োজন (Needs)', .5), ('ইচ্ছা (Wants)', .3), ('সঞ্চয় (Savings)', .2)], r + 1):
        ws.cell(row=j, column=1, value='%s — %d%%' % (k, pct * 100)).font = O.xfont(11)
        ws.cell(row=j, column=2, value='=SUMIF($C$7:$C$%d,"%s",$B$7:$B$%d)' % (last, k, last)).number_format = '#,##0'
        ws.cell(row=j, column=3, value='=$B$4*%s' % pct).number_format = '#,##0'
        ws.cell(row=j, column=4, value='=B%d-C%d' % (j, j)).number_format = '#,##0;[Red]-#,##0'
        if 'Savings' in k:
            ws.cell(row=j, column=5, value='=IF(B%d>=C%d,"ঠিক আছে","কম সঞ্চয়")' % (j, j))
        else:
            ws.cell(row=j, column=5, value='=IF(B%d>C%d,"বেশি খরচ","ঠিক আছে")' % (j, j))
        for col in range(1, 6):
            ws.cell(row=j, column=col).border = O.BOX
    r2 = r + 5
    O.label_value(ws, r2, [
        ('মোট খরচ (সঞ্চয়সহ)', '=SUM(B7:B%d)' % last, '#,##0'),
        ('আয় − মোট', '=B4-B%d' % r2, '#,##0;[Red]-#,##0'),
        ('লক্ষ্য: ১৮ মাসে সঞ্চয়', 100000, '#,##0'),
        ('প্রতি মাসে দরকার', '=B%d/18' % (r2 + 2), '#,##0'),
        ('এখনকার সঞ্চয়ে কত মাস লাগবে', '=IF(B%d>0,B%d/B%d,"—")' % (last, r2 + 2, last), '0.0'),
    ])
    O.sheet(wb, 'AI বনাম আমার যাচাই', 'AI-এর বাজেট বনাম আমার সংশোধন',
            'AI বাংলাদেশের বাস্তব দাম জানে না — অন্তত ২টা জায়গায় নিজে সংশোধন করুন এবং প্রতিটা যোগফল ক্যালকুলেটরে মিলিয়ে দেখুন।',
            ['খাত', 'AI যা বলেছে', 'আমার সংশোধন', 'কেন বদলালাম', 'যোগফল মিলেছে?'], [],
            [26, 18, 18, 40, 16], blank=8, lists={5: ['হ্যাঁ', 'না — গরমিল']})
    wb.save(out('Day04-Monthly-Budget-50-30-20.xlsx'))
    return [('Day04-Monthly-Budget-50-30-20.xlsx', 'মাসিক বাজেট (50/30/20)',
             'নিজের আয় বসালেই ভাগ, লক্ষ্য ও ১৮ মাসের সঞ্চয় হিসাব হয়; AI-এর বাজেট মেলানোর শিটসহ')]


# ------------------------------------------------------------------ Day 05
@day(5)
def d05(out):
    doc = O.new_doc('পরামর্শক রিপোর্ট — এক পৃষ্ঠা', 'Day 05 · Job Sheet JS-05',
                    'চারটা খাতের একটা বেছে নিন: Healthcare, Finance, Marketing বা HR। প্রতিটা অংশ ২–৪ বাক্যে।')
    O.fields(doc, ['নাম', 'খাত', 'তারিখ'])
    for t, hint in [('সমস্যা', 'এই খাতে কোন সময়সাপেক্ষ বা ব্যয়বহুল কাজটা সমস্যা?'),
                    ('সমাধান', 'AI কীভাবে সাহায্য করবে — একটা নির্দিষ্ট প্রয়োগ'),
                    ('টুল', 'কোন টুল, আর কেন এটাই'),
                    ('প্রত্যাশিত ফল', 'কী বদলাবে — সময়, খরচ, মান? যতটা সম্ভব মাপযোগ্য'),
                    ('ঝুঁকি', 'কী ভুল হতে পারে, আর কীভাবে ঠেকাবেন')]:
        O.h(doc, t, 12)
        O.answer_box(doc, 4, hint)
    O.h(doc, 'এই খাতে AI যা পারবে না', 12, O.B3D)
    O.note(doc, 'রিপোর্টের সবচেয়ে গুরুত্বপূর্ণ অনুচ্ছেদ। যে পরামর্শক সীমাটাও বলে, ক্লায়েন্ট তাকে বিশ্বাস করে।')
    O.answer_box(doc, 5)
    O.h(doc, 'Perplexity দিয়ে যাচাই — সূত্র', 12)
    O.table(doc, ['প্রয়োগ', 'বাস্তবে কোথায় ব্যবহৃত হচ্ছে', 'সূত্রের লিংক'], [], [5, 6, 6], blank_rows=3)
    doc.save(out('Day05-Consultant-Report-Template.docx'))
    return [('Day05-Consultant-Report-Template.docx', 'পরামর্শক রিপোর্টের ছক',
             'সমস্যা → সমাধান → টুল → ফল → ঝুঁকি, "AI যা পারবে না" ও সূত্রের তালিকা')]


# ------------------------------------------------------------------ Day 06
@day(6)
def d06(out):
    random.seed(6)
    wb = O.new_book()
    ws = wb.create_sheet('Sales')
    prods = [('চাল (৫ কেজি)', 420), ('মসুর ডাল (১ কেজি)', 140), ('সয়াবিন তেল (১ লিটার)', 190),
             ('চিনি (১ কেজি)', 135), ('আটা (২ কেজি)', 130), ('চা পাতা (৪০০ গ্রাম)', 230)]
    heads = ['Date', 'Product Name', 'Quantity', 'Unit Price']
    for i, h in enumerate(heads, 1):
        c = ws.cell(row=1, column=i, value=h)
        c.font = O.xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B1)
    start = dt.date(2026, 1, 3)
    rows = []
    for i in range(30):
        d = start + dt.timedelta(days=int(i * 2.9) + random.randint(0, 1))
        p, price = random.choice(prods)
        rows.append((d, p, random.randint(2, 18), price))
    rows.sort()
    for r, (d, p, q, pr) in enumerate(rows, 2):
        ws.cell(row=r, column=1, value=d).number_format = 'yyyy-mm-dd'
        ws.cell(row=r, column=2, value=p)
        ws.cell(row=r, column=3, value=q)
        ws.cell(row=r, column=4, value=pr)
        for col in range(1, 5):
            ws.cell(row=r, column=col).font = O.xfont(10.5)
            ws.cell(row=r, column=col).border = O.BOX
    ws['E1'], ws['F1'] = 'Product to check', 'Your formula →'
    for k in ('E1', 'F1'):
        ws[k].font = O.xfont(11, True, 'FFFFFF')
        ws[k].fill = PatternFill('solid', fgColor=O.B3D)
    ws['E2'] = prods[0][0]
    ws['F2'].fill = PatternFill('solid', fgColor='FFF7D6')
    ws['E4'] = 'F2-তে লিখুন: E2-এর পণ্যের শুধু জানুয়ারি ২০২৬-এর মোট বিক্রয় (Quantity × Unit Price)। Day 06-এর prompt ঠিক এই কলামগুলো ধরে লেখা।'
    ws['E4'].font = O.xfont(10, False, O.MUTED)
    ws['E5'] = SAMPLE
    ws['E5'].font = O.xfont(10, False, O.MUTED)
    for col, w in zip('ABCDEF', (14, 24, 11, 12, 24, 22)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = 'A2'
    O.sheet(wb, 'হাতে যাচাই', 'প্রতিটা ফর্মুলার ফল হাতে মিলিয়ে দেখুন',
            'JS-06 ধাপ ৩: AI-এর বানানো ফর্মুলার ফল ক্যালকুলেটরে হিসাব করে মেলান — প্রমাণ হিসেবে আপনার হিসাব লিখুন।',
            ['ফর্মুলা', 'কী বের করে', 'ফর্মুলার ফল', 'হাতে হিসাব (ধাপসহ)', 'মিলেছে?', 'AI বলেছে কোথায় ভাঙবে'],
            [['(ক) মোট বিক্রয়', '', '', '', '', ''], ['(খ) সর্বোচ্চ বিক্রীত পণ্য', '', '', '', '', ''],
             ['(গ) মাসভিত্তিক যোগফল', '', '', '', '', '']], [22, 22, 14, 36, 10, 30], blank=2,
            lists={5: ['হ্যাঁ', 'না']})
    wb.save(out('Day06-Sample-Sales-Data-30-rows.xlsx'))
    return [('Day06-Sample-Sales-Data-30-rows.xlsx', 'নমুনা বিক্রয় ডেটা (৩০ সারি)',
             'JS-06-এর অনুশীলন শিট: Date, Product, Quantity, Unit Price — prompt-এর কলাম মিলিয়ে, সাথে হাতে-যাচাইয়ের ছক')]


# ------------------------------------------------------------------ Day 07
@day(7)
def d07(out):
    random.seed(7)
    wb = O.new_book()
    O.readme(wb, 'Day 07 — নোংরা ডেটাশিট (JS-07)', [
        'এই শিটে ইচ্ছা করে Day 07-এর ছয়টা সাধারণ সমস্যা রাখা হয়েছে:',
        '• ' + ' · '.join(r[0] for r in lt(7, 'সমস্যা', 'উদাহরণ')[1]),
        'কাজ: AI দিয়ে সমস্যা চিহ্নিত করুন (কমপক্ষে ৫টা), নিজে হাতে ঠিক করুন, প্রতিটা সিদ্ধান্ত "পরিষ্কারকরণ লগ"-এ লিখুন।',
        'মূল শিট অক্ষত রাখুন — একটা কপি বানিয়ে সেখানে পরিষ্কার করুন।',
        SAMPLE])
    ws = wb.create_sheet('নোংরা ডেটা')
    heads = ['অর্ডার নং', 'তারিখ', 'জেলা', 'পণ্য', 'পরিমাণ', 'একক দাম', 'মোট']
    for i, h in enumerate(heads, 1):
        c = ws.cell(row=1, column=i, value=h)
        c.font = O.xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B1)
    dists = ['ঢাকা', 'ময়মনসিংহ', 'নেত্রকোনা', 'সিলেট', 'চট্টগ্রাম']
    prods = [('টি-শার্ট', 350), ('পাঞ্জাবি', 1200), ('শাড়ি', 2500), ('ওড়না', 450)]
    rows = []
    for i in range(1, 29):
        d = dt.date(2026, 2, 1) + dt.timedelta(days=i)
        p, pr = random.choice(prods)
        q = random.randint(1, 6)
        rows.append(['ORD-%03d' % i, d.strftime('%Y-%m-%d'), random.choice(dists), p, q, pr, q * pr])
    # inject the six problems
    rows[2][1] = '01/02/26'
    rows[5][1] = '৭ ফেব্রু'
    rows[3][2] = ' ঢাকা '
    rows[9][2] = 'Dhaka'
    rows[14][2] = 'dhaka'
    rows[19][2] = 'DHAKA'
    rows.insert(8, list(rows[7]))          # duplicate order
    rows[11][5] = None                     # blank price
    rows[11][6] = None
    rows[16][4] = None                     # blank quantity
    rows[20][4] = str(rows[20][4])         # number stored as text
    rows[21][5] = str(rows[21][5])
    rows[24][4] = 60                       # outlier to question
    rows[24][6] = 60 * rows[24][5]
    for r, row in enumerate(rows, 2):
        for ci, v in enumerate(row, 1):
            c = ws.cell(row=r, column=ci, value=v)
            c.font = O.xfont(10.5)
            c.border = O.BOX
    for col, w in zip('ABCDEFG', (12, 14, 14, 12, 10, 10, 12)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = 'A2'
    O.sheet(wb, 'পরিষ্কারকরণ লগ', 'পরিষ্কারকরণ লগ',
            'প্রতিটা ফাঁকা ঘরের জন্য লিখুন — এটা শূন্য না অনুপস্থিত, এবং কী সিদ্ধান্ত নিলেন।',
            ['সারি/ঘর', 'সমস্যার ধরন', 'কী দেখলাম', 'শূন্য না অনুপস্থিত?', 'সিদ্ধান্ত', 'কেন'],
            [], [12, 20, 28, 18, 26, 34], blank=12,
            lists={2: [r[0] for r in lt(7, 'সমস্যা', 'উদাহরণ')[1]] + ['আউটলায়ার'],
                   4: ['শূন্য', 'অনুপস্থিত', 'প্রযোজ্য নয়']})
    O.sheet(wb, 'Insight', 'তিনটা insight — তিন অংশের কাঠামোয়',
            'প্রতিটার জন্য একটা বিকল্প ব্যাখ্যাও লিখুন।',
            ['#', 'কী দেখছি (তথ্য)', 'এর মানে কী', 'কী করা উচিত', 'বিকল্প ব্যাখ্যা'],
            [['১', '', '', '', ''], ['২', '', '', '', ''], ['৩', '', '', '', '']], [5, 30, 30, 30, 30], blank=0)
    wb.save(out('Day07-Messy-Data-Practice.xlsx'))

    doc = O.new_doc('রিপোর্ট ও সভার কার্যবিবরণী — ছক', 'Day 07 · অফিস ডকুমেন্ট', 'JS-07-এর ১ পৃষ্ঠার রিপোর্ট আর হোমওয়ার্কের Meeting Minutes।')
    hd, rows = lt(7, 'অংশ', 'কী থাকবে', 'দৈর্ঘ্য')
    O.h(doc, 'রিপোর্টের সাত অংশ (সারসংক্ষেপ শুরুতে)')
    for r in rows:
        O.h(doc, '%s  ·  %s' % (r[0], r[2]), 11, O.INK)
        O.answer_box(doc, 3, r[1])
    O.h(doc, 'সভার কার্যবিবরণী (Meeting Minutes) — Day 07-এর কাঠামো')
    O.fields(doc, ['সভার শিরোনাম', 'তারিখ, সময়, স্থান'])
    O.fields(doc, ['সভাপতি', 'উপস্থিতি', 'অনুপস্থিত'])
    for t in ['আলোচ্যসূচি', 'আলোচনার সারসংক্ষেপ', 'সিদ্ধান্তসমূহ']:
        O.h(doc, t, 11, O.INK)
        O.answer_box(doc, 3)
    O.h(doc, 'করণীয় (Action Items) — প্রতিটায় কী, কে, কবে', 11, O.INK)
    O.table(doc, ['করণীয়', 'দায়িত্বপ্রাপ্ত', 'সময়সীমা'], [], [8, 4.5, 4.5], blank_rows=6)
    O.fields(doc, ['পরবর্তী সভা'])
    O.note(doc, 'AI কোনো সিদ্ধান্ত বানিয়ে দিলে সেটা চিহ্নিত করে বাদ দিন এবং লিখুন কীভাবে ধরলেন।')
    doc.save(out('Day07-Report-and-Meeting-Minutes.docx'))
    return [('Day07-Messy-Data-Practice.xlsx', 'নোংরা ডেটাশিট (অনুশীলন)',
             'ছয় ধরনের সমস্যা ইচ্ছা করে রাখা ২৯ সারির শিট, পরিষ্কারকরণ লগ ও insight ছক'),
            ('Day07-Report-and-Meeting-Minutes.docx', 'রিপোর্ট ও Meeting Minutes-এর ছক',
             'সাত অংশের রিপোর্ট আর কী-কে-কবে কলামসহ সভার কার্যবিবরণী')]


# ------------------------------------------------------------------ Day 08
@day(8)
def d08(out):
    wb = O.new_book()
    body = sec_body(8, 'Workflow Automation')
    qs = [L.plain(m) for m in re.findall(r'^\d\.\s+\*\*(.+?)\*\*', body, re.M)][:5]
    ws, f, l = O.sheet(wb, 'Workflow ম্যাপ', 'Workflow ম্যাপ — একটা পুনরাবৃত্ত কাজ',
                       'কাজের প্রতিটা ধাপ লিখুন, যত ছোটই হোক। তারপর প্রতিটার পাশে বেছে নিন: স্বয়ংক্রিয় / আংশিক / মানুষ লাগবে।',
                       ['ধাপ', 'কী করা হয়', 'কে করে', 'সময় (মিনিট)', 'স্বয়ংক্রিয় হতে পারে?', 'নোট'],
                       [[L.bn(i), '', '', '', '', ''] for i in range(1, 11)], [7, 40, 14, 12, 22, 30], blank=0,
                       lists={5: ['স্বয়ংক্রিয় হতে পারে', 'আংশিক', 'মানুষ লাগবে']})
    r = l + 2
    ws.cell(row=r, column=1, value='কাজের নাম:').font = O.xfont(11, True)
    ws.cell(row=r + 1, column=1, value='পাঁচ প্রশ্ন').font = O.xfont(12, True, O.B1)
    for i, q in enumerate(qs, r + 2):
        ws.cell(row=i, column=1, value=L.bn(i - r - 1))
        ws.cell(row=i, column=2, value=q).font = O.xfont(11)
        ws.merge_cells(start_row=i, start_column=3, end_row=i, end_column=6)
        ws.cell(row=i, column=3).fill = PatternFill('solid', fgColor='FBFBFF')
        ws.cell(row=i, column=3).border = O.BOX
    rr = r + 2 + len(qs) + 1
    O.label_value(ws, rr, [('স্বয়ংক্রিয়যোগ্য ধাপ', '=COUNTIF(E%d:E%d,"স্বয়ংক্রিয় হতে পারে")' % (f, l)),
                           ('মোট সময় (মিনিট)', '=SUM(D%d:D%d)' % (f, l)),
                           ('স্বয়ংক্রিয়যোগ্য ধাপের সময়', '=SUMIF(E%d:E%d,"স্বয়ংক্রিয় হতে পারে",D%d:D%d)' % (f, l, f, l))])
    ws.column_dimensions['A'].width = 24
    O.sheet(wb, 'ফোল্ডার ও নামকরণ', 'Batch01_Knowledge_Base — নামকরণের নিয়ম',
            'README ডকে এই নিয়ম লিখুন এবং আজ পর্যন্তের সব ফাইল সেই নিয়মে নাম বদলান।',
            ['সাব-ফোল্ডার', 'কী রাখবেন', 'নামকরণের নিয়ম', 'উদাহরণ নাম'],
            [['Class Notes', '', '', ''], ['Job Sheets', '', 'JS-NN-নাম', 'JS-08-আপনার নাম'],
             ['Resources', '', '', ''], ['Assignments', '', '', '']], [18, 30, 30, 30], blank=2)
    O.sheet(wb, 'Proofreading', 'চার স্তরের proofreading — আগে-পরে',
            'প্রতিটা স্তরে কী বদলাল তালিকা করুন। শেষে আপনার ৩টা পুনরাবৃত্ত ভুল লিখুন।',
            ['স্তর', 'কী বদলাল', 'উদাহরণ (আগে → পরে)'],
            [[L.strip_num(x), '', ''] for x in L.h3s(sec_body(8, 'Proofreading'))[:4]], [30, 40, 50], blank=3)
    wb.save(out('Day08-Workflow-Map-and-Knowledge-Base.xlsx'))
    return [('Day08-Workflow-Map-and-Knowledge-Base.xlsx', 'Workflow ম্যাপ ও নলেজ বেস',
             'ধাপ-ভিত্তিক workflow ম্যাপ ও পাঁচ প্রশ্ন, ফোল্ডার-নামকরণের নিয়ম আর proofreading লগ')]


# ------------------------------------------------------------------ Day 09
@day(9)
def d09(out):
    doc = O.new_doc('Brand Voice Document ও ফানেল প্ল্যান', 'Day 09 · Job Sheet JS-09',
                    'যে ব্যবসাটা বাছবেন, সেটাই বাকি কোর্সে ব্যবহার করবেন — তাই ভেবে বাছুন। Day 15-এ এই ডকটাই চূড়ান্ত করবেন।')
    O.fields(doc, ['ব্যবসার নাম', 'কী বিক্রি করে', 'কোথায়'])
    O.h(doc, 'Brand Voice Document — পাঁচ অংশ')
    for part, q in lt(15, 'অংশ', 'প্রশ্ন')[1]:
        O.h(doc, part, 11, O.INK)
        O.answer_box(doc, 3, q)
    O.h(doc, 'ফানেল কনটেন্ট প্ল্যান — প্রতি ধাপে ২টা আইডিয়া')
    hd, rows = lt(9, 'ধাপ', 'গ্রাহক কী ভাবছে')
    O.table(doc, [hd[0], hd[1], 'কনটেন্ট আইডিয়া ১', 'কনটেন্ট আইডিয়া ২'],
            [[r[0], r[1], '', ''] for r in rows], [3, 4.5, 4.5, 4.5])
    O.h(doc, 'একই সেবার দুই কপি — AIDA ও PAS')
    O.h(doc, 'AIDA', 11, O.INK)
    O.answer_box(doc, 6, 'Attention → Interest → Desire → Action — প্রতিটা অংশ চিহ্নিত করুন')
    O.h(doc, 'PAS', 11, O.INK)
    O.answer_box(doc, 6, 'Problem → Agitate → Solution')
    O.h(doc, 'কোনটা ভালো ও কেন', 11, O.INK)
    O.answer_box(doc, 3)
    doc.save(out('Day09-Brand-Voice-and-Funnel-Plan.docx'))
    return [('Day09-Brand-Voice-and-Funnel-Plan.docx', 'Brand Voice Document ও ফানেল প্ল্যান',
             'পাঁচ অংশের Brand Voice ছক, ফানেলের প্রতি ধাপে ২টা আইডিয়া, AIDA ও PAS কপির জায়গা')]


# ------------------------------------------------------------------ Day 10
@day(10)
def d10(out):
    doc = O.new_doc('পাঁচটা ইমেইল টেমপ্লেট', 'Day 10 · Smart Email Management',
                    '[ব্র্যাকেটে] যা আছে, প্রতিবার বদলান। ব্র্যাকেট রাখলে পুরনো ক্লায়েন্টের নাম রেখে পাঠানোর ভুল হয় না।')
    tpl = [
        ('১. নতুন অনুসন্ধানের উত্তর', [
            'সালাম [নাম],', '[সেবার নাম] নিয়ে আপনার আগ্রহের জন্য ধন্যবাদ।',
            'আপনার প্রয়োজন অনুযায়ী আমার প্রস্তাব: [কাজের বিবরণ], সময় [X দিন], মূল্য [Y টাকা]।',
            'শুরু করার আগে আমার যা লাগবে: [তালিকা]।', 'কোনো প্রশ্ন থাকলে জানাবেন।', '[আপনার নাম]']),
        ('২. মূল্য প্রস্তাব', [
            'সালাম [নাম],', '[কাজের নাম]-এর জন্য আমার মূল্য প্রস্তাব নিচে দিলাম।',
            'কাজের পরিধি: [কী কী থাকবে]', 'যা অন্তর্ভুক্ত নয়: [তালিকা]',
            'মূল্য: [টাকা] · ডেলিভারি: [তারিখ] · সংশোধন: [কতবার]',
            'পেমেন্টের শর্ত: [যেমন ৫০% শুরুতে, ৫০% ডেলিভারিতে]',
            'এই প্রস্তাব [তারিখ] পর্যন্ত বহাল থাকবে।', '[আপনার নাম]']),
        ('৩. কাজ হস্তান্তর', [
            'সালাম [নাম],', '[কাজের নাম] সম্পন্ন হয়েছে। ফাইলগুলো এখানে: [লিংক]',
            'যা দিচ্ছি: [ফাইলের তালিকা ও ফরম্যাট]', 'কীভাবে ব্যবহার করবেন: [সংক্ষিপ্ত নির্দেশনা]',
            'কোনো সংশোধন লাগলে [তারিখ]-এর মধ্যে জানাবেন।', '[আপনার নাম]']),
        ('৪. পেমেন্ট রিমাইন্ডার', [
            'সালাম [নাম],', '[কাজের নাম]-এর [টাকা] পেমেন্টের তারিখ ছিল [তারিখ]।',
            'যদি ইতিমধ্যে পাঠিয়ে থাকেন, অনুগ্রহ করে লেনদেনের তথ্যটা জানাবেন।',
            'না পাঠিয়ে থাকলে [পেমেন্টের মাধ্যম ও তথ্য]-এ পাঠাতে পারেন।', 'ধন্যবাদ,', '[আপনার নাম]']),
        ('৫. বিনয়ের সাথে প্রত্যাখ্যান', [
            'সালাম [নাম],', '[কাজের নাম] নিয়ে যোগাযোগের জন্য ধন্যবাদ।',
            'এই কাজটা এখন আমার [দক্ষতার বাইরে / সময়সূচিতে সম্ভব নয়], তাই ভালোভাবে করতে পারব না।',
            '[ঐচ্ছিক: কে বা কোথায় সাহায্য পেতে পারেন]', 'ভবিষ্যতে [আপনার নিশের কাজ] লাগলে জানাবেন।',
            '[আপনার নাম]']),
    ]
    for title, lines in tpl:
        O.h(doc, title, 12.5)
        O.answer_box(doc, 0)
        t = doc.tables[-1]
        c = t.rows[0].cells[0]
        c.text = ''
        for i, ln in enumerate(lines):
            p = c.paragraphs[0] if i == 0 else c.add_paragraph()
            O._font_run(p.add_run(ln), 10.5)
    O.note(doc, 'প্রথম টেমপ্লেটটা Day 10-এর পাঠের উদাহরণ থেকে; বাকিগুলো একই নিয়মে লেখা খসড়া — নিজের ব্যবসার সুরে বদলে নিন।')
    doc.save(out('Day10-Five-Email-Templates.docx'))
    return [('Day10-Five-Email-Templates.docx', 'পাঁচটা ইমেইল টেমপ্লেট',
             'অনুসন্ধান, মূল্য প্রস্তাব, হস্তান্তর, পেমেন্ট রিমাইন্ডার, প্রত্যাখ্যান — ব্র্যাকেটসহ, বদলে ব্যবহারযোগ্য')]


# ------------------------------------------------------------------ Day 11
@day(11)
def d11(out):
    doc = O.new_doc('আমার লেখার ৫টি ভুল ও নিয়ম', 'Day 11 · নিজের ভুলের নির্দেশিকা',
                    'এক পৃষ্ঠার নির্দেশিকা। প্রিন্ট করে ফাইলে রাখুন — Day 43 ও 46-এ প্রস্তাব আর প্রোফাইল লেখার সময় কাজে লাগবে।')
    O.fields(doc, ['নাম', 'তৈরি (তারিখ)'])
    for i in range(1, 6):
        O.h(doc, '%s. ভুল' % L.bn(i), 11, O.INK)
        O.table(doc, ['ভুল', 'নিয়ম', 'আমার উদাহরণ (ভুল → সঠিক)'],
                [['I am agree', 'agree, disagree, understand — এগুলোর আগে am/is/are বসে না',
                  '"I am agree with your plan" → "I agree with your plan"']] if i == 1 else [],
                [4, 6.5, 6.5], blank_rows=0 if i == 1 else 1)
    O.h(doc, 'রেফারেন্স — দশটা ভুল যা প্রায় সবাই করে (Day 11)')
    hd, rows = lt(11, 'ভুল', 'সঠিক', 'কারণ')
    O.table(doc, hd, rows, [5, 5, 7], size=9.5)
    doc.save(out('Day11-My-Error-Guide.docx'))
    return [('Day11-My-Error-Guide.docx', 'নিজের ভুলের নির্দেশিকা',
             'পাঠের ফরম্যাটে ৫টা ভুল-নিয়ম-উদাহরণের ঘর, সাথে দশটা সাধারণ ভুলের রেফারেন্স')]


# ------------------------------------------------------------------ Day 12
@day(12)
def d12(out):
    doc = O.new_doc('ব্লগ প্ল্যানার ও সাজেশন লগ', 'Day 12 · Job Sheet JS-12', '৮০০ শব্দের ব্লগ — কাঠামো মেনে, তারপর ৩০% নিজে বদলান।')
    O.fields(doc, ['বিষয়', 'লক্ষ্য পাঠক', 'মূল কীওয়ার্ড'])
    hd, rows = lt(12, 'অংশ', 'শব্দ', 'কাজ')
    O.h(doc, '৮০০ শব্দের কাঠামো')
    for r in rows:
        O.h(doc, '%s · %s শব্দ' % (r[0], r[1]), 11, O.INK)
        O.answer_box(doc, 3, r[2])
    O.h(doc, 'Grammarly সাজেশন — গ্রহণ না প্রত্যাখ্যান (অন্তত ২টা প্রত্যাখ্যান)')
    O.table(doc, ['সাজেশন', 'গ্রহণ / প্রত্যাখ্যান', 'কেন'], [], [6, 3.5, 7.5], blank_rows=6)
    O.h(doc, 'ব্লগ থেকে ৩টা সোশ্যাল পোস্ট')
    hd, rows = lt(12, 'প্ল্যাটফর্ম', 'দৈর্ঘ্য', 'সুর')
    O.table(doc, hd[:3] + ['আমার পোস্ট'], [r[:3] + [''] for r in rows if r[0] != 'X'][:3], [3, 3, 3, 8])
    O.fields(doc, ['Performance Score', 'কেন ১০০ করার চেষ্টা করিনি'])
    doc.save(out('Day12-Blog-Planner-and-Suggestion-Log.docx'))
    return [('Day12-Blog-Planner-and-Suggestion-Log.docx', 'ব্লগ প্ল্যানার ও সাজেশন লগ',
             '৮০০ শব্দের কাঠামো, Grammarly সাজেশনের গ্রহণ/প্রত্যাখ্যান লগ ও ৩ প্ল্যাটফর্মের পোস্ট')]


# ------------------------------------------------------------------ Day 14
@day(14)
def d14(out):
    doc = O.new_doc('কপিরাইটিং কাঠামো ও ফলো-আপ সিকোয়েন্স', 'Day 14 · Job Sheet JS-14', 'AIDA, PAS আর তিন ধাপের ফলো-আপ — পাঠের ছক মেনে।')
    for key, title in [(('ধাপ', 'মানসিক অবস্থা'), 'AIDA'), (('ধাপ', 'কী করে', 'সতর্কতা'), 'PAS')]:
        hd, rows = lt(14, *key)
        O.h(doc, title + ' — পাঠের ছক')
        O.table(doc, hd, rows, size=9.5)
        O.h(doc, 'আমার %s কপি' % title, 11, O.INK)
        for r in rows:
            O.answer_box(doc, 2, r[0])
    O.note(doc, 'PAS-এর Agitate অংশে শুধু বাস্তব খরচ লিখুন, ভয় নয়।')
    hd, rows = lt(14, 'ধাপ', 'কখন', 'সুর')
    O.h(doc, 'তিন ধাপের ফলো-আপ সিকোয়েন্স')
    O.table(doc, hd, rows, size=9.5)
    for r in rows:
        O.h(doc, 'ইমেইল — %s (%s)' % (r[0], r[1]), 11, O.INK)
        O.answer_box(doc, 4, r[4] if len(r) > 4 else '')
    O.note(doc, 'দ্বিতীয় ইমেইলে একটা প্রকৃত বিনামূল্যের পরামর্শ থাকতে হবে।')
    O.h(doc, 'Feature থেকে Benefit — "তো?" পদ্ধতি')
    O.table(doc, ['Feature (বৈশিষ্ট্য)', 'তো?', 'Benefit (উপকার)'], [], [5.5, 5, 6.5], blank_rows=5)
    doc.save(out('Day14-Copywriting-and-Follow-up-Kit.docx'))
    return [('Day14-Copywriting-and-Follow-up-Kit.docx', 'কপিরাইটিং ও ফলো-আপ কিট',
             'AIDA ও PAS-এর ছক, তিন ধাপের ফলো-আপ ইমেইলের জায়গা আর Feature→Benefit ছক')]


# ------------------------------------------------------------------ Day 15
@day(15)
def d15(out):
    wb = O.new_book()
    hd, rows = lt(15, 'পরিস্থিতি', 'টেমপ্লেটের নাম')
    O.sheet(wb, 'টেমপ্লেট সিস্টেম', 'পুনরাবৃত্ত যোগাযোগের টেমপ্লেট সিস্টেম',
            'কমপক্ষে ৬টা পরিস্থিতি। টেমপ্লেটে বর্ণনামূলক ব্র্যাকেট রাখুন — [গ্রাহকের নাম], [ডেলিভারির তারিখ]। প্রথম সারিগুলো পাঠের উদাহরণ।',
            hd + ['টেমপ্লেটের লেখা (ব্র্যাকেটসহ)'], [r + [''] for r in rows], [24, 24, 26, 14, 16, 50], blank=6,
            example=True)
    hd, rows = lt(15, 'উৎস', 'রূপান্তর', 'কী বদলায়')
    O.sheet(wb, 'Repurposing', 'Content Repurposing — এক ব্লগ থেকে চার চ্যানেল',
            'Day 12-এর ব্লগ থেকে। প্রতিটার হুক সম্পূর্ণ ভিন্ন হবে।',
            ['চ্যানেল', 'কী বদলায় (পাঠ থেকে)', 'আমার হুক', 'মূল লেখা', 'CTA'],
            [[r[1], r[2], '', '', ''] for r in rows], [22, 30, 30, 50, 18], blank=0)
    hd, rows = lt(15, 'অংশ', 'দৈর্ঘ্য', 'কাজ')
    O.sheet(wb, 'নিউজলেটার', 'নিউজলেটার — কাঠামো ধরে লিখুন',
            'Subject ও Preview text জোড়া হিসেবে লিখুন, আর একটাই CTA রাখুন।',
            hd + ['আমার লেখা'], [r + [''] for r in rows], [18, 14, 34, 60], blank=0)
    wb.save(out('Day15-Template-System-and-Repurposing.xlsx'))
    return [('Day15-Template-System-and-Repurposing.xlsx', 'টেমপ্লেট সিস্টেম ও Repurposing',
             'Google Sheets-এর টেমপ্লেট সিস্টেম, চার চ্যানেলের repurposing আর নিউজলেটার কাঠামো')]


# ------------------------------------------------------------------ Day 16
@day(16)
def d16(out):
    wb = O.new_book()
    ws = wb.create_sheet('সিদ্ধান্ত ম্যাট্রিক্স')
    ws.sheet_view.showGridLines = False
    hd, rows = lt(16, 'বিকল্প', 'খরচ')
    crit = [re.sub(r'\s*\(.*\)', '', h) for h in hd[1:5]]
    wts = [num(re.search(r'\((.*)\)', h).group(1)) / 100 for h in hd[1:5]]
    ws['A1'] = 'সিদ্ধান্ত ম্যাট্রিক্স — ওজনসহ'
    ws['A1'].font = O.xfont(15, True, O.B1)
    ws['A2'] = 'প্রতিটা বিকল্পকে প্রতি মানদণ্ডে ১–১০ দিন (বেশি = ভালো)। ওজন বদলাতে পারেন; ওজনের যোগফল ১০০% হতে হবে। নিচের সারিগুলো Day 16-এর উদাহরণ — নিজের সিদ্ধান্ত বসান।'
    ws['A2'].font = O.xfont(10, False, O.MUTED)
    ws['A4'] = 'ওজন →'
    ws['A4'].font = O.xfont(11, True)
    for i, (cname, w) in enumerate(zip(crit, wts), 2):
        h = ws.cell(row=5, column=i, value=cname)
        h.font = O.xfont(11, True, 'FFFFFF')
        h.fill = PatternFill('solid', fgColor=O.B1)
        c = ws.cell(row=4, column=i, value=w)
        c.number_format = '0%'
        c.fill = PatternFill('solid', fgColor='FFF7D6')
    ws.cell(row=4, column=6, value='=SUM(B4:E4)').number_format = '0%'
    ws.cell(row=4, column=7, value='=IF(ROUND(F4,4)=1,"ওজন ঠিক আছে","ওজনের যোগফল ১০০% নয়")')
    for i, t in [(1, 'বিকল্প'), (6, 'মোট'), (7, 'ওজনের যুক্তি / নোট')]:
        h = ws.cell(row=5, column=i, value=t)
        h.font = O.xfont(11, True, 'FFFFFF')
        h.fill = PatternFill('solid', fgColor=O.B1 if i != 6 else O.B3D)
    for r, row in enumerate(rows + [[''] * 6] * 2, 6):
        ws.cell(row=r, column=1, value=row[0])
        for i in range(2, 6):
            ws.cell(row=r, column=i, value=num(row[i - 1]) if row[i - 1] else None)
        ws.cell(row=r, column=6, value='=IF(COUNT(B%d:E%d)=4,SUMPRODUCT(B%d:E%d,$B$4:$E$4),"")' % (r, r, r, r)).number_format = '0.0'
        for i in range(1, 8):
            ws.cell(row=r, column=i).border = O.BOX
            ws.cell(row=r, column=i).font = O.xfont(10.5, i == 6, O.B3D if i == 6 else O.INK)
    end = 6 + len(rows) + 1
    ws.cell(row=end + 2, column=1, value='সর্বোচ্চ স্কোর:').font = O.xfont(11, True)
    ws.cell(row=end + 2, column=2, value='=INDEX(A6:A%d,MATCH(MAX(F6:F%d),F6:F%d,0))' % (end, end, end))
    ws.cell(row=end + 3, column=1, value='মনে রাখুন: ম্যাট্রিক্সের মূল্য উত্তরে না, চিন্তা স্পষ্ট করায়। "কিছু না করা" বিকল্প রাখুন।').font = O.xfont(10, False, O.MUTED)
    ws.column_dimensions['A'].width = 30
    for c in 'BCDEF':
        ws.column_dimensions[c].width = 13
    ws.column_dimensions['G'].width = 40
    # KPI dashboard
    ws2, f, l = O.sheet(wb, 'KPI ড্যাশবোর্ড', 'KPI ড্যাশবোর্ড — ৫টা সংখ্যা',
                        'প্রতিটা KPI-এর পাশে "স্বাভাবিক সীমা" ও "সতর্কতা সীমা" লিখুন। অবস্থা নিজে হিসাব হয়।',
                        ['KPI', 'এখনকার মান', 'স্বাভাবিক — সর্বনিম্ন', 'স্বাভাবিক — সর্বোচ্চ', 'সতর্কতা সীমা', 'অবস্থা'],
                        [], [30, 14, 16, 16, 16, 18], blank=5,
                        formulas={6: '=IF(B{r}="","",IF(AND(B{r}>=C{r},B{r}<=D{r}),"স্বাভাবিক",IF(AND(E{r}<>"",B{r}<=E{r}),"সতর্কতা","নজরে রাখুন")))'})
    ws2.cell(row=l + 2, column=1, value='ক্ষেত্র অনুযায়ী সম্ভাব্য KPI (Day 16):').font = O.xfont(11, True)
    for i, (a, b) in enumerate(lt(16, 'ক্ষেত্র', 'সম্ভাব্য KPI')[1], l + 3):
        ws2.cell(row=i, column=1, value=a)
        ws2.cell(row=i, column=2, value=b)
    # scenarios
    ws3 = wb.create_sheet('তিন দৃশ্যপট')
    ws3.sheet_view.showGridLines = False
    ws3['A1'] = 'তিন দৃশ্যপটের ১২ মাসের পূর্বাভাস ও runway'
    ws3['A1'].font = O.xfont(15, True, O.B1)
    ws3['A2'] = 'হলুদ ঘরে অনুমান বসান। runway = হাতে থাকা টাকা কত মাস চলবে (খরচ আয়ের চেয়ে বেশি হলে)। সব হিসাব ক্যালকুলেটরে যাচাই করুন।'
    ws3['A2'].font = O.xfont(10, False, O.MUTED)
    ws3['A4'] = 'শুরুর নগদ টাকা'
    ws3['B4'] = 50000
    ws3['B4'].fill = PatternFill('solid', fgColor='FFF7D6')
    ws3['B4'].number_format = '#,##0'
    heads = ['', 'Best case', 'Base case', 'Worst case']
    for i, h in enumerate(heads, 1):
        c = ws3.cell(row=6, column=i, value=h)
        c.font = O.xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B1)
    labels = [('মাসিক আয় (শুরু)', [40000, 30000, 18000]), ('মাসিক আয় বৃদ্ধি %', [0.05, 0.02, 0]),
              ('মাসিক খরচ', [25000, 25000, 25000])]
    for j, (lab, vals) in enumerate(labels, 7):
        ws3.cell(row=j, column=1, value=lab)
        for i, v in enumerate(vals, 2):
            c = ws3.cell(row=j, column=i, value=v)
            c.fill = PatternFill('solid', fgColor='FFF7D6')
            c.number_format = '0%' if '%' in lab else '#,##0'
    ws3.cell(row=11, column=1, value='মাস').font = O.xfont(11, True)
    for i, h in enumerate(['মাস', 'Best — নগদ', 'Base — নগদ', 'Worst — নগদ'], 1):
        c = ws3.cell(row=11, column=i, value=h)
        c.font = O.xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B3D)
    for m in range(1, 13):
        r = 11 + m
        ws3.cell(row=r, column=1, value=m)
        for i, col in enumerate('BCD', 2):
            prev = '$B$4' if m == 1 else '%s%d' % (col, r - 1)
            ws3.cell(row=r, column=i,
                     value='=%s+%s$7*(1+%s$8)^(A%d-1)-%s$9' % (prev, col, col, r, col)).number_format = '#,##0;[Red]-#,##0'
    ws3.cell(row=25, column=1, value='Worst case runway (মাস)').font = O.xfont(11, True)
    ws3['B25'] = '=IF(D9>D7,$B$4/(D9-D7),"আয় খরচের চেয়ে বেশি")'
    ws3['B25'].number_format = '0.0'
    ws3.column_dimensions['A'].width = 26
    for c in 'BCD':
        ws3.column_dimensions[c].width = 16
    wb.save(out('Day16-Decision-Matrix-KPI-Forecast.xlsx'))
    return [('Day16-Decision-Matrix-KPI-Forecast.xlsx', 'সিদ্ধান্ত ম্যাট্রিক্স, KPI ও পূর্বাভাস',
             'ওজনসহ ম্যাট্রিক্স (পাঠের উদাহরণসহ), সীমা-ভিত্তিক KPI ড্যাশবোর্ড আর তিন দৃশ্যপটের ১২ মাস ও runway')]


# ------------------------------------------------------------------ Day 17
@day(17)
def d17(out):
    random.seed(17)
    wb = O.new_book()
    O.readme(wb, 'Day 17 — RFM সেগমেন্টেশন (JS-17)', [
        '"গ্রাহক ডেটা" শিটে ৩০ জন কাল্পনিক গ্রাহক। বিশ্লেষণের তারিখ: ৩১ জুলাই ২০২৬।',
        '"RFM স্কোর" শিট নিজে হিসাব করে: R (কতদিন আগে কিনেছে), F (কতবার), M (মোট খরচ) — প্রতিটা ১–৫।',
        'সেগমেন্টের নিয়ম পাঠের ছক থেকে: Champions, Loyal, At Risk, New, Lost।',
        'At Risk গ্রাহকদের নাম ধরে তালিকা করুন, প্রতি সেগমেন্টের জন্য এই মাসের কর্মপরিকল্পনা লিখুন।',
        'সতর্কতা: নাম ও ফোন নম্বর AI-তে পেস্ট করবেন না — "গ্রাহক কোড" কলাম ব্যবহার করুন (Privacy নীতি)।',
        SAMPLE])
    first = ['রহিম', 'করিম', 'সুমি', 'নাসরিন', 'জামাল', 'রুমা', 'তানভীর', 'শিলা', 'হাসান', 'মিতু',
             'আরিফ', 'লিপি', 'সাকিব', 'নুসরাত', 'ফাহিম', 'রিয়া', 'মাসুদ', 'পপি', 'জাহিদ', 'তানিয়া',
             'রাসেল', 'মুক্তা', 'সোহেল', 'ইমা', 'বাবুল', 'সাথী', 'রনি', 'শাহানা', 'কামাল', 'লাবণী']
    ws, f, l = O.sheet(wb, 'গ্রাহক ডেটা', 'নমুনা গ্রাহক ডেটাসেট (৩০ জন)', SAMPLE,
                       ['গ্রাহক কোড', 'নাম', 'শেষ কেনার তারিখ', 'কতবার কিনেছে', 'মোট খরচ (টাকা)'], [],
                       [12, 14, 18, 14, 16], blank=0)
    end = dt.date(2026, 7, 31)
    profiles = (['champ'] * 6 + ['loyal'] * 6 + ['risk'] * 5 + ['new'] * 6 + ['lost'] * 7)
    random.shuffle(profiles)
    for i, (nm, pf) in enumerate(zip(first, profiles)):
        r = f + i
        days = {'champ': (3, 20), 'loyal': (10, 45), 'risk': (100, 170), 'new': (2, 25), 'lost': (120, 200)}[pf]
        freq = {'champ': (12, 20), 'loyal': (9, 15), 'risk': (10, 18), 'new': (1, 2), 'lost': (1, 3)}[pf]
        avg = {'champ': (900, 1400), 'loyal': (500, 800), 'risk': (900, 1500), 'new': (400, 900), 'lost': (300, 700)}[pf]
        fq = random.randint(*freq)
        vals = ['C-%03d' % (i + 1), nm, end - dt.timedelta(days=random.randint(*days)), fq, fq * random.randint(*avg)]
        for ci, v in enumerate(vals, 1):
            c = ws.cell(row=r, column=ci, value=v)
            c.border = O.BOX
            c.font = O.xfont(10.5)
        ws.cell(row=r, column=3).number_format = 'yyyy-mm-dd'
        ws.cell(row=r, column=5).number_format = '#,##0'
    l = f + 29
    ws2 = wb.create_sheet('RFM স্কোর')
    ws2.sheet_view.showGridLines = False
    ws2['A1'] = 'RFM স্কোর ও সেগমেন্ট'
    ws2['A1'].font = O.xfont(15, True, O.B1)
    ws2['A2'] = 'বিশ্লেষণের তারিখ'
    ws2['B2'] = end
    ws2['B2'].number_format = 'yyyy-mm-dd'
    ws2['B2'].fill = PatternFill('solid', fgColor='FFF7D6')
    ws2['C2'] = 'স্কোর ১–৫: ৩০ জনের মধ্যে অবস্থান (ছোট ভাগে ভাগ)। R-এ কম দিন = বেশি স্কোর।'
    ws2['C2'].font = O.xfont(10, False, O.MUTED)
    heads = ['গ্রাহক কোড', 'নাম', 'দিন আগে', 'R', 'F', 'M', 'সেগমেন্ট', 'এই মাসে কী করব']
    for i, h in enumerate(heads, 1):
        c = ws2.cell(row=4, column=i, value=h)
        c.font = O.xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B1)
    D = "'গ্রাহক ডেটা'!"
    for k in range(30):
        r = 5 + k
        src = f + k
        ws2.cell(row=r, column=1, value='=%sA%d' % (D, src))
        ws2.cell(row=r, column=2, value='=%sB%d' % (D, src))
        ws2.cell(row=r, column=3, value='=$B$2-%sC%d' % (D, src))
        ws2.cell(row=r, column=4, value='=6-MIN(5,1+INT(PERCENTRANK($C$5:$C$34,C%d)*5))' % r)
        ws2.cell(row=r, column=5, value='=MIN(5,1+INT(PERCENTRANK(%s$D$%d:$D$%d,%sD%d)*5))' % (D, f, l, D, src))
        ws2.cell(row=r, column=6, value='=MIN(5,1+INT(PERCENTRANK(%s$E$%d:$E$%d,%sE%d)*5))' % (D, f, l, D, src))
        ws2.cell(row=r, column=7, value=('=IF(AND(D{r}>=4,E{r}>=4,F{r}>=4),"Champions",IF(AND(D{r}<=2,E{r}>=4,F{r}>=4),"At Risk",'
                                          'IF(AND(D{r}>=4,E{r}<=2),"New",IF(AND(D{r}<=2,E{r}<=2),"Lost",IF(E{r}>=4,"Loyal","মাঝামাঝি")))))').format(r=r))
        for ci in range(1, 9):
            c = ws2.cell(row=r, column=ci)
            c.border = O.BOX
            c.font = O.xfont(10.5, ci == 7, O.B3D if ci in (4, 5, 6, 7) else O.INK)
        ws2.cell(row=r, column=8).fill = PatternFill('solid', fgColor='FBFBFF')
    ws2['J4'] = 'সেগমেন্ট'
    ws2['K4'] = 'কতজন'
    ws2['L4'] = 'কী করবেন (Day 17)'
    for k in ('J4', 'K4', 'L4'):
        ws2[k].font = O.xfont(11, True, 'FFFFFF')
        ws2[k].fill = PatternFill('solid', fgColor=O.B3D)
    for i, row in enumerate(lt(17, 'সেগমেন্ট', 'RFM প্যাটার্ন')[1], 5):
        ws2.cell(row=i, column=10, value=row[0])
        ws2.cell(row=i, column=11, value='=COUNTIF($G$5:$G$34,J%d)' % i)
        ws2.cell(row=i, column=12, value=row[2]).alignment = Alignment(wrap_text=True)
    for col, w in zip('ABCDEFGHIJKL', (12, 12, 10, 6, 6, 6, 14, 34, 2, 14, 8, 50)):
        ws2.column_dimensions[col].width = w
    ws2.freeze_panes = 'A5'
    wb.save(out('Day17-RFM-Customer-Dataset.xlsx'))
    doc = O.new_doc('Executive Summary — এক মিনিটের নিয়ম', 'Day 17 · JS-17 ধাপ ৫', '২৫০ শব্দের মধ্যে। পাঠের কাঠামো মেনে প্রতিটা অংশ এক-দুই বাক্যে।')
    for part, sent in lt(17, 'অংশ', 'বাক্য')[1]:
        O.h(doc, part, 11, O.INK)
        O.answer_box(doc, 2, sent)
    O.h(doc, 'Responsible AI — আমার বিশ্লেষণে কোথায় ঝুঁকি ছিল (৫ লাইন)')
    O.table(doc, ['নীতি', 'মানে', 'আমার বিশ্লেষণে'], [[r[0], r[1], ''] for r in lt(17, 'নীতি', 'মানে')[1]], [3.5, 6, 7.5])
    doc.save(out('Day17-Executive-Summary-Template.docx'))
    return [('Day17-RFM-Customer-Dataset.xlsx', 'RFM গ্রাহক ডেটাসেট ও স্কোর',
             '৩০ জন কাল্পনিক গ্রাহক; R, F, M স্কোর ও Champions/At Risk সেগমেন্ট নিজে হিসাব হয়'),
            ('Day17-Executive-Summary-Template.docx', 'Executive Summary-র ছক',
             'পাঠের পাঁচ অংশের কাঠামো আর Responsible AI-এর পাঁচ নীতির আত্ম-যাচাই')]


# ------------------------------------------------------------------ Day 18
@day(18)
def d18(out):
    wb = O.new_book()
    ws = wb.create_sheet('DIR হিসাব')
    ws.sheet_view.showGridLines = False
    ws['A1'] = 'Disparate Impact Ratio (DIR) — হিসাব'
    ws['A1'].font = O.xfont(15, True, O.B1)
    ws['A2'] = 'DIR = সুবিধাবঞ্চিত গোষ্ঠীর নির্বাচনের হার ÷ সুবিধাপ্রাপ্ত গোষ্ঠীর হার। সাধারণ নিয়ম: ০.৮০-এর নিচে হলে তদন্ত দরকার (থাম্ব-রুল, আইনি মানদণ্ড নয়)।'
    ws['A2'].font = O.xfont(10, False, O.MUTED)
    heads = ['প্রক্রিয়া', 'গোষ্ঠী ১ (সুবিধাপ্রাপ্ত)', 'আবেদন', 'নির্বাচিত', 'হার', 'গোষ্ঠী ২ (সুবিধাবঞ্চিত)', 'আবেদন', 'নির্বাচিত', 'হার', 'DIR', 'অবস্থা']
    for i, h in enumerate(heads, 1):
        c = ws.cell(row=4, column=i, value=h)
        c.font = O.xfont(10.5, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B1)
        c.alignment = Alignment(wrap_text=True)
    data = [['পাঠের উদাহরণ', 'পুরুষ', 100, 50, None, 'নারী', 80, 20],
            ['অনুশীলন — চাকরির প্রাথমিক বাছাই', 'জেলা শহর', 120, 42, None, 'উপজেলা/গ্রাম', 90, 21],
            ['অনুশীলন — বৃত্তির আবেদন', 'বাংলা মাধ্যম', 150, 45, None, 'মাদ্রাসা', 60, 15],
            ['অনুশীলন — ঋণ অনুমোদন (AI স্কোর)', 'চাকরিজীবী', 200, 140, None, 'ছোট ব্যবসায়ী', 160, 80]]
    for r in range(5, 5 + len(data) + 3):
        row = data[r - 5] if r - 5 < len(data) else [''] * 8
        for i, v in enumerate(row, 1):
            if v is not None:
                ws.cell(row=r, column=i, value=v)
        ws.cell(row=r, column=5, value='=IF(C%d>0,D%d/C%d,"")' % (r, r, r)).number_format = '0%'
        ws.cell(row=r, column=9, value='=IF(G%d>0,H%d/G%d,"")' % (r, r, r)).number_format = '0%'
        ws.cell(row=r, column=10, value='=IF(AND(E%d<>"",I%d<>"",E%d>0),I%d/E%d,"")' % (r, r, r, r, r)).number_format = '0.00'
        ws.cell(row=r, column=11, value='=IF(J%d="","",IF(J%d<0.8,"০.৮০-এর নিচে — তদন্ত দরকার","গ্রহণযোগ্য সীমায়"))' % (r, r))
        for i in range(1, 12):
            ws.cell(row=r, column=i).border = O.BOX
    ws.cell(row=13, column=1, value='অনুশীলনের সংখ্যাগুলো কাল্পনিক। ০.৮০-এর নিচে হলে লিখুন কী তদন্ত করা দরকার।').font = O.xfont(10, False, O.MUTED)
    for col, w in zip('ABCDEFGHIJK', (30, 16, 9, 9, 8, 16, 9, 9, 8, 8, 26)):
        ws.column_dimensions[col].width = w
    steps = [x for x in L.bold_leads(sec_body(18, 'Hallucination')) if x.startswith('ধাপ')]
    O.sheet(wb, 'Hallucination যাচাই', 'চার ধাপে যাচাই — ৩টা প্রশ্ন',
            'AI-কে এমন ৩টা প্রশ্ন করুন যেখানে ভুলের সম্ভাবনা বেশি (স্থানীয় তথ্য, সাম্প্রতিক ঘটনা, নির্দিষ্ট পরিসংখ্যান)।',
            ['প্রশ্ন', 'AI-এর উত্তর (সংক্ষেপে)'] + steps + ['রায়', 'প্রমাণ (লিংক)'],
            [], [26, 30] + [20] * len(steps) + [16, 30], blank=3,
            lists={3 + len(steps): ['সঠিক', 'আংশিক সঠিক', 'Hallucination']})
    wb.save(out('Day18-DIR-and-Hallucination-Check.xlsx'))
    return [('Day18-DIR-and-Hallucination-Check.xlsx', 'DIR ক্যালকুলেটর ও যাচাই লগ',
             'পাঠের উদাহরণ ও অনুশীলনের নির্বাচন-ডেটায় DIR নিজে হিসাব হয়; চার ধাপের hallucination যাচাই')]


# ------------------------------------------------------------------ Day 19
@day(19)
def d19(out):
    doc = O.new_doc('নমুনা ক্লায়েন্ট ব্রিফ — PII খুঁজে মাস্ক করুন', 'Day 19 · ল্যাব ১ ও JS-19',
                    'নিচের ব্রিফের সব নাম, ফোন, ঠিকানা ও পরিচয়-নম্বর কাল্পনিক। কাজ: সব PII খুঁজে বের করুন, সংমিশ্রণের ঝুঁকিও চিহ্নিত করুন, তারপর মাস্ক করা সংস্করণ লিখুন।')
    brief = [
        'প্রকল্প: "নতুন বছরের অফার" ফেসবুক ক্যাম্পেইন',
        'ক্লায়েন্ট: মোসাম্মৎ রাশিদা খাতুন, মালিক — রাশিদা বুটিক, বাড়ি ১২, রোড ৪, কালীবাড়ি মোড়, নেত্রকোনা সদর।',
        'যোগাযোগ: ০১৭১১-০০০১২৩ (WhatsApp), rashida.boutique.sample@example.com',
        'জাতীয় পরিচয়পত্র নং (পেমেন্ট যাচাইয়ের জন্য পাঠানো): ১৯৮৮ ০০০০ ০০০০ ১২৩',
        'ক্লায়েন্টের বিকাশ নম্বর: ০১৮১৯-০০০৪৫৬ — অগ্রিম ৳৩,০০০ এখানে পাঠানো হয়েছে।',
        'টার্গেট গ্রাহক: গত ৬ মাসের ক্রেতা — তালিকা সংযুক্ত (নাম, ফোন, ঠিকানা, কত টাকার কেনাকাটা)।',
        'নোট: ক্লায়েন্ট চান ক্যাম্পেইনে তাঁর মেয়ে নুসরাত (বয়স ১৪, নেত্রকোনা সরকারি বালিকা উচ্চ বিদ্যালয়, ৯ম শ্রেণি) মডেল হিসেবে থাকবে।',
        'সংযুক্তি: দোকানের ভেতরের ছবি (কাউন্টারে খাতায় গ্রাহকদের ফোন নম্বর দেখা যাচ্ছে)।',
    ]
    t = doc.add_table(rows=1, cols=1)
    t.style = 'Table Grid'
    c = t.rows[0].cells[0]
    O._shade(c, 'FFF9E8')
    c.text = ''
    for i, ln in enumerate(brief):
        p = c.paragraphs[0] if i == 0 else c.add_paragraph()
        O._font_run(p.add_run(ln), 10.5, i == 0)
    doc.add_paragraph()
    O.h(doc, 'PII-এর তালিকা')
    O.table(doc, ['যা পেলাম', 'শ্রেণি', 'ঝুঁকি', 'মাস্ক করার পর'], [], [5, 3.5, 4.5, 4], blank_rows=8)
    O.h(doc, 'সংমিশ্রণের ঝুঁকি — আলাদাভাবে নিরীহ, একসাথে শনাক্তযোগ্য', 11, O.INK)
    O.answer_box(doc, 4)
    O.h(doc, 'মাস্ক করা ব্রিফ', 11, O.INK)
    O.answer_box(doc, 6)
    O.h(doc, 'রেফারেন্স — PII-এর শ্রেণি (Day 19)')
    O.table(doc, *lt(19, 'শ্রেণি', 'উদাহরণ'), widths=[5, 12], size=9.5)
    body = sec_body(19, 'ফ্রিল্যান্সারের ডেটা')
    items = [L.plain(m) for m in re.findall(r'^- \[ \] (.+)$', body, re.M)]
    O.h(doc, 'আমার Data Protection চেকলিস্ট — আমি এখন কোথায়')
    O.table(doc, ['পয়েন্ট', 'আমি এখন কোথায়', 'পরের পদক্ষেপ'], [[x, '', ''] for x in items], [8, 4, 5])
    O.h(doc, 'AI-ব্যবহার ঘোষণা — বাংলা ও ইংরেজি')
    O.answer_box(doc, 4, 'বাংলা')
    O.answer_box(doc, 4, 'English')
    O.note(doc, 'এমন কিছু লিখবেন না যা আপনি মানতে পারবেন না।')
    doc.save(out('Day19-Sample-Client-Brief-PII-and-Checklist.docx'))
    return [('Day19-Sample-Client-Brief-PII-and-Checklist.docx', 'নমুনা ক্লায়েন্ট ব্রিফ (PII অনুশীলন)',
             'কাল্পনিক PII-সহ ব্রিফ, মাস্কিং ছক, ৯ পয়েন্টের Data Protection চেকলিস্ট ও AI-ব্যবহার ঘোষণা')]


# ------------------------------------------------------------------ Day 20
@day(20)
def d20(out):
    wb = O.new_book()
    hd, rows = lt(20, 'কলাম', 'ধরন', 'উদাহরণ')
    cols = [r[0] for r in rows]
    O.readme(wb, 'Day 20 — ব্যবসার ডেটা শিট (JS-20)', [
        'কলামগুলো Day 20-এর "একটা শিটের নকশা" ছক থেকে: ' + ' · '.join(cols),
        '• "ডেটা" শিটে পণ্য ও মাধ্যম ড্রপডাউন থেকে বাছুন; "মোট" নিজে হিসাব হয়।',
        '• "পণ্য তালিকা" শিটে নিজের পণ্যের নাম বসালে ড্রপডাউনে চলে আসবে।',
        '• "গ্রাহক (PII)" আলাদা শিট — নাম ও ফোন শুধু এখানে, ডেটা শিটে শুধু গ্রাহক কোড।',
        '• "ড্যাশবোর্ড" শিটের ৫টা সংখ্যা নিজে হিসাব হয়।',
        'অন্তত ১০ সারি বাস্তব বা নমুনা ডেটা তুলুন।'])
    wsP = wb.create_sheet('পণ্য তালিকা')
    for k, v in (('A1', 'পণ্য/সেবা'), ('B1', 'মোট পরিমাণ (নিজে হিসাব হয়)')):
        wsP[k] = v
        wsP[k].font = O.xfont(11, True, 'FFFFFF')
        wsP[k].fill = PatternFill('solid', fgColor=O.B1)
    names = ['চা', 'কফি', 'শিঙাড়া', 'সমুচা', 'কেক']
    for i in range(2, 31):
        wsP.cell(row=i, column=1, value=names[i - 2] if i - 2 < len(names) else None).fill = PatternFill('solid', fgColor='FBFBFF')
        wsP.cell(row=i, column=2, value="=IF(A%d=\"\",\"\",SUMIF('ডেটা'!$B$2:$B$51,A%d,'ডেটা'!$C$2:$C$51))" % (i, i))
    wsP.column_dimensions['A'].width = 24
    wsP.column_dimensions['B'].width = 26
    from openpyxl.worksheet.datavalidation import DataValidation
    ws = wb.create_sheet('ডেটা', 1)
    ws.sheet_view.showGridLines = False
    for i, h in enumerate(cols, 1):
        c = ws.cell(row=1, column=i, value=h)
        c.font = O.xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B1)
    ex = [dt.date(2026, 8, 20), 'চা', 25, 10, None, 'C-001', 'দোকান', 'ঈদের অর্ডার']
    for r in range(2, 52):
        for ci in range(1, len(cols) + 1):
            c = ws.cell(row=r, column=ci, value=ex[ci - 1] if r == 2 and ci != 5 else None)
            c.border = O.BOX
            c.font = O.xfont(10.5)
        ws.cell(row=r, column=1).number_format = 'yyyy-mm-dd'
        ws.cell(row=r, column=5, value='=IF(AND(C%d<>"",D%d<>""),C%d*D%d,"")' % (r, r, r, r)).number_format = '#,##0'
    dv1 = DataValidation(type='list', formula1="='পণ্য তালিকা'!$A$2:$A$30", allow_blank=True)
    dv2 = DataValidation(type='list', formula1='"দোকান,ফোন,ফেসবুক"', allow_blank=True)
    ws.add_data_validation(dv1)
    ws.add_data_validation(dv2)
    dv1.add('B2:B51')
    dv2.add('G2:G51')
    for col, w in zip('ABCDEFGH', (13, 16, 10, 10, 11, 12, 12, 24)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = 'A2'
    O.sheet(wb, 'গ্রাহক (PII)', 'গ্রাহকের ব্যক্তিগত তথ্য — আলাদা শিট',
            'এই শিট কারো সাথে শেয়ার করবেন না, AI-তে পেস্ট করবেন না। ডেটা শিটে শুধু গ্রাহক কোড যায়।',
            ['গ্রাহক কোড', 'নাম', 'ফোন', 'ঠিকানা/এলাকা', 'নোট'], [], [12, 20, 16, 24, 24], blank=15)
    wd = wb.create_sheet('ড্যাশবোর্ড', 2)
    wd.sheet_view.showGridLines = False
    wd['A1'] = 'ড্যাশবোর্ড — ৫টা মূল সংখ্যা'
    wd['A1'].font = O.xfont(15, True, O.B1)
    wd.column_dimensions['A'].width = 34
    wd.column_dimensions['B'].width = 20
    O.label_value(wd, 3, [
        ('মোট বিক্রয় (টাকা)', "=SUM('ডেটা'!E2:E51)", '#,##0'),
        ('মোট অর্ডার', "=COUNT('ডেটা'!C2:C51)"),
        ('গড় অর্ডারের মূল্য', '=IF(B4>0,B3/B4,0)', '#,##0'),
        ('সবচেয়ে বেশি বিক্রীত পণ্য (পরিমাণে)', "=IF(MAX('পণ্য তালিকা'!B2:B30)=0,\"\",INDEX('পণ্য তালিকা'!A2:A30,MATCH(MAX('পণ্য তালিকা'!B2:B30),'পণ্য তালিকা'!B2:B30,0)))"),
        ('ফেসবুক থেকে বিক্রয়ের অংশ', "=IF(B3>0,SUMIF('ডেটা'!G2:G51,\"ফেসবুক\",'ডেটা'!E2:E51)/B3,0)", '0%'),
    ])
    hd2, rows2 = lt(20, 'অংশ', 'কী', 'দৈর্ঘ্য')
    O.sheet(wb, 'পণ্যের বিবরণ', 'পণ্যের বিবরণ — কাঠামো ধরে লিখুন', 'Feature নয়, Benefit লিখুন।',
            hd2 + ['আমার লেখা'], [r + [''] for r in rows2], [18, 34, 14, 60], blank=0)
    wb.save(out('Day20-Business-Data-Sheet-and-Dashboard.xlsx'))
    return [('Day20-Business-Data-Sheet-and-Dashboard.xlsx', 'ব্যবসার ডেটা শিট ও ড্যাশবোর্ড',
             'পাঠের নকশায় ড্রপডাউনসহ ডেটা শিট, আলাদা PII শিট, ৫ সংখ্যার ড্যাশবোর্ড ও পণ্যের বিবরণের ছক')]


# ------------------------------------------------------------------ Day 21
@day(21)
def d21(out):
    wb = O.new_book()
    hd, rows = lt(21, 'প্রয়োগ', 'সহজ?', 'প্রভাব?')
    lv = {'সহজ': 3, 'মাঝারি': 2, 'কঠিন': 1, 'বেশি': 3, 'কম': 1}
    O.sheet(wb, '২×২ ম্যাট্রিক্স', 'AI সুযোগ — ২×২ ম্যাট্রিক্স',
            'প্রতিটা প্রয়োগে সহজতা ও প্রভাব ১–৩ দিন (৩ = সহজ / বেশি প্রভাব)। ঘর নিজে বের হয়। প্রথম সারিগুলো পাঠের নমুনা — নিজের ৮টা প্রয়োগ নিচে বসান।',
            ['প্রয়োগ', 'সহজতা (১–৩)', 'প্রভাব (১–৩)', 'ঘর', 'পাঠের সিদ্ধান্ত / আমার সিদ্ধান্ত'],
            [[r[0], lv.get(r[1], 2), lv.get(r[2], 2), None, r[3]] for r in rows], [36, 13, 13, 30, 28], blank=8,
            formulas={4: '=IF(OR(B{r}="",C{r}=""),"",IF(AND(B{r}>=2,C{r}>=3),"আগে করুন (সহজ + বেশি প্রভাব)",IF(C{r}>=3,"পরিকল্পনা করুন (বেশি প্রভাব)",IF(B{r}>=2,"দ্রুত লাভ, ছোট","এখন না"))))'},
            lists={2: ['1', '2', '3'], 3: ['1', '2', '3']})
    hd, rows = lt(21, 'শর্ত', 'প্রশ্ন', 'না থাকলে কী')
    ws, f, l = O.sheet(wb, 'AI-Readiness', 'AI-Readiness — চার স্তম্ভে স্কোর',
                       'প্রতিটা স্তম্ভে ১–৫ স্কোর দিন, যুক্তিসহ। সবচেয়ে কম স্কোরটাই আপনার ৩০ দিনের পরিকল্পনার বিষয়।',
                       hd + ['স্কোর (১–৫)', 'যুক্তি'], [r + ['', ''] for r in rows], [20, 34, 30, 12, 40], blank=0,
                       lists={4: list('12345')})
    O.label_value(ws, l + 2, [('মোট (২০-এ)', '=SUM(D%d:D%d)' % (f, l)),
                              ('সবচেয়ে বড় ফাঁক', '=IFERROR(INDEX(A%d:A%d,MATCH(MIN(D%d:D%d),D%d:D%d,0)),"")' % (f, l, f, l, f, l))])
    O.sheet(wb, '৩০ দিনের পরিকল্পনা', 'সবচেয়ে বড় ফাঁক পূরণের ৩০ দিন',
            'সপ্তাহভিত্তিক কাজ, প্রতিটার মাপার উপায়সহ।', ['সপ্তাহ', 'কী করব', 'কীভাবে বুঝব হয়েছে', 'অবস্থা'],
            [['১', '', '', ''], ['২', '', '', ''], ['৩', '', '', ''], ['৪', '', '', '']], [10, 44, 34, 14], blank=0,
            lists={4: ['শুরু হয়নি', 'চলছে', 'শেষ']})
    O.sheet(wb, 'গ্রাহক মতামত', 'গ্রাহক মতামত থেকে ৩টা সমাধানযোগ্য সমস্যা',
            'প্রতিটার সাথে প্রকৃত উদ্ধৃতি, আর Day 22–29-এর কোন দক্ষতা লাগবে।',
            ['সমস্যা', 'প্রকৃত উদ্ধৃতি', 'উৎস (নোটবুকের সূত্র)', 'কোন দিনের দক্ষতা লাগবে'], [], [30, 44, 24, 22], blank=3)
    wb.save(out('Day21-AI-Opportunity-Matrix-and-Readiness.xlsx'))
    return [('Day21-AI-Opportunity-Matrix-and-Readiness.xlsx', 'AI সুযোগ ম্যাট্রিক্স ও Readiness',
             '২×২ ম্যাট্রিক্সে ঘর নিজে বের হয়, চার স্তম্ভের স্কোর, ৩০ দিনের পরিকল্পনা ও গ্রাহক মতামতের ছক')]


# ------------------------------------------------------------------ Day 22
@day(22)
def d22(out):
    doc = O.new_doc('Brand Kit ও ডিজাইন মাপের কার্ড', 'Day 22 · Canva', 'রঙের hex কোড এখানে লিখে রাখুন — Canva ছাড়াও লাগবে।')
    O.h(doc, 'Brand Kit — পাঁচ উপাদান')
    hd, rows = lt(22, 'উপাদান', 'কী রাখবেন')
    O.table(doc, hd + ['আমার Brand Kit'], [r + [''] for r in rows], [3.5, 6.5, 7])
    O.table(doc, ['রঙ', 'নাম', 'Hex কোড', 'কোথায় ব্যবহার (৬০-৩০-১০)'],
            [['প্রধান ১', '', '#', '৬০%'], ['প্রধান ২', '', '#', '৩০%'], ['উচ্চারণ', '', '#', '১০%']], [3, 4, 4, 6])
    O.h(doc, 'মুখস্থ রাখার মাপ')
    O.table(doc, *lt(22, 'প্ল্যাটফর্ম', 'মাপ (px)', 'অনুপাত'), widths=[7, 5, 5])
    O.h(doc, 'প্রিন্ট বনাম ডিজিটাল')
    O.table(doc, *lt(22, 'বিষয়', 'ডিজিটাল', 'প্রিন্ট'), widths=[4, 6.5, 6.5], size=9.5)
    O.h(doc, 'ফ্লায়ারের ছয় অংশ')
    O.table(doc, *lt(22, '#', 'অংশ', 'নিয়ম'), widths=[1.2, 4, 11.8], size=9.5)
    O.h(doc, 'যাচাই তালিকা — প্রতিটা ডিজাইনে')
    js = L.job_sheet(L.load(22)['content'])
    items = [x.replace('☐ ', '') for s in js['steps'] for x in s[1:]]
    O.checklist(doc, items)
    doc.save(out('Day22-Brand-Kit-and-Design-Size-Card.docx'))
    return [('Day22-Brand-Kit-and-Design-Size-Card.docx', 'Brand Kit ও মাপের কার্ড',
             'পাঁচ উপাদানের Brand Kit, hex কোডের ঘর, মাপ, প্রিন্ট-ডিজিটাল পার্থক্য, ফ্লায়ারের অংশ ও যাচাই তালিকা')]


# ------------------------------------------------------------------ Day 23
@day(23)
def d23(out):
    rows = [['পণ্যের নাম', 'দাম', 'অফার', 'বিবরণ']]
    items = [('হাতে বোনা নকশি কাঁথা', '২,৫০০', '১০% ছাড়', 'খাঁটি সুতি, হাতের কাজ'),
             ('মাটির ফুলদানি', '৪৫০', '২টায় ১টা ফ্রি', 'নেত্রকোনার কুমারপাড়ার তৈরি'),
             ('জামদানি ওড়না', '১,২০০', 'ফ্রি ডেলিভারি', 'নরম, হালকা'),
             ('বাঁশের ঝুড়ি সেট', '৮০০', '১৫% ছাড়', '৩টা ভিন্ন মাপ'),
             ('খেজুরের গুড় (১ কেজি)', '৩৫০', 'নতুন মৌসুম', 'ভেজালমুক্ত'),
             ('পাটের ব্যাগ', '৩০০', '৩টায় ৭৫০', 'পরিবেশবান্ধব'),
             ('হাতের তৈরি সাবান', '১৫০', '৫টায় ৬০০', 'প্রাকৃতিক উপাদান'),
             ('নকশি পিঠার ছাঁচ', '২০০', 'উৎসবের অফার', 'কাঠের তৈরি'),
             ('শীতল পাটি', '১,৮০০', '১০% ছাড়', 'সিলেটের মুর্তা বেত'),
             ('তালপাতার পাখা', '১২০', '২টায় ২০০', 'রঙিন নকশা')]
    rows += [list(x) for x in items]
    p = out('Day23-Canva-Bulk-Create-Sample.csv')
    with open(p, 'w', encoding='utf-8-sig', newline='') as fh:
        csv.writer(fh).writerows(rows)
    wb = O.new_book()
    O.sheet(wb, 'ব্যানার সেট', 'একটা বিজ্ঞাপন ধারণা — ৫ মাপে ব্যানার',
            'Resize করার পর প্রতিটা মাপ খুলে যাচাই ও সংশোধন করুন।',
            lt(23, 'ধরন', 'মাপ (px)')[0] + ['বানিয়েছি?', 'যাচাই ও সংশোধন — কী ঠিক করলাম'],
            [r + ['', ''] for r in lt(23, 'ধরন', 'মাপ (px)')[1]], [26, 16, 12, 44], blank=0,
            lists={3: ['হ্যাঁ', 'না']})
    O.sheet(wb, 'Marketing Strategy', 'এক পৃষ্ঠার Marketing Strategy',
            'কোন সম্পদ কোন চ্যানেলে, কখন, কী মাপবেন।',
            ['সম্পদ (ডিজাইন/ভিডিও)', 'চ্যানেল', 'কখন', 'লক্ষ্য', 'কী মাপবেন'], [], [28, 18, 16, 26, 26], blank=8)
    wb.save(out('Day23-Banner-Set-and-Marketing-Plan.xlsx'))
    return [('Day23-Canva-Bulk-Create-Sample.csv', 'Bulk Create-এর নমুনা CSV',
             '১০টা পণ্যের নাম, দাম ও অফার — Canva-র Bulk Create-এ আপলোড করে এক ধাপে ১০টা ডিজাইন'),
            ('Day23-Banner-Set-and-Marketing-Plan.xlsx', 'ব্যানার সেট ও Marketing Strategy',
             'পাঠের মাপ ধরে ৫ মাপের ব্যানারের যাচাই ছক আর এক পৃষ্ঠার কৌশল')]


# ------------------------------------------------------------------ Day 24
@day(24)
def d24(out):
    wb = O.new_book()
    hd, rows = lt(24, 'নিয়ন্ত্রণ', 'কী বদলায়', 'অতিরিক্ত দিলে')
    ctr = [r[0] for r in rows]
    recs = []
    for ph in ('পণ্যের ছবি', 'মানুষের ছবি', 'স্থানের ছবি'):
        recs.append([ph, 'Crop', '', ''])
        recs += [['', c, '', ''] for c in ctr]
    O.sheet(wb, 'সম্পাদনা লগ', 'Crop + ৫টা Adjust — কতটা, কেন',
            'JS-24 ধাপ ৩–৪: সঠিক ক্রমে প্রয়োগ করুন, আগে-পরে পাশাপাশি সংরক্ষণ করুন।',
            ['ছবি', 'নিয়ন্ত্রণ', 'কতটা বদলালাম', 'কেন'], recs, [16, 18, 18, 50], blank=0)
    O.sheet(wb, 'রেফারেন্স', 'পাঁচ নিয়ন্ত্রণ — কী বদলায়, অতিরিক্ত দিলে কী হয় (Day 24)', '',
            hd, rows, [18, 36, 36], blank=0)
    wb.save(out('Day24-Photo-Edit-Log.xlsx'))
    return [('Day24-Photo-Edit-Log.xlsx', 'ছবি সম্পাদনার লগ',
             'তিন ছবির Crop ও পাঁচ Adjust কতটা ও কেন — সাথে পাঁচ নিয়ন্ত্রণের রেফারেন্স')]


# ------------------------------------------------------------------ Day 26
@day(26)
def d26(out):
    wb = O.new_book()
    hd, rows = lt(26, 'অংশ', 'সময়', 'কাজ')
    O.sheet(wb, 'স্ক্রিপ্ট', '৪৫ সেকেন্ডের স্ক্রিপ্ট — পাঁচ অংশ, টাইমস্ট্যাম্পসহ', 'প্রতিটা অংশের লেখা আর আমার টাইমস্ট্যাম্প।',
            hd + ['আমার টাইমস্ট্যাম্প', 'স্ক্রিপ্ট (যা বলা/দেখানো হবে)'], [r + ['', ''] for r in rows], [16, 12, 34, 16, 56], blank=0)
    hd, rows = lt(26, 'দৃশ্য', 'সময়', 'ভিজ্যুয়াল')
    O.sheet(wb, 'স্টোরিবোর্ড', 'ছয়-কলামের স্টোরিবোর্ড', 'কাগজে বানানোর আগে বা পরে এখানে তুলে রাখুন। প্রথম সারি পাঠের উদাহরণ।',
            hd, rows, [8, 10, 30, 26, 30, 20], blank=10, example=True)
    O.sheet(wb, 'প্ল্যাটফর্মের মাপ', 'প্ল্যাটফর্ম অনুযায়ী অনুপাত ও দৈর্ঘ্য (Day 26)', '',
            *lt(26, 'প্ল্যাটফর্ম', 'অনুপাত', 'আদর্শ দৈর্ঘ্য'), widths=[22, 14, 22], blank=0)
    wb.save(out('Day26-Video-Script-and-Storyboard.xlsx'))
    return [('Day26-Video-Script-and-Storyboard.xlsx', 'ভিডিও স্ক্রিপ্ট ও স্টোরিবোর্ড',
             'পাঁচ অংশের স্ক্রিপ্ট, ছয়-কলামের স্টোরিবোর্ড আর প্ল্যাটফর্মের অনুপাত-দৈর্ঘ্য')]


# ------------------------------------------------------------------ Day 27
@day(27)
def d27(out):
    wb = O.new_book()
    hd, rows = lt(27, 'পর্যায়', 'দর্শক কে')
    O.sheet(wb, 'চার-পর্যায় ক্যাম্পেইন', 'চার-পর্যায়ের ভিডিও ক্যাম্পেইন',
            'প্রথম সারিগুলো পাঠের কাঠামো — "আমার ভিডিওর স্ক্রিপ্ট" কলামে নিজের চারটা লিখুন।',
            hd + ['আমার ভিডিওর স্ক্রিপ্ট', 'বানানো হয়েছে?'], [r + ['', ''] for r in rows],
            [16, 18, 22, 12, 18, 16, 50, 14], blank=0, lists={8: ['হ্যাঁ', 'না']})
    hd, rows = lt(27, 'মেট্রিক', 'কী বলে')
    O.sheet(wb, 'অ্যানালিটিক্স', 'ভিডিও অ্যানালিটিক্স — সংখ্যা দেখে সিদ্ধান্ত',
            'প্রকাশিত ভিডিওর সংখ্যা বসান, তারপর একটা ডেটা-ভিত্তিক সিদ্ধান্ত ও সফলতার মাপকাঠি লিখুন।',
            hd + ['আমার ভিডিওর সংখ্যা', 'আমার সিদ্ধান্ত'], [r + ['', ''] for r in rows], [18, 32, 34, 16, 40], blank=0)
    wb.save(out('Day27-Video-Campaign-and-Analytics.xlsx'))
    return [('Day27-Video-Campaign-and-Analytics.xlsx', 'ভিডিও ক্যাম্পেইন ও অ্যানালিটিক্স',
             'চার-পর্যায়ের ক্যাম্পেইন পরিকল্পনা আর পাঁচ মেট্রিক দেখে অপ্টিমাইজেশনের সিদ্ধান্ত')]


# ------------------------------------------------------------------ Day 28
@day(28)
def d28(out):
    doc = O.new_doc('ভয়েসওভার স্ক্রিপ্ট শিট', 'Day 28 · ElevenLabs', 'ফ্রি ক্রেডিট বাঁচাতে স্ক্রিপ্ট চূড়ান্ত না করে generate করবেন না।')
    O.h(doc, 'লেখার ভাষা থেকে বলার ভাষা')
    O.table(doc, *lt(28, 'যা লিখেছেন', 'যা লেখা উচিত'), widths=[8.5, 8.5], size=9.5)
    O.h(doc, 'আমার ভয়েসওভার স্ক্রিপ্ট — সংখ্যা শব্দে, বিরতি চিহ্নিত')
    O.answer_box(doc, 8, 'জোরে পড়ে যেখানে আটকান, সেখানে সংশোধন করুন')
    O.h(doc, 'একই স্ক্রিপ্ট — তিন সেটিং')
    hd, rows = lt(28, 'সেটিং', 'কম মানে')
    O.table(doc, ['সেটিং', 'সংস্করণ ক', 'সংস্করণ খ', 'সংস্করণ গ'], [[r[0], '', '', ''] for r in rows], [5, 4, 4, 4])
    O.fields(doc, ['সেরাটা', 'কেন'])
    O.h(doc, 'তিন উদ্দেশ্য — সুর ও গতি')
    O.table(doc, *lt(28, 'উদ্দেশ্য', 'সুর', 'গতি'), size=9.5)
    O.h(doc, 'Voice cloning — আমার ৫ লাইনের নীতি')
    O.answer_box(doc, 5)
    doc.save(out('Day28-Voiceover-Script-Sheet.docx'))
    return [('Day28-Voiceover-Script-Sheet.docx', 'ভয়েসওভার স্ক্রিপ্ট শিট',
             'লেখা→বলার ভাষা, তিন সেটিংয়ের তুলনা, উদ্দেশ্য অনুযায়ী সুর-গতি ও cloning নীতির জায়গা')]


# ------------------------------------------------------------------ Day 29
@day(29)
def d29(out):
    doc = O.new_doc('পডকাস্ট পর্বের রান-শিট', 'Day 29 · JS-29', 'cold open থেকে outro পর্যন্ত — পাঠের কাঠামো ধরে।')
    O.fields(doc, ['পর্বের নাম', 'অতিথি/কণ্ঠ', 'দৈর্ঘ্য'])
    hd, rows = lt(29, 'অংশ', 'সময়', 'কাজ')
    O.table(doc, hd + ['আমার স্ক্রিপ্ট/নোট'], [r + [''] for r in rows], [3, 2.5, 5, 6.5])
    O.h(doc, 'অডিও মানের পাঁচ শর্ত')
    O.checklist(doc, ['%s — %s' % (r[0], r[1]) for r in lt(29, 'শর্ত', 'কেন')[1]])
    O.h(doc, 'প্রতিটা ধাপে কত সময় লাগল')
    hd, rows = lt(29, 'ধাপ', 'প্রথমবার', 'দক্ষ হলে')
    O.table(doc, hd + ['আমার সময়'], [r + [''] for r in rows], [6, 3.5, 3.5, 4])
    doc.save(out('Day29-Podcast-Run-Sheet.docx'))
    return [('Day29-Podcast-Run-Sheet.docx', 'পডকাস্ট রান-শিট',
             'পর্বের প্রতিটা অংশের সময় ও স্ক্রিপ্ট, অডিও মানের পাঁচ শর্ত আর সময়ের হিসাব')]


# ------------------------------------------------------------------ Day 30
@day(30)
def d30(out):
    doc = O.new_doc('বিক্রয় কিট — কথোপকথন, আপত্তি, যাত্রা ও প্রস্তাবপত্র', 'Day 30 · JS-30', 'গ্রাহক ৭০% কথা বলবেন, আপনি ৩০%।')
    O.h(doc, 'বিক্রয় কথোপকথনের ছয় ধাপ')
    hd, rows = lt(30, 'ধাপ', 'কাজ', 'আনুমানিক সময়')
    O.table(doc, hd + ['আমি যা বলব'], [r + [''] for r in rows], [3, 5, 3, 6])
    O.h(doc, 'ছয়টা Discovery প্রশ্ন — আমার সেবার জন্য')
    O.table(doc, ['#', 'প্রশ্ন'], [[L.bn(i), ''] for i in range(1, 7)], [1.2, 15.8])
    O.h(doc, 'পাঁচটা আপত্তির নিরসন — ৪ ধাপে')
    hd, rows = lt(30, 'আপত্তি', 'পিছনের প্রকৃত অর্থ')
    O.table(doc, ['আপত্তি', 'প্রকৃত অর্থ', 'আমার ৪-ধাপের উত্তর', 'যা বলব না'],
            [[r[0], r[1], '', ''] for r in rows], [3.5, 4, 6, 3.5], size=9.5)
    O.h(doc, 'গ্রাহক যাত্রা — ৫ পর্যায়')
    hd, rows = lt(30, 'পর্যায়', 'গ্রাহক কী করছেন')
    O.table(doc, hd + ['আমার ব্যবসায় ঘর্ষণ', 'কোন সেবা সমাধান করবে'], [r + ['', ''] for r in rows], [2.5, 3.5, 3.5, 4, 3.5], size=9.5)
    O.h(doc, 'প্রস্তাবপত্র — সাত অংশ')
    for r in lt(30, '#', 'অংশ', 'কী থাকবে')[1]:
        O.h(doc, '%s. %s' % (r[0], r[1]), 11, O.INK)
        O.answer_box(doc, 3, r[2])
    doc.save(out('Day30-Sales-Kit-and-Proposal.docx'))
    return [('Day30-Sales-Kit-and-Proposal.docx', 'বিক্রয় কিট ও প্রস্তাবপত্র',
             'ছয় ধাপের কথোপকথন, ৬ discovery প্রশ্ন, ৫ আপত্তি, গ্রাহক যাত্রা ও সাত অংশের প্রস্তাবপত্র')]


# ------------------------------------------------------------------ Day 31
@day(31)
def d31(out):
    wb = O.new_book()
    hd, rows = lt(31, 'ঝুঁকি', 'সম্ভাবনা (১–৩)')
    O.sheet(wb, 'ঝুঁকি রেজিস্টার', 'Risk Register — স্কোর = সম্ভাবনা × প্রভাব',
            '৬ বা বেশি: আজই ব্যবস্থা · ৩–৪: এই মাসে · ১–২: নজরে রাখুন। প্রতিটার নাম-ধরা মালিক আর কাজের ভাষায় প্রতিরোধ। প্রথম সারিগুলো পাঠের উদাহরণ।',
            hd + ['কখন'], [[r[0], num(r[1]), num(r[2]), None, r[4], r[5], None] for r in rows], [34, 14, 14, 10, 44, 18, 16],
            blank=8, lists={2: ['1', '2', '3'], 3: ['1', '2', '3']},
            formulas={4: '=IF(OR(B{r}="",C{r}=""),"",B{r}*C{r})',
                      7: '=IF(D{r}="","",IF(D{r}>=6,"আজই",IF(D{r}>=3,"এই মাসে","নজরে রাখুন")))'})
    hd, rows = lt(31, '#', 'প্রশ্ন', 'কেন গুরুত্বপূর্ণ')
    O.sheet(wb, 'টুল যাচাই', 'টুল নির্বাচনের সাত প্রশ্ন', 'যে প্রশ্নের উত্তর নিশ্চিত নন, "নিশ্চিত নই" দিন।',
            hd + ['উত্তর', 'প্রমাণ/নোট'], [r + ['', ''] for r in rows], [5, 38, 38, 14, 34], blank=0,
            lists={4: ['হ্যাঁ', 'না', 'নিশ্চিত নই']})
    O.sheet(wb, 'উত্তরভাণ্ডার', '১৫টি প্রশ্নের উত্তরভাণ্ডার — AUTO / HUMAN',
            'যে প্রশ্নে টাকা, অভিযোগ বা ব্যক্তিগত তথ্য — HUMAN।', ['#', 'প্রশ্ন', 'উত্তর', 'AUTO/HUMAN'],
            [[L.bn(i), '', '', ''] for i in range(1, 16)], [5, 36, 50, 14], blank=0, lists={4: ['AUTO', 'HUMAN']})
    O.sheet(wb, 'Escalation', 'Escalation List — যে সিদ্ধান্ত AI কখনো নেবে না', 'অন্তত ৬টি।',
            ['#', 'সিদ্ধান্ত', 'কেন মানুষ', 'কার কাছে যাবে'], [[L.bn(i), '', '', ''] for i in range(1, 7)], [5, 36, 36, 20], blank=0)
    hd, rows = lt(31, 'মেট্রিক', 'সংজ্ঞা', 'ভালো দিক')
    O.sheet(wb, 'সাফল্য মেট্রিক', 'পাঁচটি সাফল্য-মেট্রিক — বেসলাইন', 'শুরুর আগে মাপুন, নইলে পরে উন্নতি প্রমাণ করতে পারবেন না।',
            hd + ['বেসলাইন', 'কীভাবে মাপব', 'কবে'], [r + ['', '', ''] for r in rows], [20, 34, 14, 14, 30, 12], blank=0)
    wb.save(out('Day31-Risk-Register-and-AI-Policy-Kit.xlsx'))
    doc = O.new_doc('ব্যবসায়িক AI-নীতি — এক পৃষ্ঠা', 'Day 31 · পাঁচ স্তম্ভ', 'প্রতিটা স্তম্ভে ২–৩ বাক্য, কাজের ভাষায় — যা মানা যাচাই করা যায়।')
    O.fields(doc, ['প্রতিষ্ঠান', 'কার্যকর তারিখ', 'নীতির মালিক'])
    for p in L.bold_leads(sec_body(31, 'AI-নীতি'))[:5]:
        O.h(doc, p, 11.5, O.INK)
        O.answer_box(doc, 3)
    doc.save(out('Day31-AI-Policy-One-Page.docx'))
    return [('Day31-Risk-Register-and-AI-Policy-Kit.xlsx', 'Risk Register ও নীতি কিট',
             'স্কোর ও "কখন" নিজে হিসাব হয়; টুলের ৭ প্রশ্ন, ১৫ প্রশ্নের AUTO/HUMAN ভাণ্ডার, Escalation ও মেট্রিক'),
            ('Day31-AI-Policy-One-Page.docx', 'এক পৃষ্ঠার AI-নীতি', 'পাঁচ স্তম্ভ ধরে লেখার ছক')]


# ------------------------------------------------------------------ Day 32
@day(32)
def d32(out):
    wb = O.new_book()
    hd, rows = lt(32, 'ধাপ', 'ঘটনা', 'কে করে')
    O.sheet(wb, 'Sales Automation', 'সাত ধাপের Sales Automation Workflow',
            'প্রথম সারিগুলো পাঠের উদাহরণ — নিজের ব্যবসার জন্য অভিনেতা ও শর্তসহ নিচে লিখুন।',
            hd + ['শর্ত (কখন হবে / থামবে)'], [r + [''] for r in rows], [8, 30, 16, 36, 30], blank=7, example=True)
    O.sheet(wb, 'হারানোর কারণ', 'থামার নিয়ম ও হারানোর কারণের ছক', 'প্রতিটা হারানো লিড এক লাইনে।',
            ['তারিখ', 'লিড (কোড)', 'কোন ধাপে থামল', 'হারানোর কারণ', 'শিক্ষা'], [], [12, 14, 18, 26, 36], blank=12,
            lists={4: ['দাম', 'সময়', 'বিশ্বাস', 'প্রয়োজন নেই', 'উত্তর নেই', 'অন্য কেউ']})
    O.sheet(wb, 'ফলো-আপ বার্তা', 'তিনটি ফলো-আপ বার্তা — ৬০ শব্দের মধ্যে, opt-out সহ', '',
            ['#', 'কখন', 'বার্তা', 'শব্দসংখ্যা', 'opt-out আছে?'], [['১', '', '', '', ''], ['২', '', '', '', ''], ['৩', '', '', '', '']],
            [5, 14, 60, 12, 14], blank=0, lists={5: ['হ্যাঁ', 'না']})
    wb.save(out('Day32-Sales-Automation-Workflow.xlsx'))
    return [('Day32-Sales-Automation-Workflow.xlsx', 'Sales Automation Workflow',
             'পাঠের সাত ধাপের উদাহরণসহ workflow ছক, হারানোর কারণের লগ আর তিন ফলো-আপ বার্তা')]


# ------------------------------------------------------------------ Day 33
@day(33)
def d33(out):
    wb = O.new_book()
    comments = [
        'ডেলিভারি দুই দিন দেরি হলো, কেউ ফোনও ধরেনি।', 'জামার কাপড় খুব ভালো, আবার অর্ডার করব।',
        'বাহ, অর্ডারের এক সপ্তাহ পর পৌঁছাল — দারুণ দ্রুত সার্ভিস! 🙄', 'দাম একটু বেশি মনে হলো, তবে মান ঠিক আছে।',
        'সাইজ চার্ট মেলেনি, ফেরত দিতে চাই — কীভাবে?', 'প্যাকেজিং সুন্দর, উপহার দেওয়ার মতো।',
        'আমার টাকা কেটে নিয়েছে কিন্তু অর্ডার কনফার্ম হয়নি!!', 'ইনবক্সে মেসেজ দিয়েছি তিন দিন আগে, উত্তর নেই।',
        'রঙ ছবির মতোই এসেছে, ধন্যবাদ।', 'ঠিক আছে।', 'কোয়ালিটি আগের চেয়ে খারাপ হয়েছে।',
        'অসাধারণ! আর একবার যদি ভুল সাইজ পাঠান, পুরো পরিবার নিয়ে অর্ডার দেব। 😒',
        'কুরিয়ারের ছেলেটা খুব ভদ্র ছিল।', 'কাপড় ধোয়ার পর রঙ উঠে গেছে।', 'অফারটা কবে শেষ হবে?',
        'বাচ্চার জন্য কিনেছিলাম, খুব পছন্দ করেছে।', 'ক্যাশ অন ডেলিভারি নেই কেন?',
        'দুইবার অর্ডার দিয়েছি, দুইবারই সময়মতো পেয়েছি।', 'অর্ডার নম্বর দিলাম, তবু ট্র্যাক করতে পারছি না।',
        'পেজে দাম এক, চেকআউটে আরেক — এটা কী?', 'মোটামুটি, আশা আরেকটু বেশি ছিল।', 'আপনাদের সার্ভিস সেরা, সবাইকে বলি।']
    O.sheet(wb, 'মন্তব্য শ্রেণিবিন্যাস', '২২টি গ্রাহক মন্তব্য — শ্রেণিবিন্যাস',
            'মন্তব্যগুলো কাল্পনিক, কয়েকটায় ব্যঙ্গ আছে — AI ব্যঙ্গ প্রায়ই ভুল পড়ে। AI-এর রায় আর আপনার রায় আলাদা কলামে লিখে মিলিয়ে দেখুন।',
            ['#', 'মন্তব্য', 'AI-এর sentiment', 'আমার sentiment', 'মাত্রা (১–৩)', 'জরুরিতা', 'থিম', 'AI ভুল করেছে?'],
            [[L.bn(i), c, '', '', '', '', '', ''] for i, c in enumerate(comments, 1)], [5, 50, 14, 14, 10, 12, 16, 14], blank=3,
            lists={3: ['ইতিবাচক', 'নেতিবাচক', 'নিরপেক্ষ', 'মিশ্র'], 4: ['ইতিবাচক', 'নেতিবাচক', 'নিরপেক্ষ', 'মিশ্র'],
                   5: ['1', '2', '3'], 6: ['জরুরি', 'সাধারণ', 'নয়'],
                   7: ['ডেলিভারি', 'মান', 'দাম', 'যোগাযোগ', 'পেমেন্ট', 'ফেরত', 'প্রশংসা', 'অন্যান্য'], 8: ['হ্যাঁ', 'না']})
    ws, f, l = O.sheet(wb, 'থিম সারাংশ', 'থিম বিশ্লেষণ', 'গণনা নিজে হয়। এই সপ্তাহের একটা সিদ্ধান্ত আর মাপার পরিকল্পনা লিখুন।',
                       ['থিম', 'কতগুলো মন্তব্য', 'নেতিবাচক কতগুলো'],
                       [[t, None, None] for t in ['ডেলিভারি', 'মান', 'দাম', 'যোগাযোগ', 'পেমেন্ট', 'ফেরত', 'প্রশংসা', 'অন্যান্য']],
                       [18, 16, 18], blank=0,
                       formulas={2: "=COUNTIF('মন্তব্য শ্রেণিবিন্যাস'!$G:$G,A{r})",
                                 3: "=COUNTIFS('মন্তব্য শ্রেণিবিন্যাস'!$G:$G,A{r},'মন্তব্য শ্রেণিবিন্যাস'!$D:$D,\"নেতিবাচক\")"})
    O.label_value(ws, l + 2, [('এই সপ্তাহের সিদ্ধান্ত', ''), ('কীভাবে মাপব', '')])
    ws.column_dimensions['B'].width = 50
    O.sheet(wb, 'Sentiment রাউটিং', 'কোন মেজাজে কে, কত দ্রুত (Day 33)', '', *lt(33, 'Sentiment', 'জরুরিতা'),
            widths=[16, 14, 16, 22], blank=0)
    hd, rows = lt(33, 'কলাম', 'কেন')
    O.sheet(wb, 'CRM', '৫-কলামের CRM — ১০টি রেকর্ড',
            'নাম পুরো লিখবেন না — কোড বা আদ্যক্ষর (PII মাস্কিং)।', [r[0] for r in rows], [], [22, 26, 16, 16, 30], blank=10,
            lists={4: ['নতুন', 'আলোচনায়', 'গ্রাহক', 'হারানো']})
    wb.save(out('Day33-Feedback-Classification-and-CRM.xlsx'))
    return [('Day33-Feedback-Classification-and-CRM.xlsx', 'মন্তব্য শ্রেণিবিন্যাস ও CRM',
             '২২টি কাল্পনিক মন্তব্য (ব্যঙ্গসহ) ড্রপডাউনে শ্রেণিবিন্যাস, থিম গণনা, রাউটিং আর ৫-কলামের CRM')]


# ------------------------------------------------------------------ Day 34
@day(34)
def d34(out):
    random.seed(34)
    wb = O.new_book()
    O.readme(wb, 'Day 34 — বিশ্লেষণের অনুশীলন ডেটাসেট (৬২ সারি)', [
        'একটা অনলাইন বইয়ের দোকানের কাল্পনিক অর্ডার। এতে আছে: অসঙ্গত বানান, অতিরিক্ত স্পেস, ডুপ্লিকেট, ফাঁকা ঘর, টেক্সট-সংখ্যা ও একটা আউটলায়ার।',
        'কাজ: ছয়টি পরিষ্কারকরণ কাজ করে প্রতিটা সিদ্ধান্ত "পরিষ্কারকরণ লগ"-এ লিখুন। তারপর দুটো Pivot Table বানান — হাতে, AI ছাড়া।',
        'মোট যোগফল মিলিয়ে দেখুন: পরিষ্কারের আগে ও পরে কত সারি, কত টাকা।',
        SAMPLE])
    ws = wb.create_sheet('ডেটা')
    heads = ['অর্ডার আইডি', 'তারিখ', 'বিভাগ', 'বইয়ের ধরন', 'পরিমাণ', 'একক দাম', 'পেমেন্ট']
    for i, h in enumerate(heads, 1):
        c = ws.cell(row=1, column=i, value=h)
        c.font = O.xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B1)
    divs = ['ঢাকা', 'চট্টগ্রাম', 'ময়মনসিংহ', 'রাজশাহী', 'খুলনা', 'সিলেট']
    kinds = [('উপন্যাস', 320), ('শিশুতোষ', 180), ('একাডেমিক', 450), ('আত্মোন্নয়ন', 280)]
    pays = ['বিকাশ', 'নগদ', 'ক্যাশ অন ডেলিভারি', 'কার্ড']
    rows = []
    for i in range(1, 61):
        k, p = random.choice(kinds)
        rows.append(['B-%04d' % (1000 + i), dt.date(2026, 3, 1) + dt.timedelta(days=random.randint(0, 60)),
                     random.choice(divs), k, random.randint(1, 4), p, random.choice(pays)])
    rows.sort(key=lambda r: r[1])
    rows[4][2] = 'dhaka'
    rows[9][2] = ' ঢাকা'
    rows[13][2] = 'Chattogram'
    rows[18][3] = 'উপন্যাস '
    rows[22][6] = 'bkash'
    rows[26][4] = None
    rows[31][5] = None
    rows[35][4] = '৩'
    rows[40][5] = '320'
    rows[44][4] = 45
    rows.insert(15, list(rows[14]))
    rows.insert(50, list(rows[49]))
    for r, row in enumerate(rows, 2):
        for ci, v in enumerate(row, 1):
            c = ws.cell(row=r, column=ci, value=v)
            c.font = O.xfont(10.5)
            c.border = O.BOX
        ws.cell(row=r, column=2).number_format = 'yyyy-mm-dd'
    for col, w in zip('ABCDEFG', (12, 12, 14, 14, 9, 10, 20)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = 'A2'
    O.sheet(wb, 'পরিষ্কারকরণ লগ', 'পরিষ্কারকরণ লগ — কী, কেন, কতগুলো সারিতে', '',
            ['কাজ', 'কী বদলেছি', 'কেন', 'কতগুলো সারিতে'],
            [[L.strip_num(x), '', '', ''] for x in L.h3s(sec_body(34, 'Data Preprocessing'))[:6]], [26, 34, 34, 14], blank=4)
    O.sheet(wb, 'আউটলায়ার ও যাচাই', 'আউটলায়ার নোট ও যোগফল যাচাই', '',
            ['বিষয়', 'পরিষ্কারের আগে', 'পরিষ্কারের পরে', 'নোট'],
            [['মোট সারি', '', '', ''], ['মোট পরিমাণ', '', '', ''], ['মোট বিক্রয় (টাকা)', '', '', ''],
             ['আউটলায়ার — মুছেছি না রেখেছি, কেন', '', '', '']], [34, 16, 16, 40], blank=0)
    O.sheet(wb, 'তিনটি ফলাফল', 'তিনটি ফলাফল — প্রতিটির সাথে "যা প্রমাণ করে না"', '',
            ['#', 'ফলাফল', 'কোন চার্ট/Pivot থেকে', 'যা প্রমাণ করে না'], [['১', '', '', ''], ['২', '', '', ''], ['৩', '', '', '']],
            [5, 40, 24, 40], blank=0)
    wb.save(out('Day34-Analysis-Practice-Dataset.xlsx'))
    return [('Day34-Analysis-Practice-Dataset.xlsx', 'বিশ্লেষণের অনুশীলন ডেটাসেট',
             '৬২ সারির নোংরা অর্ডার ডেটা (৫০+ সারির শর্ত মেটে), পরিষ্কারকরণ লগ, যোগফল যাচাই ও তিন ফলাফলের ছক')]


# ------------------------------------------------------------------ Day 35
@day(35)
def d35(out):
    wb = O.new_book()
    hd, rows = lt(35, 'উৎস', 'সাল', 'গবেষণা প্রশ্ন')
    O.sheet(wb, 'Literature Matrix', 'Literature Review Matrix — তিনটি উৎস',
            'প্রতিটা উৎসের লিংক ও অ্যাক্সেসের তারিখ "উৎস যাচাই" শিটে লিখুন।', hd, [], [22, 8, 26, 20, 30, 26, 26], blank=5)
    O.sheet(wb, 'একমত-দ্বিমত-ফাঁক', 'উৎসগুলো কোথায় একমত, কোথায় দ্বিমত, কোথায় ফাঁক', '',
            ['ধরন', 'কী', 'কোন উৎস'], [['একমত', '', ''], ['দ্বিমত', '', ''], ['ফাঁক', '', '']], [14, 50, 24], blank=3,
            lists={1: ['একমত', 'দ্বিমত', 'ফাঁক']})
    hd, rows = lt(35, 'শর্ত', 'মানে')
    O.sheet(wb, 'হাইপোথিসিস', '৫টি হাইপোথিসিস — শর্ত মেনে',
            'শর্তগুলো Day 35 থেকে: ' + ' · '.join(r[0] for r in rows),
            ['#', 'হাইপোথিসিস'] + [r[0] + '?' for r in rows] + ['কীভাবে পরীক্ষা করব'],
            [[L.bn(i), ''] + [''] * len(rows) + [''] for i in range(1, 6)], [5, 44] + [12] * len(rows) + [34], blank=0,
            lists={3 + i: ['হ্যাঁ', 'না'] for i in range(len(rows))})
    O.sheet(wb, 'উৎস যাচাই', 'উৎস যাচাইয়ের প্রমাণ', '', ['উৎস', 'লিংক', 'অ্যাক্সেসের তারিখ', 'উৎসটা আসলেই আছে?'],
            [], [30, 44, 16, 16], blank=6, lists={4: ['হ্যাঁ', 'না']})
    O.sheet(wb, 'হাতে-যাচাই', 'ADA-এর তিনটি সংখ্যা Sheets-এ মিলিয়ে দেখা', '',
            ['ADA যা বলেছে', 'Sheets-এ আমার হিসাব', 'মিলেছে?', 'গরমিলের কারণ'], [], [30, 26, 12, 40], blank=3,
            lists={3: ['হ্যাঁ', 'না']})
    wb.save(out('Day35-Literature-Matrix-and-Hypotheses.xlsx'))
    return [('Day35-Literature-Matrix-and-Hypotheses.xlsx', 'Literature Matrix ও হাইপোথিসিস',
             'পাঠের সাত কলামের matrix, একমত-দ্বিমত-ফাঁক, শর্ত-যাচাইসহ ৫ হাইপোথিসিস ও উৎস-প্রমাণ')]


# ------------------------------------------------------------------ Day 36
@day(36)
def d36(out):
    wb = O.new_book()
    cats = ['আয় আনে', 'প্রয়োজনীয় কিন্তু আয় আনে না', 'স্বয়ংক্রিয় করা যায়', 'বাদ দেওয়া যায়']
    ws, f, l = O.sheet(wb, 'সময় নিরীক্ষা', 'সাত দিনের সময় নিরীক্ষা — প্রতি ৩০ মিনিটে এক লাইন',
                       'প্রতিটা লাইন = ৩০ মিনিট। সপ্তাহ শেষে চার ভাগে ভাগ করুন — তৃতীয় ভাগটাই অটোমেশনের তালিকা।',
                       ['তারিখ', 'সময়', 'কাজ', 'ভাগ'], [], [12, 10, 44, 30], blank=200, lists={4: cats})
    r = 4
    ws.cell(row=r - 1, column=6, value='সারাংশ').font = O.xfont(12, True, O.B1)
    for i, cname in enumerate(cats):
        ws.cell(row=r + i, column=6, value=cname).font = O.xfont(10.5)
        ws.cell(row=r + i, column=7, value='=COUNTIF(D%d:D%d,F%d)*0.5' % (f, l, r + i)).number_format = '0.0" ঘণ্টা"'
    ws.column_dimensions['F'].width = 30
    ws.column_dimensions['G'].width = 14
    O.sheet(wb, 'অটোমেশন অগ্রাধিকার', 'অটোমেশনের অগ্রাধিকার — সময় সাশ্রয় ÷ কষ্ট',
            'অনুপাত যত বেশি, তত আগে। কষ্ট ১ (খুব সহজ) থেকে ৫ (খুব কঠিন)।',
            ['কাজ', 'সপ্তাহে সাশ্রয় (ঘণ্টা)', 'কষ্ট (১–৫)', 'অনুপাত', 'টুল'], [], [36, 18, 12, 12, 18], blank=10,
            formulas={4: '=IF(OR(B{r}="",C{r}="",C{r}=0),"",B{r}/C{r})'}, lists={3: list('12345'), 5: ['Zapier', 'Make', 'n8n', 'Google Apps Script', 'অন্য']})
    O.sheet(wb, 'টেস্ট কেস', 'তিনটি টেস্ট কেস', 'স্ক্রিনশট প্রমাণসহ।',
            ['ধরন', 'ইনপুট', 'প্রত্যাশিত ফল', 'যা হলো', 'পাস?'],
            [['স্বাভাবিক', '', '', '', ''], ['অদ্ভুত', '', '', '', ''], ['আটকানোর কথা', '', '', '', '']], [16, 30, 30, 30, 10], blank=0,
            lists={5: ['হ্যাঁ', 'না']})
    O.sheet(wb, 'ব্যর্থতা পরিকল্পনা', 'অটোমেশন ব্যর্থ হলে', '', ['প্রশ্ন', 'উত্তর'],
            [['কীভাবে টের পাব?', ''], ['কে ঠিক করবে?', ''], ['কত দিনের মধ্যে?', ''], ['ততক্ষণ হাতে কী করব?', '']], [30, 60], blank=0)
    wb.save(out('Day36-Time-Audit-and-Automation-Planner.xlsx'))
    return [('Day36-Time-Audit-and-Automation-Planner.xlsx', 'সময় নিরীক্ষা ও অটোমেশন পরিকল্পনা',
             '৩০-মিনিটের সময় লগ চার ভাগে (ঘণ্টা নিজে যোগ হয়), সাশ্রয় ÷ কষ্ট অগ্রাধিকার, টেস্ট কেস ও ব্যর্থতা পরিকল্পনা')]


# ------------------------------------------------------------------ Day 37
@day(37)
def d37(out):
    wb = O.new_book()
    hd, rows = lt(37, 'মানদণ্ড', 'ওজন', 'কীভাবে মাপব')
    ws, f, l = O.sheet(wb, 'রুব্রিক', 'স্ক্রিনিং রুব্রিক — CV দেখার আগে তৈরি করুন',
                       'রুব্রিক বানানোর তারিখ/সময় লিখে রাখুন (প্রমাণ)। পাঠের উদাহরণ বসানো — নিজের পদের জন্য বদলান; ওজনের যোগফল ১০০%।',
                       hd, [[r[0], num(r[1]) / 100, r[2], r[3]] for r in rows], [24, 10, 36, 30], blank=2,
                       number_cols={2: '0%'})
    O.label_value(ws, l + 2, [('ওজনের যোগফল', '=SUM(B%d:B%d)' % (f, l), '0%'), ('তৈরির তারিখ ও সময়', '')])
    crit = [r[0] for r in rows]
    n = len(crit)
    heads = ['প্রার্থী (কোড)'] + ['%s (১–৪)' % c for c in crit] + ['ওজনসহ স্কোর', 'উদ্ধৃতি-প্রমাণ', 'AI-এর স্কোর', 'AI ভুল করেছে কোথায়']
    ws2, f2, l2 = O.sheet(wb, 'Blind screening', '৫টি CV — blind screening',
                          'নাম, ছবি, ঠিকানা, বয়সের মতো শনাক্তকারী তথ্য মুছে কোড দিন। প্রতিটা স্কোরের পাশে CV থেকে উদ্ধৃতি।',
                          heads, [['P-%02d' % i] + [''] * (len(heads) - 1) for i in range(1, 6)],
                          [14] + [14] * n + [14, 40, 12, 34], blank=0,
                          lists={i: list('1234') for i in range(2, 2 + n)})
    from openpyxl.utils import get_column_letter as gl
    for r in range(f2, l2 + 1):
        rng = '%s%d:%s%d' % (gl(2), r, gl(1 + n), r)
        terms = '+'.join("%s%d*'রুব্রিক'!$B$%d" % (gl(2 + i), r, f + i) for i in range(n))
        c = ws2.cell(row=r, column=2 + n, value='=IF(COUNT(%s)=%d,%s,"")' % (rng, n, terms))
        c.number_format = '0.00'
        c.font = O.xfont(10.5, True, O.B3D)
    ws2.cell(row=l2 + 2, column=1, value='ওজনসহ স্কোর ১–৪ স্কেলে, রুব্রিক শিটের ওজন দিয়ে নিজে হিসাব হয়।').font = O.xfont(9.5, False, O.MUTED)
    O.sheet(wb, 'সাক্ষাৎকার গাইড', 'কাঠামোবদ্ধ সাক্ষাৎকার — ৫ দক্ষতা, ৪-স্তরের রুব্রিক', 'প্রতি দক্ষতায় একই প্রশ্ন সবাইকে।',
            ['দক্ষতা', 'প্রশ্ন', '১ — দুর্বল', '২ — চলনসই', '৩ — ভালো', '৪ — চমৎকার'],
            [[L.bn(i), '', '', '', '', ''] for i in range(1, 6)], [16, 36, 22, 22, 22, 22], blank=0)
    wb.save(out('Day37-Screening-Rubric-and-Interview-Guide.xlsx'))
    return [('Day37-Screening-Rubric-and-Interview-Guide.xlsx', 'স্ক্রিনিং রুব্রিক ও সাক্ষাৎকার গাইড',
             'পাঠের ওজনসহ রুব্রিক, ৫ CV-র blind screening (ওজনসহ স্কোর নিজে হয়) ও ৪-স্তরের সাক্ষাৎকার গাইড')]


# ------------------------------------------------------------------ Day 38
@day(38)
def d38(out):
    doc = O.new_doc('অনবোর্ডিং প্যাকেজ ও পারফরম্যান্স কিট', 'Day 38 · JS-38', 'সাতটি নথি placeholder দিয়ে, ৩০-৬০-৯০ পরিকল্পনা আর SBI ফিডব্যাক।')
    O.h(doc, 'অনবোর্ডিং প্যাকেজ — সাতটি নথি')
    hd, rows = lt(38, '#', 'নথি', 'উদ্দেশ্য')
    O.table(doc, hd + ['তৈরি?'], [r + ['☐'] for r in rows], [1.2, 5, 9, 1.8])
    O.h(doc, '৩০-৬০-৯০ পরিকল্পনা — প্রতিটি লক্ষ্য পর্যবেক্ষণযোগ্য')
    hd, rows = lt(38, 'সময়', 'লক্ষ্য', 'সাফল্যের চিহ্ন')
    O.table(doc, hd + ['এই পদের জন্য আমার লক্ষ্য'], [r + [''] for r in rows], [2.5, 4.5, 4.5, 5.5])
    O.h(doc, 'খারাপ ফিডব্যাক → SBI')
    O.table(doc, *lt(38, 'অংশ', 'মানে', 'উদাহরণ'), widths=[3, 5, 9], size=9.5)
    O.table(doc, ['খারাপ ফিডব্যাক', 'Situation', 'Behavior', 'Impact'], [], [4.5, 4, 4, 4.5], blank_rows=2)
    O.h(doc, 'HR ঘোষণা — ২৫০ শব্দের মধ্যে, বাংলা ও ইংরেজি')
    O.answer_box(doc, 4, 'বাংলা')
    O.answer_box(doc, 4, 'English')
    doc.save(out('Day38-Onboarding-and-Performance-Kit.docx'))
    return [('Day38-Onboarding-and-Performance-Kit.docx', 'অনবোর্ডিং ও পারফরম্যান্স কিট',
             'সাত নথির চেকলিস্ট, ৩০-৬০-৯০ পরিকল্পনা, SBI ফিডব্যাক রূপান্তর ও HR ঘোষণার জায়গা')]


# ------------------------------------------------------------------ Day 39
@day(39)
def d39(out):
    wb = O.new_book()
    O.sheet(wb, 'প্রতিযোগী বিশ্লেষণ', '১০ প্রতিযোগীর বিশ্লেষণ',
            'নিশের শীর্ষ দশজনের প্রোফাইল থেকে। রিভিউর অভিযোগগুলো বিশেষভাবে পড়ুন — সেখানে ক্লায়েন্ট বলে দিচ্ছেন কী পাচ্ছেন না।',
            ['#', 'প্রোফাইল/লিংক', 'শিরোনাম', 'দামের পরিসর', 'প্যাকেজে কী দেয়', 'ডেলিভারির সময়', 'রিভিউ সংখ্যা',
             'রিভিউতে প্রশংসা', 'রিভিউতে অভিযোগ'],
            [[L.bn(i)] + [''] * 8 for i in range(1, 11)], [5, 22, 30, 14, 26, 12, 10, 28, 28], blank=0)
    O.sheet(wb, 'ফাঁক', 'রিভিউ থেকে চিহ্নিত ৩টি ফাঁক', '', ['ফাঁক', 'কোন রিভিউ থেকে', 'আমি কীভাবে পূরণ করব'],
            [['', '', ''], ['', '', ''], ['', '', '']], [34, 30, 40], blank=0)
    O.sheet(wb, 'ক্লায়েন্টের ভাষা', 'ক্লায়েন্টের ভাষার শব্দভাণ্ডার — অন্তত ২০টি',
            'কাজের বিজ্ঞাপনে ক্লায়েন্টরা যে শব্দ ব্যবহার করেন, হুবহু। প্রোফাইল ও প্রস্তাবে এগুলোই বসাবেন।',
            ['শব্দ/বাক্যাংশ', 'কোথায় পেলাম', 'কোথায় ব্যবহার করব'], [], [34, 30, 30], blank=20,
            lists={3: ['শিরোনাম', 'প্রোফাইল', 'প্রস্তাব', 'পোর্টফোলিও']})
    ws = wb.create_sheet('আয় পরিকল্পনা')
    ws.sheet_view.showGridLines = False
    ws['A1'] = 'তিন-ভাগের আয় পরিকল্পনা ও ট্র্যাকিং'
    ws['A1'].font = O.xfont(15, True, O.B1)
    hd, rows = lt(39, 'ভাগ', 'কীসের জন্য')
    ws['A2'] = 'ভাগ (Day 39): ' + ' · '.join('%s — %s' % (r[0], r[1]) for r in rows)
    ws['A2'].font = O.xfont(10, False, O.MUTED)
    ws['A2'].alignment = Alignment(wrap_text=True)
    ws.merge_cells('A2:F2')
    ws.row_dimensions[2].height = 40
    ws['A4'] = 'প্রতিটা ভাগের %'
    for i, r in enumerate(rows, 2):
        h = ws.cell(row=3, column=i, value=r[0])
        h.font = O.xfont(11, True, 'FFFFFF')
        h.fill = PatternFill('solid', fgColor=O.B1)
        c = ws.cell(row=4, column=i, value=None)
        c.fill = PatternFill('solid', fgColor='FFF7D6')
        c.number_format = '0%'
    ws.cell(row=4, column=2 + len(rows), value='=SUM(B4:%s4)' % get_column_letter(1 + len(rows))).number_format = '0%'
    heads = ['মাস', 'আয় (টাকা)'] + [r[0] for r in rows]
    for i, h in enumerate(heads, 1):
        c = ws.cell(row=6, column=i, value=h)
        c.font = O.xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B3D)
    for m in range(12):
        r = 7 + m
        ws.cell(row=r, column=1, value='মাস %s' % L.bn(m + 1))
        ws.cell(row=r, column=2).fill = PatternFill('solid', fgColor='FBFBFF')
        ws.cell(row=r, column=2).number_format = '#,##0'
        for i in range(len(rows)):
            col = get_column_letter(2 + i)
            ws.cell(row=r, column=3 + i, value='=IF(B%d="","",B%d*%s$4)' % (r, r, col)).number_format = '#,##0'
        for i in range(1, len(heads) + 1):
            ws.cell(row=r, column=i).border = O.BOX
    ws.cell(row=20, column=1, value='মোট').font = O.xfont(11, True)
    for i in range(2, len(heads) + 1):
        col = get_column_letter(i)
        ws.cell(row=20, column=i, value='=SUM(%s7:%s18)' % (col, col)).number_format = '#,##0'
    ws.cell(row=22, column=1, value='% হলুদ ঘরে নিজে ঠিক করুন — পাঠে যে ভাগের কথা বলা হয়েছে, সেই অনুযায়ী।').font = O.xfont(10, False, O.MUTED)
    for c, w in zip('ABCDEF', (16, 16, 18, 18, 18, 10)):
        ws.column_dimensions[c].width = w
    wb.save(out('Day39-Niche-Market-and-Income-Tracker.xlsx'))
    return [('Day39-Niche-Market-and-Income-Tracker.xlsx', 'নিশ, বাজার ও আয়-ট্র্যাকার',
             '১০ প্রতিযোগীর ৭-কলামের শিট, ৩ ফাঁক, ক্লায়েন্টের শব্দভাণ্ডার আর তিন-ভাগের আয় পরিকল্পনা')]


# ------------------------------------------------------------------ Day 40
@day(40)
def d40(out):
    doc = O.new_doc('ক্লায়েন্ট কিট — চাহিদা, কার্যপরিধি ও সমাপনী', 'Day 40 · JS-40', 'কাজ শুরুর আগে সাত প্রশ্ন, তারপর "আমি যা বুঝলাম" আর লিখিত কার্যপরিধি।')
    O.h(doc, 'সাত প্রশ্নের চাহিদা বিশ্লেষণ — আমার নিশের জন্য')
    hd, rows = lt(40, '#', 'প্রশ্ন', 'কেন')
    O.table(doc, hd + ['আমার নিশে প্রশ্নটা'], [r + [''] for r in rows], [1.2, 5, 5, 5.8], size=9.5)
    O.h(doc, '"আমি যা বুঝলাম" — নিশ্চিতকরণ বার্তা')
    tb = O.answer_box(doc, 0)
    c = tb.rows[0].cells[0]
    for i, ln in enumerate(['সালাম [নাম],', 'আলোচনা থেকে আমি যা বুঝলাম —',
                            'আপনার লক্ষ্য: [এক বাক্যে]', 'আমি যা দেব: [ডেলিভারেবলের তালিকা]',
                            'সময়: [তারিখ] · মূল্য: [টাকা] · সংশোধন: [কতবার]', 'যা অন্তর্ভুক্ত নয়: [তালিকা]',
                            'কোনো কিছু ভুল বুঝে থাকলে জানাবেন — নিশ্চিত হলে কাজ শুরু করব।', '[আপনার নাম]']):
        p = c.paragraphs[0] if i == 0 else c.add_paragraph()
        O._font_run(p.add_run(ln), 10.5)
    O.h(doc, 'এক পৃষ্ঠার কার্যপরিধি নথি')
    for t in ['প্রকল্পের নাম ও ক্লায়েন্ট', 'লক্ষ্য', 'ডেলিভারেবল (সংখ্যা ও ফরম্যাটসহ)', 'সময়সূচি ও মাইলস্টোন',
              'সংশোধনের নিয়ম', 'অন্তর্ভুক্ত নয়', 'পরিবর্তন হলে কী হবে (নতুন দাম/সময়)']:
        O.h(doc, t, 11, O.INK if t != 'অন্তর্ভুক্ত নয়' else O.B3D)
        O.answer_box(doc, 2)
    O.h(doc, 'কঠিন ক্লায়েন্ট — পাঁচ ধরন (Day 40)')
    O.table(doc, *lt(40, 'ধরন', 'আচরণ', 'কৌশল'), widths=[3.5, 6, 7.5], size=9.5)
    O.h(doc, 'সমাপনী বার্তা, প্রশংসাপত্র ও রেফারেল অনুরোধ')
    O.answer_box(doc, 5, 'কাজ শেষে ধন্যবাদ + ফাইল হস্তান্তর + একটা প্রশংসাপত্র ও রেফারেলের বিনীত অনুরোধ')
    doc.save(out('Day40-Client-Kit-Scope-and-Closing.docx'))
    kit = ('Day40-Client-Kit-Scope-and-Closing.docx', 'ক্লায়েন্ট কিট ও কার্যপরিধি',
           'সাত প্রশ্ন, "আমি যা বুঝলাম" বার্তা, "অন্তর্ভুক্ত নয়"-সহ কার্যপরিধি, কঠিন ক্লায়েন্টের ছক ও সমাপনী বার্তা')
    return [kit, d40_simulation(out)]


def d40_simulation(out):
    doc = O.new_doc('ক্লায়েন্ট সিমুলেশন কিট — ডেন্টাল ক্লিনিকের SEO', 'Day 40 · JS-40',
                    'ব্রিফ থেকে লিখিত অনুমোদন — ছয় ধাপ, প্রতিটার শেষে একটা নথি। ক্লিনিক ও মানুষের নাম কাল্পনিক।')
    O.h(doc, 'ছয় ধাপ ও সময়')
    O.table(doc, *lt(40, 'ধাপ', 'সময়', 'আপনি যা করবেন', 'যা জমা দেবেন'), widths=[3.4, 2.2, 6.4, 5], size=9.5)
    O.h(doc, 'ধাপ ১ — ব্রিফ ফর্ম')
    O.fields(doc, ['ক্লায়েন্ট ও প্রতিষ্ঠান', 'যোগাযোগের মানুষ', 'চূড়ান্ত সিদ্ধান্ত কে নেবেন'])
    for t in ['লক্ষ্য — কোন সেবার রোগী বাড়াতে চান', 'কারা খোঁজে — এলাকা, বয়স, কীভাবে সার্চ করে',
              'সফলতার মাপ — এখন মাসে কত কল বা বুকিং, না জানলে কীভাবে মাপব',
              'পছন্দ ও অপছন্দের উদাহরণ', 'অবশ্যই থাকবে / কখনো থাকবে না', 'সময় — কবে, আর কেন ওই তারিখ',
              'কী কী আছে — Business Profile, ওয়েবসাইট, লগইন কার কাছে', 'বাজেট — ক্লায়েন্টের ভাষায়',
              'আমার অনুমান — যা এখনো জিজ্ঞেস করা হয়নি']:
        O.h(doc, t, 11, O.INK)
        O.answer_box(doc, 2)
    O.h(doc, 'ধাপ ২ — চাহিদা বিশ্লেষণ')
    O.table(doc, ['স্পষ্ট', 'অস্পষ্ট — আরও জিজ্ঞেস করব', 'ঝুঁকি'], [['', '', ''] for _ in range(5)], [5.6, 5.6, 5.6], size=9.5)
    O.h(doc, '"সবার আগে আসা" → মাপা যায় এমন লক্ষ্য', 11, O.INK)
    O.answer_box(doc, 3)
    O.h(doc, 'ধাপ ৩ — এক পাতার কার্যপরিধি')
    for t in ['লক্ষ্য ও মাপার সূচক', 'ডেলিভারেবল — সংখ্যাসহ', 'অন্তর্ভুক্ত নয় (অন্তত চারটি)',
              'ক্লায়েন্টের কাছে যা লাগবে — সময়সহ', 'মূল্য ও পেমেন্ট']:
        O.h(doc, t, 11, O.INK if 'অন্তর্ভুক্ত নয়' not in t else O.B3D)
        O.answer_box(doc, 2)
    O.h(doc, 'ধাপ ৪ — সময়রেখা ও ডেলিভারেবল')
    O.table(doc, ['মাস', 'মাইলস্টোন', 'ডেলিভারেবল', 'কিসের ওপর নির্ভর করে', 'তারিখ'],
            [[L.bn(i), '', '', '', ''] for i in (1, 2, 3)], [1.6, 4, 4.8, 4.4, 2], size=9.5)
    O.h(doc, 'ধাপ ৫ — সংশোধন নীতি (পাঁচ লাইন)')
    O.table(doc, ['বিষয়', 'আমার নিয়ম'],
            [['কয় রাউন্ড', ''], ['ফিডব্যাকের সময়', ''], ['দেরি হলে কী হবে', ''],
             ['বাড়তি রাউন্ডের নিয়ম', ''], ['সংশোধন বনাম নতুন কাজ', '']], [5, 11.8], size=9.5)
    O.h(doc, 'ধাপ ৬ — অনুমোদন বার্তা (দুই সিদ্ধান্তদাতাকেই)')
    O.answer_box(doc, 7, 'আমি যা বুঝলাম · সংযুক্ত কার্যপরিধি · গ্যারান্টি নয়, মাসিক রিপোর্ট · "অনুমোদিত" লিখে উত্তর দিন')
    O.h(doc, 'পর্যবেক্ষকের রুব্রিক শিট — C / NYC')
    O.table(doc, ['মানদণ্ড', 'C / NYC', 'প্রমাণ — এক লাইনে'],
            [[t, '', ''] for t in ['১. ব্রিফ সংগ্রহ', '২. চাহিদা বিশ্লেষণ', '৩. কার্যপরিধি', '৪. সময়রেখা ও ডেলিভারেবল',
                                   '৫. সংশোধন নীতি', '৬. উপস্থাপন ও অনুমোদন']], [5, 2.6, 9.2], size=9.5)
    O.note(doc, 'ছয়টিতেই C হলে সক্ষম। কোনো একটিতে NYC হলে শুধু সেই নথিটা ঠিক করে আবার জমা দিন। '
                'র‍্যাঙ্কিংয়ের গ্যারান্টি বা ভুয়া রিভিউর প্রস্তাব থাকলে ধাপ ৬ সরাসরি NYC। '
                'কার্যপরিধি কাজের নথি, আইনি চুক্তি নয়।')
    name = 'Day40-Client-Simulation-Kit-Dental-SEO.docx'
    doc.save(out(name))
    return (name, 'ক্লায়েন্ট সিমুলেশন কিট',
            'ডেন্টাল ক্লিনিকের SEO — ব্রিফ ফর্ম, বিশ্লেষণ, কার্যপরিধি, সময়রেখা, সংশোধন নীতি, অনুমোদন বার্তা ও পর্যবেক্ষকের রুব্রিক')


# ------------------------------------------------------------------ Day 41
@day(41)
def d41(out):
    wb = O.new_book()
    hd, rows = lt(41, 'কীওয়ার্ড', 'উৎস')
    O.sheet(wb, 'কীওয়ার্ড', '২০+ কীওয়ার্ড — ক্রেতার ভাষায়',
            'Fiverr-এর সার্চ বার, প্রতিযোগীর শিরোনাম ও রিভিউ থেকে তুলুন — AI থেকে নয়। প্রথম সারিগুলো পাঠের উদাহরণ (voice over নিশ)।',
            hd + ['স্ক্রিনশট প্রমাণ'], [r + [''] for r in rows], [26, 18, 24, 14, 22, 20], blank=20, example=True,
            lists={2: ['সার্চ বার', 'প্রতিযোগীর শিরোনাম', 'রিভিউ'], 4: ['কম', 'মাঝারি', 'বেশি']})
    O.sheet(wb, 'শিরোনাম', '১৩টি শিরোনাম — ৫টি নিজের + ৮টি AI-এর',
            'সহপাঠীকে দেখিয়ে জিজ্ঞেস করুন কোনটায় ক্লিক করবেন। একটাই বেছে নিন।',
            ['#', 'শিরোনাম', 'কে লিখেছে', 'অক্ষর সংখ্যা', 'সহপাঠীর ভোট', 'বাছাই'],
            [[L.bn(i), '', 'নিজে' if i <= 5 else 'AI', None, '', ''] for i in range(1, 14)], [5, 60, 10, 12, 12, 10], blank=0,
            formulas={4: '=IF(B{r}="","",LEN(B{r}))'}, lists={6: ['✓']})
    hd, rows = lt(41, '#', 'প্রশ্ন')
    ws, f, l = O.sheet(wb, 'স্কোরকার্ড', 'প্রকাশের আগে ১০-পয়েন্ট স্কোরকার্ড', '',
                       hd + ['হ্যাঁ/না'], [r + [''] for r in rows], [5, 70, 10], blank=0, lists={3: ['হ্যাঁ', 'না']})
    O.label_value(ws, l + 2, [('স্কোর (১০-এ)', '=COUNTIF(C%d:C%d,"হ্যাঁ")' % (f, l))])
    wb.save(out('Day41-Fiverr-Keyword-Title-Scorecard.xlsx'))
    doc = O.new_doc('গিগ বিবরণ — সাত অংশের খসড়া', 'Day 41 · Fiverr', '"অন্তর্ভুক্ত নয়" অংশটাই খারাপ রিভিউ ঠেকানোর সবচেয়ে বড় হাতিয়ার।')
    O.fields(doc, ['গিগ শিরোনাম', 'প্রধান কীওয়ার্ড'])
    for part, what in lt(41, 'অংশ', 'কী থাকবে')[1]:
        O.h(doc, part, 11, O.INK)
        O.answer_box(doc, 3, what)
    doc.save(out('Day41-Fiverr-Gig-Description-Draft.docx'))
    return [('Day41-Fiverr-Keyword-Title-Scorecard.xlsx', 'কীওয়ার্ড, শিরোনাম ও স্কোরকার্ড',
             'উৎস-ড্রপডাউনসহ কীওয়ার্ড শিট, ১৩ শিরোনামের অক্ষর গণনা আর ১০-পয়েন্ট স্কোরকার্ড'),
            ('Day41-Fiverr-Gig-Description-Draft.docx', 'গিগ বিবরণের খসড়া', 'পাঠের সাত অংশ ধরে লেখার ছক')]


# ------------------------------------------------------------------ Day 42
@day(42)
def d42(out):
    wb = O.new_book()
    ws = wb.create_sheet('নিচ-থেকে-উপরে মূল্য')
    ws.sheet_view.showGridLines = False
    ws['A1'] = 'নিচ থেকে হিসাব করে দাম'
    ws['A1'].font = O.xfont(15, True, O.B1)
    ws['A2'] = 'হলুদ ঘরে নিজের সংখ্যা। কমিশনের হার প্ল্যাটফর্মের অফিসিয়াল পাতায় দেখে বসান — এটা বদলায়, তাই এখানে আগে থেকে দেওয়া নেই।'
    ws['A2'].font = O.xfont(10, False, O.MUTED)
    ws.column_dimensions['A'].width = 44
    ws.column_dimensions['B'].width = 18
    rows = [('১. আমার সময়ের ন্যূনতম মূল্য (ঘণ্টায়, টাকা)', None, '#,##0'),
            ('২ক. মূল কাজের ঘণ্টা', None, '0.0'),
            ('২খ. যোগাযোগের ঘণ্টা', None, '0.0'),
            ('২গ. সংশোধনের ঘণ্টা', None, '0.0'),
            ('৩. টুল, ইন্টারনেট, ডিভাইসের খরচ (এই কাজে, টাকা)', None, '#,##0'),
            ('৪. প্ল্যাটফর্মের কমিশন ও লেনদেন খরচ (%)', None, '0%')]
    for i, (lab, v, fmt) in enumerate(rows, 4):
        ws.cell(row=i, column=1, value=lab).font = O.xfont(11)
        c = ws.cell(row=i, column=2, value=v)
        c.fill = PatternFill('solid', fgColor='FFF7D6')
        c.number_format = fmt
        c.border = O.BOX
    O.label_value(ws, 11, [
        ('মোট ঘণ্টা', '=SUM(B5:B7)', '0.0'),
        ('সময় + খরচ (টাকা)', '=B4*B11+B8', '#,##0'),
        ('ন্যূনতম দাম — কমিশনের পরে এটুকু হাতে আসবে', '=IF(B9<1,B12/(1-B9),"কমিশন ১০০%-এর কম দিন")', '#,##0'),
    ])
    ws['A15'] = '৫. এবার বাজারের সাথে মিলিয়ে দেখুন — খুব বেশি ব্যবধান হলে হয় দক্ষতা বাড়ান, নয় নিশ বদলান। (Day 42)'
    ws['A15'].font = O.xfont(10, False, O.MUTED)
    O.label_value(ws, 16, [('বাজারে মাঝামাঝি দাম (Day 39-এর শিট থেকে)', None, '#,##0'),
                           ('ব্যবধান', '=IF(B16="","",B13-B16)', '#,##0;[Red]-#,##0')])
    hd, rows3 = lt(42, 'স্তর', 'কার জন্য', 'কী থাকে')
    O.sheet(wb, 'তিন প্যাকেজ', 'তিন-স্তরের প্যাকেজ — পার্থক্য পরিমাণে',
            'Standard-এ বেশিরভাগ ক্রেতা আসেন। দাম = ঘণ্টা × আপনার ঘণ্টার মূল্য ÷ (১ − কমিশন)।',
            hd + ['আমার প্যাকেজে কী', 'ডেলিভারি (দিন)', 'সংশোধন', 'ঘণ্টা', 'হিসাবের দাম'],
            [r + ['', '', '', '', None] for r in rows3], [12, 20, 26, 34, 12, 10, 10, 14], blank=0,
            formulas={8: "=IF(G{r}=\"\",\"\",G{r}*'নিচ-থেকে-উপরে মূল্য'!$B$4/(1-'নিচ-থেকে-উপরে মূল্য'!$B$9))"},
            number_cols={8: '#,##0'})
    O.sheet(wb, 'Gig Extras', '৪টি gig extra — যুক্তিসহ', '', ['Extra', 'দাম', 'বাড়তি সময়', 'কেন ক্রেতা নেবেন'],
            [['', '', '', ''] for _ in range(4)], [30, 12, 14, 44], blank=0)
    O.sheet(wb, 'প্রত্যাশা চেকলিস্ট', 'প্রত্যাশা ব্যবস্থাপনার নিজস্ব চেকলিস্ট', 'অর্ডার নেওয়ার আগে ক্রেতার সাথে কী কী নিশ্চিত করবেন।',
            ['বিষয়', 'নিশ্চিত করেছি?'], [['', ''] for _ in range(8)], [60, 16], blank=0, lists={2: ['হ্যাঁ', 'না']})
    wb.save(out('Day42-Pricing-Calculator-and-Packages.xlsx'))
    return [('Day42-Pricing-Calculator-and-Packages.xlsx', 'মূল্য ক্যালকুলেটর ও প্যাকেজ',
             'পাঠের পাঁচ ধাপে নিচ-থেকে-উপরে দাম, তিন প্যাকেজের দাম নিজে হিসাব হয়, gig extras ও প্রত্যাশা চেকলিস্ট')]


# ------------------------------------------------------------------ Day 43
@day(43)
def d43(out):
    wb = O.new_book()
    O.sheet(wb, 'প্রকল্প যাচাই', '১০টি প্রকল্পের যাচাই — BID / SKIP', 'নিচের "লক্ষণ" শিটের ভালো ও সতর্কতার লক্ষণ দেখে সিদ্ধান্ত নিন।',
            ['#', 'প্রকল্প (শিরোনাম/লিংক)', 'বাজেট', 'বিড সংখ্যা', 'ভালো লক্ষণ', 'সতর্কতার লক্ষণ', 'সিদ্ধান্ত', 'কারণ'],
            [[L.bn(i)] + [''] * 7 for i in range(1, 11)], [5, 34, 12, 10, 26, 26, 10, 34], blank=0, lists={7: ['BID', 'SKIP']})
    O.sheet(wb, 'লক্ষণ', 'কোথায় বিড করবেন, কোথায় নয় (Day 43)', '', *lt(43, 'দেখুন', 'ভালো লক্ষণ', 'সতর্কতার লক্ষণ'),
            widths=[22, 40, 40], blank=0)
    wb.save(out('Day43-Project-Vetting-BID-SKIP.xlsx'))
    doc = O.new_doc('চার অনুচ্ছেদের প্রস্তাব', 'Day 43 · Freelancer.com', '১৫০ শব্দের মধ্যে, প্রতিটায় একটি প্রকল্প-নির্দিষ্ট প্রশ্ন।')
    leads = L.bold_leads(sec_body(43, 'প্রস্তাব লেখা'))
    paras = [x for x in leads if x.startswith('অনুচ্ছেদ')]
    for k in range(1, 4):
        O.h(doc, 'প্রস্তাব %s' % L.bn(k), 13)
        O.fields(doc, ['প্রকল্প', 'শব্দসংখ্যা'])
        for p in paras:
            O.h(doc, p, 10.5, O.INK)
            O.answer_box(doc, 2)
    doc.save(out('Day43-Four-Paragraph-Proposal.docx'))
    return [('Day43-Project-Vetting-BID-SKIP.xlsx', 'প্রকল্প যাচাই (BID/SKIP)', '১০ প্রকল্পের যাচাই ছক ও পাঠের ভালো-সতর্কতার লক্ষণ'),
            ('Day43-Four-Paragraph-Proposal.docx', 'চার অনুচ্ছেদের প্রস্তাব', 'তিনটা প্রস্তাব লেখার ছক, পাঠের চার অনুচ্ছেদ ধরে')]


# ------------------------------------------------------------------ bid tracker (Day 44, reused 49/50)
def bid_tracker(wb, title='বিড ট্র্যাকার'):
    hd, rows = lt(44, 'কলাম', 'কী লিখবেন')
    cols = [r[0] for r in rows]
    heads = cols[:-1] + ['আয় (জিতলে, টাকা)', cols[-1]]
    ws, f, l = O.sheet(wb, title, 'বিড ট্র্যাকার', 'প্রতিটা বিড এক সারিতে। "শিক্ষা" কলাম ফাঁকা রাখবেন না — এক লাইনই যথেষ্ট।',
                       heads, [], [12, 18, 14, 12, 14, 12, 12, 16, 14, 40], blank=100,
                       lists={7: ['হ্যাঁ', 'না'], 8: ['জিতেছি', 'হেরেছি', 'উত্তর নেই']},
                       number_cols={1: 'yyyy-mm-dd', 4: '#,##0', 5: '#,##0', 9: '#,##0'})
    return ws, f, l


def bid_metrics(wb, src, f, l):
    ws = wb.create_sheet('হার ও নির্ণয়')
    ws.sheet_view.showGridLines = False
    ws['A1'] = 'তিনটি মাপ — নিজে হিসাব হয়'
    ws['A1'].font = O.xfont(15, True, O.B1)
    S = "'%s'!" % src
    O.label_value(ws, 3, [
        ('মোট বিড', '=COUNTA(%sA%d:A%d)' % (S, f, l)),
        ('উত্তর এসেছে', '=COUNTIF(%sG%d:G%d,"হ্যাঁ")' % (S, f, l)),
        ('জিতেছি', '=COUNTIF(%sH%d:H%d,"জিতেছি")' % (S, f, l)),
        ('উত্তরের হার = উত্তর এসেছে ÷ মোট বিড', '=IF(B3>0,B4/B3,"")', '0%'),
        ('জেতার হার = জিতেছি ÷ উত্তর এসেছে', '=IF(B4>0,B5/B4,"")', '0%'),
        ('গড় প্রকল্প মূল্য = মোট আয় ÷ জেতা প্রকল্প', '=IF(B5>0,SUM(%sI%d:I%d)/B5,"")' % (S, f, l), '#,##0'),
    ])
    ws['A10'] = 'উত্তরের হার কম → প্রস্তাব বা প্রকল্প-বাছাই দুর্বল। উত্তর আসে কিন্তু জেতেন না → আলোচনার পর্যায়ে সমস্যা (দাম, বিশ্বাস, প্রশ্নের উত্তর)। (Day 44)'
    ws['A10'].font = O.xfont(10, False, O.MUTED)
    ws['A10'].alignment = Alignment(wrap_text=True)
    ws.merge_cells('A10:C10')
    ws.row_dimensions[10].height = 44
    ws.column_dimensions['A'].width = 46
    ws.column_dimensions['B'].width = 16
    ws.column_dimensions['C'].width = 30
    return ws


@day(44)
def d44(out):
    wb = O.new_book()
    ws, f, l = bid_tracker(wb)
    bid_metrics(wb, 'বিড ট্র্যাকার', f, l)
    wb.save(out('Day44-Bid-Tracker.xlsx'))
    doc = O.new_doc('প্রস্তাব ব্লক লাইব্রেরি', 'Day 44', 'একবার লিখে রাখুন, প্রতিটা প্রস্তাবে মিলিয়ে নিন — তবে প্রথম লাইন সবসময় নতুন।')
    O.table(doc, *lt(44, 'ব্লক', 'কতগুলো রাখবেন', 'কতটা বদলাবে'), widths=[5, 4, 8], size=9.5)
    for t, n in [('পদ্ধতি', 4), ('প্রমাণ', 5), ('প্রস্তাব-কাঠামো', 3), ('প্রক্রিয়া', 3)]:
        O.h(doc, '%s — %sটি' % (t, L.bn(n)), 11.5)
        for i in range(1, n + 1):
            O.answer_box(doc, 2, '%s %s' % (t, L.bn(i)))
    O.h(doc, 'ক্লায়েন্ট ধরে রাখার ৩ বার্তা ও রিটেইনার প্রস্তাব')
    for t in ['বার্তা ১', 'বার্তা ২', 'বার্তা ৩', 'রিটেইনার প্রস্তাব — কী, কত, কতদিন']:
        O.answer_box(doc, 3, t)
    doc.save(out('Day44-Proposal-Block-Library.docx'))
    return [('Day44-Bid-Tracker.xlsx', 'বিড ট্র্যাকার (ফর্মুলাসহ)',
             'পাঠের ৯ কলাম + আয়; উত্তরের হার, জেতার হার ও গড় প্রকল্প মূল্য নিজে হিসাব হয়'),
            ('Day44-Proposal-Block-Library.docx', 'প্রস্তাব ব্লক লাইব্রেরি', '৪ পদ্ধতি, ৫ প্রমাণ, ৩ কাঠামো, ৩ প্রক্রিয়া আর ধরে রাখার বার্তা')]


# ------------------------------------------------------------------ Day 45
def capacity_sheet(wb):
    ws = wb.create_sheet('ধারণক্ষমতা')
    ws.sheet_view.showGridLines = False
    ws['A1'] = 'সাপ্তাহিক ধারণক্ষমতা — ৮০% সীমা'
    ws['A1'].font = O.xfont(15, True, O.B1)
    ws['A2'] = 'বাকি ২০% অসুস্থতা, জরুরি সংশোধন আর নতুন সুযোগের জন্য। (Day 40, 45)'
    ws['A2'].font = O.xfont(10, False, O.MUTED)
    ws.column_dimensions['A'].width = 40
    ws.column_dimensions['B'].width = 16
    O.label_value(ws, 4, [('সপ্তাহে কাজের মোট ঘণ্টা', None, '0.0'),
                          ('৮০% সীমা (ঘণ্টা)', '=B4*0.8', '0.0')])
    for i, h in enumerate(['চলমান প্রকল্প', 'এই সপ্তাহে ঘণ্টা', 'ডেডলাইন'], 1):
        c = ws.cell(row=7, column=i, value=h)
        c.font = O.xfont(11, True, 'FFFFFF')
        c.fill = PatternFill('solid', fgColor=O.B1)
    for r in range(8, 18):
        for ci in range(1, 4):
            ws.cell(row=r, column=ci).border = O.BOX
            ws.cell(row=r, column=ci).fill = PatternFill('solid', fgColor='FBFBFF')
        ws.cell(row=r, column=3).number_format = 'yyyy-mm-dd'
    ws.column_dimensions['C'].width = 14
    O.label_value(ws, 19, [('ব্যবহৃত ঘণ্টা', '=SUM(B8:B17)', '0.0'),
                           ('আর কত ঘণ্টা নিতে পারি', '=B5-B19', '0.0;[Red]-0.0'),
                           ('অবস্থা', '=IF(B4="","",IF(B19>B5,"সীমা পার — নতুন কাজ নেবেন না",IF(B19>B5*0.9,"প্রায় পূর্ণ","জায়গা আছে")))')])
    return ws


@day(45)
def d45(out):
    wb = O.new_book()
    capacity_sheet(wb)
    hd, rows = lt(45, 'সময়', 'লক্ষ্যের ধরন', 'উদাহরণ')
    O.sheet(wb, '১২ মাসের পরিকল্পনা', '১২ মাসের পরিকল্পনা — চার ত্রৈমাসিক',
            'লক্ষ্য কাজ-ভিত্তিক (যা আপনার নিয়ন্ত্রণে), শুধু আয়ের সংখ্যা নয়। প্রতিটার ঝুঁকিও লিখুন।',
            hd + ['আমার লক্ষ্য', 'ঝুঁকি', 'অবস্থা'], [r + ['', '', ''] for r in rows], [14, 22, 34, 40, 26, 12], blank=0,
            lists={6: ['শুরু হয়নি', 'চলছে', 'শেষ']})
    hd, rows = lt(45, '#', 'ফাঁদ', 'পরিণতি')
    O.sheet(wb, 'সাত ফাঁদ', 'সাত ফাঁদের ব্যক্তিগত প্রতিরোধ চেকলিস্ট', '',
            hd + ['আমার প্রতিরোধ', 'মেনে চলছি?'], [r + ['', ''] for r in rows], [5, 24, 30, 30, 34, 12], blank=0,
            lists={6: ['হ্যাঁ', 'না']})
    O.sheet(wb, 'দাম কমানোর চাপ', 'দাম কমানোর চাপের ৩টি লিখিত উত্তর', 'দাম না কমিয়ে বিকল্প দিন — পরিধি কমানো, মাইলস্টোন ভাগ করা।',
            ['ক্লায়েন্ট যা বললেন', 'আমার উত্তর'], [['', ''], ['', ''], ['', '']], [40, 60], blank=0)
    wb.save(out('Day45-Capacity-12-Month-Plan-Traps.xlsx'))
    return [('Day45-Capacity-12-Month-Plan-Traps.xlsx', 'ধারণক্ষমতা, ১২ মাসের পরিকল্পনা ও ফাঁদ',
             '৮০% সীমার ক্যালকুলেটর, চার ত্রৈমাসিকের পরিকল্পনা, সাত ফাঁদের চেকলিস্ট ও দাম-চাপের উত্তর')]


# ------------------------------------------------------------------ Day 46
@day(46)
def d46(out):
    wb = O.new_book()
    hd, rows = lt(46, 'প্রশ্ন', 'পোস্টে কী আছে')
    qs = [r[0] for r in rows]
    O.sheet(wb, 'Job Post বিশ্লেষণ', '১০টি job post — বিশ্লেষণ ও APPLY/SKIP',
            'প্রতিটা প্রশ্নের উত্তর পোস্ট থেকে। লুকানো নির্দেশনা থাকলে হুবহু মানবেন।',
            ['#', 'পোস্ট (শিরোনাম/লিংক)'] + qs + ['সিদ্ধান্ত'], [[L.bn(i)] + [''] * (len(qs) + 2) for i in range(1, 11)],
            [5, 30] + [22] * len(qs) + [10], blank=0, lists={3 + len(qs): ['APPLY', 'SKIP']})
    O.sheet(wb, 'প্রস্তাবে কীভাবে', 'প্রতিটা প্রশ্ন প্রস্তাবে কীভাবে দেখাব (Day 46)', '', hd[::2] if False else [hd[0], hd[2]],
            [[r[0], r[2]] for r in rows], [36, 40], blank=0)
    wb.save(out('Day46-Upwork-Job-Post-Analysis.xlsx'))
    doc = O.new_doc('Upwork প্রোফাইল ও প্রস্তাবের খসড়া', 'Day 46', 'প্রথম দুই লাইনেই ক্লায়েন্ট সিদ্ধান্ত নেন — পাঁচটা খসড়া লিখে সেরাটা বাছুন।')
    O.h(doc, 'সারাংশের প্রথম দুই লাইন — ৫টি খসড়া')
    O.table(doc, ['#', 'খসড়া', 'বাছাই'], [[L.bn(i), '', ''] for i in range(1, 6)], [1.2, 13.8, 2])
    O.fields(doc, ['বাছাইয়ের কারণ'])
    leads = L.bold_leads(sec_body(46, 'জেতার প্রস্তাব'))
    O.h(doc, 'প্রস্তাব লেখার আগে মনে রাখুন')
    O.bullets(doc, [x for x in leads if x.startswith('সমন্বয়') or 'দৈর্ঘ্য' in x])
    for k in range(1, 4):
        O.h(doc, 'প্রস্তাব %s' % L.bn(k), 12)
        O.fields(doc, ['Job post', 'শব্দসংখ্যা'])
        O.answer_box(doc, 2, 'প্রথম লাইন — নিজের লেখা')
        O.answer_box(doc, 5, 'মূল অংশ')
        O.answer_box(doc, 2, 'সমাপনী প্রশ্ন — নিজের লেখা')
    doc.save(out('Day46-Upwork-Profile-and-Proposals.docx'))
    return [('Day46-Upwork-Job-Post-Analysis.xlsx', 'Job Post বিশ্লেষণ (APPLY/SKIP)', 'পাঠের ছয় প্রশ্নে ১০টা পোস্ট বিশ্লেষণ'),
            ('Day46-Upwork-Profile-and-Proposals.docx', 'Upwork প্রোফাইল ও প্রস্তাবের খসড়া', 'প্রথম দুই লাইনের ৫ খসড়া ও তিন প্রস্তাবের ছক')]


# ------------------------------------------------------------------ Day 47
def milestone_sheet(wb):
    hd, rows = lt(47, 'মাইলস্টোন', 'ডেলিভারি', 'কেন এভাবে')
    ws, f, l = O.sheet(wb, 'মাইলস্টোন', 'মাইলস্টোন কাঠামো — প্রথমটা ছোট',
                       'প্রতিটা ডেলিভারি পর্যবেক্ষণযোগ্য হবে। fund না হলে কাজ শুরু নয়। প্রকল্পের মোট দাম B-কলামের নিচে বসান।',
                       hd + ['আমার ডেলিভারি', '% অংশ', 'টাকা', 'তারিখ', 'Funded?'],
                       [r + ['', None, None, '', ''] for r in rows], [12, 28, 30, 30, 10, 12, 12, 10], blank=0,
                       lists={8: ['হ্যাঁ', 'না']}, number_cols={5: '0%', 6: '#,##0', 7: 'yyyy-mm-dd'})
    tot = l + 2
    ws.cell(row=tot, column=1, value='প্রকল্পের মোট দাম').font = O.xfont(11, True)
    ws.cell(row=tot, column=2).fill = PatternFill('solid', fgColor='FFF7D6')
    ws.cell(row=tot, column=2).number_format = '#,##0'
    for r in range(f, l + 1):
        ws.cell(row=r, column=6, value='=IF(OR(E%d="",$B$%d=""),"",E%d*$B$%d)' % (r, tot, r, tot)).number_format = '#,##0'
    ws.cell(row=tot + 1, column=1, value='% যোগফল').font = O.xfont(11, True)
    ws.cell(row=tot + 1, column=2, value='=SUM(E%d:E%d)' % (f, l)).number_format = '0%'
    return ws


@day(47)
def d47(out):
    wb = O.new_book()
    ws = wb.create_sheet('হার নির্ধারণ')
    ws.sheet_view.showGridLines = False
    ws['A1'] = 'মেঝে থেকে হার — ঘণ্টাভিত্তিক ও নির্দিষ্ট দাম'
    ws['A1'].font = O.xfont(15, True, O.B1)
    ws['A2'] = 'কোর্সের সূত্র: রেট = মাসিক লক্ষ্য ÷ কাজের ঘণ্টা; দাম = রেট × ঘণ্টা × ১.৩ (যোগাযোগ, সংশোধন ও অপ্রত্যাশিত সময়ের জন্য)।'
    ws['A2'].font = O.xfont(10, False, O.MUTED)
    ws.column_dimensions['A'].width = 46
    ws.column_dimensions['B'].width = 18
    O.label_value(ws, 4, [('মাসিক আয়ের লক্ষ্য (টাকা)', None, '#,##0'),
                          ('মাসে বিলযোগ্য কাজের ঘণ্টা', None, '0'),
                          ('মেঝে — ঘণ্টার হার (টাকা)', '=IF(B5>0,B4/B5,"")', '#,##0'),
                          ('একটা প্রকল্পে আনুমানিক ঘণ্টা', None, '0.0'),
                          ('নির্দিষ্ট দাম = রেট × ঘণ্টা × ১.৩', '=IF(AND(B6<>"",B7<>""),B6*B7*1.3,"")', '#,##0'),
                          ('ডলারে দেখতে চাইলে — আজকের বিনিময় হার (১ USD = ? টাকা)', None, '0.00'),
                          ('ঘণ্টার হার (USD)', '=IF(AND(B6<>"",B9>0),B6/B9,"")', '0.00'),
                          ('নির্দিষ্ট দাম (USD)', '=IF(AND(B8<>"",B9>0),B8/B9,"")', '#,##0')])
    for r in (4, 5, 7, 9):
        ws.cell(row=r, column=2).fill = PatternFill('solid', fgColor='FFF7D6')
    ws['A13'] = 'বিনিময় হার নিজে দেখে বসান — এটা প্রতিদিন বদলায়।'
    ws['A13'].font = O.xfont(10, False, O.MUTED)
    hd, rows = lt(47, 'Hourly')
    O.sheet(wb, 'Hourly বনাম Fixed', 'কোনটি কখন (Day 47)', 'নিচে নিজের কাজের ধরন অনুযায়ী লিখিত যুক্তি দিন।',
            hd, rows, [24, 36, 36], blank=0)
    milestone_sheet(wb)
    O.sheet(wb, 'বিরোধ-প্রস্তুতি', 'বিরোধ-প্রস্তুতির চেকলিস্ট — কী কী প্রমাণ রাখবেন', '',
            ['প্রমাণ', 'কোথায় রাখছি', 'আছে?'], [['', '', ''] for _ in range(8)], [40, 30, 10], blank=0, lists={3: ['হ্যাঁ', 'না']})
    wb.save(out('Day47-Rate-Calculator-and-Milestones.xlsx'))
    return [('Day47-Rate-Calculator-and-Milestones.xlsx', 'হার ক্যালকুলেটর ও মাইলস্টোন',
             'কোর্সের সূত্রে মেঝে-হার ও নির্দিষ্ট দাম, Hourly বনাম Fixed, % দিয়ে টাকা ভাগের মাইলস্টোন ও বিরোধ-প্রস্তুতি')]


# ------------------------------------------------------------------ Day 48
@day(48)
def d48(out):
    doc = O.new_doc('মূল্য কৌশল নথি — পাঁচ অংশ', 'Day 48 · JS-48', 'হোমওয়ার্ক: "আমি এই দামের নিচে কাজ করব না, কারণ ___।" — কারণ লিখতে না পারলে মেঝে এখনো ঠিক হয়নি।')
    parts = [x for x in L.bold_leads(sec_body(48, 'পূর্ণাঙ্গ মূল্য')) if x.startswith('অংশ')]
    for p in parts:
        O.h(doc, p, 11.5, O.INK)
        O.answer_box(doc, 3)
    O.h(doc, 'দাম বাড়ানোর বার্তা — পুরনো ক্লায়েন্টের জন্য')
    O.answer_box(doc, 5)
    O.h(doc, 'তিনটি সংশোধন-অনুরোধ — শ্রেণি ও উত্তর')
    O.table(doc, ['অনুরোধ', 'শ্রেণি (চুক্তির ভেতরে / বাইরে / অস্পষ্ট)', 'আমার উত্তর'], [], [5, 4.5, 7.5], blank_rows=3)
    O.h(doc, '৯০ দিনের বাইরের প্রচার পরিকল্পনা')
    O.table(doc, ['সপ্তাহ', 'চ্যানেল', 'কনটেন্ট (কাজ দেখানো, "hire me" নয়)', 'লিংক'],
            [['১–৪', '', '', ''], ['৫–৮', '', '', ''], ['৯–১৩', '', '', '']], [2, 3.5, 8, 3.5])
    O.h(doc, 'র‍্যাঙ্কিং-বান্ধব আচরণের ব্যক্তিগত চেকলিস্ট')
    O.checklist(doc, ['%s — %s' % (r[0], r[1]) for r in lt(48, 'আচরণ', 'কেন কাজ করে')[1]])
    doc.save(out('Day48-Pricing-Strategy-Document.docx'))
    return [('Day48-Pricing-Strategy-Document.docx', 'মূল্য কৌশল নথি',
             'পাঠের পাঁচ অংশ, দাম বাড়ানোর বার্তা, সংশোধন-শ্রেণি, ৯০ দিনের প্রচার ও র‍্যাঙ্কিং চেকলিস্ট')]


# ------------------------------------------------------------------ Day 49
@day(49)
def d49(out):
    wb = O.new_book()
    O.readme(wb, 'Day 49 — সংহত ব্যবস্থাপনা ফাইল', [
        'Day 49-এর নির্দেশনা: ছয়টাকে একটা জায়গায় আনুন — একটা Google Sheets ফাইলে ছয়টি ট্যাব।',
        '• CRM (Day 33) · প্রকল্প বোর্ড (Day 40) · বিড ট্র্যাকার (Day 44) · ধারণক্ষমতা (Day 45) · মাইলস্টোন (Day 47) · সময় ট্র্যাকিং (Day 49)',
        'আগের দিনের ডেটা থাকলে সেই ট্যাবে কপি-পেস্ট করুন।',
        'প্রতিদিন সকালে পাঁচ মিনিট — আজ কী ডেলিভারি, কার উত্তরের অপেক্ষায়, কী আটকে যেতে পারে।'])
    hd, rows = lt(33, 'কলাম', 'কেন')
    O.sheet(wb, 'CRM', 'CRM', 'নাম পুরো না লিখে কোড/আদ্যক্ষর।', [r[0] for r in rows], [], [22, 26, 16, 16, 30], blank=30,
            lists={4: ['নতুন', 'আলোচনায়', 'গ্রাহক', 'হারানো']})
    hd, rows = lt(40, '#', 'জিনিস', 'কী থাকবে')
    O.sheet(wb, 'প্রকল্প বোর্ড', 'প্রকল্প বোর্ড', 'Day 40-এর চার জিনিস: ' + ' · '.join(r[1] for r in rows),
            ['প্রকল্প', 'ক্লায়েন্ট (কোড)', 'অবস্থা', 'পরের ডেলিভারি', 'ডেডলাইন', 'কার অপেক্ষায়', 'নোট'], [],
            [24, 16, 14, 26, 12, 16, 30], blank=20, lists={3: ['করতে হবে', 'চলছে', 'রিভিউতে', 'শেষ']},
            number_cols={5: 'yyyy-mm-dd'})
    ws, f, l = bid_tracker(wb)
    capacity_sheet(wb)
    milestone_sheet(wb)
    hd, rows = lt(49, 'কলাম', 'কেন')
    cols = ['তারিখ', 'প্রকল্প', 'কাজের ধরন', 'ঘণ্টা', 'বিলযোগ্য?', 'নোট']
    ws6, f6, l6 = O.sheet(wb, 'সময় ট্র্যাকিং', 'সময় ট্র্যাকিং', 'ঘণ্টা মাপা, অনুমান নয়।', cols, [], [12, 22, 16, 10, 12, 30], blank=150,
                          lists={3: ['গবেষণা', 'তৈরি', 'সংশোধন', 'যোগাযোগ'], 5: ['হ্যাঁ', 'না']},
                          number_cols={1: 'yyyy-mm-dd', 4: '0.0'})
    r0 = 4
    ws6.cell(row=r0 - 1, column=8, value='প্রকৃত ঘণ্টা-আয়').font = O.xfont(12, True, O.B1)
    lab = [('মোট ঘণ্টা', '=SUM(D%d:D%d)' % (f6, l6), '0.0'),
           ('বিলযোগ্য ঘণ্টা', '=SUMIF(E%d:E%d,"হ্যাঁ",D%d:D%d)' % (f6, l6, f6, l6), '0.0'),
           ('বিলযোগ্য %', '=IF(I4>0,I5/I4,"")', '0%'),
           ('এই সময়ে মোট আয় (টাকা)', None, '#,##0'),
           ('প্রকৃত ঘণ্টা-আয় = মোট আয় ÷ মোট ঘণ্টা', '=IF(AND(I4>0,I7<>""),I7/I4,"")', '#,##0')]
    for i, (a, v, fmt) in enumerate(lab, r0):
        ws6.cell(row=i, column=8, value=a).font = O.xfont(10.5, True)
        c = ws6.cell(row=i, column=9, value=v)
        c.number_format = fmt
        c.border = O.BOX
        c.fill = PatternFill('solid', fgColor='FFF7D6' if v is None else 'EEF9F7')
    ws6.column_dimensions['H'].width = 38
    ws6.column_dimensions['I'].width = 14
    bid_metrics(wb, 'বিড ট্র্যাকার', f, l)
    wb.save(out('Day49-Integrated-Management-File.xlsx'))
    return [('Day49-Integrated-Management-File.xlsx', 'সংহত ব্যবস্থাপনা ফাইল (ছয় ট্যাব)',
             'CRM, প্রকল্প বোর্ড, বিড ট্র্যাকার, ধারণক্ষমতা, মাইলস্টোন ও সময় ট্র্যাকিং — প্রকৃত ঘণ্টা-আয় নিজে হিসাব হয়')]


# ------------------------------------------------------------------ Day 50
@day(50)
def d50(out):
    wb = O.new_book()
    hd, rows = lt(50, 'সপ্তাহ', 'লক্ষ্য')
    O.sheet(wb, '৩০ দিনের পরিকল্পনা', 'আগামীকাল থেকে — ৩০ দিনের পরিকল্পনা', 'সাপ্তাহিক লক্ষ্য পাঠ থেকে; প্রতিদিন ৯০ মিনিট ক্যালেন্ডারে বসান।',
            hd + ['আমার নির্দিষ্ট কাজ', 'হয়েছে?'], [r + ['', ''] for r in rows], [12, 44, 44, 12], blank=0, lists={4: ['হ্যাঁ', 'না']})
    ws, f, l = O.sheet(wb, 'দৈনিক ৯০ মিনিট', 'দৈনিক ৯০ মিনিট — ৩০ দিন', '',
                       ['দিন', 'তারিখ', 'কী করলাম', 'মিনিট', 'ফল'], [[L.bn(i), '', '', '', ''] for i in range(1, 31)],
                       [6, 12, 44, 10, 34], blank=0, number_cols={2: 'yyyy-mm-dd'})
    O.label_value(ws, l + 2, [('মোট মিনিট', '=SUM(D%d:D%d)' % (f, l)), ('৯০ মিনিট পূর্ণ হওয়া দিন', '=COUNTIF(D%d:D%d,">=90")' % (f, l))])
    hd, rows = lt(50, 'অবস্থা', 'মানে', 'পরের পদক্ষেপ')
    O.sheet(wb, 'বিড নির্ণয়', 'বিড ট্র্যাকার বিশ্লেষণ — নির্ণয় (Day 50)',
            'Day 44/49-এর ট্র্যাকারের তিন হার বসিয়ে কোন অবস্থায় আছেন মিলিয়ে নিন। নির্ণয় ডেটা থেকে, অনুমান থেকে নয়।',
            hd + ['আমার অবস্থা?'], [r + [''] for r in rows], [30, 34, 40, 14], blank=0, lists={4: ['✓']})
    assets = []
    for d, key in [(19, ('সম্পদ', 'কোন দিনে বানানো')), (35, ('সম্পদ', 'কোন দিনে')), (40, ('সম্পদ', 'কোন দিনে')),
                   (45, ('সম্পদ', 'কোন দিনে')), (50, ('সম্পদ', 'কোন দিনে'))]:
        hd, rows = lt(d, *key)
        i_s = hd.index('সম্পদ')
        i_d = [i for i, h in enumerate(hd) if 'দিনে' in h][0]
        for r in rows:
            assets.append([r[i_s], r[i_d], '', ''])
    O.sheet(wb, '৫০ দিনের সম্পদ', 'পঞ্চাশ দিনের সম্পদের তালিকা',
            'পাঠের পর্যালোচনা চেকলিস্টগুলো থেকে একসাথে। প্রতিটার লিংক বসান — JS-50-এ লিংকগুলো কাজ করতে হবে।',
            ['সম্পদ', 'কোন দিনে', 'লিংক', 'আছে?'], assets, [44, 14, 44, 10], blank=5, lists={4: ['হ্যাঁ', 'না']})
    O.sheet(wb, 'আত্ম-মূল্যায়ন', 'সংক্ষিপ্ত আত্ম-মূল্যায়ন', '', ['প্রশ্ন', 'উত্তর'],
            [['সবচেয়ে শক্ত জায়গা', ''], ['সবচেয়ে দুর্বল জায়গা', ''], ['পরের তিন মাসে কী শিখব', ''],
             ['পেমেন্ট ও কর — কোন অফিসিয়াল উৎস দেখব, কার সাথে কথা বলব', '']], [44, 70], blank=0)
    wb.save(out('Day50-30-Day-Plan-and-Course-Assets.xlsx'))
    return [('Day50-30-Day-Plan-and-Course-Assets.xlsx', '৩০ দিনের পরিকল্পনা ও কোর্সের সম্পদ',
             'সাপ্তাহিক লক্ষ্য, দৈনিক ৯০ মিনিটের লগ, বিড নির্ণয়, পর্যালোচনা চেকলিস্ট থেকে ৫০ দিনের সম্পদ আর আত্ম-মূল্যায়ন')]
