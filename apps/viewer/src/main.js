import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import './style.css';
// NEW independent viewer starter. The original v1.5 published source is not available.
document.querySelector('#app').innerHTML=`
 <aside><header>CASA <strong>PALMA</strong></header><p class="eyebrow">ARCHITECTURAL STUDIO</p>
 <h1>Digital Twin</h1><p class="description">Base autónoma para geometria validada. Sem paredes, vãos ou piscina fictícios.</p>
 <div id="status" class="status">A carregar geometria...</div>
 <p class="eyebrow">VISUALIZAÇÃO</p>
 <nav><button data-floor="all" class="active">Todos</button><button data-floor="p0">Piso 0</button><button data-floor="p1">Piso 1</button></nav>
 <label><input id="grid" type="checkbox" checked> Grelha técnica</label><label><input id="night" type="checkbox"> Luz noturna</label>
 <footer><a href="https://casa-palma.diogocpalma.chatgpt.site" target="_blank" rel="noopener noreferrer">Visita publicada anteriormente ↗</a><small>A v1.5 antiga não é reproduzida neste scaffold.</small></footer>
 </aside><main><div id="scene"></div><span class="warning">MODELO DE TRABALHO · NÃO É PROJETO DE EXECUÇÃO</span></main>`;
const holder=document.querySelector('#scene'),scene=new THREE.Scene();scene.background=new THREE.Color('#e8eae4');
const camera=new THREE.PerspectiveCamera(50,1,.05,1000);camera.position.set(8,7,10);
const renderer=new THREE.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));holder.append(renderer.domElement);
const orbit=new OrbitControls(camera,renderer.domElement);orbit.enableDamping=true;orbit.target.set(0,0,0);
const ambient=new THREE.HemisphereLight(0xffffff,0x8b8b80,2.4);scene.add(ambient);
const light=new THREE.DirectionalLight(0xffffff,2);light.position.set(8,14,5);scene.add(light);
const grid=new THREE.GridHelper(30,30,0x98aba0,0xced6cc);scene.add(grid);
const axes=new THREE.AxesHelper(2);scene.add(axes);
const chunks=[];let selection='all';
function updateVisibility(){for(const v of chunks)v.mesh.visible=selection==='all'||v.floor===selection;}
const color={wall:0xe9e3d8,wood:0xb48c61,stone:0xcfc3b6,glass:0x99c4c7,metal:0x565a55};
function addBox(item){
 if(!Array.isArray(item.position)||item.position.length!==3||item.position.some(x=>!Number.isFinite(x))||!Array.isArray(item.size)||item.size.length!==3||item.size.some(x=>!Number.isFinite(x)||x<=0))return;
 const glass=item.material==='glass',mat=new THREE.MeshStandardMaterial({color:color[item.material]??0xb5beb3,roughness:glass?.12:.85,transparent:glass,opacity:glass?.4:1});
 const mesh=new THREE.Mesh(new THREE.BoxGeometry(...item.size),mat);mesh.position.set(...item.position);scene.add(mesh);chunks.push({mesh,floor:item.floor??'all'});
}
fetch('/model/geometry.json').then(r=>{if(!r.ok)throw Error('Sem geometria');return r.json()}).then(data=>{
 (data.objects??[]).forEach(addBox);updateVisibility();document.querySelector('#status').textContent=chunks.length?`${chunks.length} elementos importados; conferir CAD`:'Geometria CAD por importar — grelha de referência, sem paredes';
}).catch(e=>document.querySelector('#status').textContent=e.message);
document.querySelectorAll('[data-floor]').forEach(btn=>btn.addEventListener('click',()=>{
 selection=btn.dataset.floor;document.querySelectorAll('[data-floor]').forEach(b=>b.classList.toggle('active',b===btn));updateVisibility();
}));
document.querySelector('#grid').addEventListener('change',e=>{grid.visible=e.target.checked;axes.visible=e.target.checked});
document.querySelector('#night').addEventListener('change',e=>{const night=e.target.checked;scene.background.set(night?'#141d1d':'#e8eae4');ambient.intensity=night?.6:2.4;light.intensity=night?.2:2;});
function resize(){const w=holder.clientWidth,h=holder.clientHeight;if(w&&h){camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false)}}
new ResizeObserver(resize).observe(holder);resize();renderer.setAnimationLoop(()=>{orbit.update();renderer.render(scene,camera)});
