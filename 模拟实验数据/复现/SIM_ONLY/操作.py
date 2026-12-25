from pathlib import Path as P
import subprocess as sp, json, tempfile,os,time,hashlib
os.chdir(P(__file__).parent)
src=next(P('../输入').glob('*/论文正文/1-*/exp1-probe.html'));h=src.read_text()
assert "publishableKey: ''" in h
h=h.replace("      viewport.syncSize();\n      renderT2Canvas();","      window.xy={viewport,canvas,placed,getCompPinWorld};viewport.syncSize();\n      renderT2Canvas();").replace("      updatePrompt();\n      viewport.syncSize();","      window.zz={data,viewport,canvas,findWireNear,computeWirePoints,getPinWorld};updatePrompt();\n      viewport.syncSize();")
h=h.replace("function triggerDownload(filename, content, mime) {","function triggerDownload(filename, content, mime) {window.csv=content;return;")
test=P('../../第五轮/校验/探针测试.py').read_text().split('js="""')[1].split(' let rec=getHistoryRecords')[0]
import re
test=re.sub(r'if\(g===\d[^)]*\)resume\(\);','',test)
test=test.replace('g<=4','g<=1').replace("'P'+String(5*g).padStart(2,'0')","'SIM_ONLY_P01'").replace("btn('btn-start-exp');chk(state.startedAt==null,'先验缺失放行');","$('inp-age').value=10;$('inp-grade').value=4;for(let i of [1,4,7])all('.radio-pill')[i].click();").replace("all('.radio-pill').forEach((a,i)=>{if(i%3===0)a.click()});","await pause(500,'先验各1分');")
test=test.replace("btn('btn-begin-period1');","await pause(600,'练习');btn('btn-begin-period1');").replace("const el=all('.pin-hotspot')","await pause(380,'定位 '+p+q.pin);if(q===TASK1_PAPERS[p].questions[2]){all('.pin-hotspot').find(x=>x.dataset.comp!==q.compId).dispatchEvent(new MouseEvent('click'));await pause(330,'纠正误点')}const el=all('.pin-hotspot')")
test=test.replace("if(!cfg.swB)","await pause(600,'引入 '+m.id);if(!cfg.swB)").replace("for(let w of a.targetWires){","""let w0=a.targetWires[0],bad=a.targetWires.find(t=>t.b[0]===w0.b[0]&&t.b[1]!==w0.b[1]&&!a.targetWires.some(y=>JSON.stringify(y.a)==JSON.stringify(w0.a)&&JSON.stringify(y.b)==JSON.stringify(t.b)));if(bad){await pause(420,'错接');tap(xy,pin(w0.a),'pointerdown');tap(xy,pin(bad.b),'pointermove');tap(xy,pin(bad.b),'pointerup');await pause(250,'撤销');btn('btn-t2-undo')}
 for(let w of a.targetWires){await pause(450,'连线 '+JSON.stringify(w));""")
test=test.replace("function scale(){all('.star-btn[data-val=\"3\"]').forEach(x=>x.click());btn('btn-scale-next')}","""async function scale(){for(let x of all('.star-btn[data-val="3"]')){await pause(185,'量表中点');x.click()}btn('btn-scale-next')}""").replace('scale();','await scale();')
test=test.replace("all('.quiz-item').forEach((el,i)=>el.querySelectorAll('.quiz-opt')[QUIZZES[p][i].ans].click());","for(let [i,el] of all('.quiz-item').entries()){await pause(510,'识别 '+i);el.querySelectorAll('.quiz-opt')[(QUIZZES[p][i].ans+(i===2?1:0))%4].click()}")
test=test.replace('chk(pt,wid);tap(zz,pt);',"await pause(500,'查找 '+wid);chk(pt,wid);tap(zz,pt);await pause(380,'执行 '+task.type);if(task===zz.data.tasks[0]){btn('btn-t3-delete');await pause(250,'误删被拦截')}")
test=test.replace("chk($('btn-start-period2').disabled,'休息未锁定');$('btn-start-period2').onclick()","await pause(120100,'段间等待结束');btn('btn-start-period2')")
js="""(async()=>{const t=performance.now(),timeline=[],pause=async(ms,msg)=>{await new Promise(r=>setTimeout(r,ms));timeline.push([performance.now()-t,ms,msg]);console.error('SIMSTEP '+msg)};"""+test+"""
 let file=csv;btn('btn-download-json');let raw=JSON.parse(csv);console.error('SIMDATA '+btoa(unescape(encodeURIComponent(JSON.stringify({timeline,file,raw})))));
}
}catch(e){console.error('SIMFAIL '+step+' '+e.message)}
})();"""
assert 'await scale()' in js and 'await pause(120100' in js
h=h.replace('    renderSetupPage();\n  })();','    renderSetupPage();\n'+js+'\n  })();')
import base64
result=P('操作_'+time.strftime('%H%M%S'));result.mkdir();print(result,flush=True)
with tempfile.TemporaryDirectory(dir='.') as tmp:
 f=P(tmp)/'SIM_ONLY.html';f.write_text(h)
 log=result/'浏览器.log'
 with log.open('wb')as out:
  child=sp.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless=new','--disable-background-networking','--disable-sync','--no-first-run','--enable-logging=stderr','--window-size=1520,950','--user-data-dir='+str(P(tmp).absolute()/'浏览器'),f.absolute().as_uri()],stderr=out)
  try:
   for k in range(380):
    time.sleep(.5);l=log.read_text(errors='ignore')
    if 'SIMFAIL' in l:raise RuntimeError(l.split('SIMFAIL')[-1][:190])
    m=re.search('SIMDATA ([a-zA-Z0-9+/=]+)"',l)
    if m:
     v=json.loads(base64.b64decode(m[1]));break
   else:raise RuntimeError('timeout')
  finally:child.terminate();child.wait()
(result/'SIM_ONLY_83.csv').write_text(v['file'])
(result/'SIM_ONLY.json').write_text(json.dumps(v['raw'],ensure_ascii=False,indent=2))
(result/'SIM_ONLY_日志.json').write_text(json.dumps(dict(sha=hashlib.sha256(src.read_bytes()).hexdigest(),events=v['timeline']),ensure_ascii=False,indent=2))
print(v['raw']['record'])
