import pandas as pd, collections, re
from source_timings import S
import sys
x=pd.ExcelFile(sys.argv[1])
tf=x.parse('Trips_Full (Readable)'); nt=x.parse('New_Trips'); tf['src']='TF'; nt['src']='NT'
df=pd.concat([tf,nt],ignore_index=True).dropna(subset=['Arrival Time']).rename(columns={'Arrival Time':'tm'})
K=lambda s:{'nechipuzhoor':'nechiphuzhoor'}.get(str(s).strip().lower(),str(s).strip().lower())
df['k']=df.Stop.map(K)
nop=lambda s:re.sub(r'[^a-z0-9]','',str(s).lower())
# duplicate analysis
sig={t:(nop(g.Operator.iloc[0]),tuple(zip(g.k,g.tm))) for t,g in df.groupby('Trip ID',sort=False)}
grp=collections.defaultdict(list)
for t,s in sig.items(): grp[s].append(t)
dups=[v for v in grp.values() if len(v)>1]
print('duplicate groups',len(dups),'| both in TF',sum(all(df[df['Trip ID']==t].src.iloc[0]=='TF' for t in v) for v in dups),'| TF+NT',sum(len({df[df['Trip ID']==t].src.iloc[0] for t in v})>1 for v in dups))
print('example dups',dups[:4])
keep=set(v[0] for v in grp.values())-{'trip_002'}
d=df[df['Trip ID'].isin(keep)]
print('unique trips after dedupe + trip_002 removal:',len(keep))
def rows(stop,toward_pala):
    out=[]
    for t,g in d.groupby('Trip ID',sort=False):
        g=g.reset_index(drop=True); i=g.index[g.k==stop]; j=g.index[g.k=='pala']
        if len(i) and len(j) and (j[0]>i[0])==toward_pala: out.append((g.tm[i[0]],t,g.Operator[0],g.Class[0],g.src[0]))
    return out
def add(t,m): h,mi=map(int,t.split(':')); v=h*60+mi+m; return '%02d:%02d'%divmod(v,60)
KTn=[add(t,15) for t in S['kottaramattom_list_pala_stand']]
def report(name,stop,toward,srcl):
    ex=rows(stop,toward); exc=collections.Counter(r[0] for r in ex); sc=collections.Counter(srcl)
    miss=[(t,sc[t]-exc[t]) for t in sorted(sc) if exc[t]<sc[t]]
    extra=[(t,exc[t]-sc[t],[(r[1],r[2],r[4]) for r in ex if r[0]==t]) for t in sorted(exc) if exc[t]>sc[t]]
    print(f'\n### {name}: source {len(srcl)} | excel(unique) {len(ex)}\n MISSING:',miss)
    print(' EXTRA:'); [print('   ',e) for e in extra]
report('Nechi->Pala','nechiphuzhoor',True,S['nechi_to_pala'])
report('Valavoor->Pala','valavoor',True,S['valavoor_to_pala'])
report('Valavoor away','valavoor',False,S['valavoor_away'])
report('Nechi away (ekm+tcr+Kottaramattom list)','nechiphuzhoor',False,S['nechi_to_ekm']+S['nechi_to_tcr']+KTn)
# Source overlaps: nechi-away source collisions
