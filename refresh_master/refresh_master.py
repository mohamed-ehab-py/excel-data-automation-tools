"""Refresh a master sheet from a folder of periodic exports, and keep a change log.

Each file in the folder is one snapshot of the same list (a monthly stock export, a
weekly client list, a daily price list...). The tool upserts every row into one master
workbook by a key column, records exactly what changed between snapshots, and never
deletes a row: a row that disappears from the newest export is marked as missing.

Sheets in the master workbook:
  Master    - one row per key, with _first_seen, _last_seen, _source_file, _status
  ChangeLog - one row per change: run time, file, key, column, old value, new value, type
  Summary   - one row per processed file: rows read, new, updated, unchanged, missing

Nothing in the input files is modified. Sheets are set right-to-left so Arabic headers
and values read correctly in Excel.

Usage:
  python refresh_master.py exports/ master.xlsx
  python refresh_master.py exports/ master.xlsx --key "كود الصنف"
  python refresh_master.py exports/ master.xlsx --key code --sheet Sheet1 --dry-run

CSV exports are supported too (utf-8 or utf-8-sig).
"""
import argparse
import csv
import datetime
import glob
import os
import re
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
STATUS_NEW, STATUS_CHANGED, STATUS_SAME, STATUS_MISSING = "جديد", "متغيّر", "كما هو", "ناقص"
LOG_NEW, LOG_EDIT, LOG_MISSING, LOG_BACK = "جديد", "تعديل", "ناقص", "رجع"


def norm_text(value):
    """Trim, collapse spaces and turn Arabic-Indic digits into ASCII digits."""
    if value is None:
        return ""
    text = str(value).translate(AR_DIGITS)
    return re.sub(r"\s+", " ", text).strip()


def norm_key(value):
    return norm_text(value).lower()


def as_number(value):
    """Return a float when the value is a number (or a number written as text)."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = norm_text(value).replace(",", "").replace("٫", ".")
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        return None


def same_value(old, new):
    """Compare two cell values: 12.5 equals '12.50', spaces and Arabic digits do not count."""
    if old is None and new is None:
        return True
    old_num, new_num = as_number(old), as_number(new)
    if old_num is not None and new_num is not None:
        return abs(old_num - new_num) < 1e-9
    return norm_text(old) == norm_text(new)


def read_table(path, sheet=None):
    """Read one export into (headers, rows). Works for .xlsx/.xlsm and .csv."""
    if path.lower().endswith(".csv"):
        with open(path, encoding="utf-8-sig", newline="") as handle:
            raw = list(csv.reader(handle))
    else:
        workbook = openpyxl.load_workbook(path, data_only=True, read_only=True)
        worksheet = workbook[sheet] if sheet else workbook.worksheets[0]
        raw = [list(row) for row in worksheet.iter_rows(values_only=True)]
        workbook.close()
    if not raw:
        return [], []
    headers = [norm_text(cell) or f"عمود {i + 1}" for i, cell in enumerate(raw[0])]
    rows = []
    for row in raw[1:]:
        if all(cell in (None, "") for cell in row):
            continue
        rows.append(list(row) + [None] * (len(headers) - len(row)))
    return headers, rows


def load_state(master_path):
    """Read an existing master workbook back into memory (empty state if it is new)."""
    state = {"columns": [], "rows": {}, "order": [], "processed": [], "log": [], "summary": []}
    if not os.path.exists(master_path):
        return state
    workbook = openpyxl.load_workbook(master_path, data_only=True)
    if "Master" not in workbook.sheetnames:
        workbook.close()
        return state
    if "ChangeLog" in workbook.sheetnames:
        for row in workbook["ChangeLog"].iter_rows(min_row=2, values_only=True):
            if row and any(cell not in (None, "") for cell in row):
                state["log"].append(list(row))
    if "Summary" in workbook.sheetnames:
        for row in workbook["Summary"].iter_rows(min_row=2, values_only=True):
            if row and row[0]:
                state["processed"].append(str(row[0]))
                state["summary"].append(list(row))
    sheet = workbook["Master"]
    values = [list(row) for row in sheet.iter_rows(values_only=True)]
    workbook.close()
    if not values:
        return state
    headers = [norm_text(cell) for cell in values[0]]
    meta = {"_first_seen", "_last_seen", "_source_file", "_status"}
    state["columns"] = [h for h in headers if h not in meta and h and h != "_key"]
    for row in values[1:]:
        record = dict(zip(headers, row))
        key = norm_key(record.get("_key"))
        if not key:
            continue
        state["rows"][key] = record
        state["order"].append(key)
    return state


def merge(state, headers, rows, key_header, source, run_at):
    """Upsert one snapshot into the state and return (changes, counts)."""
    changes = []
    counts = {"rows": len(rows), "new": 0, "updated": 0, "same": 0, "missing": 0}
    if key_header not in headers:
        match = [h for h in headers if norm_key(h) == norm_key(key_header)]
        if not match:
            sys.exit(f"{source}: no column called «{key_header}» — found: {', '.join(headers)}")
        key_header = match[0]
    for header in headers:
        if header not in state["columns"]:
            state["columns"].append(header)
    seen = set()
    for row in rows:
        record = dict(zip(headers, row))
        key = norm_key(record.get(key_header))
        if not key:
            continue
        seen.add(key)
        if key not in state["rows"]:
            new_row = {column: record.get(column) for column in state["columns"]}
            new_row["_key"] = norm_text(record.get(key_header))
            new_row["_first_seen"] = run_at
            new_row["_last_seen"] = run_at
            new_row["_source_file"] = source
            new_row["_status"] = STATUS_NEW
            state["rows"][key] = new_row
            state["order"].append(key)
            counts["new"] += 1
            changes.append((run_at, source, new_row["_key"], "كل الأعمدة", "", "صف جديد", LOG_NEW))
            continue
        current = state["rows"][key]
        changed_columns = []
        for column in state["columns"]:
            old, new = current.get(column), record.get(column)
            if not same_value(old, new):
                changes.append((run_at, source, current["_key"], column, norm_text(old), norm_text(new), LOG_EDIT))
                current[column] = new
                changed_columns.append(column)
        if changed_columns:
            counts["updated"] += 1
            current["_status"] = STATUS_CHANGED
        else:
            counts["same"] += 1
            if current.get("_status") == STATUS_MISSING:
                changes.append((run_at, source, current["_key"], "-", "كان ناقص", "رجع", LOG_BACK))
            current["_status"] = STATUS_SAME
        current["_last_seen"] = run_at
        current["_source_file"] = source
    for key in state["order"]:
        if key in seen:
            continue
        current = state["rows"][key]
        if current.get("_status") != STATUS_MISSING:
            current["_status"] = STATUS_MISSING
            counts["missing"] += 1
            changes.append((run_at, source, current["_key"], "-", "موجود قبل كده", "ناقص في الملف", LOG_MISSING))
    return changes, counts


def write_master(state, master_path, changes, summary):
    workbook = openpyxl.Workbook()
    master = workbook.active
    master.title = "Master"
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="2F6F4E")
    status_fill = {
        STATUS_NEW: PatternFill("solid", fgColor="D9EAD3"),
        STATUS_CHANGED: PatternFill("solid", fgColor="FFF2CC"),
        STATUS_MISSING: PatternFill("solid", fgColor="F4CCCC"),
    }
    columns = state["columns"]
    meta = ["_first_seen", "_last_seen", "_source_file", "_status"]
    headers = ["_key"] + columns + meta
    master.append(headers)
    for cell in master[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for key in state["order"]:
        record = state["rows"][key]
        master.append([record.get(column) for column in headers])
        status = record.get("_status")
        if status in status_fill:
            master.cell(row=master.max_row, column=len(headers)).fill = status_fill[status]
    master.freeze_panes = "A2"
    master.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{max(master.max_row, 1)}"
    for index, column in enumerate(headers, start=1):
        width = max(10, min(38, len(str(column)) + 4))
        master.column_dimensions[get_column_letter(index)].width = width

    log = workbook.create_sheet("ChangeLog")
    log.append(["وقت التشغيل", "الملف", "المفتاح", "العمود", "القيمة القديمة", "القيمة الجديدة", "النوع"])
    for cell in log[1]:
        cell.font = header_font
        cell.fill = header_fill
    for row in state.get("log", []) + list(changes):
        log.append(list(row))
    log.freeze_panes = "A2"

    totals = workbook.create_sheet("Summary")
    totals.append(["الملف", "صفوف في الملف", "جديد", "متغيّر", "كما هو", "ناقص", "وقت التشغيل"])
    for cell in totals[1]:
        cell.font = header_font
        cell.fill = header_fill
    for row in state.get("summary", []) + list(summary):
        totals.append(list(row))

    for sheet in workbook.worksheets:
        sheet.sheet_view.rightToLeft = True
        for column in sheet.columns:
            letter = get_column_letter(column[0].column)
            sheet.column_dimensions[letter].width = max(
                sheet.column_dimensions[letter].width or 10, 14
            )
    workbook.save(master_path)


def main():
    parser = argparse.ArgumentParser(description="Update a master sheet from a folder of exports.")
    parser.add_argument(
        "folder",
        help="folder with the export files (.xlsx/.csv), or a glob pattern like \"sample_*.xlsx\"",
    )
    parser.add_argument("master", help="master workbook to create or update")
    parser.add_argument("--key", default=None, help="key column (default: the first column)")
    parser.add_argument("--sheet", default=None, help="sheet name to read inside each export")
    parser.add_argument("--dry-run", action="store_true", help="show what would change, save nothing")
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="ignore the existing master and apply every file again, in order",
    )
    args = parser.parse_args()

    pattern = os.path.join(args.folder, "*") if os.path.isdir(args.folder) else args.folder
    files = sorted(
        path
        for path in glob.glob(pattern)
        if path.lower().endswith((".xlsx", ".xlsm", ".csv"))
        and os.path.abspath(path) != os.path.abspath(args.master)
        and not os.path.basename(path).startswith("~$")
    )
    if not files:
        sys.exit(f"no .xlsx/.csv files matched: {args.folder}")

    state = {} if args.rebuild else load_state(args.master)
    if not state:
        state = {"columns": [], "rows": {}, "order": [], "processed": [], "log": [], "summary": []}
    processed = set(state.get("processed", []))
    pending = [path for path in files if os.path.basename(path) not in processed]
    skipped = [os.path.basename(path) for path in files if os.path.basename(path) in processed]
    for name in skipped:
        print(f"skip (already applied): {name}")
    if not pending:
        print("nothing new: every file in the folder is already in the master")
        return
    key_header = args.key
    all_changes, summary = [], []
    summary = [(name, "-", "-", "-", "-", "-", "already applied") for name in skipped]
    for path in pending:
        headers, rows = read_table(path, args.sheet)
        if not headers:
            print(f"skip (empty): {os.path.basename(path)}")
            continue
        if key_header is None:
            key_header = headers[0]
        run_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        changes, counts = merge(state, headers, rows, key_header, os.path.basename(path), run_at)
        all_changes.extend(changes)
        summary.append(
            (
                os.path.basename(path),
                counts["rows"],
                counts["new"],
                counts["updated"],
                counts["same"],
                counts["missing"],
                run_at,
            )
        )
        print(
            f"{os.path.basename(path)}: rows={counts['rows']} new={counts['new']} "
            f"updated={counts['updated']} same={counts['same']} missing={counts['missing']}"
        )

    numeric = [item for item in summary if isinstance(item[2], int)]
    total_new = sum(item[2] for item in numeric)
    total_updated = sum(item[3] for item in numeric)
    total_missing = sum(item[5] for item in numeric)
    print(f"TOTAL new={total_new} updated={total_updated} missing={total_missing} log_rows={len(all_changes)}")
    if args.dry_run:
        print("dry run: nothing saved")
        return
    write_master(state, args.master, all_changes, summary)
    print(f"saved {args.master}")


if __name__ == "__main__":
    main()
