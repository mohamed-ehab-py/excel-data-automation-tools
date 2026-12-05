# Merge sheets

> **Demo data only.** The sample files in this folder are generated for testing. No client data.

Merge many sheets (different column order, English or Arabic headers) into one clean table plus a per-branch summary.

![before and after](before_after.png)

![demo](demo.gif)

## Run it

Requirements: Python 3 and `pip install openpyxl`.

```
python merge_sheets.py sample_branches.xlsx my_merged_report.xlsx
```

Real output of that command on the sample:

```
rows in=14 merged=14 blank skipped=0 grand total=722
```

The sample input is in this folder. The result file we got when we ran it on the sample is also here, so you can compare it with yours (your run writes a file with the name you give it).

## Tested

Result on the sample: 14 rows in, 14 merged, grand total 722, matching the independently computed total.

## Limits

Reads 4 columns only: date, item, qty, price. Tested on demo data, not on real client data.

---

<div dir="rtl">

## بالعربي: دمج الشيتات

دمج شيتات كتير (ترتيب الأعمدة أو لغة العناوين مختلفة) في جدول واحد نظيف مع ملخص لكل فرع.

</div>

```text
دمج شيتات الفروع في تقرير واحد

المطلوب: بايثون 3 + مكتبة openpyxl (pip install openpyxl)

المدخلات: ملف إكسل فيه شيت لكل فرع (ترتيب الأعمدة أو لغة العناوين ممكن تختلف: date/item/qty/price أو التاريخ/الصنف/الكمية/السعر).
المخرجات: شيت All فيه كل الصفوف مع اسم الفرع والإجمالي، وشيت Summary بإجمالي كل فرع.

التشغيل:
python merge_sheets.py sample_branches.xlsx my_merged_report.xlsx

مثال قبل وبعد: قبل: 3 شيتات (14 صف). بعد: شيت واحد 14 صف، الإجمالي 722 (طابق الحساب المستقل).

حدود: بيانات تجريبية. بيتعرف على 4 أعمدة بس: التاريخ والصنف والكمية والسعر.
الأداة اتجربت على بيانات تجريبية مش بيانات عميل حقيقي.
```
