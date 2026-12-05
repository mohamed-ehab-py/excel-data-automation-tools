"""Monthly qty sold per item per price from a sales sheet.
- keeps only invoices with status in VALID (default: paid)
- needs a 'Prices' sheet (item, price) with the allowed prices per item
- fixes rows where price and qty were swapped: when the price is not in the item's
  price list but the qty is, swap them and list the row in 'Fixed' sheet
- rows it cannot explain go to 'Review' instead of being guessed
Usage: python sales_report.py in.xlsx out.xlsx"""
import sys, openpyxl
from collections import defaultdict
VALID={'paid'}
def main(src,dst):
    wbk=openpyxl.load_workbook(src,data_only=True); ws=wbk['Sales']
    known=defaultdict(set)
    for it,p in list(wbk['Prices'].iter_rows(min_row=2,values_only=True)): known[it].add(p)
    rows=[r for r in ws.iter_rows(min_row=2,values_only=True) if any(v is not None for v in r)]
    ok=[r for r in rows if str(r[4]).strip().lower() in VALID]
    removed=len(rows)-len(ok)
    out=defaultdict(int); fixed=[]; review=[]
    for n,(d,it,q,p,s) in enumerate(ok):
        if p not in known[it]:
            if q in known[it]: fixed.append((d,it,q,p)); q,p=p,q
            else: review.append((d,it,q,p)); continue
        out[(str(d)[:7],it,p)]+=q
    wb=openpyxl.Workbook(); a=wb.active; a.title='Report'; a.append(['month','item','price','qty_sold'])
    for k in sorted(out): a.append([*k,out[k]])
    f=wb.create_sheet('Fixed'); f.append(['date','item','qty_was','price_was']); [f.append(x) for x in fixed]
    r=wb.create_sheet('Review'); r.append(['date','item','qty','price']); [r.append(x) for x in review]
    wb.save(dst)
    import os
    if os.environ.get('DUMP_JSON'):
        import json; json.dump({'|'.join(map(str,k)):v for k,v in out.items()},open(dst+'.json','w'))
    print(f'rows in={len(rows)} removed(not paid)={removed} swapped fixed={len(fixed)} to review={len(review)} report lines={len(out)} total qty={sum(out.values())}')
main(*sys.argv[1:3])
