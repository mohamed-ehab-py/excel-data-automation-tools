# WhatsApp order bot (rule-based, offline)

> **Demo data only.** The conversations and prices in this folder are generated for testing. No client data.

Replay a file of incoming WhatsApp messages through the bot logic and see what the bot answers, which orders it captures, and which chats it hands to a human.

![before and after](before_after.png)

![demo](demo.gif)

## What it does

- Answers the questions a shop gets every day: price, stock, delivery, payment, discount.
- Captures an order when the customer names an item and a quantity, prices it from `prices.csv`, and writes it to the orders sheet.
- Remembers the last item discussed, so "اطلب واحدة" straight after a price question becomes a real order.
- Hands the chat to a human on a complaint, a refund request, a request for a person, or two messages it cannot place.
- Writes the whole dialogue to `transcript_out.txt` and both sheets to `bot_out.xlsx` (`Orders`, `Handoff`).

## Run it

Requirements: Python 3 and `pip install openpyxl`.

```
python whatsapp_bot.py sample_conversations.txt prices.csv
```

Real output of that command on the sample:

```
messages=13 replies=13 contacts=4 orders=2 orders total=820 handoffs=1
```

The output files we got when we ran it are in this folder, so you can compare them with yours.

## Tested

Result on the sample: 13 messages from 4 contacts, 13 replies, 2 orders (2 x 250 = 500 and 1 x 320 = 320, total 820) and 1 handoff (the complaint). Counted by hand against the conversation file: every message is answered once, and the two orders are the two the sample is built around.

## Limits

- The demo **replays a file**. It does not connect to WhatsApp: that needs a Meta developer account and a business number. What is tested here is the bot logic and its output, not the WhatsApp connection.
- Rule-based, not an AI model: it matches Arabic keywords after normalising the letters. A question phrased in a way the rules do not cover gets the fallback answer, and after two of those the chat is handed to a human.
- One shop, four items, one price list, Arabic only. No images, no voice notes, no payment links.
- Tested on demo data, not on real customer conversations.

---

<div dir="rtl">

## بالعربي: بوت واتساب للطلبات

بوت بيرد على أسئلة العملاء المتكررة، بيسجّل الطلبات ويحسب الإجمالي، وبيحوّل الشات لموظف عند الشكوى أو لما يحتاج تدخل بشري.

**المحادثات والأسعار هنا تجريبية بالكامل.** مفيش بيانات عملاء.

### بيعمل إيه

- بيرد على أسئلة المحل اليومية: السعر، التوفر، التوصيل، الدفع، الخصم.
- بيسجّل الطلب لما العميل يذكر المنتج والكمية، ويحسب السعر من `prices.csv`، ويكتبه في شيت الطلبات.
- بيفتكر آخر منتج اتكلموا عنه، فـ«اطلب واحدة» بعد سؤال سعر بتتحول لطلب حقيقي.
- بيحوّل الشات لموظف عند الشكوى أو طلب الاسترجاع أو طلب موظف، أو رسالتين مش مفهومين على التوالي.
- بيكتب المحادثة كلها في `transcript_out.txt`، والشيتين في `bot_out.xlsx` (`Orders` و`Handoff`).

### التشغيل

```
python whatsapp_bot.py sample_conversations.txt prices.csv
```

النتيجة على الملف التجريبي:

```
messages=13 replies=13 contacts=4 orders=2 orders total=820 handoffs=1
```

### حدود

- العرض التجريبي **بيعيد تشغيل ملف**. مش متصل بواتساب: الربط محتاج حساب Meta developer ورقم بيزنس. اللي متجرب هنا هو منطق البوت وناتجه، مش الربط نفسه.
- قواعد كلمات، مش موديل ذكاء اصطناعي: بيطابق كلمات عربية بعد توحيد الحروف. السؤال اللي مش مغطى بياخد رد عام، وبعد اتنين منهم الشات بيتحول لموظف.
- محل واحد، أربع منتجات، قائمة أسعار واحدة، عربي بس. مفيش صور ولا رسايل صوتية ولا روابط دفع.
- اتجرب على بيانات تجريبية مش محادثات عملاء حقيقية.

</div>
