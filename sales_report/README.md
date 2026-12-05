# Sales cleaning and monthly report

> **Demo data only.** The sample files in this folder are generated for testing. No client data.

Fix swapped price/quantity cells using the allowed price list, drop unpaid invoices, and build a monthly report.

![before and after](before_after.png)

![demo](demo.gif)

## Run it

Requirements: Python 3 and `pip install openpyxl`.

```
python sales_report.py sample_sales.xlsx my_report.xlsx
```

Real output of that command on the sample:

```
rows in=40 removed(not paid)=2 swapped fixed=10 to review=0 report lines=13 total qty=105
```

The sample input is in this folder. The result file we got when we ran it on the sample is also here, so you can compare it with yours (your run writes a file with the name you give it).

## Tested

Result on the sample: 40 rows in, 2 removed (not paid), 10 swapped cells fixed, 13 report lines, total qty 105, matching the correct count.

## Limits

Needs a price list. If quantity happens to equal price, a swap may go unnoticed. Tested on demo data, not on real client data.

---

<div dir="rtl">

## بالعربي: تنظيف المبيعات وتقرير شهري

تصحيح السعر والكمية المبدلين بالاعتماد على قائمة الأسعار، واستبعاد الفواتير غير المدفوعة، وعمل تقرير شهري.

</div>

```text
تقرير مبيعات شهري من شيت إكسل مع تصحيح السعر والكمية المبدلين

المطلوب: بايثون 3 + مكتبة openpyxl (pip install openpyxl)

المدخلات: ملف فيه شيت Sales (date,item,qty,price,invoice_status) وشيت Prices (item,price) بالأسعار المسموحة لكل صنف.
المخرجات: شيت Report بالكمية المباعة لكل صنف عند كل سعر في كل شهر، وشيت Fixed بالصفوف اللي اتصلحت، وشيت Review للصفوف اللي مش مفهومة.

التشغيل:
python sales_report.py sample_sales.xlsx my_report.xlsx

مثال قبل وبعد: قبل: 40 صف منهم 10 مبدلين و2 ملغية. بعد: 13 سطر تقرير، الإجمالي 105، طابق الحساب الصحيح.

حدود: بيانات تجريبية. لازم قائمة أسعار. لو الكمية بالصدفة = السعر ممكن مايتعرفش التبديل.
الأداة اتجربت على بيانات تجريبية مش بيانات عميل حقيقي.
```
