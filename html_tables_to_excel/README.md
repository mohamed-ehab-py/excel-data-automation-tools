# HTML tables to Excel

> **Demo data only.** The sample files in this folder are generated for testing. No client data.

Turn the tables in a saved HTML file into Excel sheets, one sheet per table. Numbers become real numbers (thousands separators removed).

![before and after](before_after.png)

![demo](demo.gif)

## Run it

Requirements: Python 3 and `pip install openpyxl`.

```
python html_tables_to_excel.py sample_page.html my_tables_out.xlsx
```

Real output of that command on the sample:

```
tables=2 rows=15
```

The sample input is in this folder. The result file we got when we ran it on the sample is also here, so you can compare it with yours (your run writes a file with the name you give it).

## Tested

Result on the sample: 2 tables, 15 rows, values matched the source.

## Limits

Works on a file you saved locally (it does not open websites). Simple tables, no merged cells. Tested on demo data, not on real client data.

---

<div dir="rtl">

## بالعربي: جداول HTML إلى إكسل

تحويل الجداول في ملف HTML محفوظ لشيتات إكسل، شيت لكل جدول. الأرقام بتتحول لأرقام فعلية (الفواصل بتتشال).

</div>

```text
استخراج الجداول من صفحة HTML محفوظة إلى إكسل

المطلوب: بايثون 3 + مكتبة openpyxl (pip install openpyxl)

المدخلات: ملف HTML محفوظ على جهازك (مش بيفتح مواقع).
المخرجات: شيت إكسل لكل جدول، والأرقام بتتحول لأرقام (الفواصل بتتشال).

التشغيل:
python html_tables_to_excel.py sample_page.html my_tables_out.xlsx

مثال قبل وبعد: قبل: صفحة فيها جدولين. بعد: شيتين (8 و5 صفوف + العناوين) والقيم طابقت المصدر.

حدود: بيانات تجريبية. جداول بسيطة بدون خلايا مدمجة.
الأداة اتجربت على بيانات تجريبية مش بيانات عميل حقيقي.
```
