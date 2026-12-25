import numpy as np, csv,os,hashlib
from pathlib import Path as P
os.chdir(P(__file__).parent)
def write(name,rows):
 with open(name,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def build():
 r=np.random.default_rng(241225);rows=[];chosen=[]
 for g in range(1,5):
  for age in range(8,13):
   v=[]
   for j in range(50):
    a=(age-10)/2**.5;k=.30*a+.954*r.normal()
    q=np.clip(np.rint(1+.55*k+.65*r.normal(size=3)),0,2).astype(int)
    reaction=round(np.clip(700*np.exp(-.08*a-.06*k+.2*r.normal()),350,1300),2)
    grade=int(np.clip(age-r.integers(5,7),3,6))
    pr,rt=[(1,920),(2,580),(3,700),(4,820),(5,510)][(age-8+g-1)%5]
    d=((sum(q)-pr)/1.5)**2+((reaction-rt)/170)**2
    row=dict(source='SIM_ONLY_非实测',version='d58bc7d_v3',pid=f'SIM_ONLY_{len(rows)+1:04}',group_no=g,age=age,grade=grade,grade_level='低段3-4' if grade<5 else '高段5-6',pq1=q[0],pq2=q[1],pq3=q[2],prior_score=sum(q),reaction_ms=reaction,target_prior=pr,target_ms=rt,distance=round(d,9),order_type='A_then_B' if g<=2 else 'B_then_A',paper_A=(1,2,2,1)[g-1],paper_B=(2,1,1,2)[g-1])
    v.append(row);rows.append(row)
   chosen.append(min(v,key=lambda u:(u['distance'],u['pid'])))
 return rows,chosen
if __name__=='__main__':
 rows,sel=build();write('输入1000.csv',rows);write('锁定20.csv',sel)
 P('抽样.sha256').write_text(''.join(hashlib.sha256(P(f).read_bytes()).hexdigest()+'  '+f+'\n'for f in ['预设.md','lock.py','输入1000.csv','锁定20.csv']))
