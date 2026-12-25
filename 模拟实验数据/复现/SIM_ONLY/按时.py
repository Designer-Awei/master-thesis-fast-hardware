from pathlib import Path as P
import re,csv,os,json
os.chdir(P(__file__).resolve().parent)
script=P('操作.py').read_text()
exec(script.split('test=P(')[0].replace('os.chdir(P(__file__).parent)',''))
cfg=json.loads(P('回放/锁定.json').read_text())
record=next(u for u in csv.DictReader(open('主情景20.csv',encoding='utf-8-sig'))if u['pid']==cfg['pid'])
assert all(record[k]==v for k,v in cfg.items())
helpers=P('../../第五轮/校验/探针测试.py').read_text().split('const all=s=>')[1].split('function scale()')[0]
js="""(async()=>{try{
const d=DATA,all=s=>""".replace('DATA',json.dumps(record))+helpers+"""
window.alert=()=>{};window.confirm=()=>true;
const t=performance.now(),timeline=[],pause=async(sec,msg)=>{await new Promise(done=>setTimeout(done,sec*1000));mark(msg,sec)},mark=(msg,sec=0)=>{timeline.push([performance.now()-t,sec,msg,Date.now()]);console.error('SIMSTEP '+msg)}
mark('start');$('inp-pid').value=d.pid;$('inp-pid').dispatchEvent(new Event('input'));
all('.group-card')[0].click();$('inp-grade').value=d.grade;$('inp-age').value=d.age;
for(let i=0;i<3;i++){await pause(60,'prior'+i);all('.radio-pill')[i*3+Number(d['pq'+(i+1)])].click()}
chk(state.groupNo===1,'group');btn('btn-start-exp');
const svg=$('warmup-svg'),r=svg.getBoundingClientRect();
await pause(30,'practice.down');svg.onpointerdown({preventDefault(){},clientX:r.left+r.width*95/460,clientY:r.top+r.height/2});
await pause(30,'practice.up');window.onpointerup({preventDefault(){},clientX:r.left+r.width*365/460,clientY:r.top+r.height/2});
for(let u=0;u<2;u++){
 const c='AB'[u],p=u+1,val=k=>Number(d[k+'_'+c]),wait=(s,m)=>pause(s,c+'.'+m)
 mark(c+'.begin');btn(u?'btn-start-period2':'btn-begin-period1')
 async function scale(k){let a=all('.scale-item');chk(a.length===SCALES[k].items.length,'length');for(let [i,x] of a.entries()){let id=SCALES[k].items[i].id;await wait(val('survey_sec')/18,'rating.'+id+'='+val(id));x.querySelector('[data-val="'+val(id)+'"]').click()}btn('btn-scale-next')}
 for(let [i,q]of TASK1_PAPERS[p].questions.entries()){
 let n=val('pin'+(i+1)+'_err'),s=val('pin'+(i+1)+'_sec')/(n+1);
 for(let j=0;j<=n;j++){let el=all('.pin-hotspot').find(x=>j<n?x.dataset.comp!==q.compId:x.dataset.comp===q.compId&&x.dataset.pin===q.pin);await wait(s,'pin.'+(i+1)+(j<n?'.miss':'.hit'));el.dispatchEvent(new MouseEvent('click'))}}
 mark(c+'.pin.end');await scale('t1');let a=TASK2_PAPERS[p]
 for(let m of a.requiredModules){
 await wait(val('t2_import')/3,'module.'+m.id)
 if(!u){document.querySelector('.lib-item[data-id="'+m.id+'"]').click()}
 else{$('b1-name').value=m.name;m.pins.forEach((pin,i)=>{all('.b1-pin-name')[i].value=pin.name;all('.b1-pin-type')[i].value=pin.type});btn('btn-b1-create')}}
 function pin(t){return xy.placed.flatMap(xy.getCompPinWorld).find(v=>v.compId===t[0]&&v.pinName===t[1])}
 let w0=a.targetWires[0],bad=a.targetWires.find(t=>t.b[0]===w0.b[0]&&t.b[1]!==w0.b[1]&&!a.targetWires.some(y=>JSON.stringify(y.a)==JSON.stringify(w0.a)&&JSON.stringify(y.b)==JSON.stringify(t.b)));
 const E=val('t2_err'),delay=val('reaction_ms')||Number(d.reaction_ms)/1000,unit=(val('t2_wire')-E*delay)/(7+E)
 for(let i=0;i<7+E;i++){let err=i<E,w=err?{a:w0.a,b:bad.b}:a.targetWires[i-E]
 await wait(unit-delay,'wire.down.'+i);tap(xy,pin(w.a),'pointerdown');await wait(delay,err?'wire.miss':'wire.hit');tap(xy,pin(w.b),'pointermove');tap(xy,pin(w.b),'pointerup')
 if(err){await wait(delay,'undo');btn('btn-t2-undo')}}
 btn('btn-t2-submit');await scale('t2')
 for(let [i,el]of all('.quiz-item').entries()){let k=d['quiz'+(i+1)+'_'+c];await wait(val('quiz_sec')/5,'quiz.'+(i+1)+'='+k);el.querySelectorAll('.quiz-opt')['ABCD'.indexOf(k)].click()}
 btn('btn-quiz-submit')
 function point(wire){let pts=zz.computeWirePoints(wire);return pts.slice(1).map((q,i)=>({x:(q.x+pts[i].x)/2,y:(q.y+pts[i].y)/2})).find(k=>zz.findWireNear(k.x,k.y)===wire)}
 let act=(val('t3_time')-[1,2,3,4].reduce((x,y)=>x+val('loc'+y),0)-val('t3_misdelete')*delay)/5;
 for(let [i,task]of zz.data.tasks.entries()){
 if(!i){let wrong=zz.data.wires.find(w=>w.id!==task.wireId&&point(w));await wait(delay,'wrong.select');tap(zz,point(wrong))}
 for(let [j,wid] of (task.targetWireIds||[task.wireId]).entries()){
 let wire=zz.data.wires.find(w=>w.id===wid);if(!j)await wait(val('loc'+(i+1))-(i?0:delay),'loc.'+(i+1));else await wait(act/2,'second.delete.loc')
 tap(zz,point(wire))
 if(i<val('t3_misdelete')){await wait(delay,'wrong.delete');btn('btn-t3-delete')}
 await wait(j?act/2:act,'action.'+wid)
 if(task.type==='delete')btn('btn-t3-delete');else{btn('btn-t3-rewire');tap(zz,zz.getPinWorld('mcu',task.newTgtPin))}
 }}
 await scale('t3');mark(c+'.end')
 if(!u){await pause(120.1,'rest.end')}
}
let file=csv;btn('btn-download-json');let raw=JSON.parse(csv);
console.error('SIMDATA '+btoa(unescape(encodeURIComponent(JSON.stringify({timeline,file,raw})))));
}catch(e){console.error('SIMFAIL '+e.message+' '+e.stack)}
})();"""
tail=script[script.index("h=h.replace('    renderSetupPage();"):]
tail=tail.replace("result=P('操作_'","result=P('回放/墙钟_'").replace('range(380)','range(4400)').replace('print(v[\'raw\'][\'record\'])','print(result)')
exec(tail)
