"""Build the demo exports used to test refresh_master.py (demo data only, no client data).

Creates exports/2026-01.xlsx, exports/2026-02.xlsx, exports/2026-03.xlsx — three
monthly stock exports of the same small shop list, with planted changes between them.
"""
import os
import openpyxl

HEADERS = ["كود الصنف", "اسم الصنف", "السعر", "الكمية", "الفرع"]
JAN = [
    ["A1", "صابون سائل 1 لتر", 42, 30, "الجيزة"],
    ["A2", "شامبو أطفال", 65, 18, "الجيزة"],
    ["A3", "سكر 1 كيلو", 28, 50, "الجيزة"],
    ["A4", "أرز مصري 5 كيلو", 120, 22, "الدقي"],
    ["A5", "زيت عافية 1 لتر", 88, 40, "الدقي"],
    ["A6", "شاي العروسة 250 جم", 55, 35, "الجيزة"],
    ["A7", "مسحوق غسيل 3 كيلو", 145, 12, "الدقي"],
    ["A8", "مكرونة 400 جم", 18, 60, "الجيزة"],
]
FEB = [
    ["A1", "صابون سائل 1 لتر", 47, 30, "الجيزة"],        # price went up
    ["A2", "شامبو أطفال ", 65, 18, "الجيزة"],            # extra space: not a real change
    ["A4", "أرز مصري 5 كيلو", 120, "٢٢", "الدقي"],       # Arabic-Indic digits: not a change
    ["A5", "زيت عافية 1 لتر", 88, 40, "الدقي"],
    ["A6", "شاي العروسة 250 جم", 55, 35, "الجيزة"],
    ["A7", "مسحوق غسيل 3 كيلو", 145, 10, "الدقي"],       # quantity dropped
    ["A8", "مكرونة 400 جم", 18, 60, "الجيزة"],
    ["A9", "معجون أسنان 100 مل", 32, 25, "الدقي"],       # new item (A3 is missing this month)
]
MAR = [
    ["A1", "صابون سائل 1 لتر", 47, 28, "الجيزة"],        # quantity dropped
    ["A2", "شامبو أطفال", 65, 18, "الجيزة"],
    ["A3", "سكر 1 كيلو", 28, 50, "الجيزة"],              # came back with the same values
    ["A4", "أرز مصري 5 كيلو", 120, 22, "الدقي"],
    ["A5", "زيت عافية 1 لتر", 92, 40, "الدقي"],          # price went up
    ["A6", "شاي العروسة 250 جم", 55, 35, "الجيزة"],
    ["A7", "مسحوق غسيل 3 كيلو", 145, 10, "الدقي"],
    ["A8", "مكرونة 400 جم", 18, 60, "الجيزة"],
    ["A9", "معجون أسنان 100 مل", 32, 25, "الدقي"],
    ["A10", "نسكافيه 100 جم", 95, 15, "الدقي"],          # new item
]
EXPECTED = {
    "2026-01.xlsx": {"rows": 8, "new": 8, "updated": 0, "same": 0, "missing": 0},
    "2026-02.xlsx": {"rows": 8, "new": 1, "updated": 2, "same": 5, "missing": 1},
    "2026-03.xlsx": {"rows": 10, "new": 1, "updated": 2, "same": 7, "missing": 0},
}


def build():
    os.makedirs("exports", exist_ok=True)
    for name, rows in (("2026-01.xlsx", JAN), ("2026-02.xlsx", FEB), ("2026-03.xlsx", MAR)):
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "المخزون"
        sheet.append(HEADERS)
        for row in rows:
            sheet.append(row)
        sheet.sheet_view.rightToLeft = True
        workbook.save(os.path.join("exports", name))
    print("wrote exports/2026-01.xlsx, exports/2026-02.xlsx, exports/2026-03.xlsx")


if __name__ == "__main__":
    build()
