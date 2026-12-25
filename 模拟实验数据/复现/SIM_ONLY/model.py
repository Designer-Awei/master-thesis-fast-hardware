from lock import *
import math,json
from scipy.special import expit
from scipy.stats import binom
dims={'t1_clear':'A1 A2 A3','t2_il':'B1 B2 B3','t2_el':'B4 B5 B6','t2_gl':'B7 B8 B9','t3_easy':'C1 C2 C3','sat':'S1 S2 S3'}
def simulate(u,scenario):
 i=int(u['pid'].split('_')[-1]);r=np.random.default_rng([241226,i]);z=r.normal
 a=(u['age']-10)/np.sqrt(2);x=(u['prior_score']-3)/3
 h=.45*np.log(u['reaction_ms']/700)-.045*a-.18*x+.09*z()
 style=.22*z();stable=.45*z(size=6)
 d=dict(u,scenario=scenario)
 for period,c in enumerate(u['order_type'].split('_then_')):
  p=u['paper_'+c];v=dict(period=period+1)
  e=(c=='B')*(0 if scenario=='零效应' else -1 if scenario=='反转' else 1)
  extra=.24*(c=='B' and scenario!='零效应')
  latent=h+.07*z()+.035*(p-1)-.08*period
  fa=period*(2 if scenario=='疲劳' else 1)
  t=latent+.01*fa+.08*x*e;b=latent+.04*fa;l=latent+.08*fa-.09*x*e
  def secs(base,y,sd):return round(base*np.clip(np.exp(y+sd*z()),.45,2),2)
  def chance(logodds):return int(r.random()<expit(logodds))
  hits=[];ts=[]
  for j,base in enumerate([12,13,17,14,18,15],1):
   err=chance(-1.55+2.1*t+.32*(j in [3,5]))*(1+chance(-1.8+t)+chance(-2.2+t))
   hits.append(err);ts.append(round(secs(base,t,.29)+2.8*err,2))
   v[f'pin{j}_err']=err;v[f'pin{j}_sec']=ts[-1]
  v.update(t1_time=round(sum(ts),2),t1_err=sum(hits),t1_acc=round(100*hits.count(0)/6,2),t1_error_fraction=round(sum(hits)/(6+sum(hits)),5))
  we=sum(chance(-1.55+1.8*b-.18*x*e)for _ in range(10))
  v.update(t2_import=secs(69,b+extra,.23),t2_wire=round(secs(106,b,.22)+we*5,2),t2_err=we,t2_error_fraction=round(we/(7+we),5))
  marks=[]
  for j,key in enumerate(['ABBBA','CCABB'][p-1]):
   eta=[.85,.56,.12,.57,.29][j]+.78*x+.12*a-.63*b+.24*x*e+(.35 if j==2 and p==2 else 0)
   correct=r.random()<.25+.75*expit(eta)
   distractor=r.choice(list('ABCD'.replace(key,'')))
   v['quiz'+str(j+1)]=key if correct else distractor;marks.append(2*int(correct))
  v.update(t2_test=sum(marks),t2_four=sum(marks)-marks[2],quiz_acc=sum(marks)*10)
  ms=sum(chance(-1.61+2.2*l)for _ in range(8));md=sum(chance(-2.4+1.8*l)for _ in range(3))
  loc=[secs(j,l,.25) for j in (12,14,16,13)]
  for j,y in enumerate(loc,1):v['loc'+str(j)]=y
  v.update(t3_locate=round(sum(loc)/4,2),t3_time=round(sum(loc)+secs(65,l,.26)+ms*3+md*4,2),t3_misselect=ms,t3_misdelete=md,t3_err=ms+md,t3_acc=max(0,100-8*ms-15*md),t3_events_per_action=round((ms+md)/5,3))
  means=[3.6-t-.16*sum(hits),2.65+b+.12*we,2.4+.8*b+extra,3.05+.12*(sum(marks)-5),3.65-l-.17*(ms+md),3.55-.7*latent-.08*(we+ms)]
  for k,(field,qs) in enumerate(dims.items()):
   center=means[k]+stable[k]+style+.38*z()
   vals=np.clip(np.rint(center+np.array([.1,-.12,.02])+.63*z(size=3)),1,5).astype(int)
   v.update(zip(qs.split(),vals));v[field]=round(vals.mean(),2)
  v['survey_sec']=secs(56,latent,.14);v['quiz_sec']=secs(52,b,.2)
  v['period_sec']=round(sum(v[j]for j in ['t1_time','t2_import','t2_wire','t3_time','survey_sec','quiz_sec']),2)
  v['over720']=int(v['period_sec']>720)
  for j in (1,2,3):v[f'stage{j}']='完成';d[f'pair{j}']=1
  v['missing']='无'
  d.update({k+'_'+c:v[k] for k in sorted(v)})
 # order columns consistently within and across sequence groups
 return d
def missing(d):
 i=int(d['pid'].split('_')[-1]);r=np.random.default_rng([241227,i])
 stopped=False;v=dict(source=d['source'],pid=d['pid'],scenario='缺失压力测试',group_no=d['group_no'])
 for period,c in enumerate(d['order_type'].split('_then_')):
  for j,metric in enumerate(['t1_time','t2_test','t3_time'],1):
   risk=.02+max(0,d['reaction_ms']-700)*.00006+.012*period
   status='未进入' if stopped else ('中断' if r.random()<risk else '完成')
   v[f'stage{j}_{c}']=status;stopped=status!='完成';key=metric+'_'+c;v[key]='' if stopped else d[key]
 for j in [1,2,3]:v[f'pair{j}']=int(all(v[f'stage{j}_{c}']=='完成' for c in 'AB'))
 return v
def check(d):
 def req(a):
  if not a:raise ValueError('数据不一致 '+d['pid'])
 req(d['pid'].startswith('SIM_ONLY_')and d['source']=='SIM_ONLY_非实测' and d['version']=='d58bc7d_v3')
 g=d['group_no'];req(1<=g<=4 and d['order_type']==('A_then_B' if g<3 else 'B_then_A'))
 req(d['paper_A']==[1,2,2,1][g-1] and d['paper_B']==3-d['paper_A'])
 req(8<=d['age']<=12 and 3<=d['grade']<=6 and 350<=d['reaction_ms']<=1300)
 req(all(0<=d[f'pq{i}']<=2 for i in (1,2,3)) and d['prior_score']==sum(d[f'pq{i}'] for i in (1,2,3)))
 for c in 'AB':
  w=lambda s:d[s+'_'+c]
  req(w('period')==d['order_type'].split('_then_').index(c)+1 and w('missing')=='无')
  req(all(w(f'stage{j}')=='完成' and d[f'pair{j}']==1 for j in (1,2,3)))
  pe=[w(f'pin{j}_err')for j in range(1,7)];req(all(v in range(4)for v in pe))
  req(w('t1_acc')==round(100*pe.count(0)/6,2) and w('t1_err')==sum(pe) and w('t1_time')==round(sum(w(f'pin{j}_sec')for j in range(1,7)),2))
  for j,N in [(1,6),(2,7)]:
   err=w(f't{j}_err');req(err>=0 and w(f't{j}_error_fraction')==round(err/(N+err),5))
  keys=['ABBBA','CCABB'][w('paper')-1];ans=[w(f'quiz{j}') for j in range(1,6)];req(all(v in list('ABCD') for v in ans))
  marks=[2*int(x==y)for x,y in zip(keys,ans)];req(w('t2_test')==sum(marks) and w('t2_four')==sum(marks)-marks[2] and w('quiz_acc')==sum(marks)*10)
  ms=w('t3_misselect');md=w('t3_misdelete');req(ms>=0 and md>=0 and w('t3_err')==ms+md and w('t3_acc')==max(0,100-8*ms-15*md)and w('t3_events_per_action')==(ms+md)/5)
  loc=sum(w(f'loc{j}')for j in range(1,5));req(w('t3_locate')==round(loc/4,2) and loc<w('t3_time'))
  times=[w(s)for s in ['t1_time','t2_import','t2_wire','t3_time','survey_sec','quiz_sec']]
  req(min(times)>0 and w('period_sec')==round(sum(times),2) and w('over720')==int(sum(times)>720.001))
  for k,qs in dims.items():
   v=[w(s) for s in qs.split()];req(all(y in range(1,6)for y in v) and w(k)==round(np.mean(v),2))
if __name__=='__main__':
 import subprocess
 subprocess.run(['shasum','-a','256','-c','抽样.sha256'],check=True)
 rows,sel=build();locked=[x['pid']for x in csv.DictReader(open('锁定20.csv',encoding='utf-8-sig'))]
 assert locked==[u['pid'] for u in sel] and len(set(locked))==20
 for scenario in ('主情景','零效应','反转','疲劳'):
  data=[simulate(u,scenario)for u in rows]
  assert len(set(d['pid'] for d in data))==1000
  for d in data:check(d)
  sample=[d for d in data if d['pid'] in locked]
  write(scenario+'1000.csv',data);write(scenario+'20.csv',sample)
  if scenario=='主情景':
   for field,bad in dict(pid='P01',version='R5C1',source='field',paper_A=2,age=18,pq1=5,period_B=1,pair1=0,missing_A='缺失',t1_err_A=-1,t1_acc_B=99,t2_four_A=9,t2_test_A=9,t2_error_fraction_A=1,t3_acc_B=-1,t3_misdelete_A=-1,quiz1_A='Z',B7_B=6,period_sec_B=-1).items():
    try:check(dict(data[0],**{field:bad}))
    except ValueError:continue
    raise AssertionError(field)
   stress=[missing(d)for d in data]
   for d in stress:
    for j,key in enumerate(['t1_time','t2_test','t3_time'],1):
     assert d[f'pair{j}']==int(all(d[key+'_'+c]!='' for c in 'AB'))
   write('缺失压力1000.csv',stress);write('缺失压力20.csv',[d for d in stress if d['pid']in locked])
  print(scenario,len(data),len(sample),len(data[0]),flush=True)
