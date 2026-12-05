"""Merge every sheet of a workbook into one table + summary sheets.
Handles: different column order and English/Arabic headers. Skips fully blank rows (not exercised by the sample).
Usage: python merge_sheets.py input.xlsx output.xlsx"""
import sys, openpyxl
ALIASES={'date':'date','التاريخ':'date','item':'item','الصنف':'item','qty':'qty','quantity':'qty','الكمية':'qty','price':'price','السعر':'price'}
def main(src,dst):
    wb=openpyxl.load_workbook(src,data_only=True); rows=[]; skipped=0
    for ws in wb.worksheets:
        it=ws.iter_rows(values_only=True); hdr=next(it,None)
        if not hdr: continue
        cols=[ALIASES.get(str(h).strip().lower()) if h else None for h in hdr]
        for r in it:
            if all(v in (None,'') for v in r): skipped+=1; continue
            d={c:v for c,v in zip(cols,r) if c}
            d['branch']=ws.title; d['total']=(d.get('qty') or 0)*(d.get('price') or 0); rows.append(d)
    out=openpyxl.Workbook(); a=out.active; a.title='All'
    H=['branch','date','item','qty','price','total']; a.append(H)
    for d in rows: a.append([d.get(h) for h in H])
    s=out.create_sheet('Summary'); s.append(['branch','rows','total'])
    for b in dict.fromkeys(d['branch'] for d in rows):
        s.append([b,sum(1 for d in rows if d['branch']==b),sum(d['total'] for d in rows if d['branch']==b)])
    s.append(['ALL',len(rows),sum(d['total'] for d in rows)])
    out.save(dst); print(f'rows in={len(rows)+skipped} merged={len(rows)} blank skipped={skipped} grand total={sum(d["total"] for d in rows)}')
main(*sys.argv[1:3])
