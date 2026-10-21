// Execute the historical source in a canvas-capable VM; never edit legacy files.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import crypto from 'node:crypto';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const legacy=path.join(root,'apps/legacy-site');
const out=path.join(root,'model/web-v16');fs.mkdirSync(out,{recursive:true});
const cache=path.join(root,'.cache/web-export');fs.mkdirSync(cache,{recursive:true});
const require=createRequire(path.join(cache,'package.json'));
const {createCanvas}=require('@napi-rs/canvas');
const THREE=await import(pathToFileURL(path.join(legacy,'dist/three.module.js')));
const source=fs.readFileSync(path.join(legacy,'dist/app.js'),'utf8');
const sha=crypto.createHash('sha256').update(source).digest('hex');
// Baseline exporter, adapted only in-memory for Windows CRLF and isolated output.
let baseline=fs.readFileSync(path.join(legacy,'export-scene.mjs'),'utf8');
baseline=baseline.replace("'./dist/three.module.js'",JSON.stringify(pathToFileURL(path.join(legacy,'dist/three.module.js')).href))
 .replace("'dist/app.js'",JSON.stringify(path.join(legacy,'dist/app.js')))
 .replace("'render-work/scene.json'",JSON.stringify(path.join(cache,'historical-scene.json').replaceAll('\\','/')))
 .replace('/^import .*?;\\n/','/^import .*?;\\r?\\n/');
fs.writeFileSync(path.join(cache,'baseline.mjs'),baseline);
await import(pathToFileURL(path.join(cache,'baseline.mjs')));
const noop=()=>{};
const el=()=>({style:{},classList:{add:noop,remove:noop,toggle:noop},append:noop,setAttribute:noop,addEventListener:noop,getContext:()=>createCanvas(230,210).getContext('2d'),closest:()=>({close:noop}),click:noop,dataset:{},innerHTML:'',textContent:''});
const els=new Map();
const document={createElement:tag=>tag==='canvas'?createCanvas(512,512):el(),querySelector:s=>{if(s==='dialog[open]')return null;if(!els.has(s))els.set(s,el());return els.get(s)},querySelectorAll:()=>[],exitPointerLock:noop,pointerLockElement:null};
class Renderer{constructor(){this.domElement=el();this.shadowMap={}}setSize(){}setPixelRatio(){}render(){}}
const contexts=[];
class Mesh extends THREE.Mesh{constructor(...args){super(...args);this.userData.migration={contexts:contexts.map(x=>({...x})),sourceLines:[...new Error().stack.matchAll(/legacy-app\.js:(\d+):/g)].map(m=>Number(m[1]))};}}
let contextSerial=0;
const wrap=(name,fn)=>function(...args){const call={name,id:++contextSerial,args:args.map(a=>typeof a==='number'||typeof a==='string'?a:null)};contexts.push(call);try{return fn(...args)}finally{contexts.pop()}};
const sandbox={T:{...THREE,Mesh,WebGLRenderer:Renderer},document,window:{},innerWidth:1400,innerHeight:900,devicePixelRatio:1,addEventListener:noop,requestAnimationFrame:noop,performance:{now:()=>0},setTimeout:noop,fetch:async()=>({json:async()=>[]}),console,__wrap:wrap};
let app=source.replace(/^import .*?;\r?\n/,'\n');
const names=['box','round','cyl','ball','wall','windowPanel','rail','plant','artwork','rug','bed','wardrobe','vanity','wc','shower','fitting','corridorWardrobe','masterWardrobe','lamp','roofPlane','chair','curtain'];
app=app.replace('// PISO 0:',names.map(n=>`${n}=__wrap('${n}',${n});`).join('')+'// PISO 0:');
app+='\nscene.updateMatrixWorld(true);window.__export={scene,floors,roofs,M,views,upper,fixtureRecords,storageRecords,stair,terrace};';
vm.runInNewContext(app,sandbox,{filename:'legacy-app.js',timeout:30000});
const E=sandbox.window.__export;
E.floors.forEach((o,i)=>o.name='PISO_'+i);E.roofs.name='COBERTURA';E.scene.name='CASA_PALMA_WEB_V16';
const ids=new Map();let serial=0;E.scene.traverse(o=>ids.set(o,'N'+String(serial++).padStart(4,'0')));
const geometries={},materials={},textures={};let nodes=[];
const labels=new Map(Object.entries(E.M).map(([n,m])=>[m.uuid,n]));
function material(m){
 if(materials[m.uuid])return;
 const rec={id:m.uuid,name:labels.get(m.uuid)||'custom',type:m.type,color:m.color?.toArray(),emissive:m.emissive?.toArray(),metalness:m.metalness,roughness:m.roughness,opacity:m.opacity,transparent:m.transparent,side:m.side,map:m.map?.uuid};
 materials[m.uuid]=rec;
 if(m.map&&!textures[m.map.uuid]){
  const t=m.map,file='texture-'+Object.keys(textures).length+'.png';
  fs.writeFileSync(path.join(out,file),t.image.toBuffer('image/png'));
  textures[t.uuid]={id:t.uuid,file,repeat:t.repeat.toArray(),offset:t.offset.toArray(),rotation:t.rotation,colorSpace:t.colorSpace,wrapS:t.wrapS,wrapT:t.wrapT};
 }
}
E.scene.traverse(o=>{
 const bounds=o.isMesh?new THREE.Box3().setFromObject(o):null;
 let floor=null;for(let p=o;p;p=p.parent){if(E.floors.includes(p))floor=E.floors.indexOf(p);if(p===E.roofs)floor='roof';}
 const rec={id:ids.get(o),parent:ids.get(o.parent)||null,name:o.name,type:o.type,floor,visible:o.visible,matrix:o.matrix.toArray(),matrixWorld:o.matrixWorld.toArray(),userData:o.userData};
 if(o.isMesh){
  const g=o.geometry;
  if(!geometries[g.uuid])geometries[g.uuid]={id:g.uuid,type:g.type,position:Array.from(g.attributes.position.array),normal:g.attributes.normal?Array.from(g.attributes.normal.array):null,uv:g.attributes.uv?Array.from(g.attributes.uv.array):null,index:g.index?Array.from(g.index.array):null,groups:g.groups};
  const ms=Array.isArray(o.material)?o.material:[o.material];ms.forEach(material);
  rec.geometry=g.uuid;rec.materials=ms.map(m=>m.uuid);rec.worldBounds=[bounds.min.toArray(),bounds.max.toArray()];
 }
 if(o.isLight)rec.light={type:o.type,color:o.color.toArray(),intensity:o.intensity,distance:o.distance,decay:o.decay,target:o.target?.position.toArray(),groundColor:o.groundColor?.toArray()};
 nodes.push(rec);
});
// Verify every historical exported world vertex, ordered by transparency bucket.
const old=JSON.parse(fs.readFileSync(path.join(cache,'historical-scene.json'),'utf8'));
const buckets={opaque:[],transparent:[]};E.scene.traverse(o=>{if(!o.isMesh)return;const g=o.geometry,p=g.attributes.position,m=Array.isArray(o.material)?o.material[0]:o.material;const b=buckets[m.transparent?'transparent':'opaque'];for(let i=0;i<(g.index?g.index.count:p.count);i++){const k=g.index?g.index.getX(i):i;const v=new THREE.Vector3().fromBufferAttribute(p,k).applyMatrix4(o.matrixWorld);b.push(v.x,v.y,v.z);}});
let maxError=0,vertices=0;
for(const key of ['opaque','transparent']){if(buckets[key].length/3!==old[key].length/11)throw Error('Historical vertex count mismatch '+key);for(let i=0;i<buckets[key].length/3;i++){for(let j=0;j<3;j++)maxError=Math.max(maxError,Math.abs(buckets[key][i*3+j]-old[key][i*11+j]));vertices++;}}
if(maxError>1e-9)throw Error('Historical geometry differs '+maxError);
const result={schema:'casa-palma-three-scene-1',source:'apps/legacy-site/dist/app.js',source_sha256:sha,axes:'RIGHT_HANDED_Y_UP',units:'historical_nominal_meters_NOT_CAD_VALIDATED',nodes,geometries:Object.values(geometries),materials:Object.values(materials),textures:Object.values(textures),views:E.views,metadata:{upper:E.upper,fixtureRecords:E.fixtureRecords,storageRecords:E.storageRecords,stair:E.stair,terrace:E.terrace}};
fs.writeFileSync(path.join(out,'scene.json'),JSON.stringify(result));
const report={source_sha256:sha,nodes:nodes.length,meshes:nodes.filter(o=>o.geometry).length,geometries:Object.keys(geometries).length,materials:Object.keys(materials).length,textures:Object.keys(textures).length,vertices_compared_with_historical_export:vertices,max_world_coordinate_error:maxError,source_unchanged:crypto.createHash('sha256').update(fs.readFileSync(path.join(legacy,'dist/app.js'))).digest('hex')===sha};
fs.writeFileSync(path.join(out,'export-verification.json'),JSON.stringify(report,null,2)+'\n');console.log(report);
