from pathlib import Path as P
import csv, json, os, sys, datetime as dt, hashlib
os.chdir(P(__file__).resolve().parent)
assert __debug__
def rows(f):return list(csv.DictReader(open(f,encoding='utf-8-sig')))
def read(f):return json.loads(P(f).read_text())
def score(d):return (((float(d['age'])-10)/1.414)**2+((float(d['prior_score'])-3)/1.5)**2+((float(d['reaction_ms'])-700)/170)**2,d['pid'])
lock=read('回放/锁定.json')
assert min(rows('锁定20.csv'),key=score)==lock
[d]=[x for x in rows('主情景20.csv')if x['pid']==lock['pid']]
assert lock.items()<=d.items()
root=P('回放')/sys.argv[1]
log=read(root/'SIM_ONLY_日志.json')
assert log['sha']==hashlib.sha256(next(P('../输入').glob('*/论文正文/1-*/exp1-probe.html')).read_bytes()).hexdigest()
ev=log['events'];times={m:w for t,s,m,w in ev}
assert all(a[0]<=b[0]and a[3]<=b[3] for a,b in zip(ev,ev[1:]))
def delta(a,b):return (times[b]-times[a])/1000
[v]=rows(root/'SIM_ONLY_83.csv');raw=read(root/'SIM_ONLY.json')
def equal(a,b):
 try:return float(a)==float(b)
 except:return str(a)==str(b)
assert len(v)==83 and v.keys()==raw['record'].keys()
columns=[['SIM_ONLY 非实测','计划','HTML CSV','HTML JSON','核对','差值秒']]
for k,a in v.items():
 b=raw['record'][k];assert equal(a,b),k
 elapsed=k[:-2] in ['t1_time','t2_wire','t2_import','t3_time','t3_locate']
 if k=='completed_at':
  assert abs(dt.datetime.fromisoformat(a.replace('Z','+00:00')).timestamp()-times['B.end']/1000)<3
 elif not elapsed:assert equal(a,d[k]),k
 columns.append([k,d.get(k,''),a,b,'计时' if elapsed else '导出时刻' if k=='completed_at' else '一致',round(float(a)-float(d[k]),3)if elapsed else ''])
assert sum(r[4]=='一致'for r in columns)==72
buckets=[]
for j,(t,sec,m,wall) in enumerate(ev):
 if not j:continue
 measured=(wall-ev[j-1][3])/1000
 assert sec>=0
 if m.startswith(('A.','B.')):
  c=m[0];task=m.split('.')[1]
  key={'pin':'t1_time','wire':'t2_wire','undo':'t2_wire','module':'t2_import','rating':'survey_sec','quiz':'quiz_sec','begin':'切换','end':'切换'}.get(task,'t3_time')
  buckets.append([c,key,sec,measured])
summary=['# 模拟数据／非实测 · 按时回放','虚拟个体 SIM_ONLY_0101，甲卷一后乙卷二。日志记录脚本在浏览器中发出的动作，另以页面导出的状态和计分核对。不能用于估计儿童操作速度或验证研究假设。']
sections=[['SIM_ONLY 非实测','计划秒','墙钟秒','差值秒']]
def part(k,planned,t):
 sections.append([k,round(planned,3),round(t,3),round(t-planned,3)])
part('问卷和练习',240,delta('start','A.begin'))
for i,c in enumerate('AB'):
 r=raw['raw'][c];val=lambda k:float(d[k+'_'+c])
 assert r['scheme']==c and r['paper']==i+1 and all(r['sw'+x]==i for x in 'ABC')
 e=[m[2:] for _,_,m,_ in ev if m.startswith(c+'.')]
 n=lambda prefix:sum(x.startswith(prefix)for x in e)
 for k in ['t1_time','t2_import','t2_wire','quiz_sec','t3_time','survey_sec']:
  chunks=[(planned,spent) for phase,key,planned,spent in buckets if phase==c and key==k]
  assert abs(sum(x[0]for x in chunks)-val(k))<.011,k
  part(c+' 轨迹 '+k,val(k),sum(x[1]for x in chunks))
 duration=delta(c+'.begin',c+'.end')
 assert d['missing_'+c]=='无' and not val('over720') and duration<=720
 assert all(d[f'stage{j}_{c}']=='完成'and d[f'pair{j}']=='1' for j in range(1,4))
 part(c,val('period_sec'),duration)
 if i==0:part('间休',120.1,delta('A.end','B.begin'))
 t1,t2,t3=[r[k]for k in ['t1','t2','t3']]
 assert len(t1['perItemMs'])==6 and abs(sum(t1['perItemMs'])/1000-t1['totalSec'])<.02
 for j in range(1,7):
  assert e.count(f'pin.{j}.hit')==1 and e.count(f'pin.{j}.miss')==val(f'pin{j}_err')
  part(f'{c}定位{j}',val(f'pin{j}_sec'),t1['perItemMs'][j-1]/1000)
 err=sum(x.endswith('.miss') and x.startswith('pin.') for x in e)
 first=sum(f'pin.{j}.miss'not in e for j in range(1,7))
 assert err==t1['errClicks']==val('t1_err') and round(first/6*100,2)==t1['firstAcc']==val('t1_acc')
 assert abs(err/(6+err)-val('t1_error_fraction'))<.000006
 assert n('module.')==3 and n('wire.hit')==7 and n('wire.down.')==7+n('wire.miss')
 assert n('wire.miss')==n('undo')==t2['wrongWires']==t2['undoCount']==val('t2_err') and not t2['distractorClicks']
 assert abs(n('wire.miss')/n('wire.down.')-val('t2_error_fraction'))<.000006
 answers=''.join('ABCD'[r['quiz']['answers'][str(j)]] for j in range(5))
 assert n('quiz.')==len(r['quiz']['answers'])==5
 for j,x in enumerate(answers,1):assert f'quiz.{j}={x}'in e and x==d[f'quiz{j}_{c}']
 points=[2*int(x==y)for x,y in zip(answers,['ABBBA','CCABB'][i])]
 assert sum(points)==r['quiz']['score']==val('t2_test') and sum(points)-points[2]==val('t2_four') and val('quiz_acc')==sum(points)*10
 ms=n('wrong.select');md=n('wrong.delete')
 assert n('action.')==5 and n('loc.')==4 and ms==t3['misselect']==val('t3_misselect') and md==t3['misdelete']==val('t3_misdelete')
 assert ms+md==t3['totalErr']==val('t3_err') and (ms+md)/5==val('t3_events_per_action') and 100-8*ms-15*md==t3['accuracy']==val('t3_acc')
 assert n('rating.')==len(r['scales'])==18
 for k,x in r['scales'].items():assert f'rating.{k}={x}' in e and 1<=x<=5 and x==val(k)
 for k,ids in zip('t1_clear t2_il t2_el t2_gl t3_easy sat'.split(),'A1 A2 A3,B1 B2 B3,B4 B5 B6,B7 B8 B9,C1 C2 C3,S1 S2 S3'.split(',')):
  assert round(sum(r['scales'][x]for x in ids.split())/3,2)==val(k)
 for k,x in zip('t1_time t2_import t2_wire t3_time t3_locate'.split(),[t1['totalSec'],t2['importSec'],t2['wireSec'],t3['totalSec'],t3['locateSec']]):
  assert x==float(v[k+'_'+c])
 summary.append(f"## {c}　计划 {val('period_sec'):.2f} 秒，墙钟 {duration:.3f} 秒\n定位首击正确 {first}/6，错点 {err}/{6+err}。接线正确 7/9，错误 2/9，撤销两次。识别作答 {answers}，正确 {sum(points)//2}/5，剔除识别第三题后 {sum(points)-points[2]}/8 分。四个查改提示共五个动作，误选 {ms} 次、受阻误删 {md} 次，每动作 {(ms+md)/5:.1f} 个错误事件，加权分 {t3['accuracy']}/100。18 项评分齐全，未超时。")
part('全程',240+120.1+sum(float(d['period_sec_'+c])for c in 'AB'),delta('start','B.end'))
print(sections[:3],sections[-1])
assert root.name.startswith('墙钟_')and delta('A.end','B.begin')>=120 and delta('start','A.begin')>=239.9
assert all(abs((y[3]-x[3])/1000-y[1])<10 for x,y in zip(ev,ev[1:]))
summary.append(f"共 {len(ev)} 个轨迹标记，准备 {sections[1][2]} 秒，间休 {delta('A.end','B.begin'):.3f} 秒。全程计划 {sections[-1][1]} 秒，实耗 {sections[-1][2]} 秒。83 列 CSV 与 JSON 全部一致，其中 72 列与输入相符，10 项时长另列差值，完成时刻对照末次事件。")
for name,data in [('逐列核对',columns),('分段时长',sections)]:
 with open(root/(name+'.csv'),'w',encoding='utf-8-sig',newline='')as f:csv.writer(f).writerows(data)
(root/'结果.md').write_text('\n\n'.join(summary)+'\n')
