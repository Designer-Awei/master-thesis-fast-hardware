from pathlib import Path as P
import hashlib,tempfile,shutil,subprocess as sp,sys,os
os.chdir(P(__file__).resolve().parent)
assert __debug__
base=P('SIM_ONLY')
with tempfile.TemporaryDirectory(dir='十九审读') as td:
 root=P(td); d=root/'SIM_ONLY';d.mkdir()
 tasks='lock.py model.py analysis.py stability.py validate.py'.split()
 for name in tasks+['预设.md','复算前.sha256']:
  shutil.copy2(base/name,d/name)
 shutil.copytree(base/'操作_223747',d/'操作_223747',ignore=shutil.ignore_patterns('*.log'))
 src=next(P('输入').glob('*/论文正文/1-*/exp1-probe.html'))
 (root/src.parent).mkdir(parents=True)
 shutil.copy2(src,root/src)
 out=[]
 for step in tasks:
  a=sp.run([sys.executable,step],cwd=d,capture_output=True,text=True)
  if a.returncode:raise RuntimeError(a.stderr[-700:])
  out.append(step+' OK')
 for row in (d/'复算前.sha256').read_text().splitlines():
  h,f=row.split('  ')
  assert hashlib.sha256((d/f).read_bytes()).hexdigest()==h==hashlib.sha256((base/f).read_bytes()).hexdigest(),f
  out.append(f+' '+h)
 print(len(out)-5)
 P('十九审读/隔离复算.txt').write_text('SIM_ONLY 非实测。临时新目录中从原脚本、参数和基准技术日志复建。原始模拟与新建 CSV 同时通过基准哈希比对。\n'+'\n'.join(out)+'\n'+(d/'核验.txt').read_text())
