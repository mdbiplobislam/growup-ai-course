"""Build every day's downloads and the list the site shows.

    pip install python-pptx python-docx openpyxl
    python tools/downloads/build.py            # all 50 days
    python tools/downloads/build.py 20 21 22   # only these days

Writes downloads/dayNN/* and data/resources.json. Each day gets a slide
deck and a Job Sheet workbook made from its lesson text, plus the
day-specific templates in templates.py. Re-run after a lesson changes.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import deck       # noqa: E402
import lesson as L  # noqa: E402
import templates  # noqa: E402
import workbook   # noqa: E402

ROOT = L.ROOT
OUT = os.path.join(ROOT, 'downloads')
INDEX = os.path.join(ROOT, 'data', 'resources.json')

KIND = {'pptx': 'PowerPoint', 'xlsx': 'Excel / Sheets', 'docx': 'Word / Docs', 'csv': 'CSV'}


def size_label(path):
    b = os.path.getsize(path)
    return L.bn('%d KB' % max(1, round(b / 1024)))


def build_day(n):
    k = '%02d' % n
    folder = os.path.join(OUT, 'day' + k)
    os.makedirs(folder, exist_ok=True)
    for f in os.listdir(folder):
        os.remove(os.path.join(folder, f))
    items = []

    def out(name):
        return os.path.join(folder, name)

    title = L.load(n)['title']
    deck_name = 'Day%s-Slides.pptx' % k
    count = deck.build(n, out(deck_name))
    what = 'পাঠের মূল অংশ, ছবি, ছক' if L.images(n) else 'পাঠের মূল অংশ, ছক'
    items.append((deck_name, 'আজকের স্লাইড', '%s, পাঁচটা কথা ও আজকের কাজ — %sটি স্লাইড, ক্লাস ও রিভিশনের জন্য' % (what, L.bn(count))))
    js_name = 'Day%s-Job-Sheet-JS-%s-Workbook.docx' % (k, k)
    if workbook.build(n, out(js_name)):
        items.append((js_name, 'Job Sheet JS-%s ওয়ার্কবুক' % k, 'প্রতিটা ধাপের নিচে উত্তরের জায়গা, সফলতার মানদণ্ড ও হোমওয়ার্ক — পূরণ করে লিংক জমা দিন'))
    if n in templates.T:
        items[1:1] = templates.T[n](out)
    res = []
    for name, t, d in items:
        ext = name.rsplit('.', 1)[1]
        res.append({'f': 'downloads/day%s/%s' % (k, name), 't': t, 'd': d, 'k': ext,
                    'm': '%s · %s' % (KIND[ext], size_label(out(name)))})
    return res


def main(days):
    idx = {}
    if os.path.exists(INDEX):
        with open(INDEX, encoding='utf-8') as fh:
            idx = json.load(fh)
    for n in days:
        idx['%02d' % n] = build_day(n)
        print('Day %02d: %d files' % (n, len(idx['%02d' % n])))
    idx = dict(sorted(idx.items()))
    with open(INDEX, 'w', encoding='utf-8') as fh:
        json.dump(idx, fh, ensure_ascii=False, indent=1)
        fh.write('\n')


if __name__ == '__main__':
    args = [int(a) for a in sys.argv[1:]] or list(range(1, 51))
    main(args)
