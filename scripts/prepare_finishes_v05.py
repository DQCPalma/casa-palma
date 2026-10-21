"""Finish source matrix; PDF pages refer to 1-based physical pages (7 spreads)."""
import json,csv
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'model/interiors-v05';rows=[]
def add(room,application,material,page,shader=None,brand=None,status='tipo_indicativo_aplicabilidade_e_referencia_exata_por_confirmar',note=''):
 rows.append(dict(room=room,application=application,material=material,pdf_page=page,printed_page=page*2-1 if page else None,source='assets/design/developer-specs/MOOD BOARD_Pharma Village_JLL.pdf' if page else 'Pedido Master v05 e assets/pool/reference/projecto piscina.png',brand_type=brand,exact_model=None,color_finish='Conforme descricao; tonalidade de shader provisoria',status=status,shader=shader,model_application='see shader assignment; unmodelled where shader is null',note=note))
for room in ['Sala/jantar','Quarto principal','Quarto criancas','Hall/corredor']:
 add(room,'Pavimento','Madeira de riga estratificada',2,'V05_A_Riga_estratificada',note='Regua 1.8 x 0.16 m e orientacao sao estudo, nao cota contratual')
 add(room,'Paredes','Estuque pintado',2,'V05_A_Estuque_pintado')
 add(room,'Teto','Gesso cartonado',2,'V05_A_Gesso_cartonado')
 add(room,'Rodape','MDF hidrofugo lacado',2,'V05_A_MDF_hidrofugo_lacado',note='Geometria integral dos rodapes ainda em falta')
for room in ['Quarto principal','Quarto criancas']:
 add(room,'Roupeiro frentes','MDF lacado, portas de abrir ate teto falso',2,'V05_A_MDF_hidrofugo_lacado',note='Aplicacao integral pendente; geometria herdada provisoria')
 add(room,'Roupeiro interior','MDF melaminico pinho mate',2,None)
 add(room,'Roupeiro iluminacao','LED com sensor de abertura',2,None)
 add(room,'Mosquiteira','Eletrica, rede fibra vidro',1,None)
for room in ['Sala/jantar','Quarto principal','Quarto criancas']:
 add(room,'Caixilharia','Aluminio anodizado antracite',1,'V05_A_Aluminio_antracite')
 add(room,'Vidro','Duplo temperado, baixa emissividade, argon',1,'V05_A_Vidro_duplo',note='Shader optico nao certifica composicao/coating')
 add(room,'Sombreamento exterior','Estores eletricos laminas orientaveis',1,None,note='Cassete herdada nao equivale a sistema completo')
add('Cozinha','Pavimento','Riga estratificada E/OU pedra sinterizada',3,'V05_A_Riga_estratificada','Neolith',note='Mapa lista ambas; alocacao nao resolvida. Riga continua placeholder no modelo')
for application in ['Bancada','Revestimento entre bancada e armarios']:
 add('Cozinha',application,'Pedra sinterizada',3,'V05_A_Pedra_sinterizada_tipo_Neolith','Neolith')
add('Cozinha','Frentes e ilhargas','MDF hidrofugo lacado e apontamentos folheados',3,'V05_A_MDF_hidrofugo_lacado')
add('Cozinha','Interior armarios','Melamina',3,None)
add('Cozinha','Lava-loica','Metal preto mate, embutido',3,'V05_C_Black_equipment',note='Cuba reconstruida; dimensoes de estudo, sem fabricante atribuido')
add('Cozinha','Misturadora','Duche extraivel',3,'V05_A_Aluminio_antracite',note='Forma representativa; acabamento final por confirmar')
for appliance in ['Forno','Micro-ondas','Frigorifico/congelador','Maquina lavar loica','Maquina lavar/secar roupa']:
 add('Cozinha',appliance,'Encastrar',3,None,note='Forno/micro representados como propostas; demais equipamentos sem detalhe individual validado')
add('Cozinha','Ilha 1.20 x .60 m','Placa e extracao descendente',0,None,status='intencao_cliente_confirmada_execucao_pendente')
for room in ['IS principal','IS criancas','IS piso 1']:
 add(room,'Pavimento','Pedra sinterizada; lavabos genericos preveem Riga',4,None,'Neolith',note='Classificacao desta IS e limites do revestimento por compatibilizar; pagina 5 distingue lavabos')
 add(room,'Paredes/duche','Pedra sinterizada e pintura antifungos; duche revestido ate teto',4,None,'Neolith')
 add(room,'Teto','Gesso cartonado hidrofugo',4,None)
 add(room,'Bancada','Pedra sinterizada',4,'V05_A_Pedra_sinterizada_tipo_Neolith','Neolith',note='Aplicacao individual nao concluida')
 for application,material,brand in [('Sanita','Suspensa','Sanindusa'),('Autoclismo','Encastrado','Geberit'),('Base duche','Base de duche','Duravit'),('Misturadoras','Cromadas','Jacob Delafon'),('Armario','Suspenso, MDF hidrofugo lacado ou folheado conforme categoria',None),('Toalheiro','Aquecido',None)]:add(room,application,material,4,None,brand,note='Tipo e nao modelo confirmado; validar implantacao CAD antes do detalhe')
add('Terraco','Pavimento','Deck riga, estrutura oculta',2,'V05_A_Riga_deck')
add('Terraco','Guarda','Vidro laminado / chapa microperfurada no mapa geral',2,None,note='Aplicabilidade e seguranca especificas pendentes')
add('Piscina','Interior/bordas','Gres porcelanico limestone bege/areia',0,'V05_B_Porcelanico_limestone_areia',status='direcao_visual_cliente_aprovada_produto_e_execucao_pendentes')
add('Piscina','Profundidade agua','0.70 a 0.75 m; estudo 0.72 m',0,'V05_B_Agua',status='objetivo_cliente_dimensoes_tecnicas_por_validar',note='Nao aplicar genericamente 1.20-1.50m nem mosaico de vidro PDF pagina7')
add('Terraco','Banco construido','Porcelanico limestone e almofadas',0,'V05_B_Porcelanico_limestone_areia',status='direcao_visual_aprovada_detalhe_provisorio')
add('Sala/terraco','Estofos','Linho/tecido exterior areia',0,'V05_C_Linho_areia',status='proposta_decorativa')
(O/'finish-matrix.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
with (O/'finish-matrix.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows)
print(len(rows),'source/application entries')
