"""Reconcile two lists of transactions (e.g. bank statement vs accounting ledger).
Columns recognised (English/Arabic): date/التاريخ, amount/المبلغ, ref/المرجع (optional), desc/البيان (optional).
Matching, one-to-one: 1) same ref AND same amount; 2) same amount and date within --days (default 3).
Same ref but different amount is reported separately as 'Amount differs'. Nothing is changed in the input files.
Usage: python reconcile.py A.xlsx B.xlsx report.xlsx [--days 3] [--sheetA NAME] [--sheetB NAME]
CSV is supported too."""
import sys, csv, argparse, datetime, openpyxl
AL={'date':'date','التاريخ':'date','amount':'amount','المبلغ':'amount','ref':'ref','reference':'ref','المرجع':'ref','desc':'desc','description':'desc','البيان':'desc'}
def todate(v):
    if isinstance(v,datetime.datetime): return v.date()
    if isinstance(v,datetime.date): return v
    for f in ('%Y-%m-%d','%d/%m/%Y','%Y/%m/%d'):
        try: return datetime.datetime.strptime(str(v).strip(),f).date()
        except ValueError: pass
    return None
def tonum(v):
    if isinstance(v,(int,float)): return round(float(v),2)
    try: return round(float(str(v).replace(',','').strip()),2)
    except ValueError: return None
def load(path,sheet=None):
    if path.lower().endswith('.csv'):
        rows=list(csv.reader(open(path,encoding='utf-8-sig')))
    else:
        wb=openpyxl.load_workbook(path,data_only=True); ws=wb[sheet] if sheet else wb.worksheets[0]
        rows=[list(r) for r in ws.iter_rows(values_only=True)]
    hdr=[AL.get(str(h).strip().lower()) if h is not None else None for h in rows[0]]
    if 'date' not in hdr or 'amount' not in hdr: sys.exit(f'{path}: need date and amount columns')
    out=[];bad=[]
    for i,r in enumerate(rows[1:],start=2):
        if all(v in (None,'') for v in r): continue
        d={c:v for c,v in zip(hdr,r) if c}
        d['date']=todate(d.get('date')); d['amount']=tonum(d.get('amount')); d['row']=i
        d['ref']=str(d['ref']).strip() if d.get('ref') not in (None,'') else None
        (bad if d['date'] is None or d['amount'] is None else out).append(d)
    return out,bad
def reconcile(A,B,days=3):
    ua=list(range(len(A))); ub=set(range(len(B))); pairs=[]; diff=[]
    # pass 1: ref + amount
    for i in list(ua):
        if not A[i]['ref']: continue
        for j in sorted(ub):
            if B[j]['ref']==A[i]['ref'] and B[j]['amount']==A[i]['amount']:
                pairs.append((i,j,'ref')); ub.discard(j); ua.remove(i); break
    # pass 1b: same ref but different amount (claimed before the loose pass so it is not mis-matched)
    for i in list(ua):
        if not A[i]['ref']: continue
        for j in sorted(ub):
            if B[j]['ref']==A[i]['ref']:
                diff.append((i,j)); ub.discard(j); ua.remove(i); break
    # pass 2: amount + closest date within tolerance
    for i in list(ua):
        best=None
        for j in ub:
            if B[j]['amount']==A[i]['amount']:
                gap=abs((B[j]['date']-A[i]['date']).days)
                if gap<=days and (best is None or gap<best[0]): best=(gap,j)
        if best: pairs.append((i,best[1],'amount+date')); ub.discard(best[1]); ua.remove(i)
    return pairs,diff,ua,sorted(ub)
def main():
    p=argparse.ArgumentParser(); p.add_argument('a'); p.add_argument('b'); p.add_argument('out')
    p.add_argument('--days',type=int,default=3); p.add_argument('--sheetA'); p.add_argument('--sheetB'); n=p.parse_args()
    A,badA=load(n.a,n.sheetA); B,badB=load(n.b,n.sheetB)
    pairs,diff,oa,ob=reconcile(A,B,n.days)
    wb=openpyxl.Workbook(); s=wb.active; s.title='Summary'
    sa=sum(x['amount'] for x in A); sb=sum(x['amount'] for x in B)
    for r in [['','rows','total'],['A',len(A),round(sa,2)],['B',len(B),round(sb,2)],['Matched',len(pairs),round(sum(A[i]['amount'] for i,_,_ in pairs),2)],
              ['Amount differs',len(diff),''],['Only in A',len(oa),round(sum(A[i]['amount'] for i in oa),2)],['Only in B',len(ob),round(sum(B[j]['amount'] for j in ob),2)],
              ['Unreadable rows (A / B)',f'{len(badA)} / {len(badB)}','']]: s.append(r)
    m=wb.create_sheet('Matched'); m.append(['A row','B row','date A','date B','amount','ref','rule'])
    for i,j,r in pairs: m.append([A[i]['row'],B[j]['row'],A[i]['date'],B[j]['date'],A[i]['amount'],A[i]['ref'],r])
    d=wb.create_sheet('Amount differs'); d.append(['A row','B row','ref','amount A','amount B','difference'])
    for i,j in diff: d.append([A[i]['row'],B[j]['row'],A[i]['ref'],A[i]['amount'],B[j]['amount'],round(A[i]['amount']-B[j]['amount'],2)])
    for name,items,L in (('Only in A',oa,A),('Only in B',ob,B)):
        w=wb.create_sheet(name); w.append(['row','date','amount','ref','desc'])
        for k in items: w.append([L[k]['row'],L[k]['date'],L[k]['amount'],L[k]['ref'],L[k].get('desc')])
    bw=wb.create_sheet('Unreadable'); bw.append(['file','row']); [bw.append(['A',x['row']]) for x in badA]; [bw.append(['B',x['row']]) for x in badB]
    wb.save(n.out)
    print(f'A={len(A)} B={len(B)} matched={len(pairs)} amount_differs={len(diff)} only_A={len(oa)} only_B={len(ob)} unreadable={len(badA)+len(badB)}')
if __name__=='__main__': main()
