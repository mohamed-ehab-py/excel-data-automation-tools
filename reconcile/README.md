# Reconcile two lists

> **Demo data only.** The sample files in this folder are generated for testing. No client data.

Match a bank statement against a ledger: matched rows, same reference with a different amount, and rows only on one side.

![before and after](before_after.png)

![demo](demo.gif)

## Run it

Requirements: Python 3 and `pip install openpyxl`.

```
python reconcile.py ledger.xlsx bank.xlsx my_report.xlsx
```

Real output of that command on the sample:

```
A=40 B=39 matched=33 amount_differs=3 only_A=4 only_B=3 unreadable=0
```

The sample input is in this folder. The result file we got when we ran it on the sample is also here, so you can compare it with yours (your run writes a file with the name you give it).

## Tested

Result on the sample: 40 ledger rows and 39 bank rows gave 33 matched, 3 amount differences, 4 only in the ledger, 3 only in the bank, equal to the answers planted in advance.

## Limits

If two rows share an amount within a few days and one is missing, the count and amount are right but the tool may flag the wrong one of the two. No split-payment matching. Tested on demo data, not on real client data.

---

<div dir="rtl">

## بالعربي: مطابقة كشفين

مطابقة كشف البنك مع دفتر الحسابات: المتطابق، نفس المرجع بمبلغ مختلف، وما هو موجود في جهة واحدة بس.

</div>

```text
مطابقة كشفين (كشف البنك مقابل دفتر الحسابات مثلا)

المطلوب: بايثون 3 + openpyxl (pip install openpyxl)
المدخلات: ملفين Excel أو CSV. الأعمدة: التاريخ/date، المبلغ/amount، (اختياري) المرجع/ref، البيان/desc. العناوين عربي أو انجليزي.
المخرجات: ملف Excel فيه شيتات: Summary، Matched (المتطابق)، Amount differs (نفس المرجع ومبلغ مختلف)، Only in A، Only in B، Unreadable (صفوف مش مفهومة).
قواعد المطابقة (واحد لواحد): 1) نفس المرجع ونفس المبلغ. 2) نفس المرجع ومبلغ مختلف يتسجل كفرق. 3) نفس المبلغ وتاريخ فرقه 3 أيام أو أقل (قابل للتغيير).

التشغيل:
python reconcile.py ledger.xlsx bank.xlsx my_report.xlsx

مثال قبل وبعد (بيانات تجريبية): دفتر 40 حركة وكشف بنك 39. الناتج: 33 متطابقة، 3 فروق مبالغ، 4 في الدفتر بس، 3 في البنك بس. طابق النتيجة المعروفة مسبقا.

حدود: الأداة بتطابق بالمبلغ والتاريخ والمرجع بس. لو فيه حركتين بنفس المبلغ في أيام قريبة وواحدة ناقصة من البنك، الأداة تعرف إن فيه حركة ناقصة بالمبلغ ده لكن مش بالضرورة تحدد أنهي واحدة (راجع الشيت يدويا). مفيش مطابقة جزئية (دفعة واحدة مقابل أكتر من حركة). الأداة اتجربت على بيانات تجريبية مش بيانات عميل حقيقي.
```
