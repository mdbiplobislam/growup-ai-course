"""Job Sheet workbook (DOCX): the day's Job Sheet steps as written in the
lesson, each with space for the learner's answer, then the success criteria
as a checklist and the homework. Learners fill it in Google Docs or Word,
then submit the link on the course site."""
import lesson as L
import office as O


def build(day, out_path):
    d = L.load(day)
    js = L.job_sheet(d['content'])
    if not js or not js['steps']:
        return False
    k = '%02d' % int(day)
    doc = O.new_doc(js['title'] + ' — ওয়ার্কবুক', 'Day %s · %s' % (k, d['title']),
                    'নিচের প্রতিটা ধাপের নিচের বাক্সে আপনার উত্তর, লিংক বা স্ক্রিনশট বসান। '
                    'শেষ হলে Google Drive-এ রেখে লিংকটা কোর্স সাইটে "আমার কাজ" অংশে জমা দিন।')
    O.fields(doc, ['নাম', 'ব্যাচ', 'তারিখ'])
    if js.get('intro'):
        O.para(doc, js['intro'], 11, True)
    for i, step in enumerate(js['steps'], 1):
        O.h(doc, 'ধাপ %s' % L.bn(i), 11, O.B1)
        O.para(doc, step[0], 11)
        if len(step) > 1:
            O.bullets(doc, step[1:], '–', 10.5)
        long = any(w in step[0] for w in ('লিখুন', 'রিপোর্ট', 'বানান', 'তৈরি', 'Summary', 'পরিকল্পনা', 'প্রস্তাব'))
        O.answer_box(doc, 6 if long else 4, 'আপনার উত্তর / লিংক / স্ক্রিনশট')
    if js['criteria']:
        O.h(doc, 'সফলতার মানদণ্ড — জমা দেওয়ার আগে মিলিয়ে নিন', 12, O.B3D)
        O.checklist(doc, js['criteria'])
    if js['homework']:
        O.h(doc, 'হোমওয়ার্ক', 12, O.B3D)
        O.para(doc, js['homework'], 10.5)
        O.answer_box(doc, 5)
    O.note(doc, 'ফাইলের নাম: JS-%s-আপনার নাম · পাঠের পুরো ব্যাখ্যা কোর্স সাইটে Day %s-এ।' % (k, k))
    doc.save(out_path)
    return True
