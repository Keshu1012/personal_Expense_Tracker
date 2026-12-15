"""Run with Python 3.10+ from any directory. Amounts are whole rupees."""
import csv, json, calendar, random
from datetime import date
from pathlib import Path
root=Path(__file__).resolve().parent
def save(name,rows):
    with (root/name).open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerows(rows)
def sample():
    rng=random.Random(9)
    rows=[['id','day','description','amount']]
    for m in range(1,13):
        for d in range(1,calendar.monthrange(2025,m)[1]+1):
            item,amount=rng.choice([('Lunch',130),('Dinner',170),('Bus',65),('Snacks',80),('Auto',120),('Laundry',100)])
            rows.append([len(rows),date(2025,m,d),item,amount+rng.randrange(40)])
        for d,item,v in [(1,'Hostel',4200),(8,'Books',rng.randrange(200,900)),(18,'Cinema',300),(22,'Recharge',299)]:
            rows.append([len(rows),date(2025,m,d),item,v])
    for day,item,v in [('2025-02-28','Books',-250),('2025-03-01','Headphones',2350),('2025-06-30','',145),('2025-08-31','Course',3100),('2025-09-01','Course',-750),('2025-12-31','Train',1800)]:
        rows.append([len(rows),day,item,v])
    save('raw.csv',rows)
    save('budgets.csv',[['month','budget']]+[[f'2025-{m:02}',10000] for m in range(1,13)])
def read(name):
    with (root/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def run():
    if not (root/'raw.csv').exists() and not (root/'budgets.csv').exists():sample()
    groups={'Food':'lunch dinner snacks','Travel':'bus auto train','Housing':'hostel','Study':'books course','Personal':'laundry recharge headphones','Leisure':'cinema'}
    lookup={k:g for g,words in groups.items() for k in words.split()}
    budgets=read('budgets.csv')
    b={r['month']:int(r['budget']) for r in budgets}
    if len(b)!=len(budgets) or any(v<=0 for v in b.values()):raise ValueError('Duplicate month or invalid budget')
    data=[]; ids=set(); raw=read('raw.csv')
    for r in raw:
        i=int(r['id']); day=date.fromisoformat(r['day']).isoformat(); m=day[:7]
        if i in ids or m not in b:raise ValueError(r)
        ids.add(i)
        item=r['description'].strip() or 'Unknown'
        data.append([i,day,m,item,lookup.get(item.lower(),'Other'),int(r['amount'])])
    data.sort(key=lambda x:x[1])
    save('expenses.csv',[['ID','Day','Month','Item','Category','Amount']]+data)
    summary=[]; sql=['set define off','whenever sqlerror exit failure rollback']
    for m,limit in sorted(b.items()):
        net=sum(x[-1] for x in data if x[2]==m)
        source=sum(int(r['amount']) for r in raw if r['day'][:7]==m)
        if source!=net:raise ValueError(m)
        summary.append([m,limit,net,limit-net,'OVER' if net>limit else 'OK',source])
        sql.append(f"insert into budgets values ('{m}',{limit});")
    save('monthly.csv',[['Month','Budget','Net','Balance','Status','RawTotal']]+summary)
    for i,d,m,item,c,v in data:
        item=item.replace("'","''")
        sql.append(f"insert into expenses values ({i},date '{d}','{m}','{item}','{c}',{v});")
    (root/'load.sql').write_text('\n'.join(sql+['commit;']),encoding='utf8')
    (root/'Dashboard.html').write_text((root/'template.html').read_text(encoding='utf8').replace('DATA_HERE',json.dumps([data,summary]).replace('<',r'\u003c')),encoding='utf8')
    print(len(data),'rows | refunds',sum(x[-1]<0 for x in data),'| Other',sum(x[4]=='Other' for x in data),'| all monthly sums matched')
    print('Total',sum(x[2] for x in summary))
if __name__=='__main__':run()
