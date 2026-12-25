# Automation and data tools (Python)

Nine small Python tools: two automation demos and seven spreadsheet jobs. Each one has sample input, the output it produced, a before/after image, a short terminal demo, and a README in English and Arabic.

Maintainer: Mohamed Ehab (`mohamed-ehab-py`). Live page: https://mohamed-ehab-py.github.io/excel-data-automation-tools/

**All data in this repo is demo data generated for testing. No client data is included.** Each tool was run on its sample files and checked against results computed independently. Limits are listed in each README.

| Tool | What it does |
|---|---|
| [Lead routing automation (Zap-style)](lead_routing_automation) | Take form submissions, drop duplicates and incomplete rows, then append the lead to a CRM sheet, render the first reply and set a follow-up task. |
| [WhatsApp order bot](whatsapp_order_bot) | Answer repeat customer questions, capture orders with totals, and hand the chat to a human when it should. |
| [Merge sheets](merge_sheets) | Merge many sheets (different column order, English or Arabic headers) into one clean table plus a per-branch summary. |
| [Sales cleaning and monthly report](sales_report) | Fix swapped price/quantity cells using the allowed price list, drop unpaid invoices, and build a monthly report. |
| [Split a file by column](split_by_column) | Split one sheet into a separate Excel file for each value of a column (department, branch, client). |
| [HTML tables to Excel](html_tables_to_excel) | Turn the tables in a saved HTML file into Excel sheets, one sheet per table. |
| [Weekly hours report](hours_report) | Turn a clock-in/clock-out log into hours per employee per week. |
| [Reconcile two lists](reconcile) | Match a bank statement against a ledger: matched rows, same reference with a different amount, and rows only on one side. |
| [Refresh a master sheet from exports](refresh_master) | Take a folder of periodic exports, upsert them into one master sheet by a key column, and keep a cumulative change log (new rows, changed cells, rows that went missing). |

Requirements: Python 3 and `pip install openpyxl`. Run each tool from its own folder, for example:

```
cd sales_report
python sales_report.py sample_sales.xlsx my_report.xlsx
```

---

<div dir="rtl">

# أدوات الأتمتة والبيانات

ثماني أدوات صغيرة: عرضان لأتمتة العمل، وست أدوات لأشغال إكسل الشائعة. كل أداة معاها ملف تجريبي، والناتج اللي طلع منه، صورة قبل وبعد، فيديو قصير للتشغيل، وشرح بالعربي والانجليزي.

**كل البيانات هنا بيانات تجريبية متولدة للاختبار. مفيش بيانات عملاء.** كل أداة اتجربت على ملفاتها وقورنت بنتيجة محسوبة بشكل مستقل. الحدود مكتوبة في README كل أداة.

المطلوب: بايثون 3 و `pip install openpyxl`.

</div>
