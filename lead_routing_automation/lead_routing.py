"""Lead routing automation, Zap-style: runs locally, no accounts.

Does the same five steps a Zapier or Make scenario performs when a form
submission arrives: trigger -> filter -> format -> three actions -> run log.

  action 1: append the lead to a CRM sheet
  action 2: render the first reply message, ready to send
  action 3: create a follow-up task with a due date

Usage: python lead_routing.py sample_form_submissions.csv crm_out.xlsx
"""
import sys, csv, re, datetime
import openpyxl

INTEREST = {
    'automation': 'أتمتة سير العمل',
    'تلقائي': 'أتمتة سير العمل',
    'bot': 'بوت محادثة',
    'chatbot': 'بوت محادثة',
    'بوت': 'بوت محادثة',
    'excel': 'أتمتة إكسل والتقارير',
    'اكسل': 'أتمتة إكسل والتقارير',
    'إكسل': 'أتمتة إكسل والتقارير',
}
HIGH_TRUST_SOURCES = {'referral', 'website'}


def norm_phone(raw):
    d = re.sub(r'\D', '', raw or '')
    if d.startswith('0020'):
        d = d[2:]
    if len(d) == 12 and d.startswith('20'):
        return '+' + d
    if len(d) == 11 and d.startswith('0'):
        return '+20' + d[1:]
    if len(d) == 10 and d.startswith('1'):
        return '+20' + d
    return ''


def tidy_name(raw):
    s = re.sub(r'\s+', ' ', (raw or '').strip())
    return s.title() if s.isascii() else s


def parse_budget(raw):
    s = (raw or '').strip().lower()
    if not s or 'غير محدد' in s:
        return (None, None)
    s = re.sub(r'(egp|جنيه|ج\.م)', '', s).strip()

    def num(x):
        x = x.strip()
        if x.endswith('k'):
            return int(float(x[:-1]) * 1000)
        return int(float(x))

    m = re.match(r'^(\d+(?:\.\d+)?k?)\s*[-\u2013]\s*(\d+(?:\.\d+)?k?)$', s)
    if m:
        return (num(m.group(1)), num(m.group(2)))
    m = re.match(r'^(?:about|حوالي|~)?\s*(\d+(?:\.\d+)?k?)$', s)
    if m:
        return (num(m.group(1)), num(m.group(1)))
    return (None, None)


def parse_dt(raw):
    for fmt in ('%Y-%m-%d %H:%M', '%Y-%m-%d'):
        try:
            return datetime.datetime.strptime((raw or '').strip(), fmt)
        except ValueError:
            pass
    return None


def next_followup(dt):
    due = dt + datetime.timedelta(days=2)
    while due.weekday() in (4, 5):        # Friday and Saturday weekend
        due += datetime.timedelta(days=1)
    return due.date().isoformat()


def is_test(row):
    blob = ' '.join(str(v or '') for v in row.values()).lower()
    return 'test' in blob or 'demo' in blob


def main(src, dst):
    rows = list(csv.DictReader(open(src, encoding='utf-8')))
    dropped, seen, leads = [], {}, []

    for i, r in enumerate(rows, start=2):
        name = tidy_name(r.get('name'))
        phone = norm_phone(r.get('phone'))
        if is_test(r):
            dropped.append((i, name, 'test row'))
            continue
        if not name:
            dropped.append((i, '', 'missing name'))
            continue
        if not phone:
            dropped.append((i, name, 'missing or invalid phone'))
            continue
        if phone in seen:
            dropped.append((i, name, 'duplicate of row %d' % seen[phone]))
            continue
        seen[phone] = i

        bmin, bmax = parse_budget(r.get('budget'))
        label = INTEREST.get((r.get('interest') or '').strip().lower(), '')
        source = (r.get('source') or '').strip().lower()
        score = 1 + (2 if bmin is not None else 0) + (1 if label else 0)
        score += 1 if source in HIGH_TRUST_SOURCES else 0
        dt = parse_dt(r.get('submitted_at')) or datetime.datetime(2026, 1, 1)
        leads.append({
            'id': 'L-%03d' % (len(leads) + 1),
            'received': dt.strftime('%Y-%m-%d %H:%M'),
            'name': name,
            'phone': phone,
            'city': tidy_name(r.get('city')) or '-',
            'interest': label or 'غير محدد',
            'budget_min': bmin,
            'budget_max': bmax,
            'source': source or '-',
            'score': score,
            'status': 'new',
            'followup': next_followup(dt),
        })

    # action 2: first reply, one per lead
    for l in leads:
        msg = ('أهلاً %s، شكراً لتواصلك بخصوص %s. استلمنا طلبك وسنرد عليك '
               'خلال يوم عمل واحد لتحديد التفاصيل.' % (l['name'], l['interest']))
        if l['budget_min'] is not None:
            if l['budget_min'] == l['budget_max']:
                msg += ' الميزانية المسجّلة: %d جنيه.' % l['budget_min']
            else:
                msg += ' الميزانية المسجّلة: %d إلى %d جنيه.' % (l['budget_min'], l['budget_max'])
        l['message'] = msg

    # workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Leads'
    H = ['lead_id', 'received', 'name', 'phone', 'city', 'interest',
         'budget_min', 'budget_max', 'source', 'score', 'status', 'follow_up']
    ws.append(H)
    for l in leads:
        ws.append([l['id'], l['received'], l['name'], l['phone'], l['city'],
                   l['interest'], l['budget_min'], l['budget_max'], l['source'],
                   l['score'], l['status'], l['followup']])

    wsd = wb.create_sheet('Dropped')
    wsd.append(['csv_row', 'name', 'reason'])
    for d in dropped:
        wsd.append(list(d))

    wss = wb.create_sheet('Summary')
    wss.append(['city', 'leads'])
    cities = {}
    for l in leads:
        cities[l['city']] = cities.get(l['city'], 0) + 1
    for c, n in sorted(cities.items(), key=lambda x: (-x[1], x[0])):
        wss.append([c, n])
    wss.append(['ALL', len(leads)])
    wb.save(dst)

    with open('messages_out.csv', 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['phone', 'name', 'message'])
        for l in leads:
            w.writerow([l['phone'], l['name'], l['message']])

    reasons = {}
    for d in dropped:
        k = d[2].split(' of ')[0]
        reasons[k] = reasons.get(k, 0) + 1

    log = [
        'run log - lead routing',
        'input file: %s' % src,
        'rows in: %d' % len(rows),
        'leads created: %d' % len(leads),
        'dropped: %d (%s)' % (len(dropped), ', '.join('%s=%d' % kv for kv in sorted(reasons.items()))),
        'messages rendered: %d' % len(leads),
        'follow-up tasks: %d' % len(leads),
        'cities: %s' % ', '.join('%s=%d' % kv for kv in sorted(cities.items(), key=lambda x: (-x[1], x[0]))),
    ]
    open('run_log.txt', 'w', encoding='utf-8').write('\n'.join(log) + '\n')

    print('rows in=%d leads=%d dropped=%d (%s) messages=%d tasks=%d'
          % (len(rows), len(leads), len(dropped),
             ', '.join('%s=%d' % kv for kv in sorted(reasons.items())),
             len(leads), len(leads)))
    print('cities: %s' % ', '.join('%s=%d' % kv for kv in sorted(cities.items(), key=lambda x: (-x[1], x[0]))))


main(*sys.argv[1:3])
