"""Independent raw CSV verification; no app imports. Pass original CSV path."""
import sys, hashlib
from pathlib import Path
import pandas as pd
p=Path(sys.argv[1] if len(sys.argv)>1 else 'lapd_nibrs_offenses_k7nn-b2ep.csv')
print('SHA256:', hashlib.file_digest(p.open('rb'),'sha256').hexdigest())
r=pd.read_csv(p,dtype=str,usecols=['UniqueNIBRNo','Date OCC','Time OCC','AREA NAME','RPT Dist No','NIBR Code','NIBR Description'])
print('Rows:',len(r),'Unique IDs:',r.UniqueNIBRNo.nunique())
r['date']=pd.to_datetime(r['Date OCC'],format='%m/%d/%Y %I:%M:%S %p',errors='coerce')
r['time']=r['Time OCC'].str.strip().str.zfill(4)
r['area']=r['AREA NAME'].str.strip(); r['district']=r['RPT Dist No'].str.strip().str.zfill(4)
r['code']=r['NIBR Code'].str.strip()
e=r[r.time.str.fullmatch(r'(?:18|19|20|21|22|23)[0-5]\d',na=False)]
def window(start,area=None):
    x=e[(e.date>=start)&(e.date<'2026-08-01')]
    return x if area is None else x[x.area==area]
def check(name,start,area=None,robbery=False,target=None):
    x=window(start,area); x=x[x.code.isin(['23C','120'])]
    g=pd.crosstab([x.area,x.district],x.code).reindex(columns=['23C','120'],fill_value=0).reset_index()
    g['total']=g['23C']+g['120']; g=g.sort_values((['120','total','23C'] if robbery else ['total','23C','120'])+['area','district'],ascending=[False]*3+[True]*2).reset_index(drop=True)
    print(name, 'counts',int((x.code=='23C').sum()),int((x.code=='120').sum()),len(x),'districts',len(g)); print(g.head(5).to_string(index=False))
    if target:
        t=g[g.district==target]; print('Target rank:',(t.index+1).tolist(),t.to_string(index=False))
    return x
x=check('Opening','2026-05-01','Topanga')
print('Code-selected rows missed by keywords:',x[~x['NIBR Description'].str.contains('SHOPLIFTING|ROBBERY',case=False,na=False)][['Date OCC','district','code','NIBR Description']].to_string(index=False))
j=x[(x.date>='2026-07-01')&(x.district=='2156')]; print('July 2156 code / keyword:',len(j),j['NIBR Description'].str.contains('SHOPLIFTING|ROBBERY',case=False,na=False).sum())
check('Ana','2025-08-01'); check('Maya','2025-08-01','Topanga'); check('Rita','2025-08-01','Wilshire',target='0759'); check('Jordan','2025-08-01',robbery=True); c=check('Elena','2025-08-01','Central'); late=c[c.time>='2200']; print('Central late:',len(late),'robbery:',sum(late.code=='120'),'0161:',sum(late.district=='0161'))
