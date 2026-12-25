# Refresh a master sheet from a folder of exports

> **Demo data only.** The sample files in this folder are generated for testing. No client data.

Keep one master sheet up to date from a folder of periodic exports (monthly stock files, weekly client lists, daily price lists) and get a written record of exactly what changed between them.

![before and after](before_after.png)

## Run it

Requirements: Python 3 and `pip install openpyxl`. Windows, macOS or Linux.

```
python refresh_master.py sample_2026-01.xlsx master.xlsx
python refresh_master.py sample_2026-02.xlsx master.xlsx
python refresh_master.py sample_2026-03.xlsx master.xlsx
```

The first run creates `master.xlsx`. Every later run only processes the files that are new since last time, so on the monthly routine you drop the new export next to the old ones and run:

```
python refresh_master.py "sample_*.xlsx" master.xlsx
```

A folder works as well as a pattern: `python refresh_master.py exports/ master.xlsx`.

```
python refresh_master.py "sample_*.xlsx" master.xlsx --key "كود الصنف"   # match rows by this column (default: first column)
python refresh_master.py "sample_*.xlsx" master.xlsx --sheet المخزون      # read a named sheet inside each export
python refresh_master.py "sample_*.xlsx" master.xlsx --dry-run            # show what would change, save nothing
python refresh_master.py "sample_*.xlsx" master.xlsx --rebuild            # start over and apply every file again
```

CSV exports work too (utf-8 or utf-8-sig).

## What you get

Three sheets, all set right-to-left so Arabic reads correctly in Excel:

- **Master** — one row per key with the current values, plus `_first_seen`, `_last_seen`, `_source_file` and `_status` (جديد / متغيّر / كما هو / ناقص). Rows are coloured by status.
- **ChangeLog** — one row per change: run time, file, key, column, old value, new value, type. It keeps growing across runs, so it is the full history, not just the last run.
- **Summary** — one row per processed file: rows read, new, updated, unchanged, missing.

Nothing is ever deleted. A row that disappears from the newest export is marked **ناقص** and keeps its last values, and if it comes back later the log records **رجع**.

## Real output on the sample files

```
--- run 1: python refresh_master.py sample_2026-01.xlsx master_out.xlsx
sample_2026-01.xlsx: rows=8 new=8 updated=0 same=0 missing=0
TOTAL new=8 updated=0 missing=0 log_rows=8
saved master_out.xlsx
--- run 2: add February
sample_2026-02.xlsx: rows=8 new=1 updated=2 same=5 missing=1
TOTAL new=1 updated=2 missing=1 log_rows=4
saved master_out.xlsx
--- run 3: add March
sample_2026-03.xlsx: rows=10 new=1 updated=2 same=7 missing=0
TOTAL new=1 updated=2 missing=0 log_rows=4
saved master_out.xlsx
--- run 4: same folder again (nothing new)
skip (already applied): sample_2026-01.xlsx
skip (already applied): sample_2026-02.xlsx
skip (already applied): sample_2026-03.xlsx
nothing new: every file in the folder is already in the master
```

`before_after.txt` in this folder has the master before and after the March export, plus the same run log as text.

## Tested

Three monthly exports of the same 10-item shop list, with these changes planted in advance: a price change and a quantity change in February, a new item in February, an item missing in February, a quantity and a price change in March, a second new item in March, and one item returning in March with its old values. The tool found exactly those changes and nothing else — including two traps: an extra space in a name and a quantity written with Arabic-Indic digits (٢٢ instead of 22) were correctly not reported as changes.

## Limits

- One header row per export, and the first sheet unless you pass `--sheet`. Files with a title row above the header, or merged cells in the header, need cleaning first.
- Rows are matched by the key column only. If a key value itself changes between exports, the tool sees one row missing and one row new.
- If a column is renamed between exports, it is added as a new column; the old one stays and is not filled.
- Numbers are compared as numbers (12.50 = 12.5), text as trimmed text. Two different values that look the same in Excel (a date and its text form) are treated as a change.
- Not tested with Arabic RTL exports beyond openpyxl's own reading: the tool sets every output sheet to right-to-left, but if a source file stores RTL marks inside cell text, those marks are kept as they are.

---

<div dir="rtl">

## بالعربي: تحديث شيت رئيسي من مجلد تصديرات

عندك كل شهر تصدير جديد لنفس القايمة (مخزون، عملاء، أسعار)، وبدل ما تدمجهم بإيدك كل مرة، الأداة بتحدّث شيت رئيسي واحد وتكتبلك بالظبط إيه اللي اتغير بين كل تصدير واللي بعده.

</div>

```text
تحديث شيت رئيسي من مجلد تصديرات

المطلوب: بايثون 3 + openpyxl (pip install openpyxl). بيشتغل على ويندوز.
المدخلات: مجلد فيه ملفات Excel أو CSV، كل ملف تصدير كامل للقايمة في تاريخ معين. أول صف عناوين، والصفوف بعده بيانات.
المخرجات: ملف Excel فيه 3 شيتات: Master (الصفوف الحالية + أول ظهور + آخر ظهور + الملف + الحالة)، ChangeLog (كل تغيير بسطر: الوقت، الملف، المفتاح، العمود، القديم، الجديد، النوع)، Summary (لكل ملف: صفوف، جديد، متغيّر، كما هو، ناقص).
القواعد: الصف بيتطابق بعمود المفتاح (--key، والافتراضي أول عمود). الصف الجديد بيتضاف. القيمة اللي اتغيرت بتتحدث وتتسجل في السجل. الصف اللي مش موجود في آخر تصدير مابيتحذفش، بيتعلم «ناقص» ويفضل بقيمه القديمة، ولو رجع يتسجل «رجع». الأرقام بتتقارن كأرقام (12.5 = 12.50)، والمسافات الزيادة والأرقام العربية (٢٢ = 22) مش بتتحسب تغيير. كل الشيتات RTL.

التشغيل:
python refresh_master.py sample_2026-01.xlsx master.xlsx
python refresh_master.py "sample_*.xlsx" master.xlsx
python refresh_master.py "sample_*.xlsx" master.xlsx --key "كود الصنف"
python refresh_master.py "sample_*.xlsx" master.xlsx --dry-run

(المجلد شغال زي النمط: python refresh_master.py exports/ master.xlsx)

مثال قبل وبعد (بيانات تجريبية): 3 تصديرات شهرية لقايمة 10 أصناف. يناير: 8 أصناف جديدة. فبراير: صنف جديد، سعر اتغير، كمية اتغيرت، صنف ناقص. مارس: صنف جديد، سعر وكمية اتغيروا، والصنف الناقص رجع. الأداة لقطت اللي اتزرع بالظبط وماحسبتش المسافة الزيادة ولا الرقم العربي كتغيير. التفاصيل في before_after.txt.

حدود: صف عناوين واحد بس في كل ملف، وأول شيت إلا لو حددت --sheet. المطابقة بعمود المفتاح بس: لو المفتاح نفسه اتغير، الأداة تشوف صف ناقص وصف جديد. لو اسم عمود اتغير بين تصدير وتصدير، بتتضاف كعمود جديد والقديم يفضل فاضي. الملفات اللي فيها صف عنوان فوق العناوين أو خلايا مدموجة في العناوين محتاجة تنضيف قبل التشغيل. اتجربت على بيانات تجريبية مش بيانات عميل حقيقي.
```
