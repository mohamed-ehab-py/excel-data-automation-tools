"""Split one Excel sheet into one file per value of a column.
Usage: python split_by_column.py in.xlsx "column name" out_folder"""
import sys, os, openpyxl, re
def main(src,col,outdir):
    ws=openpyxl.load_workbook(src,data_only=True).active
    rows=list(ws.iter_rows(values_only=True)); hdr=rows[0]; i=list(hdr).index(col)
    groups={}
    for r in rows[1:]:
        if all(v is None for v in r): continue
        groups.setdefault(str(r[i]).strip() if r[i] is not None else 'blank',[]).append(r)
    os.makedirs(outdir,exist_ok=True); n=0
    for k,rs in groups.items():
        wb=openpyxl.Workbook(); w=wb.active; w.append(hdr)
        for r in rs: w.append(r)
        wb.save(os.path.join(outdir,re.sub(r'[\\/:*?"<>|]','_',k)+'.xlsx')); n+=len(rs)
    print(f'files={len(groups)} rows out={n}')
main(*sys.argv[1:4])
