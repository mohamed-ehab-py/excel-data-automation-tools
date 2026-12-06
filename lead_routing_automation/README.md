# Lead routing automation (Zap-style)

> **Demo data only.** The sample file in this folder is generated for testing. No client data.

Take form submissions, drop duplicates and incomplete rows, clean the data, then run the three actions a Zapier or Make scenario would run: append the lead to a CRM sheet, render the first reply message, and create a follow-up task.

![before and after](before_after.png)

![demo](demo.gif)

## What it does

1. **Trigger** - read the form export (`sample_form_submissions.csv`).
2. **Filter** - drop test rows, rows with no name or no usable phone, and repeat submissions from the same phone (the first one is kept).
3. **Format** - phones to `+20...`, budgets parsed (`5000-8000 EGP`, `about 3000`, `10k`), interests mapped to a service name, names tidied.
4. **Action 1** - append the lead to the CRM sheet with an id, a score and a status.
5. **Action 2** - render the first reply for each lead, ready to send.
6. **Action 3** - set a follow-up date two days out, moved to Sunday when it lands on Friday or Saturday.
7. **Run log** - `run_log.txt` records the count at every step.

## Run it

Requirements: Python 3 and `pip install openpyxl`.

```
python lead_routing.py sample_form_submissions.csv crm_out.xlsx
```

Real output of that command on the sample:

```
rows in=16 leads=10 dropped=6 (duplicate=2, missing name=1, missing or invalid phone=1, test row=2) messages=10 tasks=10
cities: Cairo=4, Alexandria=3, Giza=3
```

The script writes `crm_out.xlsx` (sheets `Leads`, `Dropped`, `Summary`), `messages_out.csv` and `run_log.txt`. The copies we got when we ran it are in this folder, so you can compare them with yours (your run writes files with the names you give it).

## Tested

Result on the sample: 16 rows in, 10 leads out, 6 dropped, 10 messages rendered, 10 follow-up tasks. The counts were checked against the file by hand: the six drops are two test rows, one row with no name, one row with no phone, and two repeat submissions from phones already in the list.

## Limits

- This script does **not** call Zapier or Make and needs no account. It runs the same steps locally so the logic and the output can be read before anything is paid for. The live version is built in the tool itself, on your accounts.
- One CSV in, one workbook out. No webhook listener, no retry queue, no email sending: the reply is rendered to a file, not sent.
- The score is a fixed rule (1 point base, 2 for a known budget, 1 for a recognised interest, 1 for a referral or website source), not a prediction.
- Phone handling assumes Egyptian numbers. Tested on demo data, not on real client data.

---

<div dir="rtl">

## بالعربي: أتمتة استقبال العملاء

استقبال طلبات النموذج، حذف المكرر والسجلات الناقصة، تنظيف البيانات، وبعدها نفس الخطوات اللي بيعملها سيناريو Zapier أو Make: إضافة العميل لجدول CRM، وتجهيز أول رد، وإنشاء مهمة متابعة.

**البيانات هنا تجريبية بالكامل.** مفيش بيانات عملاء.

### الخطوات

1. **البداية**: قراءة ملف النموذج (`sample_form_submissions.csv`).
2. **الفلترة**: استبعاد صفوف الاختبار، والصفوف اللي ملهاش اسم أو رقم صحيح، والطلبات المكررة من نفس الرقم (بنحتفظ بأول واحد).
3. **التنظيف**: توحيد الأرقام على صيغة `+20`، وفهم الميزانية (`5000-8000 EGP` أو `about 3000` أو `10k`)، وترتيب الأسماء.
4. **الإجراء الأول**: إضافة العميل لجدول CRM برقم وتسجيل تقييم وحالة.
5. **الإجراء التاني**: تجهيز أول رد لكل عميل جاهز للإرسال.
6. **الإجراء التالت**: تاريخ متابعة بعد يومين، ولو وقع يوم جمعة أو سبت يتحرك للأحد.

### التشغيل

```
python lead_routing.py sample_form_submissions.csv crm_out.xlsx
```

النتيجة على الملف التجريبي:

```
rows in=16 leads=10 dropped=6 (duplicate=2, missing name=1, missing or invalid phone=1, test row=2) messages=10 tasks=10
cities: Cairo=4, Alexandria=3, Giza=3
```

بيتولد ملف `crm_out.xlsx` فيه شيتات `Leads` و`Dropped` و`Summary`، وملف `messages_out.csv`، وملف `run_log.txt`.

### حدود

- السكربت **مش** بيكلم Zapier أو Make ومحتاجش أي حساب. بينفذ نفس الخطوات محليًا عشان تشوف المنطق والناتج قبل ما تدفع حاجة. النسخة الحقيقية بتتبني جوه الأداة نفسها وعلى حساباتك.
- ملف CSV واحد داخل، وملف إكسل واحد خارج. مفيش استقبال webhook، ولا إعادة محاولة، ولا إرسال إيميل: الرد بيتكتب في ملف ومش بيتبعت.
- التقييم قاعدة ثابتة (نقطة أساسية، و2 لو الميزانية معروفة، و1 لو الاهتمام معروف، و1 لو المصدر إحالة أو موقع)، مش تنبؤ.
- الأرقام المصرية بس. الأداة اتجربت على بيانات تجريبية مش بيانات عميل حقيقي.

</div>
