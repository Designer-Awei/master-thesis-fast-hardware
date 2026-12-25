# 仅提供原脚本的两个定位函数，按时.py读取文本
helpers = """const all=s=>Array.from(document.querySelectorAll(s)),chk=(x,m)=>{if(!x)throw Error(m)},btn=id=>{chk(!$(id).disabled,id);$(id).click()};
function tap(o,p,k='click'){const r=o.canvas.getBoundingClientRect(),v=o.viewport.vp;o.canvas.dispatchEvent(new PointerEvent(k,{bubbles:true,clientX:r.left+v.offX+v.scale*p.x,clientY:r.top+v.offY+v.scale*p.y}))}
function scale()"""
