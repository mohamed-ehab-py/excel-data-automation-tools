# Weekly hours report

> **Demo data only.** The sample files in this folder are generated for testing. No client data.

Turn a clock-in/clock-out log into hours per employee per week. Rows with a missing time or an exit before entry go to a Review sheet.

![before and after](before_after.png)

![demo](demo.gif)

## Run it

Requirements: Python 3 and `pip install openpyxl`.

```
python hours_report.py sample_log.xlsx my_hours_out.xlsx
```

Real output of that command on the sample:

```
rows in=36 counted=34 to review=2 employee-weeks=6
```

The sample input is in this folder. The result file we got when we ran it on the sample is also here, so you can compare it with yours (your run writes a file with the name you give it).

## Tested

Result on the sample: 36 rows, 34 counted, 2 for review, 6 employee-weeks, hours matched the independent calculation.

## Limits

Does not handle shifts that cross midnight. Tested on demo data, not on real client data.

---

<div dir="rtl">

## بالعربي: تقرير ساعات العمل

تحويل سجل الحضور والانصراف لساعات كل موظف في كل أسبوع. الصفوف الناقصة أو اللي الخروج فيها قبل الدخول بتروح لشيت Review.

</div>

```text
تقرير ساعات العمل الأسبوعية من سجل الحضور والانصراف

المطلوب: بايثون 3 + مكتبة openpyxl (pip install openpyxl)

المدخلات: شيت فيه employee,date,in,out (الوقت بصيغة HH:MM).
المخرجات: شيت Hours بساعات كل موظف في كل أسبوع، وشيت Review للصفوف الناقصة أو اللي الخروج فيها قبل الدخول.

التشغيل:
python hours_report.py sample_log.xlsx my_hours_out.xlsx

مثال قبل وبعد: قبل: 36 صف سجل. بعد: 34 اتحسبوا و2 للمراجعة، 6 أسابيع، الساعات طابقت الحساب المستقل.

حدود: بيانات تجريبية. مبيحسبش ورديات عابرة لنص الليل.
الأداة اتجربت على بيانات تجريبية مش بيانات عميل حقيقي.
```
