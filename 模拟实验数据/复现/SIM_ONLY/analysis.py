from model import *
from scipy import stats as st
import sys
def read(f):return list(csv.DictReader(open(f+'.csv',encoding='utf-8-sig')))
def col(rows,k):return np.array([float(u[k])for u in rows])
def save(name,records):
 write(name+'.csv',[dict(标识='SIM_ONLY 模拟数据/非实测',**u) for u in records])
def fmt(x):return round(float(x),6)
measures=['t1_time','t2_test','t3_time','t1_acc','t1_err','t1_error_fraction','t2_import','t2_wire','t2_err','t2_error_fraction','t2_four','t3_locate','t3_acc','t3_err','t3_misselect','t3_misdelete',*dims]
def alpha(m):
 s=m.sum(1).var(ddof=1);k=m.shape[1]
 return k/(k-1)*(1-m.var(0,ddof=1).sum()/s) if s>0 else np.nan
def rate(p,n):
 if n==0:return np.nan
 return st.binomtest(p,n,.5).pvalue
des=[];rels=[];tests=[];sensitivity=[];samples=[];flows=[]
for scene in ('主情景','零效应','反转','疲劳','缺失压力'):
 for N in [20,1000]:
  rows=read(scene+str(N))
  assert len(rows)==len(set(d['pid'] for d in rows))==N
  if N==20:assert set(d['pid'] for d in rows)==set(d['pid'] for d in read('锁定20'))
  info={'情景':scene,'规模':N};stats=[]
  for j,key in enumerate(measures[:3]if scene=='缺失压力' else measures):
   if j<3:
    subset=[x for x in rows if x[f'pair{j+1}']=='1']
    for c in 'AB':
     stages=[u[f'stage{j+1}_{c}'] for u in rows]
     flows.append(dict(**info,任务=key,条件=c,进入=N-stages.count('未进入'),完成=stages.count('完成'),中断=stages.count('中断'),未进入=stages.count('未进入'),配对=len(subset)))
   else:subset=rows
   A,B=[col(subset,key+'_'+c) for c in 'AB'];D=B-A;n=len(D)
   sd=D.std(ddof=1);m=D.mean();q=st.t.ppf(.975,n-1)*sd/np.sqrt(n)
   stats.append(dict(**info,指标=key,n=n,甲均值=fmt(A.mean()),甲标准差=fmt(A.std(ddof=1)),甲中位=fmt(np.median(A)),乙均值=fmt(B.mean()),乙标准差=fmt(B.std(ddof=1)),乙中位=fmt(np.median(B)),乙减甲=fmt(m),下限=fmt(m-q),上限=fmt(m+q),dz=fmt(m/sd),提高数=int((D>0).sum()),持平=int((D==0).sum()),降低数=int((D<0).sum()),t=fmt(m/sd*np.sqrt(n))if j<3 else '',p=st.ttest_rel(B,A).pvalue if j<3 else '',Holm='',双侧符号p=fmt(rate(int((D>0).sum()),int((D!=0).sum())))if j<3 else ''))
   if j>=3 or scene!='主情景' or N!=20:continue
   rng=np.random.default_rng([241228,j]);indices=rng.integers(0,n,(10000,n));boots=D[indices];sig=boots.std(1,ddof=1)
   dzb=boots[sig>0].mean(1)/sig[sig>0];bs=np.quantile(dzb,[.025,.975])
   sensitivity.append(dict(**info,指标=key,dz=fmt(m/sd),重抽下限=fmt(bs[0]),重抽上限=fmt(bs[1]),有效抽样数=len(dzb),非零差数=int(sum(D!=0)),符号秩p=st.wilcoxon(D,method='approx').pvalue,正态检验p=st.shapiro(D).pvalue))
   gs=[D[col(subset,'group_no')==g] for g in range(1,5)]
   lev=st.levene(*gs).pvalue;res=np.concatenate([g-g.mean()for g in gs]);sw=st.shapiro(res).pvalue
   valid=key!='t2_test' and min(map(len,gs))>=5 and lev>=.05 and sw>=.05 and abs(res).max()<3*res.std(ddof=1)
   f=st.f_oneway(*gs)if valid else None
   X=np.stack([col(subset,'age'),col(subset,'prior_score')],1);X-=X.mean(axis=0)
   corr=np.corrcoef(X.T)[0,1];X=np.column_stack((np.ones(n),X));inv=np.linalg.inv(X.T@X)
   beta=inv@X.T@D;resid=D-X@beta;H=np.diag(X@inv@X.T);s2=resid@resid/(n-3)
   cook=max(resid**2*H/(3*s2*(1-H)**2));normal=st.shapiro(resid).pvalue
   rho=st.spearmanr(abs(resid),X@beta).statistic
   ok=key!='t2_test' and abs(corr)<.7 and normal>=.05 and cook<4/n and abs(rho)<.5 and H.max()<.45
   out=dict(**info,指标=key,分序列均差=' | '.join(str(fmt(g.mean()))for g in gs),Levene_p=lev,方差分析残差SW=sw,F=f.statistic if valid else '',F_p=f.pvalue if valid else '',经验年龄相关=corr,回归残差SW=normal,最大Cook=cook,最大杠杆=H.max(),异方差相关=rho,回归='仅探索' if ok else '不报告')
   for name,b,se in zip(['截距','年龄','先验'],beta,np.sqrt(np.diag(inv)*s2)):
    out[name]=fmt(b)if ok else '';out[name+'下限']=fmt(b-st.t.ppf(.975,n-3)*se) if ok else '';out[name+'上限']=fmt(b+st.t.ppf(.975,n-3)*se) if ok else ''
   tests.append(out)
  current=0.
  for rank,i in enumerate(sorted(range(3),key=lambda i:stats[i]['p'])):
   current=min(1.,max(current,stats[i]['p']*(3-rank)));stats[i]['Holm']=current
  des.extend(stats)
  if scene=='缺失压力':continue
  for c in 'AB':
   for key,items in dims.items():
    v=np.stack([col(rows,x+'_'+c)for x in items.split()],1)
    rels.append(dict(**info,条件=c,维度=key,alpha=fmt(alpha(v)),最低分比例=fmt((v==1).mean()),最高分比例=fmt((v==5).mean()),平均题间相关=fmt(np.corrcoef(v.T)[np.triu_indices(3,1)].mean())))
  if scene=='主情景':
   for field in ['age','grade','prior_score','reaction_ms','over720_A','over720_B']:
    x=col(rows,field);samples.append(dict(**info,字段=field,均值=fmt(x.mean()),标准差=fmt(x.std(ddof=1)),最小=fmt(x.min()),最大=fmt(x.max())))
   mat=np.corrcoef([col(rows,k) for k in ['age','prior_score','reaction_ms']])
   np.savetxt('SIM_ONLY相关'+str(N)+'.csv',mat,delimiter=',',header='SIM_ONLY age,prior_score,reaction_ms')
save('描述与配对',des);save('信度',rels);save('次要模型',tests);save('效应量与稳健性',sensitivity);save('抽样对照',samples);save('阶段人数',flows)
for s in des:
 if s['指标']in measures[:3]and (s['规模']==20 or s['情景']=='主情景'):print(s['情景'],s['指标'],s['n'],s['甲均值'],s['乙均值'],s['乙减甲'],s['下限'],s['上限'],fmt(s['Holm']))
print([(s['指标'],s['F_p'],s['回归']) for s in tests])
print([(s['字段'],s['均值'])for s in samples])
