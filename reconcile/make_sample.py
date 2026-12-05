"""Builds ledger.xlsx / bank.xlsx with KNOWN answers (written to expected.json) for testing."""
import random, json, datetime, openpyxl
random.seed(7); d0=datetime.date(2026,11,1)
led=[]; 
for k in range(40):
    led.append({'id':k,'date':d0+datetime.timedelta(days=random.randint(0,27)),'amount':random.choice([120,250,75.5,980,40,310.25,1500,60]) ,'ref':f'INV-{1000+k}' if k%2==0 else None,'desc':f'item {k}'})
# trap: two ledger rows same amount and same day, no ref
led[1].update(amount=555,date=d0+datetime.timedelta(days=10),ref=None); led[3].update(amount=555,date=d0+datetime.timedelta(days=10),ref=None)
bank=[];exp={'only_A':[],'only_B':[],'diff':[],'matched':0}
for r in led:
    k=r['id']
    if k in (5,11,17,29): exp['only_A'].append(k); continue          # missing in bank
    if k in (0,2,4): # same ref, different amount in bank
        bank.append({'date':r['date'],'amount':r['amount']+5,'ref':r['ref'],'desc':'bank'}); exp['diff'].append(k); continue
    shift=random.choice([0,1,2]) if k%3 else 0
    bank.append({'date':r['date']+datetime.timedelta(days=shift),'amount':r['amount'],'ref':r['ref'] if k%4==0 else None,'desc':'bank'}); exp['matched']+=1
for n in range(3):
    bank.append({'date':d0+datetime.timedelta(days=20+n),'amount':[33.33,777,4444][n],'ref':None,'desc':'bank only'}); exp['only_B'].append([33.33,777,4444][n])
random.shuffle(bank)
for name,rows in (('ledger',led),('bank',bank)):
    wb=openpyxl.Workbook(); ws=wb.active; ws.append(['التاريخ','المبلغ','المرجع','البيان'] if name=='bank' else ['date','amount','ref','desc'])
    for r in rows: ws.append([r['date'],r['amount'],r['ref'],r['desc']])
    wb.save(f'{name}.xlsx')
json.dump(exp,open('expected.json','w'))
print(exp)
