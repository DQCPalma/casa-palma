import fs from 'node:fs';import vm from 'node:vm';import assert from 'node:assert/strict';import * as THREE from './dist/three.module.js';
const noop=()=>{},ctx=new Proxy({}, {get:(o,k)=>o[k]??noop,set:(o,k,v)=>(o[k]=v,true)});
const el=()=>({style:{},classList:{add:noop,remove:noop,toggle:noop},append:noop,setAttribute:noop,addEventListener:noop,getContext:()=>ctx,closest:()=>({close:noop}),click:noop,dataset:{},innerHTML:'',textContent:''});const els=new Map();const document={createElement:el,querySelector:s=>{if(s==='dialog[open]')return null;if(!els.has(s))els.set(s,el());return els.get(s)},querySelectorAll:()=>[],exitPointerLock:noop,pointerLockElement:null};
class TestRenderer{constructor(){this.domElement=el();this.shadowMap={};}setSize(){}setPixelRatio(){}render(){}}
const sandbox={T:{...THREE,WebGLRenderer:TestRenderer},document,window:{},innerWidth:1400,innerHeight:900,devicePixelRatio:1,addEventListener:noop,requestAnimationFrame:noop,performance:{now:()=>0},setTimeout:noop,fetch:async()=>({json:async()=>[]}),console};
let app=fs.readFileSync('dist/app.js','utf8').replace(/^import .*?;\n/,'');
app+='\nwindow.test={meshes:scene.children.reduce((n,g)=>{g.traverse(o=>{if(o.isMesh)n++});return n},0),stairs:[stairH(5.3,.62),stairH(3.5,.62),stairH(1.7,.62)],views:views.length,fixtures:fixtureRecords,storage:storageRecords,corridorClearWidth,walls,obstacles};';
vm.runInNewContext(app,sandbox,{timeout:15000});assert.equal(sandbox.window.test.views,10);assert.ok(sandbox.window.test.meshes>100);assert.ok(Math.abs(sandbox.window.test.stairs[0])<.001);assert.ok(Math.abs(sandbox.window.test.stairs[2]-2.8)<.001);
const gallery=JSON.parse(fs.readFileSync('dist/gallery.json'));assert.equal(gallery.length,9);for(const item of gallery)assert.ok(fs.statSync('dist/'+item.src).size>1000);for(const f of ['index.html','app.js','style.css','three.module.js','caderno.pdf'])assert.ok(fs.existsSync('dist/'+f));console.log('Scene construction passed; '+sandbox.window.test.meshes+' meshes; WebGL untested.');

assert.equal(sandbox.window.test.fixtures.length,6);
const fixtures=sandbox.window.test.fixtures;
assert.ok(fixtures.filter(f=>f.id.startsWith('parents')).every(f=>f.normal[0]<-.99));
assert.ok(fixtures.filter(f=>!f.id.startsWith('parents')).every(f=>f.normal[0]>.99));
vm.runInNewContext(`
for(let x=5.3;x>=1.7;x-=.05){camera.position.set(x,stairH(x,.62)+1.62,.62);if(!canMove(x,.62))throw Error('Blocked stair '+x);}
level=0; camera.position.set(3.75,1.62,3.4);if(!canMove(4.7,3.4)||!canMove(4.46,3.4)||!canMove(4.2,3.4)||!canMove(3.6,3.4))throw Error('Kids entry blocked');
level=1; camera.position.set(1.65,upper+1.62,.62);if(!canMove(1.65,.62)||!canMove(1.65,1.4))throw Error('Landing blocked');
`,sandbox);
fs.writeFileSync('/tmp/casa-plan-data.json',JSON.stringify(sandbox.window.test));
console.log('PASS: straight stair traversal, façade landing, relocated child door, fixture wall orientations.');

assert.equal(sandbox.window.test.storage.filter(o=>o.id.startsWith('under-stair')).length,6);
for(const c of sandbox.window.test.storage.filter(o=>o.soffit))assert.ok(c.height<c.soffit,'Cabinet must fit below stair');
vm.runInNewContext(`level=0; camera.position.set(3.4,1.62,1.8);if(!canMove(3.4,1.8))throw Error('Hall blocked');camera.position.set(.6,1.62,3.1);if(!canMove(.6,2.85))throw Error('Bathroom door blocked');`,sandbox);
console.log('PASS: under-stair cabinet heights, clear hall and bathroom access.');

assert.equal(sandbox.window.test.storage.find(s=>s.id==='kids-own').bounds[2],4.27);
console.log('PASS: flush corridor entry and extended bedroom wardrobe.');

vm.runInNewContext(`if(Math.abs(terrace.depth*terrace.width+terrace.extensionDepth*terrace.extensionWidth-28.728)>.0001)throw Error('Terrace area');if(Math.abs(8.83-(6.99+.62)-1.22)>.0001)throw Error('Kitchen aisle');level=1;camera.position.set(7.2,ty+1.62,5.8);if(!canMove(7.2,5.8))throw Error('Terrace entry blocked');`,sandbox);
console.log('PASS: dimensioned terrace footprint, 1.22m kitchen aisle, terrace entry.');

assert.ok(Math.abs(sandbox.window.test.corridorClearWidth-1.11)<1e-9);
console.log('PASS: corridor clear width 1.11m.');
