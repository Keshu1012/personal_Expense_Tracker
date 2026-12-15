import csv,json
from pathlib import Path
base=Path(__file__).resolve().parent
def write(path,obj):
    p=base/path;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,indent=2),encoding='utf8')
def model(name,file,types):
    with (base/file).open() as f:
        h,*rows=csv.reader(f)
    cols=[dict(name=k.title(),dataType=t,sourceColumn=k.title(),summarizeBy='none') for k,t in zip(h,types)]
    code='let Source = #table({'+', '.join(json.dumps(c['name']) for c in cols)+'}, {\n'
    code+=',\n'.join('{'+','.join(str(int(v)) if t=='int64' else '"'+v.replace('"','""')+'"' for v,t in zip(row,types))+'}' for row in rows)
    code+='\n}), Typed = Table.TransformColumnTypes(Source, {'+','.join('{"'+c['name']+'", '+('Int64.Type' if c['dataType']=='int64' else 'type text')+'}' for c in cols)+'}) in Typed'
    return dict(name=name,columns=cols,partitions=[dict(name=name,mode='import',source=dict(type='m',expression=code.splitlines()))])
e=model('Expenses','expenses.csv',['int64','string','string','string','string','int64'])
b=model('Budgets','budgets.csv',['string','int64'])
measures={'Net spend':'SUM(Expenses[Amount])','Purchases':'CALCULATE([Net spend], Expenses[Amount] > 0)','Budget INR':'SUM(Budgets[Budget])','Remaining':'[Budget INR] - [Net spend]','Over months':'COUNTROWS(FILTER(VALUES(Budgets[Month]), [Remaining] < 0)) + 0'}
e['measures']=[dict(name=k,expression=v,formatString='#,0' if k=='Over months' else '"₹"#,0;-"₹"#,0;"₹"0') for k,v in measures.items()]
r='Budget.Report/';s='Budget.SemanticModel/'
write('Budget.pbip',dict(version='1.0',artifacts=[dict(report=dict(path=r[:-1]))],settings=dict(enableAutoRecovery=True)))
write(s+'definition.pbism',dict(version='1.0',settings={}))
write(s+'model.bim',dict(name='Budget',compatibilityLevel=1567,model=dict(culture='en-US',tables=[e,b],relationships=[dict(name='ExpensesToBudgets',fromTable='Expenses',fromColumn='Month',toTable='Budgets',toColumn='Month')],sourceQueryCulture='en-US')))
write(r+'definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../'+s[:-1]))))
r+='definition/'
def part(path,kind,version,**kw):
    write(r+path,{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'+kind+'/'+version+'/schema.json',**kw})
write(r+'version.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json','version':'2.0.0'})
part('report.json','report','2.0.0',themeCollection=dict(baseTheme=dict(name='CY24SU06',reportVersionAtImport='5.55',type='SharedResources')),resourcePackages=[dict(name='SharedResources',type='SharedResources',items=[dict(name='CY24SU06',path='BaseThemes/CY24SU06.json',type='BaseTheme')])])
page='a1234567890123456789'
part('pages/pages.json','pagesMetadata','1.0.0',pageOrder=[page],activePageName=page)
folder='pages/'+page+'/'
part(folder+'page.json','page','1.3.0',name=page,displayName='Personal budget | INR',displayOption='FitToPage',width=1280,height=720)
def field(k):
    table='Budgets' if k=='Month' else 'Expenses'
    typ='Measure' if k in measures else 'Column'
    return dict(field={typ:dict(Expression=dict(SourceRef=dict(Entity=table)),Property=k)},queryRef=table+'.'+k,nativeQueryRef=k)
def visual(i,t,x,y,w,h,**roles):
    name=f'b{i:019d}'
    state={k:dict(projections=[field(a) for a in keys]) for k,keys in roles.items()}
    part(folder+'visuals/'+name+'/visual.json','visualContainer','2.1.0',name=name,position=dict(x=x,y=y,z=i*1000,width=w,height=h,tabOrder=i*1000),visual=dict(visualType=t,query=dict(queryState=state),drillFilterOtherVisuals=True))
visual(1,'slicer',10,10,195,695,Values=['Month'])
for i,k in enumerate(['Budget INR','Net spend','Remaining','Over months']):
    visual(2+i,'card',215+i*265,10,260,125,Values=[k])
visual(6,'pieChart',215,145,440,320,Category=['Category','Item'],Y=['Purchases'])
visual(7,'lineChart',665,145,605,320,Category=['Month'],Y=['Net spend','Budget INR'])
visual(8,'tableEx',215,475,1055,230,Values=['Day','Category','Item','Net spend'])
