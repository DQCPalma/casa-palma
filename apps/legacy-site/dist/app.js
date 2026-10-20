import * as T from './three.module.js';
const $=s=>document.querySelector(s), all=s=>[...document.querySelectorAll(s)];
const scene=new T.Scene();scene.background=new T.Color('#dcded2');scene.fog=new T.Fog('#dcded2',28,75);
const camera=new T.PerspectiveCamera(65,innerWidth/innerHeight,.035,120);camera.rotation.order='YXZ';
let renderer;try{renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});}catch(e){$('#loading').innerHTML='<h1>CASA PALMA</h1><p>O browser não conseguiu iniciar WebGL. Ative a aceleração gráfica ou use outro browser.</p><a href="caderno.pdf">Abrir o caderno PDF</a>';throw e;}
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.18;renderer.outputColorSpace=T.SRGBColorSpace;$('#scene').append(renderer.domElement);
const floors=[new T.Group(),new T.Group()], roofs=new T.Group();scene.add(...floors,roofs);let group=floors[0];const walls=[],obstacles=[];const upper=2.8;
let seed=134;const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};
function texture(type){const c=document.createElement('canvas');c.width=512;c.height=512;const a=c.getContext('2d');a.fillStyle=type==='wood'?'#aa8760':type==='stone'?'#d8c9ae':'#ccc0ac';a.fillRect(0,0,512,512);for(let i=0;i<9000;i++){a.fillStyle=`rgba(${type==='wood'?'80,52,26':'100,91,74'},${rnd()*.08})`;let x=rnd()*512,y=rnd()*512;a.fillRect(x,y,type==='wood'?1:rnd()*3,type==='wood'?rnd()*80:1);}if(type==='wood'){a.strokeStyle='#69451f38';for(let x=0;x<512;x+=128){a.beginPath();a.moveTo(x,0);a.lineTo(x,512);a.stroke();a.beginPath();a.moveTo(x,(x/128%2)*256);a.lineTo(x+128,(x/128%2)*256);a.stroke();}}const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(type==='wood'?2:3,type==='wood'?3:3);t.colorSpace=T.SRGBColorSpace;return t;}
const mat=(color,roughness=.75,extra={})=>new T.MeshStandardMaterial({color,roughness,...extra});
const M={wall:mat('#ece7dc'),ceiling:mat('#f4efe5'),wood:mat('#c5a478',.65,{map:texture('wood')}),stone:mat('#ded1ba',.65,{map:texture('stone')}),linen:mat('#d7c9b4',.95,{map:texture('fabric')}),ivory:mat('#f0e9db',.9),sage:mat('#879178'),dark:mat('#343b36'),chrome:mat('#a7ada8',.2,{metalness:.8}),glass:mat('#c7e1de',.12,{transparent:true,opacity:.2,metalness:.05,side:T.DoubleSide,depthWrite:false}),water:mat('#61aaaf',.12,{transparent:true,opacity:.72,metalness:.2}),leaf:mat('#526c42'),white:mat('#fff7e4')};
function box(x,y,z,w,h,d,m=M.wall,parent=group){let o=new T.Mesh(new T.BoxGeometry(w,h,d),m);o.position.set(x+w/2,y+h/2,z+d/2);o.castShadow=true;o.receiveShadow=true;parent.add(o);return o;}
function round(x,y,z,w,h,d,m=M.linen,r=.05){const s=new T.Shape();s.moveTo(-w/2+r,-d/2);s.lineTo(w/2-r,-d/2);s.quadraticCurveTo(w/2,-d/2,w/2,-d/2+r);s.lineTo(w/2,d/2-r);s.quadraticCurveTo(w/2,d/2,w/2-r,d/2);s.lineTo(-w/2+r,d/2);s.quadraticCurveTo(-w/2,d/2,-w/2,d/2-r);s.lineTo(-w/2,-d/2+r);s.quadraticCurveTo(-w/2,-d/2,-w/2+r,-d/2);const o=new T.Mesh(new T.ExtrudeGeometry(s,{depth:h,bevelEnabled:true,bevelThickness:.015,bevelSize:.018,bevelSegments:2,steps:1,curveSegments:5}),m);o.rotation.x=-Math.PI/2;o.position.set(x+w/2,y,z+d/2);o.castShadow=o.receiveShadow=true;group.add(o);return o;}
function cyl(x,y,z,r,h,m){const o=new T.Mesh(new T.CylinderGeometry(r,r,h,24),m);o.position.set(x,y+h/2,z);o.castShadow=true;o.receiveShadow=true;group.add(o);return o;}
function ball(x,y,z,rx,ry,rz,m){const o=new T.Mesh(new T.SphereGeometry(1,12,10),m);o.position.set(x,y,z);o.scale.set(rx,ry,rz);o.castShadow=true;group.add(o);return o;}
function wall(x,z,w,d,y,h,openings=[],level=0){const axis=w>d?'x':'z',len=axis==='x'?w:d;let last=0;for(const op of [...openings].sort((a,b)=>a[0]-b[0])){const [s,e,b=0,top=2.1]=op;if(s>last)part(last,s,y,h);if(b>0)part(s,e,y,b);if(top<h)part(s,e,y+top,h-top);last=e;}if(last<len)part(last,len,y,h);
function part(a,b,yy,hh){const xx=x+(axis==='x'?a:0),zz=z+(axis==='z'?a:0),ww=axis==='x'?b-a:w,dd=axis==='z'?b-a:d;box(xx,yy,zz,ww,hh,dd,M.wall);if(yy<y+.8&&hh>.5)walls.push({x:xx,z:zz,w:ww,d:dd,level});}}
function windowPanel(x,y,z,w,h,axis='x'){if(axis==='x'){box(x,y,z,w,h,.025,M.glass);for(const yy of [y,y+h-.035])box(x,yy,z-.01,w,.035,.05,M.dark);for(const xx of [x,x+w/2,x+w-.035])box(xx,y,z-.01,.035,h,.05,M.dark);}else{box(x,y,z,.025,h,w,M.glass);for(const yy of [y,y+h-.035])box(x-.01,yy,z,.05,.035,w,M.dark);for(const zz of [z,z+w/2,z+w-.035])box(x-.01,y,zz,.05,h,.035,M.dark);}}
function rail(x,y,z,w,d){box(x,y,z,w,1.02,d,M.glass);box(x,y+1.02,z,w,.035,d,M.chrome);}
function plant(x,y,z,h=.85){cyl(x,y,z,.17,.28,M.stone);cyl(x,y+.25,z,.018,h*.65,M.wood);for(let i=0;i<18;i++){let a=i*2.4,r=.1+rnd()*.22;ball(x+Math.cos(a)*r,y+.35+rnd()*h,z+Math.sin(a)*r,.1,.22,.06,M.leaf);}}
function artwork(x,y,z,w,h,axis='x'){const g=new T.Group();group.add(g);const c=document.createElement('canvas');c.width=256;c.height=320;const a=c.getContext('2d');a.fillStyle='#e7ddcd';a.fillRect(0,0,256,320);for(let i=0;i<9;i++){a.fillStyle=['#b5a389','#7c876f','#d2c0a6','#a5937b'][i%4];a.beginPath();a.ellipse(rnd()*256,rnd()*320,20+rnd()*80,30+rnd()*100,rnd(),0,Math.PI*2);a.fill();}const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;const m=mat('#fff',1,{map:t});const o=box(x,y,z,w,h,.035,M.wood);const front=box(x+.025,y+.025,z+.037,w-.05,h-.05,.005,m);if(axis==='z'){o.rotation.y=front.rotation.y=Math.PI/2;}}
function rug(x,y,z,w,d){round(x,y+.006,z,w,.012,d,M.linen,.06);}
function bed(x,y,z,w=1.6,d=2){round(x,y+.12,z,w,.25,d,M.wood);round(x+.02,y+.37,z+.02,w-.04,.20,d-.04,M.ivory);round(x,y+.55,z+d-.10,w,.62,.09,M.linen);for(let i=0;i<(w>1?2:1);i++){round(x+.08+i*(w/2),y+.59,z+d-.51,w/(w>1?2:1)-.15,.12,.37,M.ivory);}round(x+.04,y+.59,z+.1,w-.08,.04,.63,M.sage);obstacles.push({x,z,w,d,level:0});}
function wardrobe(x,y,z,w,d,h=2.35){box(x,y,z,w,h,d,M.ivory);for(let a=.05;a<w;a+=.6){box(x+a,y+.04,z-.015,.012,h-.08,.02,M.stone);box(x+a+.43,y+1.0,z-.035,.013,.35,.025,M.dark);}obstacles.push({x,z,w,d,level:y>2?1:0});}
function vanity(x,y,z,w=.85){box(x,y+.3,z,w,.45,.48,M.wood);box(x-.02,y+.75,z-.02,w+.04,.04,.52,M.stone);round(x+.12,y+.79,z+.06,w-.24,.07,.31,M.white);box(x+w*.6,y+.85,z+.39,.025,.25,.025,M.chrome);box(x+w*.6,y+1.08,z+.22,.025,.025,.2,M.chrome);box(x,y+1.05,z+.47,w,1,.012,mat('#b8ccc4',.07,{metalness:.9}));}
function wc(x,y,z){round(x,y+.22,z,.38,.22,.58,M.ivory);round(x-.02,y+.44,z-.01,.42,.05,.6,M.white);box(x+.02,y+.46,z+.44,.34,.38,.12,M.ivory);}
function shower(x,y,z,w,d){box(x,y+.012,z,w,.04,d,M.stone);rail(x,y+.05,z,w,.015);box(x+w-.08,y+.08,z,.018,1.85,d,M.glass);box(x+.18,y+1,z+d-.03,.02,1.03,.02,M.chrome);box(x+.18,y+2.02,z+d-.28,.02,.02,.26,M.chrome);box(x+.07,y+2,z+d-.37,.25,.02,.22,M.chrome);}
// Back-wall anchored fittings: normal points from fixture towards its service wall.
const fixtureRecords=[];
function fitting(id,type,bx,y,bz,width,angle){const prev=group,g=new T.Group();prev.add(g);group=g;
 if(type==='wc')wc(-.19,0,-.58);else vanity(-width/2,0,-.48,width);
 group=prev;g.position.set(bx,y,bz);g.rotation.y=angle;g.updateMatrixWorld(true);
 const bounds=new T.Box3().setFromObject(g);obstacles.push({x:bounds.min.x,z:bounds.min.z,w:bounds.max.x-bounds.min.x,d:bounds.max.z-bounds.min.z,level:y>2?1:0});
 fixtureRecords.push({id,type,back:[bx,bz],normal:[Math.sin(angle),Math.cos(angle)],bounds:[bounds.min.x,bounds.min.z,bounds.max.x,bounds.max.z]});
}
function corridorWardrobe(){box(3.62,0,4.08,.77,2.35,1.68,M.ivory);for(let z=4.08;z<5.75;z+=.56){box(4.395,.05,z,.015,2.25,.012,M.stone);box(4.42,1.05,z+.44,.02,.32,.016,M.dark);}obstacles.push({x:3.62,z:4.08,w:.80,d:1.68,level:0});}
function masterWardrobe(){box(3.09,0,6.88,.72,2.35,2.47,M.ivory);for(let z=6.88;z<9.34;z+=.494){box(3.075,.035,z,.012,2.28,.012,M.stone);box(3.045,1.02,z+.40,.025,.32,.012,M.dark);}obstacles.push({x:3.045,z:6.88,w:.765,d:2.47,level:0});}
function lamp(x,y,z){cyl(x,y,z,.12,.025,M.dark);cyl(x,y+.025,z,.012,.32,M.chrome);const shade=cyl(x,y+.26,z,.13,.18,M.ivory);const l=new T.PointLight('#ffe3b3',2,3);l.position.set(x,y+.36,z);group.add(l);warmLights.push(l);}
const warmLights=[];
// PISO 0: source-plan topology; opening dimensions remain provisional.
group=floors[0];box(0,-.2,0,5.5,.2,9.35,M.wood);wall(-.12,0,.12,9.35,0,2.5,[[.45,2.4,.8,2.2],[3.1,5.55,.45,2.2],[6.3,9.15,.45,2.2]],0);wall(0,9.35,5.5,.12,0,2.5,[],0);wall(0,-.12,5.5,.12,0,2.5,[],0);wall(5.5,0,.12,9.35,0,2.5,[[1.8,2.75,0,2.15]],0);
wall(1.92,1.15,.12,1.70,0,2.5,[],0);wall(0,2.85,1.92,.12,0,2.5,[[.15,.95,0,2.1]],0);wall(1.92,2.15,2.47,.12,0,2.5,[],0);wall(4.27,2.15,.12,.82,0,2.5,[],0);wall(4.27,3.94,.12,1.91,0,2.5,[[.14,1.82,0,2.35]],0);wall(4.27,2.97,.12,.97,0,2.5,[[.08,.9,0,2.1]],0);wall(0,5.81,4.52,.12,0,2.5,[],0);wall(3.81,6.97,.12,2.38,0,2.5,[],0);wall(3.93,6.97,1.57,.12,0,2.5,[[.50,1.38,0,2.1]],0);
// Bathroom access from kids room on the original dividing wall, opening.
// Rebuild small bathroom lower boundary with access at its eastern edge.
wall(0,2.7,1.92,.1,0,2.5,[[.15,.95,0,2.1]],0);
for(const [z,w]of [[.45,1.95],[3.1,2.45],[6.3,2.85]])windowPanel(-.02,.65,z,w,1.55,'z');
bed(.85,0,7.30,1.6,2);for(const x of [.43,2.60]){box(x,.1,8.85,.32,.32,.35,M.wood);lamp(x+.16,.43,9.02);}rug(.35,0,7.25,2.8,2.2);masterWardrobe();artwork(1.05,1.35,9.28,1.25,.65);plant(.35,0,6.4,.9);
// Children bed aligned parallel to crib (rotated bed group).
let save=group,childBed=new T.Group();group.add(childBed);group=childBed;bed(0,0,0,.9,2);childBed.rotation.y=-Math.PI/2;childBed.position.set(1.0,0,5.65);group=save;obstacles.pop();obstacles.push({x:1,z:4.75,w:2,d:.9,level:0});
box(.95,.2,3.15,1.4,.15,.7,M.wood);round(.99,.35,3.19,1.32,.09,.62,M.ivory);for(let a=0;a<1.4;a+=.10){box(.95+a,.35,3.15,.025,.55,.025,M.wood);box(.95+a,.35,3.83,.025,.55,.025,M.wood);}for(const zz of [3.15,3.83])box(.95,.88,zz,1.4,.03,.025,M.wood);for(const xx of [.95,2.32]){box(xx,.35,3.15,.03,.55,.7,M.wood);}obstacles.push({x:.95,z:3.15,w:1.4,d:.7,level:0});rug(1.2,0,4.0,1.8,.65);corridorWardrobe();artwork(1.1,1.2,5.79,1.4,.55);round(1.5,.03,4.15,.22,.18,.22,M.sage);round(1.8,.03,4.2,.14,.12,.14,M.stone);
// Sanitary positions traced from the original plans, not from conceptual renders.
box(0,.005,0,1.92,.025,2.7,M.stone);shower(.10,.03,.12,1.68,.85);
fitting('kids-basin','basin',1.88,.03,2.21,.82,Math.PI/2);
fitting('kids-wc','wc',1.88,.03,1.38,.38,Math.PI/2);
box(3.93,.005,7.09,1.57,.025,2.26,M.stone);shower(3.97,.03,8.57,1.49,.70);
fitting('parents-basin','basin',3.95,.03,7.57,.80,-Math.PI/2);
fitting('parents-wc','wc',3.95,.03,8.29,.38,-Math.PI/2);
// Straight ascent from the entrance (right in source plan) towards façade landing.
// 18 equal risers and 4.10 m run are provisional; lower winders in photos need measurement.
const stair={bottom:5.3,top:1.7,z:.12,width:1.0,risers:18};
const corridorClearWidth=5.5-(4.27+.12);
const tread=(stair.bottom-stair.top)/stair.risers;
for(let i=0;i<stair.risers;i++)box(stair.bottom-(i+1)*tread,(i+1)*upper/18-.12,stair.z,tread,.12,stair.width,M.wood);
// Hall side only: continuous sloped glass balustrade, no wall-side guard.
const guardShape=new T.Shape();guardShape.moveTo(stair.top,upper+.05);guardShape.lineTo(stair.bottom,.05);guardShape.lineTo(stair.bottom,1.05);guardShape.lineTo(stair.top,upper+1.05);guardShape.closePath();
const stairGlass=new T.Mesh(new T.ExtrudeGeometry(guardShape,{depth:.018,bevelEnabled:false}),M.glass);stairGlass.position.z=stair.z+stair.width;group.add(stairGlass);
// Revision 1.3: three distinct storage zones. Hall-to-bedroom boundary moves toward hall.
const storageRecords=[];
// Children's own wardrobe: back towards hall, fronts towards bedroom (+z).
box(1.98,0,2.27,2.29,2.35,.60,M.ivory);
for(let x=1.98;x<4.26;x+=.3816){box(x,.04,2.88,.012,2.27,.018,M.stone);box(x+.30,1.03,2.91,.014,.32,.025,M.dark);}
obstacles.push({x:1.98,z:2.27,w:2.29,d:.66,level:0});
storageRecords.push({id:'kids-own',access:'bedroom',bounds:[1.98,2.27,4.27,2.93],status:'provisional dimensions'});
// Made-to-measure stepped cabinets fit below the provisional stair soffit.
for(let i=0;i<6;i++){const x=2.05+i*.30,w=.29;
 const step=Math.ceil((stair.bottom-(x+w))/(stair.bottom-stair.top)*stair.risers);
 const h=Math.max(.4,step*upper/stair.risers-.16);
 box(x,0,.14,w,h,.96,M.ivory);box(x+.025,.04,1.105,w-.05,h-.08,.02,M.ivory);box(x+w-.055,Math.min(.95,h-.35),1.13,.012,.24,.02,M.dark);
 obstacles.push({x,z:.14,w,d:1.01,level:0});storageRecords.push({id:'under-stair-'+i,height:h,soffit:step*upper/stair.risers-.12,bounds:[x,.14,x+w,1.15]});}
// Return of the hall L: fronts face the entrance (+x), without covering the bathroom door.
box(2.05,0,1.15,.60,2.08,.96,M.ivory);
for(let z=1.15;z<2.1;z+=.48){box(2.66,.04,z,.018,2,.012,M.stone);box(2.69,1.03,z+.38,.02,.30,.013,M.dark);}
obstacles.push({x:2.05,z:1.15,w:.66,d:.96,level:0});storageRecords.push({id:'hall-return',access:'hall',bounds:[2.05,1.15,2.71,2.11]});
storageRecords.push({id:'corridor-existing',access:'corridor',bounds:[3.75,4.08,4.55,5.76]});
// Entry shelf, slim mirror, ceiling lamps.
box(5.30,.85,3.2,.15,.06,.8,M.wood);box(5.46,1.1,3.22,.02,1.1,.75,M.chrome);
for(const [x,z]of [[4.7,2.1],[5.3,4.4],[2.3,6.6],[1.7,4.2],[1.8,8.0],[.8,1.5],[5.2,8]]){let l=new T.PointLight('#fff0d2',8,5,2);l.position.set(x,2.24,z);group.add(l);warmLights.push(l);cyl(x,2.43,z,.055,.02,M.dark);}
// Upper floor slabs omit stairwell, with actual open connection.
group=floors[1];box(0,upper-.18,1.2,6.2,.18,8.3,M.wood);box(0,upper-.18,0,1.7,.18,1.2,M.wood);box(4.6,upper-.18,0,1.6,.18,1.2,M.wood);
rail(1.7,upper,1.17,2.9,.025);rail(4.58,upper,.12,.025,1.05);
wall(-.12,0,.12,9.35,upper,2,[[2.2,3.7,1.05,1.65],[4.3,5.8,1.05,1.65],[7.05,9.35,.3,1.95]],1);wall(6.2,0,.12,9.35,upper,2,[[.18,2.8,.35,1.95],[3.35,6.9,0,2]],1);wall(0,9.35,6.2,.12,upper,2,[],1);wall(0,-.12,6.2,.12,upper,2,[],1);
windowPanel(-.025,upper+.3,7.05,2.3,1.65,'z');
for(const z of [2.2,4.3])windowPanel(-.025,upper+1.05,z,1.5,.6,'z');
// Door frame to exterior without fixed glass blocking the passage.
windowPanel(6.18,upper+.35,.18,2.62,1.60,'z');
box(6.15,upper+1.98,3.35,.15,.045,3.55,M.dark);box(6.15,upper,3.33,.15,2,.04,M.dark);box(6.15,upper,6.88,.15,2,.04,M.dark);
windowPanel(6.18,upper,3.35,1.15,1.98,'z');windowPanel(6.18,upper,6.15,.75,1.98,'z');
// Fixed glazing either side of the open sliding passage.
obstacles.push({x:6.12,z:3.35,w:.15,d:1.15,level:1},{x:6.12,z:6.15,w:.15,d:.75,level:1});
wall(4.6,7.05,.12,2.45,upper,2,[],1);wall(4.72,7.05,1.48,.12,upper,2,[[.05,.88,0,1.95]],1);
// Roof, white inclined planes and a central flat technical band, independently toggleable.
function roofPlane(x1,y1,x2,y2){let w=Math.hypot(x2-x1,y2-y1);let o=box(0,0,0,w,.07,9.5,M.ceiling,roofs);o.position.set((x1+x2)/2,(y1+y2)/2,4.75);o.rotation.z=Math.atan2(y2-y1,x2-x1);o.material.side=T.DoubleSide;}
roofPlane(0,upper+2,2.4,upper+2.9);roofPlane(3.8,upper+2.9,6.2,upper+2);box(2.4,upper+2.85,0,1.4,.10,9.5,M.ceiling,roofs);
// Close attic end walls up to the sloped ceiling profile.
const gable=new T.Shape();gable.moveTo(0,upper+2);gable.lineTo(2.4,upper+2.9);gable.lineTo(3.8,upper+2.9);gable.lineTo(6.2,upper+2);gable.closePath();for(const z of [-.12,9.35]){const end=new T.Mesh(new T.ExtrudeGeometry(gable,{depth:.12,bevelEnabled:false}),M.wall);end.position.z=z;group.add(end);}
// Ceiling and floor opening follow the same straight stair footprint.
box(0,2.5,1.2,6.2,.08,8.3,M.ceiling,roofs);box(0,2.5,0,1.7,.08,1.2,M.ceiling,roofs);box(4.6,2.5,0,1.6,.08,1.2,M.ceiling,roofs);
// Piso 1 — arrangement explicitly requested in annotated plan, 19 October.
// TV on stair-side partition; sofa and chaise face it. Furniture dimensions provisional.
rug(1.4,upper,2.2,3.35,2.35);
round(1.6,upper+.12,3.45,2.7,.26,.95,M.wood);round(1.6,upper+.39,3.45,2.7,.18,.9,M.linen);
round(1.6,upper+.56,4.22,2.7,.40,.17,M.linen);
for(const xx of [1.6,4.1])round(xx,upper+.39,3.45,.20,.40,.95,M.linen);
round(1.6,upper+.12,2.45,.9,.26,1.1,M.wood);round(1.6,upper+.39,2.45,.9,.18,1.1,M.linen);
for(let i=0;i<3;i++)round(1.92+i*.67,upper+.59,4.0,.48,.28,.15,i===1?M.sage:M.ivory);
obstacles.push({x:1.6,z:3.45,w:2.7,d:.95,level:1},{x:1.6,z:2.45,w:.9,d:1,level:1});
round(2.95,upper+.29,2.6,.78,.08,.48,M.stone);obstacles.push({x:2.95,z:2.6,w:.78,d:.48,level:1});
box(1.85,upper,1.23,2.3,1.45,.12,M.wall);box(1.85,upper+.12,1.35,2.3,.35,.30,M.wood);box(2.25,upper+.67,1.37,1.45,.82,.04,M.dark);box(2.27,upper+.69,1.415,1.41,.78,.004,mat('#182927',.3));obstacles.push({x:1.85,z:1.23,w:2.3,d:.42,level:1});
function chair(x,z,rot=0){const g=new T.Group();group.add(g);let prev=group;group=g;round(-.21,upper+.43,-.22,.42,.06,.44,M.linen);round(-.21,upper+.49,.17,.42,.38,.065,M.linen);for(const xx of [-.17,.17])for(const zz of [-.17,.17])cyl(xx,upper,zz,.02,.43,M.wood);g.position.set(x,0,z);g.rotation.y=rot;group=prev;}
// Dining between the sofa and kitchen, long axis parallel to sofa.
round(1.75,upper+.73,5.35,1.8,.05,.8,M.wood);for(const x of [1.88,3.42])for(const z of [5.46,6.04])cyl(x,upper,z,.035,.73,M.wood);
for(const x of [2.2,3.1]){chair(x,5.0,Math.PI);chair(x,6.5,0);}chair(1.38,5.75,-Math.PI/2);chair(3.92,5.75,Math.PI/2);obstacles.push({x:1.15,z:5.52,w:.46,d:.46,level:1},{x:3.69,z:5.52,w:.46,d:.46,level:1});
obstacles.push({x:1.75,z:5.35,w:1.8,d:.8,level:1},{x:1.97,z:4.77,w:1.36,d:.46,level:1},{x:1.97,z:6.27,w:1.36,d:.46,level:1});
// Desk on window wall (+x); storage on lateral apartment wall (z=0).
box(5.60,upper+.73,.52,.55,.055,1.35,M.wood);for(const z of [.55,1.79])box(5.62,upper,z,.50,.73,.04,M.wood);
box(6.08,upper+.79,.86,.025,.35,.55,M.dark);box(6.07,upper+.81,.88,.008,.31,.51,mat('#263e39',.4));chair(5.15,1.15,-Math.PI/2);
box(4.66,upper,.08,.85,1.15,.36,M.ivory);for(const x of [4.68,5.10])box(x,upper+.06,.45,.012,1.03,.015,M.stone);
obstacles.push({x:5.60,z:.52,w:.55,d:1.35,level:1},{x:4.66,z:.08,w:.85,d:.38,level:1});
plant(.4,upper,6.5,.9);
// Kitchen, working island and tall cabinetry.
box(.05,upper,8.86,4.4,.88,.6,M.ivory);box(.03,upper+.88,8.83,4.45,.045,.65,M.stone);for(let x=.6;x<4.4;x+=.6)box(x,upper+.08,8.84,.012,.72,.012,M.stone);
box(3.98,upper,7.18,.57,1.9,1.62,M.ivory);for(let z=7.2;z<8.7;z+=.55)box(3.96,upper+.04,z,.02,1.8,.012,M.stone);
box(1.0,upper+.93,8.95,.62,.01,.4,M.dark);box(1.42,upper+.94,9.32,.025,.34,.025,M.chrome);box(1.42,upper+1.25,9.13,.025,.025,.22,M.chrome);
box(1.55,upper,6.99,1.2,.88,.6,M.ivory);box(1.55,upper+.88,6.99,1.20,.045,.62,M.stone);box(1.75,upper+.932,7.08,.78,.01,.4,M.dark);box(2.10,upper+.944,7.13,.035,.008,.29,M.chrome);obstacles.push({x:1.55,z:6.99,w:1.20,d:.62,level:1});obstacles.push({x:.05,z:8.83,w:4.4,d:.65,level:1});obstacles.push({x:3.96,z:7.18,w:.6,d:1.62,level:1});
box(4.72,upper+.003,7.17,1.48,.025,2.33,M.stone);shower(4.77,upper+.03,8.57,1.35,.8);fitting('upper-wc','wc',6.16,upper+.03,8.16,.38,Math.PI/2);fitting('upper-basin','basin',6.16,upper+.03,7.55,.70,Math.PI/2);
// High breakfast counter facing the façade window, with three stools.
box(.18,upper+1.02,7.02,.43,.05,2.35,M.wood);box(.2,upper,7.05,.05,1.02,.05,M.wood);box(.2,upper,9.24,.05,1.02,.05,M.wood);
for(const z of [7.4,8.15,8.9]){round(.85,upper+.72,z-.18,.38,.06,.36,M.linen);for(const x of [.9,1.17])for(const zz of [z-.13,z+.13])cyl(x,upper,zz,.018,.72,M.dark);}
obstacles.push({x:.18,z:7.02,w:.43,d:2.35,level:1},{x:.85,z:7.22,w:.38,d:.36,level:1},{x:.85,z:7.97,w:.38,d:.36,level:1},{x:.85,z:8.72,w:.38,d:.36,level:1});
// Final drawing terrace: 2.80 x (2.50+3.88) plus 2.80 x 3.88 = 28.728 m².
// Attachment origin still follows provisional façade tracing; footprint dimensions are explicit.
const ty=upper+.36,terrace={x:6.2,z:2.97,depth:2.8,width:6.38,extensionDepth:2.8,extensionWidth:3.88,area:28.728};
box(6.2,ty-.2,2.97,2.8,.2,6.38,M.stone);box(9,ty-.2,5.47,2.8,.2,3.88,M.stone);
for(let i=0;i<3;i++)box(6.2+i*.2,upper,4.55,.2,(i+1)*.12,1.65,M.stone);
rail(6.2,ty,2.97,2.8,.035);rail(8.98,ty,2.97,.035,2.5);rail(9,ty,5.47,2.8,.035);rail(11.78,ty,5.47,.035,3.88);rail(6.2,ty,9.33,5.6,.035);
// Continuous masonry L with a filled corner, including cushions.
box(8.42,ty,2.97,.55,.43,2.5,M.stone);box(6.2,ty,2.97,2.22,.43,.55,M.stone);
round(8.44,ty+.43,2.99,.50,.10,2.43,M.ivory);round(6.23,ty+.43,2.99,2.21,.10,.50,M.ivory);
obstacles.push({x:8.42,z:2.97,w:.55,d:2.5,level:1},{x:6.2,z:2.97,w:2.22,d:.55,level:1});
round(7.26,ty+.40,3.9,.70,.06,.55,M.stone);cyl(7.61,ty,4.17,.11,.40,M.dark);obstacles.push({x:7.26,z:3.9,w:.70,d:.55,level:1});
// Raised pool turned to fit the measured extension; dimensions remain a design proposal.
box(9.55,ty,5.85,2.10,.16,3.20,M.stone);box(11.50,ty,5.85,.15,.78,3.20,M.stone);box(9.55,ty,5.85,2.10,.78,.15,M.stone);box(9.55,ty,8.90,2.10,.78,.15,M.stone);
box(9.55,ty+.15,6,.035,.63,2.9,M.glass);box(9.60,ty+.64,6,1.90,.012,2.9,M.water);obstacles.push({x:9.55,z:5.85,w:2.1,d:3.2,level:1});
// Outdoor lounge/dining under a light pergola beside the exterior WC wall.
const outdoor={lounge:[6.35,7.05,.70,1.45],table:[7.55,7.18,.70,1.15],bbq:[6.35,8.72,.60,.55]};
round(6.35,ty+.12,7.05,.70,.25,1.45,M.wood);round(6.35,ty+.38,7.05,.70,.14,1.45,M.linen);round(6.35,ty+.52,7.05,.13,.40,1.45,M.linen);
round(7.55,ty+.73,7.18,.70,.05,1.15,M.wood);for(const z of [7.3,8.2])cyl(7.9,ty,z,.08,.73,M.wood);
// Two dining armchairs opposite the lounge bench, facing the façade.
for(const z of [7.46,8.05]){const g=new T.Group();group.add(g);const prev=group;group=g;chair(8.6,z,Math.PI/2);g.position.y=.36;group=prev;}
for(const [x,z,w,d]of Object.values(outdoor))obstacles.push({x,z,w,d,level:1});
// Coverage stops before the barbecue zone; mounting and clearances await equipment selection.
for(const [x,z]of [[6.35,6.85],[8.83,6.85],[6.35,8.5],[8.83,8.5]]){box(x,ty,z,.06,2.35,.06,M.dark);obstacles.push({x,z,w:.06,d:.06,level:1});}
box(6.35,ty+2.35,6.85,2.54,.06,1.71,M.dark);for(let z=6.9;z<8.5;z+=.12)box(6.39,ty+2.42,z,2.46,.035,.085,M.ivory);
box(6.35,ty+.08,8.72,.60,.77,.55,M.dark);box(6.34,ty+.85,8.70,.64,.045,.59,M.chrome);for(let z=8.75;z<9.23;z+=.055)box(6.38,ty+.90,z,.52,.018,.012,M.dark);
plant(11.4,ty,5.65,.7);
// Interior lighting and architectural details.
for(let z=2;z<9;z+=1.2){cyl(3.1,upper+2.80,z,.045,.025,M.dark);const s=new T.PointLight('#ffe8c5',12,5,2);s.position.set(3.1,upper+2.65,z);group.add(s);warmLights.push(s);}
for(const [x,z] of [[.8,3],[5.2,8],[7.7,5.5],[11,8]]){let l=new T.PointLight('#ffdfad',9,5,2);l.position.set(x,(x>6?ty:upper)+1.7,z);group.add(l);warmLights.push(l);}
const hemi=new T.HemisphereLight('#fff5df','#7d8876',2);scene.add(hemi);const sun=new T.DirectionalLight('#fff1d3',3.2);sun.position.set(-8,14,10);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.camera.left=-18;sun.shadow.camera.right=18;sun.shadow.camera.top=18;sun.shadow.camera.bottom=-18;sun.shadow.normalBias=.04;scene.add(sun);const fill=new T.DirectionalLight('#eaf4ff',1);fill.position.set(14,7,-2);scene.add(fill);
group=floors[0];box(-20,-.33,-20,55,.1,55,mat('#d2d5c8'),scene);
// Casa Palma detailing: skirtings, curtains, books and styling, provisional FF&E.
for(const levelGroup of floors){group=levelGroup;const fl=levelGroup===floors[0]?0:1;for(const w of walls.filter(w=>w.level===fl)){if(w.w>w.d)box(w.x,fl*upper,w.z-.013,w.w,.075,.012,M.ivory);else box(w.x-.013,fl*upper,w.z,.012,.075,w.d,M.ivory);}}
function curtain(x,y,z,length,height){const geo=new T.PlaneGeometry(length,height,48,1);const a=geo.attributes.position;for(let i=0;i<a.count;i++)a.setZ(i,Math.sin(a.getX(i)*Math.PI*16)*.035);geo.computeVertexNormals();const mesh=new T.Mesh(geo,mat('#eee4d4',1,{side:T.DoubleSide}));mesh.rotation.y=Math.PI/2;mesh.position.set(x,y+height/2,z+length/2);group.add(mesh);}
group=floors[0];for(const z of [3.1,5.20,6.3,8.8])curtain(.05,.10,z,.32,2.30);
group=floors[1];curtain(6.09,upper+.03,3.35,.40,1.9);curtain(6.09,upper+.03,6.48,.40,1.9);
for(const [x,z]of [[2.08,1.48],[2.2,5.55],[4.8,.25]]){for(let i=0;i<3;i++)box(x,upper+.80+i*.035,z,.22,.032,.16,i===1?M.sage:M.stone);}
cyl(2.75,upper+.79,5.74,.065,.16,M.stone);cyl(2.75,upper+.95,5.74,.008,.22,M.leaf);
// Abstract surroundings, not a claimed geographic view.
for(let i=0;i<20;i++){let x=-18+rnd()*40,z=13+rnd()*15;box(x,-.2,z,1+rnd()*3,1+rnd()*5,1+rnd()*3,mat('#ccd0c3'),scene);}
const views=[
{id:'hall',name:'Entrada & escada',floor:0,pos:[5.0,1.62,1.65],target:[2.6,2.3,.62],text:'Uma chegada discreta, com madeira e luz suave.'},
{id:'kids',name:'Quarto das crianças',floor:0,pos:[3.15,1.62,3.65],target:[1.6,.7,4.7],text:'Cama, berço e espaço livre para crescer.'},
{id:'parents',name:'Suíte do casal',floor:0,pos:[2.8,1.62,6.55],target:[1.7,.9,8.8],text:'Linho, tons minerais e arrumação serena.'},
{id:'bathkids',name:'I.S. das crianças',floor:0,pos:[.55,1.55,2.25],target:[1,.9,.9],text:'Materiais claros e continuidade com a casa.'},
{id:'bathparents',name:'I.S. do casal',floor:0,pos:[5.0,1.62,7.45],target:[4.15,.9,8.15],text:'Pedra areia, cromados e móvel suspenso.'},
{id:'office',name:'Escritório',floor:1,pos:[5.5,upper+1.62,2.05],target:[5.4,upper+.9,.5],text:'Secretária e arrumação no canto junto às janelas.'},
{id:'living',name:'Sala & refeições',floor:1,pos:[5.55,upper+1.62,5.9],target:[2.9,upper+1,2.9],text:'Madeira, luz e continuidade com o terraço.'},
{id:'kitchen',name:'Cozinha',floor:1,pos:[4.5,upper+1.62,6.45],target:[2.3,upper+.85,8.2],text:'Ilha compacta com extração descendente.'},
{id:'bathupper',name:'I.S. do piso 1',floor:1,pos:[5.1,upper+1.62,7.65],target:[6.0,upper+.9,8.1],text:'A mesma linguagem, sob as águas furtadas.'},
{id:'terrace',name:'Terraço & piscina',floor:1,pos:[8.75,ty+1.62,5.85],target:[7.1,ty+.8,7.8],text:'Um prolongamento exterior em tons areia.'}
];let current=views[0],level=0,mode='walk',night=false,roofOpen=false,yaw=0,pitch=0,keys={},drag=false,lastX=0,lastY=0,orbitAngle=.8,orbitPhi=.95,orbitRadius=18;
function toast(t){$('#toast').textContent=t;$('#toast').classList.add('show');setTimeout(()=>$('#toast').classList.remove('show'),3000);}
function showRooms(){all('[data-floor]').forEach(b=>b.classList.toggle('active',+b.dataset.floor===level));$('#rooms').innerHTML=views.filter(v=>v.floor===level).map(v=>`<button data-view="${v.id}" class="${v===current?'active':''}">${v.name}<span>↗</span></button>`).join('');all('[data-view]').forEach(b=>b.onclick=()=>go(views.find(v=>v.id===b.dataset.view)));$('#floorLabel').textContent='PISO '+level;}
function go(v){current=v;level=v.floor;mode='walk';floors.forEach(f=>f.visible=true);camera.position.set(...v.pos);camera.lookAt(new T.Vector3(...v.target));yaw=camera.rotation.y;pitch=camera.rotation.x;$('#roomTitle').textContent=v.name;$('#roomText').textContent=v.text;$('#walkBtn').classList.add('active');$('#orbitBtn').classList.remove('active');roofs.visible=!roofOpen;showRooms();}
function orbit(){const target=new T.Vector3(level?5:3.1,level?3:0,5);camera.position.set(target.x+Math.sin(orbitAngle)*orbitRadius*Math.cos(orbitPhi),target.y+Math.sin(orbitPhi)*orbitRadius,target.z+Math.cos(orbitAngle)*orbitRadius*Math.cos(orbitPhi));camera.lookAt(target);}
function changeMode(m){mode=m;if(m==='orbit'){document.exitPointerLock?.();roofs.visible=false;floors[1].visible=level===1;floors[0].visible=level===0;orbit();}else{go(current);try{const r=renderer.domElement.requestPointerLock?.();r?.catch?.(()=>toast('Arraste na imagem para olhar.'));}catch{toast('Arraste na imagem para olhar.');}}$('#walkBtn').classList.toggle('active',m==='walk');$('#orbitBtn').classList.toggle('active',m==='orbit');}
$('#walkBtn').onclick=()=>changeMode('walk');$('#orbitBtn').onclick=()=>changeMode('orbit');$('#roofBtn').onclick=()=>{roofOpen=!roofOpen;roofs.visible=mode==='walk'&&!roofOpen;$('#roofBtn').textContent=roofOpen?'Fechar teto':'Abrir teto';};$('#lightBtn').onclick=()=>{night=!night;hemi.intensity=night?.26:2;sun.intensity=night?.08:3.2;fill.intensity=night?.12:1;scene.background.set(night?'#253332':'#dcded2');scene.fog.color.copy(scene.background);renderer.toneMappingExposure=night?1.1:1.18;warmLights.forEach(l=>{l.intensity*=night?1.4:1/1.4;});$('#lightBtn').textContent=night?'Luz de dia':'Luz de noite';};
$('#resetBtn').onclick=()=>go(current);all('[data-floor]').forEach(b=>b.onclick=()=>go(views.find(v=>v.floor===+b.dataset.floor)));$('#infoBtn').onclick=()=>{document.exitPointerLock?.();$('#info').showModal();};$('#galleryBtn').onclick=()=>{document.exitPointerLock?.();$('#gallery').showModal();};all('[data-close]').forEach(b=>b.onclick=()=>b.closest('dialog').close());
$('#shotBtn').onclick=()=>{renderer.render(scene,camera);const a=document.createElement('a');a.download=`casa-palma-${current.id}.png`;a.href=renderer.domElement.toDataURL('image/png');a.click();toast('Vista guardada no seu dispositivo.');};
addEventListener('keydown',e=>{if(['INPUT','TEXTAREA'].includes(e.target.tagName)||$('dialog[open]'))return;if(['ArrowUp','ArrowDown','ArrowLeft','ArrowRight',' '].includes(e.key))e.preventDefault();keys[e.key.toLowerCase()]=true;});addEventListener('keyup',e=>keys[e.key.toLowerCase()]=false);addEventListener('blur',()=>keys={});
renderer.domElement.addEventListener('pointerdown',e=>{drag=true;lastX=e.clientX;lastY=e.clientY;renderer.domElement.setPointerCapture(e.pointerId);});renderer.domElement.addEventListener('pointerup',()=>drag=false);renderer.domElement.addEventListener('pointercancel',()=>drag=false);
addEventListener('pointermove',e=>{const locked=document.pointerLockElement===renderer.domElement;if(!drag&&!locked)return;let dx=locked?e.movementX:e.clientX-lastX,dy=locked?e.movementY:e.clientY-lastY;lastX=e.clientX;lastY=e.clientY;if(mode==='walk'){yaw-=dx*.003;pitch=Math.max(-1.25,Math.min(1.25,pitch-dy*.0025));camera.rotation.set(pitch,yaw,0,'YXZ');}else{orbitAngle-=dx*.006;orbitPhi=Math.max(.22,Math.min(1.50,orbitPhi+dy*.004));orbit();}});
renderer.domElement.addEventListener('wheel',e=>{if(mode==='orbit'){orbitRadius=Math.max(6,Math.min(28,orbitRadius+e.deltaY*.015));orbit();}},{passive:true});
all('[data-move]').forEach(b=>{const map={forward:'w',back:'s',left:'a',right:'d'};b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);keys[map[b.dataset.move]]=true;};b.onpointerup=b.onpointercancel=()=>keys[map[b.dataset.move]]=false;});
function stairH(x,z){if(x>=stair.top&&x<=stair.bottom&&z>=stair.z&&z<=stair.z+stair.width)return upper*(stair.bottom-x)/(stair.bottom-stair.top);return null;}
function groundAt(x,z){const s=stairH(x,z);if(s!==null)return s;if(level===0)return 0;if(x>=6.2&&z>=4.55&&z<=6.2&&x<6.8)return upper+Math.min(.36,(x-6.2)*.6);return x>=6.2?ty:upper;}
function inside(x,z){if(x>.18&&x<(level===0?5.32:6.02)&&z>.18&&z<9.30)return true;if(level===1&&((x>=6.2&&x<8.82&&z>3.15&&z<9.17)||(x>=8.82&&x<11.62&&z>5.65&&z<9.17)))return true;if(level===1&&x>=6.02&&x<=6.4&&z>4.72&&z<6.03)return true;return false;}
function canMove(x,z){if(!inside(x,z))return false;const s=stairH(x,z);if(s!==null)return Math.abs(s-(camera.position.y-1.62))<.38;const r=.16;for(const o of [...walls,...obstacles]){if(o.level!==level)continue;if(x>o.x-r&&x<o.x+o.w+r&&z>o.z-r&&z<o.z+o.d+r)return false;}return true;}
let last=performance.now();const ctx=$('#map').getContext('2d');function map(){ctx.clearRect(0,0,230,210);ctx.fillStyle='#e1d9c8';ctx.fillRect(12,12,6.2*16,9.5*18);if(level){ctx.fillRect(111,65,2.8*16,6.38*18);ctx.fillRect(156,110,2.8*16,3.88*18);ctx.fillStyle='#79a9a8';ctx.fillRect(165,117,34,58);}else{ctx.strokeStyle='#b5ac98';for(const z of [2.85,5.85]){ctx.beginPath();ctx.moveTo(12,12+z*18);ctx.lineTo(84,12+z*18);ctx.stroke();}}ctx.fillStyle='#304f3d';ctx.beginPath();ctx.arc(12+camera.position.x*16,12+camera.position.z*18,4,0,7);ctx.fill();ctx.strokeStyle='#304f3d';ctx.beginPath();ctx.moveTo(12+camera.position.x*16,12+camera.position.z*18);ctx.lineTo(12+(camera.position.x-Math.sin(yaw)*.65)*16,12+(camera.position.z-Math.cos(yaw)*.65)*18);ctx.stroke();}
function frame(now){requestAnimationFrame(frame);const dt=Math.min((now-last)/1000,.04);last=now;if(mode==='walk'&&!$('dialog[open]')){let f=(keys.w||keys.arrowup?1:0)-(keys.s||keys.arrowdown?1:0),s=(keys.d||keys.arrowright?1:0)-(keys.a||keys.arrowleft?1:0);const l=Math.hypot(f,s)||1,v=dt*1.65;let dx=(-Math.sin(yaw)*f+Math.cos(yaw)*s)/l*v,dz=(-Math.cos(yaw)*f-Math.sin(yaw)*s)/l*v;if(canMove(camera.position.x+dx,camera.position.z))camera.position.x+=dx;if(canMove(camera.position.x,camera.position.z+dz))camera.position.z+=dz;const sh=stairH(camera.position.x,camera.position.z);if(sh!==null){let next=sh>upper-.24?1:sh<.2?0:level;if(next!==level){level=next;showRooms();}}const target=groundAt(camera.position.x,camera.position.z)+1.62;camera.position.y+=(target-camera.position.y)*Math.min(1,dt*12);}
map();renderer.render(scene,camera);}
addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);});go(current);$('#loading').style.display='none';requestAnimationFrame(frame);
fetch('gallery.json').then(r=>r.json()).then(items=>{$('#galleryGrid').innerHTML=items.map(i=>`<figure><a href="${i.src}" target="_blank" rel="noopener"><img loading="lazy" src="${i.src}" alt="${i.title} — estudo conceptual"></a><figcaption>${i.title}<small style=\"display:block;margin-top:.5rem\">Estudo v1.0 — não usar como referência de implantação.</small></figcaption></figure>`).join('');}).catch(()=>{$('#galleryGrid').textContent='O caderno visual encontra-se no PDF.';});
// Public diagnostic summary for project maintenance, no personal data or credentials.
window.casaPalma={version:'1.6',views:views.map(({id,floor,pos})=>({id,floor,pos})),geometryStatus:'provisional',rooms:views.length,go:id=>go(views.find(v=>v.id===id)||current)};
