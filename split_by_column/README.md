# Split a file by column

> **Demo data only.** The sample files in this folder are generated for testing. No client data.

Split one sheet into a separate Excel file for each value of a column (department, branch, client). Empty cells go to blank.xlsx.

![before and after](before_after.png)

![demo](demo.gif)

## Run it

Requirements: Python 3 and `pip install openpyxl`.

```
python split_by_column.py sample_staff.xlsx dept my_by_dept
```

Real output of that command on the sample:

```
files=4 rows out=30
```

The sample input is in this folder. The result file we got when we ran it on the sample is also here, so you can compare it with yours (your run writes a file with the name you give it).

## Tested

Result on the sample: 30 rows became 4 files (IT 9, HR 7, Sales 10, blank 4), total 30.

## Limits

Reads the first sheet only. Tested on demo data, not on real client data.

---

<div dir="rtl">

## بالعربي: تقسيم ملف حسب عمود

تقسيم شيت واحد لملف إكسل منفصل لكل قيمة في عمود (قسم، فرع، عميل). الخلايا الفاضية بتتجمع في blank.xlsx.

</div>

```text
تقسيم شيت إكسل لملف منفصل لكل قسم أو فرع

المطلوب: بايثون 3 + مكتبة openpyxl (pip install openpyxl)

المدخلات: شيت واحد واسم العمود اللي هتقسم عليه (مثلا dept).
المخرجات: ملف إكسل لكل قيمة في العمود، والخلايا الفاضية تتجمع في ملف blank.xlsx.

التشغيل:
python split_by_column.py sample_staff.xlsx dept my_by_dept

مثال قبل وبعد: قبل: ملف واحد 30 صف. بعد: 4 ملفات (IT 9، HR 7، Sales 10، blank 4) مجموعها 30.

حدود: بيانات تجريبية. بياخد أول شيت بس.
الأداة اتجربت على بيانات تجريبية مش بيانات عميل حقيقي.
```
