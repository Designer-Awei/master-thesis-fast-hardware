from pathlib import Path as P
import csv,hashlib,json,os
os.chdir(P(__file__).resolve().parent)
assert __debug__
def rows(p):
 with open(p,encoding="utf-8-sig",newline="")as f:return list(csv.DictReader(f))
for item in rows("文件清单.csv"):
 p=P(item["路径"])
 assert hashlib.sha256(p.read_bytes()).hexdigest()==item["SHA256"],p
s=P("复现/SIM_ONLY")
for name in ["主情景","疲劳","反转","缺失压力","零效应"]:
 for n in (20,1000):
  a=rows(s/(name+str(n)+".csv"))
  assert len(a)==len(set(d["pid"]for d in a))==n
  if n==20:assert {d["pid"]for d in a}=={d["pid"]for d in rows(s/"锁定20.csv")}
r=s/"回放/墙钟_230628"
assert len(json.loads((r/"SIM_ONLY_日志.json").read_text())["events"])==144
[a]=rows(r/"SIM_ONLY_83.csv")
assert len(a)==len(rows(r/"逐列核对.csv"))==83 and a["pid"]=="SIM_ONLY_0101"
print("OK 1000/20 x 5, 144 events, 83 columns")
