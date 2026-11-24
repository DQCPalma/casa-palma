from pathlib import Path
import json,csv,runpy
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib import colors
from reportlab.platypus import Table,TableStyle,Paragraph
from reportlab.lib.styles import ParagraphStyle
R=Path(__file__).resolve().parents[1];O=R/'model/terrace-plan';P=R/'output/pdf';P.mkdir(parents=True,exist_ok=True)
D=json.loads((O/'inventory.json').read_text());A={o['name']:o for o in D['objects']};ctx=runpy.run_path(str(R/'scripts/export_terrace_plan_dxf.py'));G=ctx['G'];doc=ctx['doc'];ms=ctx['ms'];dim=ctx['dim'];txt=ctx['text'];poly=ctx['poly'];drawpoly=ctx['drawpoly']
planters=[('C1','Lateral piscina / lado chaise','V12_POOL_integrated_block_left','V12_POOL_soil_left'),('C2','Lateral piscina / lado lounge','V12_POOL_integrated_block_right','V12_POOL_soil_right'),('C3','Traseiro piscina / parede alta','V12_POOL_integrated_block_rear','V12_POOL_soil_rear'),('C4','Continuidade piscina - barbecue','V22_continuous_block','V22_planter_soil'),('C5','Atrás do braço longo do banco L','V23_east_block','V23_east_soil'),('C6','Atrás do retorno do banco L','V23_return_block','V23_return_soil'),('C7','Ligação banco L - piscina','V23_pool_link_block','V23_pool_link_soil')]
def size(n):o=A[n];return [o['hi'][i]-o['lo'][i] for i in range(3)]
def f(v):return f'{v:.3f}'.replace('.',',')
W,H=landscape(A3);c=canvas.Canvas(str(P/'Casa_Palma_Terraco_Caderno_Cotado.pdf'),pagesize=(W,H));page=0
style=ParagraphStyle('cell',fontName='Helvetica',fontSize=9,leading=12)
def head(title,sub='Dimensões do modelo Blender v34 | metros | 24 novembro 2026'):
 global page;page+=1;c.setFillColor(colors.HexColor('#263d36'));c.rect(0,H-91,W,91,fill=1,stroke=0);c.setFillColor(colors.white);c.setFont('Helvetica',24);c.drawString(40,H-43,title);c.setFont('Helvetica',10);c.drawString(40,H-68,sub);c.setFillColor(colors.black)
def foot():
 c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#666666'));c.drawString(40,24,'CASA PALMA | Levantamento do modelo, não projeto de execução. Confirmar em obra e compatibilizar.');c.drawRightString(W-40,24,str(page));c.showPage()
def lines(text,x,y,width=110):
 import textwrap
 c.setFillColor(colors.black);c.setFont('Helvetica',10)
 for p in text.split('\n'):
  for line in textwrap.wrap(p,width):c.drawString(x,y,line);y-=15
 return y

def table(rows,x,y,widths):
 rows=[[Paragraph(str(v),style) for v in row] for row in rows];t=Table(rows,colWidths=widths,repeatRows=1);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e1e8e0')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#cccccc')),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]));w,h=t.wrap(0,0);t.drawOn(c,x,y-h);return y-h

def diagram(names,box,ids=None):
 x,y,w,h=box;obs=[A[n] for n in names];lo=[min(o['lo'][i] for o in obs) for i in range(2)];hi=[max(o['hi'][i] for o in obs) for i in range(2)];scale=min(w/(hi[0]-lo[0]+.3),h/(hi[1]-lo[1]+.3));ox=x+(w-(hi[0]-lo[0])*scale)/2;oy=y+(h-(hi[1]-lo[1])*scale)/2
 for o in sorted(obs,key=lambda o:o['hi'][2]):
  p=poly(o)
  for g in (p.geoms if p.geom_type=='MultiPolygon' else [p]):
   if g.geom_type!='Polygon':continue
   path=c.beginPath();pts=list(g.exterior.coords);path.moveTo(ox+(pts[0][0]-lo[0])*scale,oy+(pts[0][1]-lo[1])*scale)
   for a,b in pts[1:]:path.lineTo(ox+(a-lo[0])*scale,oy+(b-lo[1])*scale)
   path.close();c.setFillColor(colors.HexColor(ctx['fills'][ctx['layer'](o['name'])]));c.setStrokeColor(colors.HexColor('#777777'));c.setLineWidth(.35);c.drawPath(path,fill=1,stroke=1)
 if ids:
  for n,label in ids.items():
   o=A[n];px=ox+((o['lo'][0]+o['hi'][0])/2-lo[0])*scale;py=oy+((o['lo'][1]+o['hi'][1])/2-lo[1])*scale;c.setFillColor(colors.white);c.rect(px-10,py-5,20,15,fill=1,stroke=0);c.setFillColor(colors.black);c.setFont('Helvetica-Bold',9);c.drawCentredString(px,py,label)

head('Terraço | Caderno de medidas para arquitetura e interiores')
c.drawImage(str(O/'planta_terraco.png'),40,60,width=560,height=H-170,preserveAspectRatio=True,anchor='c')
lines('Âmbito: perímetro, piscina, patamares, canteiros, banco em L, mesa, bancada, grelhador, lavatório, frigorífico, prateleiras, almofadas, guardas e acesso.\nAs páginas seguintes explicitam dimensões exteriores, aberturas de plantação, alturas, níveis e distâncias livres. O DXF contém cotas editáveis e fichas por conjunto.\nReferencial: X/Y do Blender; nível 0,000 = piso do terraço (Blender Z=3,160 m). Medidas arredondadas ao milímetro apenas para rastreio, sem afirmar precisão de obra.\nTrês pontos a resolver antes de execução:\n1. Água útil modelada 2,240 x 1,840 m versus pedido anterior 2,40 x 2,00 m.\n2. Bloco da piscina avança 0,200 m além da laje representada.\n3. Profundidade de substrato, drenagem, impermeabilização e estrutura dos canteiros não estão definidas.',620,H-130,65)
foot()
head('01 | Canteiros contínuos - dimensões exteriores e plantação')
names=[n for n,o in A.items() if not o['detail'] and any(k in n for k in ['block','soil','envelope','bench_body','counter_top'])];diagram(names,(40,95,480,600),{n:code for code,_,n,_ in planters})
rows=[['ID / posição','Exterior X x Y','Abertura de terra X x Y','Topo terra / bordo']]
for i,(code,label,n,soil) in enumerate(planters):
 a,b=size(n),size(soil);z=A[soil]['hi'][2]-3.16;rows.append([code+' - '+label,f(a[0])+' x '+f(a[1]),f(b[0])+' x '+f(b[1]),f(z)+' / 0,870'])
 # Extra native DXF soil aperture dimensions to the right of existing sheets.
 o=A[soil];x,y=46,(i*-4);drawpoly(poly(o),'CANTEIROS',soil,(x-o['lo'][0],y-o['lo'][1]));txt(code+' ABERTURA DE PLANTACAO',x,y+3.1,.13);dim((x,y),(x+b[0],y),(x,y-.3));dim((x,y),(x,y+b[1]),(x-.3,y),90)
y=table(rows,550,H-115,[170,120,145,110]);lines('Aberturas medidas na superfície de terra representada. Os 2 cm de espessura da malha de terra NÃO são profundidade de plantação. Bordos laterais tipicamente 25 mm. C4 usa abertura 186 mm; restantes laterais cerca de 190 mm.\nAltura do bloco maciço: 0,800 / 0,818 / 0,820 m conforme segmento; bordo a 0,870 m. Profundidade útil, fundo, pendentes e drenagem: por definir pela equipa projetista.',550,y-25,82);foot()
head('02 | Piscina, patamares e zona traseira com almofadas')
names=[n for n,o in A.items() if not o['detail'] and ('POOL' in n or n.startswith('V26_') or n.startswith('V25_'))];diagram(names,(40,100,510,590))
rows=[['Elemento','Dimensão em planta','Altura / nível'],['Bloco com canteiros','3,880 x 2,800','Topo +0,870'],['Água útil','2,240 x 1,840','Superfície +0,820'],['Patamar lateral elevado','1,000 x 2,150','Topo +0,870'],['Degrau / banco frontal','1,000 x 0,450','Assento +0,450'],['Patamar traseiro completo','3,400 x 0,600','Topo +0,870'],['Faixa traseira além do patamar lateral','2,400 x 0,600','Inclui área das 3 almofadas'],['Cada almofada (3 unidades)','0,720 x 0,360','Espessura 0,110'],['Envelope das 3 almofadas','2,240 x 0,360','Topo +0,983'],['Entre almofadas','0,040','Duas juntas'],['Folga frontal / traseira das almofadas','0,220 / 0,020','Dentro do patamar de 0,600'],['Canteiro traseiro exterior','3,400 x 0,200','Terra +0,820'],['Parede traseira','3,880 x 0,100','Altura 2,500'],['Vidro piscina','2,240 x 0,032','Altura 0,590 / base +0,280']]
y=table(rows,580,H-115,[220,170,160]);lines('Patamar: área total 2,040 m². Faixa nominal para almofadas: 1,440 m². Estas áreas não descontam a lanterna nem representam área livre de circulação.',580,y-22,80);foot()
head('03 | Banco em L, assentos, mesa e espaços livres')
names=[n for n,o in A.items() if not o['detail'] and n.startswith('V21_') and any(k in n for k in ['bench','scatter','coffee','table_bowl','candle'])];diagram(names,(40,110,510,540))
rows=[['Elemento','Dimensão','Observação'],['Envelope banco L','2,150 x 2,210','Medida total dos dois braços'],['Braço longo','2,210 x 0,680','Profundidade exterior 0,680'],['Retorno / frente total','2,150 x 0,680','Troço adicional 1,470; canto 0,680'],['Base do banco','+0,110 a +0,370','Vão inferior 0,110'],['Assento almofadado','+0,480','Almofadas com 0,110 de espessura'],['Costas rígidas','Topo +0,850','Acima do assento 0,370'],['3 almofadas braço longo','0,500 x 0,480','Cada unidade'],['3 almofadas retorno','0,640 x 0,520','Cada unidade'],['Mesa centro','0,750 x 0,650','Altura 0,360'],['Mesa - frente braço longo','0,170','Distância horizontal mínima'],['Mesa - frente retorno','0,350','Distância horizontal mínima'],['Bancada - frente bloco piscina','2,154','Faixa longitudinal; não percurso certificado'],['Bancada - início banco / retorno','1,500','Faixa transversal, sem mesa'],['Patamar lateral - chaise','0,080 por lado','Apoio nominal 0,840 num patamar 1,000']]
y=table(rows,580,H-115,[220,155,175]);lines('Distâncias entre envelopes do modelo, não validação ergonómica. Verificar mesa a apenas 17 cm do banco e acessibilidade/manutenção dos equipamentos.',580,y-25,80);foot()
head('04 | Bancada do grelhador e equipamentos')
names=[n for n,o in A.items() if not o['detail'] and n.startswith(('V21_','V22_')) and any(k in n for k in ['counter','sink','grill','fridge','tap','shelf','back']) and o['lo'][0]<4.2 and o['lo'][1]>-3.4];diagram(names,(40,150,510,470))
rows=[['Elemento','Dimensão X x Y','Altura / nível'],['Tampo completo','2,340 x 0,640','Topo +0,905 / esp. 0,045'],['Corpo bancada','2,300 x 0,590','Base +0,090 / topo +0,860'],['Rodapé','2,240 x 0,500','Altura 0,090'],['Lavalouça exterior','0,410 x 0,390','Profundidade geométrica 0,235'],['Cuba interior aprox.','0,380 x 0,360','Confirmar equipamento real'],['Grelhador com puxador','0,800 x 0,648','Topo +1,265'],['Base grelhador','0,800 x 0,570','Base +0,905'],['Frigorífico - frente','0,770 x 0,720 (L x H)','Profundidade técnica não definida'],['Prateleira superior','2,260 x 0,220','Topo +1,480 / esp. 0,060'],['Revestimento traseiro','2,330 x 0,015','Altura 0,495'],['Prateleira lateral / velas','2,040 x 0,160','Topo +0,510 / esp. 0,040']]
y=table(rows,580,H-115,[220,175,155]);lines('Os modelos de barbecue, lavalouça e frigorífico são representações visuais. Medidas de encastre, ventilação, ligações e folgas térmicas dependem das fichas dos equipamentos escolhidos. Não usar a frente do frigorífico como profundidade do aparelho.',580,y-25,80);foot()
head('05 | Níveis, limites, acessos e questões para compatibilização')
rows=[['Item','Medida no modelo','Estado'],['Laje em L / envelope máximo','6,377 x 5,595 m','Não corresponde a retângulo de área total'],['Faixa lateral lounge','2,497 m','CAD nominal 2,50 m'],['Zona piscina','3,880 x 2,800 m','Bloco modelado; laje traseira insuficiente'],['Acesso sala / terraço','3 degraus de 0,260 m','Espelhos 0,120 m; desnível total 0,360 m'],['Largura escada de acesso','3,780 m','Dimensão do modelo'],['Guarda existente','Topo +1,100 m','Hipótese visual, não certificada'],['Topo piscina / bordos','+0,870 m','Não confundir com profundidade da água'],['Profundidade visual da água','0,719 m','Volume modelado; hidráulica não definida'],['Água requerida vs modelada','2,40 x 2,00 / 2,24 x 1,84 m','Resolver limites exterior/interior da cuba'],['Extensão traseira bloco vs laje','0,200 m','Corrigir laje ou implantação após validação'],['Canteiros','Profundidade de substrato desconhecida','Definir fundo, impermeabilização, drenagem e cargas']]
y=table(rows,40,H-120,[290,300,500]);lines('O modelo é fonte das medidas deste caderno, não fonte de aprovação técnica. As cotas CAD e a medição em obra prevalecem. Não foram efetuadas alterações ao terraço nesta extração. Todas as peças e microdetalhes estão no inventário CSV, com coordenadas mundiais e envelopes X/Y/Z. Folhas individuais não constituem especificação botânica ou de plantação.',40,y-30,150);foot()
# Full schedule, two pages
rows=list(csv.reader((O/'mapa_pecas.csv').open(encoding='utf-8-sig'),delimiter=';'))[1:]
for start in [0,19]:
 head('06 | Mapa completo dos conjuntos' if start==0 else '07 | Mapa completo dos conjuntos - continuação')
 out=[['ID','Peça','X','Y','H envelope','Base relativa','Topo relativo']]
 for row in rows[start:start+19]:
  if row[0] in [f'T{i:02}' for i in range(9,16)]:row[1]=planters[int(row[0][1:])-9][1]
  if row[0] in ['T34','T35','T36','T37','T38']:
   n=row[7];o=A[n];cx=(o['lo'][0]+o['hi'][0])/2;cy=(o['lo'][1]+o['hi'][1])/2;prefix=n.split('_')[0]+'_';parts=[v for k,v in A.items() if k.startswith(prefix) and any(t in k for t in ['lantern','glass','candle','wick','flame']) and abs((v['lo'][0]+v['hi'][0])/2-cx)<.13 and abs((v['lo'][1]+v['hi'][1])/2-cy)<.13];z0=min(v['lo'][2] for v in parts);z1=max(v['hi'][2] for v in parts);row[1]='Lanterna completa';row[4]=f(z1-z0);row[5]=f(z0-3.16);row[6]=f(z1-3.16)
  out.append(row[:7])
 table(out,40,H-120,[50,370,100,100,130,140,140]);lines('T34-T38: alturas completas agregadas, incluindo pega. O CSV original conserva a implantação da moldura inferior; este caderno complementa-a com a altura total. X/Y são eixos do desenho, não necessariamente comprimento/profundidade comerciais. Móveis inclinados usam o envelope global.',40,85,150);foot()
c.save();doc.saveas(O/'Casa_Palma_Terraco_Arquiteta.dxf');assert not doc.audit().errors
# Publish package with all existing provenance.
import zipfile
with zipfile.ZipFile(O/'Casa_Palma_Terraco_Arquiteta.zip','w',zipfile.ZIP_DEFLATED) as z:
 z.write(P/'Casa_Palma_Terraco_Caderno_Cotado.pdf','Casa_Palma_Terraco_Caderno_Cotado.pdf')
 for n in ['Casa_Palma_Terraco_Arquiteta.dxf','mapa_pecas.csv','inventario_completo.csv','LEIA_ME.md','verification.json']:z.write(O/n,n)
p=O/'index.html';s=p.read_text(encoding='utf-8');s=s.replace('<h1>','<p><a href="../../output/pdf/Casa_Palma_Terraco_Caderno_Cotado.pdf">CADERNO PDF PARA ARQUITETA</a> · <a href="Casa_Palma_Terraco_Arquiteta.zip">PACOTE COMPLETO ZIP</a> · <a href="Casa_Palma_Terraco_Arquiteta.dxf">DXF ampliado</a></p><h1>',1);p.write_text(s,encoding='utf-8');print('PDF',page,'pages; DXF',len(ms.query('DIMENSION')),'dimensions')
