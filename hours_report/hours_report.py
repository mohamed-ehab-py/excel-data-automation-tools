"""Hours worked per employee per week from a punch log (employee, date, in, out; HH:MM).
Rows with missing/invalid times, or out before in, go to the 'Review' sheet.
Usage: python hours_report.py log.xlsx out.xlsx"""
import sys, openpyxl
from datetime import datetime, date
from collections import defaultdict
def hm(x):
    try: h,m=str(x).split(':'); return int(h)*60+int(m)
    except: return None
def main(src,dst):
    ws=openpyxl.load_workbook(src,data_only=True).active; tot=defaultdict(int); rev=[]; n=0
    for r in ws.iter_rows(min_row=2,values_only=True):
        if all(v is None for v in r): continue
        n+=1; e,d,a,b=r[:4]; a,b=hm(a),hm(b)
        if a is None or b is None or b<=a: rev.append(r[:4]); continue
        y,w,_=datetime.strptime(str(d)[:10],'%Y-%m-%d').isocalendar(); tot[(e,f'{y}-W{w:02d}')]+=b-a
    wb=openpyxl.Workbook(); s=wb.active; s.title='Hours'; s.append(['employee','week','hours'])
    for k in sorted(tot): s.append([k[0],k[1],round(tot[k]/60,2)])
    v=wb.create_sheet('Review'); v.append(['employee','date','in','out']); [v.append(x) for x in rev]
    wb.save(dst); print(f'rows in={n} counted={n-len(rev)} to review={len(rev)} employee-weeks={len(tot)}')
main(*sys.argv[1:3])
