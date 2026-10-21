"""Local v05 review gallery, measured CAD overlay and compatibility report."""
import json,html,hashlib
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon,box
R=Path(__file__).resolve().parents[1];O=R/'model/interiors-v05';P=json.loads((R/'model/architecture-v04/parameters.json').read_text());reg=P['registration']['P1'];C=json.loads((R/'model/production/revision-02/components.json').read_text())['components'];A=json.loads((O/'geometry-audit.json').read_text());B=json.loads((O/'build-report.json').read_text());t=next(c for c in C if c['kind']=='terrace');poly=Polygon([(x+reg[0],y+reg[1]) for x,y in t['outline']]);pool=box(*B['pool']['outer_bounds']);groups={}
for row in A['evaluated_objects']:
 a=row['assembly']
 if row['hidden_render'] or not any(k in a for k in ['terrace','pergola','lounge','barbecue','pool']):continue
 groups.setdefault(a,[]).append(row)
fits=[]
for a,rows in groups.items():
 lo=[min(x['bounds'][0][i] for x in rows) for i in [0,1]];hi=[max(x['bounds'][1][i] for x in rows) for i in [0,1]];shape=box(*lo,*hi);fits.append({'assembly':a,'bounds':lo+hi,'outside_envelope_area_m2':shape.difference(poly).area,'within_envelope_tolerance_1mm':poly.buffer(.001).covers(shape),'pool_overlap_area_m2':shape.intersection(pool).area if a!='P1_pool_v05' else 0})
report={'cad_envelope_area_m2':poly.area,'reference_area_m2':28.73,'difference_m2':poly.area-28.73,'pool_inside_envelope':poly.covers(pool),'pool_boundary_clearance_m':poly.boundary.distance(pool),'pool_shell_thickness_m':.1,'shell_thickness_status':'geometric_placeholder_not_structural_sizing','pool_water_depth_actual_m':next(x for x in A['evaluated_objects'] if x['name']=='V05_POOL_water')['bounds'][1][2]-next(x for x in A['evaluated_objects'] if x['name']=='V05_POOL_water')['bounds'][0][2],'assemblies':fits,'method':'Conservative evaluated XY bounding rectangles by assembly; guards excluded as boundary elements. This is NOT circulation or load validation.','all_exterior_validated':False}
(O/'pool-compatibility.json').write_text(json.dumps(report,indent=2)+'\n',newline='\n')
fig,ax=plt.subplots(figsize=(10,8));xx,yy=poly.exterior.xy;ax.fill(xx,yy,color='#eee2ce');ax.plot(xx,yy,color='#564b3c',label=f'Terraco CAD {poly.area:.2f} m2');xx,yy=pool.exterior.xy;ax.fill(xx,yy,color='#63aaa5',alpha=.7,label='Piscina exterior 3.20 x 2.20 m')
for row in fits:
 if row['assembly']=='P1_pool_v05':continue
 x,y,X,Y=row['bounds'];ax.add_patch(plt.Rectangle((x,y),X-x,Y-y,fill=False,edgecolor='#a45c31'));ax.text((x+X)/2,(y+Y)/2,row['assembly'].replace('P1_',''),fontsize=7,ha='center')
ax.set_aspect('equal');ax.set_xlabel('X global / m');ax.set_ylabel('Y global / m');ax.legend(loc='lower right');ax.set_title('Compatibilidade em planta — envelopes conservadores; circulacao por validar');fig.tight_layout();fig.savefig(O/'pool-cad-fit.png',dpi=160);plt.close(fig)
w=next(w for w in P['windows'] if w['id']=='P1_V08');fig,axes=plt.subplots(1,2,figsize=(14,5));ax=axes[0]
for c in C:
 if c['floor']=='P1' and c['kind'] in ['wall','facade_post']:
  pts=c['outline'];ax.plot([v[0] for v in pts],[v[1] for v in pts],color='#aaa',lw=1)
for yy,color,label in [(w['y'],'#bd5656','v04 revogada'),(w['source_symbol_y'],'#258778','CAD / v05')]:ax.plot([w['x0'],w['x1']],[yy,yy],color=color,lw=4,label=label)
ax.set_xlim(w['x0']-.5,w['x1']+.5);ax.set_ylim(-4,-2);ax.set_aspect('equal');ax.legend();ax.set_title('P1_V08 | coordenadas CAD locais | largura 3.78 m');ax.set_xlabel('X / m');ax.set_ylabel('Y / m')
ax=axes[1];roof=P['roof'];ym=(roof['y0']+roof['y1'])/2;rz=lambda y:3-abs(y-ym)/((roof['y1']-roof['y0'])/2);ys=[-3.583542653,-2.72853689,-1.9];ax.plot(ys,[rz(y) for y in ys],color='#555',label='Intradorso cobertura de estudo');ax.plot([-3.8,-3.5835,-3.5835,-3.3235,-3.3235,-3.0635,-3.0635,-2.8035,-2.8035,-1.9],[.36,.36,.36,.36,.24,.24,.12,.12,0,0],color='#9c7550',label='Degraus: espelhos provisorios');ax.plot([w['source_symbol_y']]*2,[0,2],color='#258778',lw=3,label='Vidro recuado');ax.annotate('1.64 m sobre patamar\nCONFLITO NAO RESOLVIDO',(-3.58,1.2),(-3.5,.65),arrowprops={'arrowstyle':'->'},fontsize=9,color='#ad3737');ax.set_ylim(-.1,2.6);ax.set_xlabel('Y CAD local / m');ax.set_ylabel('Altura acima da sala / m');ax.legend(fontsize=8);ax.set_title('Corte parametricamente consistente; nao levantamento');fig.tight_layout();fig.savefig(O/'glazing-cad-comparison.png',dpi=160);plt.close(fig)
rows=json.loads((O/'finish-matrix.json').read_text());e=html.escape
style='body{margin:0;background:#f3efe7;color:#282b28;font:16px/1.5 system-ui}main{max-width:1280px;margin:auto;padding:32px}h1{font-size:40px}h2{margin-top:48px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}img{width:100%;display:block}figure{margin:0;background:white;padding:12px}figcaption{font-size:14px;margin-top:8px}.note{padding:18px;background:#e3d7ba;border-left:5px solid #8a602c}table{border-collapse:collapse;font-size:12px;width:100%}td,th{padding:8px;text-align:left;border-bottom:1px solid #ccc}button,input{padding:10px}a{color:#226558}@media(max-width:800px){.grid{grid-template-columns:1fr}}'
page='<!doctype html><html lang="pt"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Casa Palma | Master v05</title><style>'+style+'</style><main><p>CASA PALMA · PRODUCAO LOCAL · 21 OUT 2026</p><h1>Materiais, vidro recuado e piscina</h1><p class="note">Pilotos Cycles 1600 × 900. Iteracao de producao em desenvolvimento, nao entrega fotorealista final. Altura sobre patamar 1.64 m: acesso nao validado. Acabamentos exatos, WCs, equipamentos, cargas e guardas continuam pendentes.</p><p><a href="../blender/Casa_Palma_Master_v05.blend">Master editavel</a> · <a href="Casa_Palma_Materials_v05.blend">Biblioteca A/B/C</a> · <a href="finish-matrix.csv">Matriz CSV</a> · <a href="../../docs/INTERIORS_V05.md">Relatorio</a></p>'
for label,n in [('Sala / cozinha','living'),('Cozinha','kitchen')]:
 page+=f'<h2>{label}: v04 / v05</h2><div class="grid"><figure><img src="../architecture-v04/v04-{n}.png"><figcaption>v04 — estado anterior</figcaption></figure><figure><img src="v05-{n}.png"><figcaption>v05 — geometria real; materiais de estudo baseados no mapa. Luz de preenchimento de estúdio.</figcaption></figure></div>'
page+='<h2>Terraco e piscina</h2><figure><img src="v05-terrace.png"><figcaption>3 × 2 m interiores, aproximadamente 0.72 m agua. Deck riga; porcelanico apenas no conjunto mineral. Paisagem neutra. Detalhes e estrutura nao certificados.</figcaption></figure><div class="grid"><figure><img src="pool-cad-fit.png"></figure><figure><img src="../../assets/pool/reference/projecto%20piscina.png"><figcaption>Referencia visual aprovada; nao desenho de execucao nem render do modelo.</figcaption></figure></div><h2>Envidracado: comparacao CAD e corte</h2><img src="glazing-cad-comparison.png"><p>Fotos de obra conferidas: sala e cozinha c vista terraço.jpeg e sala3 com vista terraço.jpeg. Mostram cobertura inclinada e tres degraus; nao permitem medir alturas nem certificar pormenores.</p><h2>Matriz de acabamentos: 82 entradas</h2><input id="q" placeholder="Filtrar divisao ou material" aria-label="Filtrar matriz"><table><thead><tr><th>Divisao</th><th>Aplicacao</th><th>Material</th><th>Fonte</th><th>Estado / limite</th></tr></thead><tbody>'
for r in rows:page+='<tr>'+''.join('<td>'+e(str(v))+'</td>' for v in [r['room'],r['application'],r['material'],('PDF p. '+str(r['pdf_page'])) if r['pdf_page'] else 'Pedido v05',r['status']+'; '+r['note']])+'</tr>'
page+='</tbody></table><script>document.getElementById("q").oninput=e=>document.querySelectorAll("tbody tr").forEach(r=>r.hidden=!r.textContent.toLowerCase().includes(e.target.value.toLowerCase()))</script></main></html>'
(O/'index.html').write_text(page,encoding='utf-8',newline='\n')
# Check prior deliverables byte-for-byte.
checks=[]
for f in sorted((R/'data/audit').glob('*manifest.json')):
 if 'v05' in f.name:continue
 d=json.loads(f.read_text(encoding='utf-8-sig'));count=0
 for entry in d.get('files',[]):
  if 'sha256' not in entry:continue
  p=R/entry['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==entry['sha256'],str(p);count+=1
 checks.append({'manifest':f.name,'entries_checked':count})
(O/'preservation-checks.json').write_text(json.dumps(checks,indent=2)+'\n',newline='\n')
print(json.dumps({'pool':report,'preserved':checks},indent=2))
