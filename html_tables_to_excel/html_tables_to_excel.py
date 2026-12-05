"""Extract every <table> from a saved HTML file into an Excel workbook (one sheet per table).
Works on saved pages / local files only (it does not browse sites).
Usage: python html_tables_to_excel.py page.html out.xlsx"""
import sys, openpyxl
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s): super().__init__(); s.tables=[]; s.row=None; s.cell=None; s.depth=0
    def handle_starttag(s,t,a):
        if t=='table': s.tables.append([]); s.depth+=1
        elif t=='tr' and s.depth: s.row=[]
        elif t in('td','th') and s.row is not None: s.cell=''
    def handle_endtag(s,t):
        if t in('td','th') and s.cell is not None: s.row.append(' '.join(s.cell.split())); s.cell=None
        elif t=='tr' and s.row is not None: s.tables[-1].append(s.row); s.row=None
        elif t=='table': s.depth-=1
    def handle_data(s,d):
        if s.cell is not None: s.cell+=d
def num(v):
    try: return float(v.replace(',','')) if v.replace(',','').replace('.','',1).replace('-','',1).isdigit() else v
    except: return v
def main(src,dst):
    p=P(); p.feed(open(src,encoding='utf-8').read()); wb=openpyxl.Workbook(); wb.remove(wb.active); n=0
    for i,t in enumerate(p.tables,1):
        ws=wb.create_sheet(f'Table{i}')
        for r in t: ws.append([num(c) for c in r]); n+=1
    wb.save(dst); print(f'tables={len(p.tables)} rows={n}')
main(*sys.argv[1:3])
