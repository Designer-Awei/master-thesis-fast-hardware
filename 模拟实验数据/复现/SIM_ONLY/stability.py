from lock import *
r=np.random.default_rng(241229)
def load(n):return list(csv.DictReader(open(n+'.csv',encoding='utf-8-sig')))
pop=load('主情景1000');sample=load('主情景20')
groups=[[i for i,x in enumerate(pop)if x['group_no']==str(g) and x['age']==str(a)] for g in range(1,5)for a in range(8,13)]
assert all(len(g)==50 for g in groups)
ix=np.column_stack([r.choice(g,2000,replace=True)for g in groups])
res=[];samples=[]
for j in range(2000):samples.append(dict(source='SIM_ONLY_非实测',replicate=j+1))
for k in ['t1_time','t2_test','t3_time']:
 def diff(rows):return np.round([float(u[k+'_B'])-float(u[k+'_A'])for u in rows],5)
 y=diff(pop);means=y[ix].mean(1).round(6);fixed=diff(sample).mean()
 for row,m in zip(samples,means):row[k]=m
 lo,hi=np.quantile(means,[.025,.975])
 res.append(dict(source='SIM_ONLY_非实测',metric=k,locked=round(fixed,6),population=y.mean(),q025=lo,q975=hi,negative=int(sum(means<0)),tie=int(sum(means==0)),positive=int(sum(means>0))))
write('分层重抽2000.csv',samples);write('分层重抽摘要.csv',res)
