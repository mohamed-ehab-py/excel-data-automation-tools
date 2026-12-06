"""WhatsApp order bot, rule-based and offline.

Replays a file of incoming WhatsApp messages through the bot logic and writes
what the bot would answer, the orders it would capture and the chats it would
hand to a human. It does not connect to WhatsApp: that needs a Meta developer
account, so the demo stops at the bot logic and its output.

Usage: python whatsapp_bot.py sample_conversations.txt prices.csv
"""
import sys, csv, re
import openpyxl

WELCOME = ('أهلاً بك في المتجر. اكتب اسم المنتج أو سؤالك: الأسعار، التوصيل، '
           'الدفع، أو اطلب مباشرة.')
GREET = 'أهلاً بك. تحت أمرك: أسعار، توصيل، دفع، أو اطلب منتج.'
PRICE_UNKNOWN = ('أي منتج تقصد؟ المتوفر حالياً: طقم أكواب، شنطة لابتوب، '
                 'كوب سيراميك، ترمس 500 مل.')
DELIVERY = ('التوصيل: القاهرة والجيزة 50 جنيه، الإسكندرية 70 جنيه، '
            'باقي المحافظات 90 جنيه. الوصول من 2 إلى 3 أيام عمل.')
PAYMENT = 'الدفع كاش عند الاستلام، أو فودافون كاش أو إنستاباي على نفس الرقم.'
DISCOUNT = 'الخصم يبدأ من 5 قطع من نفس المنتج. أقل من كده السعر ثابت.'
THANKS = 'العفو، تحت أمرك في أي وقت.'
CLOSE = 'تمام، تحت أمرك وقت ما تحتاج.'
FALLBACK = ('مش متأكد إني فهمت. اكتب اسم المنتج، أو اسأل عن الأسعار '
            'أو التوصيل، أو اطلب مباشرة.')
COMPLAINT = ('آسف على ده. حوّلت الشات لموظف من الفريق وهيتواصل معاك '
             'خلال ساعات العمل.')

COMPLAINT_WORDS = ('شكوى', 'استرجاع', 'مرتجع', 'ناقص', 'مشكلة', 'غلط', 'تالف')
HUMAN_WORDS = ('موظف', 'حد يرد', 'كلمني', 'اتكلم مع حد')
DELIVERY_WORDS = ('توصيل', 'شحن', 'يوصل', 'التسليم')
PAYMENT_WORDS = ('فودافون', 'انستاباي', 'دفع', 'كاش', 'تحويل', 'فيزا')
DISCOUNT_WORDS = ('خصم', 'تخفيض', 'ارخص')
ORDER_WORDS = ('اطلب', 'عايز', 'محتاج', 'هاخد', 'احجز')
PRICE_WORDS = ('بكام', 'سعر', 'اسعار', 'كام')
STOCK_WORDS = ('متوفر', 'موجود', 'متاح', 'عندكم', 'عندك')
THANKS_WORDS = ('شكرا', 'متشكر')
CLOSE_WORDS = ('هفكر', 'خلاص', 'تمام كده')
GREET_WORDS = ('السلام عليكم', 'مرحبا', 'اهلا', 'هاي', 'صباح')

WORD_NUM = {'واحدة': 1, 'واحده': 1, 'واحد': 1, 'اتنين': 2, 'اثنين': 2,
            'تلاتة': 3, 'تلاته': 3, 'ثلاثة': 3}


def norm(s):
    s = re.sub(r'[\u064B-\u0652]', '', s or '')
    for a, b in (('أ', 'ا'), ('إ', 'ا'), ('آ', 'ا'), ('ى', 'ي'), ('ة', 'ه')):
        s = s.replace(a, b)
    return s


def has(t, words):
    return any(norm(w) in t for w in words)


def find_item(t, items):
    best, best_score = None, 0
    for name in items:
        words = [w for w in norm(name).split() if len(w) > 2]
        score = sum(1 for w in words if w in t)
        if score > best_score:
            best, best_score = name, score
    return best


def qty_from(t):
    m = re.search(r'\b(\d+)\b', t)
    if m:
        return int(m.group(1))
    for w, n in WORD_NUM.items():
        if norm(w) in t:
            return n
    return None


def detect(t, items):
    if has(t, COMPLAINT_WORDS):
        return 'complaint', None
    if has(t, HUMAN_WORDS):
        return 'human', None
    if has(t, DELIVERY_WORDS):
        return 'delivery', None
    if has(t, PAYMENT_WORDS):
        return 'payment', None
    if has(t, DISCOUNT_WORDS):
        return 'discount', None
    if has(t, ORDER_WORDS):
        return 'order', find_item(t, items)
    if has(t, PRICE_WORDS) or has(t, STOCK_WORDS):
        return 'price', find_item(t, items)
    if has(t, THANKS_WORDS):
        return 'thanks', None
    if has(t, CLOSE_WORDS):
        return 'close', None
    if has(t, GREET_WORDS):
        return 'greet', None
    return 'unknown', None


def main(chat_file, price_file):
    prices = {}
    for r in csv.DictReader(open(price_file, encoding='utf-8')):
        prices[r['item'].strip()] = int(r['price'])
    items = list(prices)

    state, transcript, orders, tickets = {}, [], [], []

    def reply(ts, text):
        transcript.append('[%s] البوت: %s' % (ts, text))

    def take_order(phone, item, qty, ts):
        oid = 'ORD-%03d' % (len(orders) + 1)
        total = qty * prices[item]
        orders.append({'id': oid, 'phone': phone, 'item': item, 'qty': qty,
                       'unit': prices[item], 'total': total, 'at': ts})
        return ('تم تسجيل طلبك: %d × %s = %d جنيه. رقم الطلب %s. '
                'هنأكد معاك العنوان قبل الشحن.' % (qty, item, total, oid))

    for raw in open(chat_file, encoding='utf-8'):
        raw = raw.strip()
        if not raw:
            continue
        ts, phone, text = [p.strip() for p in raw.split('|', 2)]
        st = state.setdefault(phone, {'seen': False, 'last_item': None,
                                      'pending_item': None, 'unmatched': 0})
        transcript.append('[%s] العميل %s: %s' % (ts, phone, text))
        first = not st['seen']
        st['seen'] = True
        t = norm(text)
        out = []

        # waiting for the quantity of a chosen item
        if st['pending_item']:
            q = qty_from(t)
            if q:
                out.append(take_order(phone, st['pending_item'], q, ts))
                st['pending_item'] = None
                st['unmatched'] = 0
                reply(ts, ' '.join(out))
                continue

        intent, item = detect(t, items)

        if first and intent not in ('complaint', 'human', 'greet'):
            out.append(WELCOME)

        if intent == 'complaint':
            tickets.append({'id': 'T-%03d' % (len(tickets) + 1), 'phone': phone,
                            'reason': 'شكوى أو استرجاع', 'message': text, 'at': ts})
            out.append(COMPLAINT)
        elif intent == 'human':
            tickets.append({'id': 'T-%03d' % (len(tickets) + 1), 'phone': phone,
                            'reason': 'طلب التحدث لموظف', 'message': text, 'at': ts})
            out.append('تمام، حوّلت الشات لموظف من الفريق.')
        elif intent == 'delivery':
            out.append(DELIVERY)
        elif intent == 'payment':
            out.append(PAYMENT)
        elif intent == 'discount':
            out.append(DISCOUNT)
        elif intent == 'order':
            item = item or st['last_item']
            q = qty_from(t)
            if item and q:
                out.append(take_order(phone, item, q, ts))
            elif item:
                st['pending_item'] = item
                st['last_item'] = item
                out.append('تمام، %s بسعر %d جنيه. كم الكمية المطلوبة؟'
                           % (item, prices[item]))
            else:
                out.append('أي منتج تحب تطلب؟ المتوفر: ' + '، '.join(items) + '.')
        elif intent == 'price':
            if item:
                st['last_item'] = item
                out.append('سعر %s: %d جنيه، ومتوفر حالياً.' % (item, prices[item]))
            else:
                out.append(PRICE_UNKNOWN)
        elif intent == 'thanks':
            out.append(THANKS)
        elif intent == 'close':
            out.append(CLOSE)
        elif intent == 'greet':
            out.append(GREET)
        else:
            st['unmatched'] += 1
            if st['unmatched'] >= 2:
                tickets.append({'id': 'T-%03d' % (len(tickets) + 1), 'phone': phone,
                                'reason': 'رسائل غير مفهومة', 'message': text, 'at': ts})
                out.append(FALLBACK + ' حوّلت الشات لموظف من الفريق.')
            else:
                out.append(FALLBACK)

        reply(ts, ' '.join(out))

    open('transcript_out.txt', 'w', encoding='utf-8').write('\n'.join(transcript) + '\n')

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Orders'
    ws.append(['order_id', 'phone', 'item', 'qty', 'unit_price', 'total', 'time', 'status'])
    for o in orders:
        ws.append([o['id'], o['phone'], o['item'], o['qty'], o['unit'],
                   o['total'], o['at'], 'confirmed'])

    wh = wb.create_sheet('Handoff')
    wh.append(['ticket_id', 'phone', 'reason', 'last_message', 'time', 'status'])
    for tk in tickets:
        wh.append([tk['id'], tk['phone'], tk['reason'], tk['message'], tk['at'], 'open'])
    wb.save('bot_out.xlsx')

    total = sum(o['total'] for o in orders)
    print('messages=%d replies=%d contacts=%d orders=%d orders total=%d handoffs=%d'
          % (len([l for l in transcript if 'العميل' in l]),
             len([l for l in transcript if 'البوت' in l]),
             len(state), len(orders), total, len(tickets)))


main(*sys.argv[1:3])
