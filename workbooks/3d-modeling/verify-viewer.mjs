// bboxy450-workbooks. Please retain credit.
// https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
import fs from 'node:fs'
import assert from 'node:assert/strict'
const wasm = new WebAssembly.Module(fs.readFileSync(process.argv[2]))
let buttons = new Set(), rects, labels, pointer=[0,0,0]
const {exports: app} = new WebAssembly.Instance(wasm,{bboxy:{
 input(p){const view=new DataView(app.memory.buffer,p)
   view.setFloat32(16,pointer[0],true)
   view.setFloat32(20,pointer[1],true)
   view.setUint32(24,pointer[2],true)
 },
 key:k=>Number(buttons.has(k)),sky(){},
 rect:(...args)=>rects.push(args),
 text:(x,y,ptr,len,size,c)=>labels.push([x,y,new TextDecoder().decode(new Uint8Array(app.memory.buffer,ptr,len)),size,c])
}})
function frame(key){
 buttons=new Set([key])
 rects=[];labels=[]
 app.frame(1/30)
 assert.ok(rects.length>50)
 assert.ok(labels.some(row=>row[2].includes(" TRI")))
 return JSON.stringify({rects,labels})
}
const initial=frame()
if(process.argv[3]) fs.writeFileSync(process.argv[3],initial,{flag:'wx'})
assert.notEqual(frame(257),initial)
assert.equal(frame(114),initial)
assert.notEqual(frame(43),initial)
frame(114)
pointer=[150,150,1];frame()
pointer=[300,210,1];assert.notEqual(frame(),initial)
pointer=[300,210,0];assert.equal(frame(114),initial)
console.log(labels[1][2],rects.length,"draws. Orbit, drag, zoom and reset passed.")
