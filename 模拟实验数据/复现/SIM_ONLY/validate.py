from model import *
import subprocess as sp,statistics,platform,scipy,sys
from scipy.stats import t
def read(path):return list(csv.DictReader(open(path,encoding='utf-8-sig')))
locked=read('锁定20.csv');identity={x['pid']:x for x in read('输入1000.csv')}
sel={x['pid']for x in locked}
assert len(sel)==20 and len(identity)==1000
for g in '1234':
 for age in range(8,13):
  group=[d for d in identity.values() if d['group_no']==g and int(d['age'])==age]
  assert len(group)==50
  assert min(group,key=lambda x:float(x['distance']))['pid'] in sel
checks=[]
for name in ('主情景','零效应','反转','疲劳','缺失压力'):
 pop=read(name+'1000.csv');sample=read(name+'20.csv')
 assert len(pop)==1000 and len(sample)==20 and sample==[x for x in pop if x['pid']in sel]
 assert set(x['pid']for x in pop)==set(identity)
 for d in pop:
  if name=='缺失压力':
   end=False
   for c in identity[d['pid']]['order_type'].split('_then_'):
    for j,k in enumerate(['t1_time','t2_test','t3_time'],1):
     stage=d[f'stage{j}_'+c]
     assert (stage=='未进入')==end
     end=stage!='完成'
     assert (d[k+'_'+c]=='')==end
   continue
  assert all(v==d[k] for k,v in identity[d['pid']].items())
  assert d['scenario']==name and len(d)==166
  for c in 'AB':
   val=lambda key:float(d[key+'_'+c]);key='ABBBA' if val('paper')==1 else 'CCABB'
   assert all(val(f'pin{j}_sec')>0 for j in range(1,7)) and all(val('loc'+str(j))>0 for j in range(1,5))
   assert val('over720')==int(val('period_sec')>720)
   assert val('t1_err')<=18 and 0<=val('t2_err')<=10 and 0<=val('t3_misselect')<=8 and 0<=val('t3_misdelete')<=3
   assert val('t2_test')==sum(2*(x==d[f'quiz{j+1}_'+c])for j,x in enumerate(key))
   assert abs(val('t1_acc')-sum(val(f'pin{j}_err')==0 for j in range(1,7))*100/6)<.005
   for k in dims:
    items=[val(q)for q in dims[k].split()]
    assert min(items)>=1 and max(items)<=5 and abs(statistics.mean(items)-val(k))<.005
 for n,ds in [(20,sample),(1000,pop)]:
  for j,k in enumerate(['t1_time','t2_test','t3_time'],1):
   dif=[float(x[k+'_B'])-float(x[k+'_A'])for x in ds if x['pair'+str(j)]=='1']
   b=next(x for x in read('描述与配对.csv')if x['情景']==name and x['规模']==str(n) and x['指标']==k)
   avg=statistics.mean(dif);sd=statistics.stdev(dif);m=len(dif)
   assert int(b['n'])==m
   for f,v in [('乙减甲',avg),('dz',avg/sd),('下限',avg-t.ppf(.975,m-1)*sd/m**.5),('上限',avg+t.ppf(.975,m-1)*sd/m**.5)]:
    assert abs(v-float(b[f]))<1e-6
 checks.append(name+'：输入配额、锁定子集、任务状态和配对复算通过')
log=P('操作_223747');doc=json.load(open(log/'SIM_ONLY.json'));v=doc['record'];events=json.load(open(log/'SIM_ONLY_日志.json'))
assert events['sha']==hashlib.sha256(next(P('../输入').glob('*/论文正文/1-*/exp1-probe.html')).read_bytes()).hexdigest()
csvrow=read(log/'SIM_ONLY_83.csv')[0];assert len(v)==len(csvrow)==83 and all(str(x)==csvrow[k]for k,x in v.items())
assert v['pid']=='SIM_ONLY_P01'
logrows=[]
for c in 'AB':
 w=lambda k:v[k+'_'+c];raw=doc['raw'][c]
 assert len(raw['scales'])==18 and len(raw['quiz']['answers'])==5 and len(raw['t1']['perItemMs'])==6
 assert w('t2_test')==8 and w('t1_err')==1 and w('t2_err')==1 and w('t3_err')==1
 logrows.append(dict(来源='SIM_ONLY_浏览器自动操作非儿童实测',条件=c,题卷=w('paper'),定位秒=w('t1_time'),首击正确百分比=w('t1_acc'),误点=w('t1_err'),误点占有效点击=w('t1_err')/(6+w('t1_err')),引入秒=w('t2_import'),接线秒=w('t2_wire'),错误连接=w('t2_err'),错接占实际连线=w('t2_err')/(7+w('t2_err')),识别正确比例=w('t2_test')/10,查改秒=w('t3_time'),误选=raw['t3']['misselect'],误删尝试=raw['t3']['misdelete'],查改每动作错误=w('t3_err')/5,查改加权分=w('t3_acc'),评价数=len(raw['scales']),完成='三个任务均完成'))
write('浏览器技术演练.csv',logrows)
P('核验.txt').write_text('SIM_ONLY 模拟数据／非实测\n'+'\n'.join(checks)+'\n浏览器CSV和JSON 83项一致。源网页版本与完整操作日志相符。\n'+platform.python_version()+' numpy '+np.__version__+' scipy '+scipy.__version__+'\n')
print(P('核验.txt').read_text())
