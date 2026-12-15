import json,csv
from pathlib import Path
from clean import read,root
r=read('expenses.csv')
assert len(r)==len({x['ID'] for x in r})==419
assert sum(int(x['Amount']) for x in r)==119721
assert sum(int(x['Amount']) for x in r if int(x['Amount'])<0)==-1000
assert [x['Day'] for x in r if x['Category']=='Other']==['2025-06-30']
assert all(x['Day'][:7]==x['Month'] for x in r)
assert [(x['Day'],x['Amount']) for x in r if x['Item']=='Course']==[('2025-08-31','3100'),('2025-09-01','-750')]
m=read('monthly.csv')
assert len(m)==12 and all(x['Net']==x['RawTotal'] for x in m)
assert [x['Balance'] for x in m if x['Status']=='OVER']==['-1845','-3257','-939']
assert (root/'load.sql').read_text().count('insert into expenses')==419
for p in root.glob('Budget*/**/*'):
    if p.is_file() and p.suffix in ['.json','.bim','.pbir','.pbism']:json.loads(p.read_text())
print('Sample checks passed. JSON syntax verified. Desktop execution still required.')
