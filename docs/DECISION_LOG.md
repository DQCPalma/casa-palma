# Decision Log

## 21-10-2026 — correções arquitetónicas v04

| Tema | Decisão / evidência | Estado |
|---|---|---|
| Cumeeira | Paralela às fachadas laterais; linhas CAD orientadas em X e fotografias confirmam interpretação | Geometria reconstruída, não rotação do objeto antigo |
| Referencial vertical | Cliente respondeu «2,00 m acima do piso da sala» | Referencial confirmado; alturas aproximadas continuam hipóteses |
| Vão sala–terraço | Manter largura CAD 3,78m e levar ao limite exterior `9FB35C1E`, −0,855m em Y | Correção solicitada; conflito com símbolo recuado explicitamente registado |
| Níveis do acesso | Não aumentar cobertura nem baixar terraço para esconder incompatibilidade | Com +0,36m hipotéticos e 2m de cobertura: 1,55m úteis; NÃO acesso validado |
| Caixilharias | Diferenciar horizontais, peitoril baixo e correr; perfis antracite, vidro de 6mm, remates e blackouts indicativos | Tipologias/alturas finais e fabricante pendentes |
| Paredes | 14 recortes booleanos reversíveis, prolongamento vertical P1 até à cobertura | Pegadas de 32 componentes conservadas, erro de área zero |
| Inspeção | Imagens comparativas, corte 2/3/2 e corte de conflito; testes geométricos executados | Correções verificadas, validação arquitetónica global incompleta |


## 21-10-2026 — integração v03 efetivamente executada

| Tema | Ação / fundamento | Estado |
|---|---|---|
| Arquitetura | Copiar 32 componentes CAD sem alterar vértices/modificadores; recuperar 446 malhas web em conjuntos rastreáveis | Verificado por script independente |
| Implantação | Rotação/translação por piso e por conjunto; sem escala global | Provisória; não valida circulação |
| Roupeiro suíte / banco L | Ajustes dimensionais individuais registados; roupeiro para pegada CAD e banco com profundidade −8% | Estudos reversíveis, não aprovação de fabrico |
| Quarto infantil | Reposicionar cama que saía do envelope web; conservar roupeiro conflitante só na revisão | Compatibilização cama/berço/roupeiro pendente |
| Vãos / terraço | Perfis nos 13 símbolos CAD, altura hipotética 2m; terraço +0,36m do estudo web | Alturas, soleiras e guarda por confirmar |
| Escada / cobertura | Preservar escada reta web e hipótese de cobertura CAD em cenas separadas | Patamares, vazio da laje e fechos superiores não resolvidos |
| Piloto | Cena independente, cinco materiais procedurais, 33 malhas refinadas, dois renders Cycles 1280×900 | Executado; não representa visualização premium final |
| Interferências | Nove pares candidatos por caixas envolventes, incluindo contactos possivelmente intencionais | Triagem; não certificação de colisões sólidas |


## 21-10-2026 — mudança de estratégia solicitada

| Tema | Decisão | Estado |
|---|---|---|
| Migração v1.6 | Recuperar primeiro a cena real Three.js com objetos e materiais individuais; só integrar após verificar | Importação executada e verificada, 647 malhas |
| Fontes | Manter código histórico, CAD, master e v02 intactos | Novos scripts separados, cópias de produção |
| Híbrido | CAD determina arquitetura; web fornece referências e objetos provisórios; não ajustar escala global para ocultar diferenças | Regra de integração |
| Visualização | Preparar piloto Cycles de sala/cozinha após integração funcional | Resolução de teste; não declarar 4K final |

| Data | Tema | Decisão / pedido | Estado |
| --- | --- | --- | --- |
| 17-10-2026 | Método | Reconstruir arquitetura antes de mobilar; plantas técnicas são fonte de verdade; distinguir confirmado, em estudo e a confirmar. | **Regra confirmada** |
| 17–18-10-2026 | Conceito | Moodboard **Casa Palma — natural sereno** aprovado: branco marfim, madeira quente, areia/taupe, apontamentos sálvia, metais discretos. | **Direção estética aprovada** |
| 17–18-10-2026 | Cozinha | Ilha **1,20 × 0,60 m**, placa, eletricidade, extração descendente com conduta ao exterior. | **Intenção/medida de trabalho confirmada; execução pendente** |
| 17–18-10-2026 | Exterior | Terraço principal em **L, ~30 m²**; piscina alvo **~3 × 2 × 0,70–0,75 m**; grés porcelânico imitação limestone bege/areia. | **Objetivo de projeto; validar estrutura e implantação** |
| 17–18-10-2026 | Alturas | Piso 0 ~2,50 m; piso 1 laterais ~2,00 m / centro ~3,00 m; faixa metálica central com teto falso e focos/cabos. | **Hipóteses autorizadas; medição pendente** |
| 18–19-10-2026 | Escadas | Traçado **em linha reta** desde o hall de entrada, não em U. | **Pedido do cliente; conferir CAD** |
| 18–19-10-2026 | Circulação piso 0 | Roupeiros do hall **em L** e arrumação sob escadas. | **Pedido do cliente; conferir folgas** |
| 18–19-10-2026 | Quartos piso 0 | WCs conforme planta; quarto das crianças com roupeiro; porta alinhada com roupeiro do corredor. | **Pedido do cliente; conferir CAD** |
| 19-10-2026 | Corredor piso 0 | **1,11 m de largura livre** — corrigir qualquer representação que pareça maior. | **Cota indicada pelo cliente; verificar na planta final** |
| 19-10-2026 | Suite principal | Espaço adjacente à I.S. é **roupeiro embutido com portas voltadas para o quarto**, não espaço vazio. | **Correção do cliente; verificar CAD** |
| 19-10-2026 | Guarda da escada | **Vidro apenas do lado aberto para o hall**. Do lado da parede não adicionar guarda de vidro. | **Pedido do cliente; detalhamento por confirmar** |
| 19-10-2026 | Visualização | Solicita renders de todas as divisões, modelo 3D global decorado, vídeo de apresentação e experiência 3D navegável. | **Objetivo ainda não verificado como entrega final** |

| 20-10-2026 | Base técnica CAD para Blender | Usar o DWG arquivado e o novo diagnóstico DXF como base de análise; validar unidades e geometria por piso **antes** de reconstruir o 3D. | **Análise integrada; DXF integral e 3D ainda pendentes** |

**Ao atualizar:** acrescentar nova linha; não eliminar a decisão anterior; identificar fundamento, estado e impacto no modelo.

## 20-10-2026 — reconstrução por faces, revisão 02

| Tema | Fundamento / ação | Estado |
|---|---|---|
| Paredes | Substituir dependência exclusiva de contornos fechados por pares de faces e seis encontros L/T revistos | Executado; proveniência por handles e pegadas candidatas; interpretação CAD não certificada |
| Vãos | Recuperar três INSERTs de janelas, preservar lacunas de portas e 13 símbolos emparelhados | Representação em planta; alturas e tipologias ainda pendentes |
| Precisão | Grelha de 0,01 mm na cópia derivada elimina microarestas que corrompiam sólidos | Verificado; nenhum original alterado |
| Integração vertical | Utilizador autoriza geometria provisória reversível; experimentar alinhamento por parede direita e face posterior dos WCs | Hipótese explícita; não estabelece continuidade da escada |
| Cobertura/lajes/terraço | Criar envelopes separados, com parâmetros e estados de hipótese | Não validados para execução, área ou estrutura |
| Interiores | Representar apenas dois roupeiros, folhas de porta e envelopes sanitários identificáveis no CAD | Intenções posteriores, hall em L e arrumação sob escada ainda por compatibilizar |
| Entrega | Nova v02, comparações e métricas de comprimento de linhas, testes geométricos e sólidos | Progresso verificado; não anunciar duplex final nem renders 4K |

## 20-10-2026 — recuperação local e diagnóstico

| Tema | Decisão / fundamento | Estado e impacto |
|---|---|---|
| Fonte web histórica | Recuperado Sites commit `72c4d6d` (v1.6) e histórico completo; preservar em `apps/legacy-site` e bundle | Recuperado; `apps/viewer` permanece scaffold independente |
| Blender local | Copiar master guardado sem alterar original nem sessão aberta | Preservação verificada por SHA-256 |
| Importação DXF | 98.297 objetos de dados no master; blocos extensos, coordenadas extremas e conflito de unidades | Criada referência 2D em 11 layers, sem extrusão ou aprovação dimensional |
| Cotas | Preservar unidades de desenho; não converter automaticamente mm→m | Validação por cota/endpoints e piso pendente |
| Programa recuperado | Reintegrar intenções v1.2–1.5: escritório, chaise, jantar seis lugares, bancada alta, lounge e banco L | Intenção documentada; medidas/layout técnicos por compatibilizar |
| Vãos e exterior | Pedido histórico de janelas da sala ao chão e três degraus exteriores | Verificar por vão e em corte; não substituir observações de obra |
| Entregas históricas | 10 JPGs 3840×2160, PDF 12 páginas, vídeo 40 s / 960×540 / 12 fps | Estudos recuperados, não apresentação premium final |
| Privacidade | GitHub privado; Sites histórico reporta público | Divergência registada; nenhuma publicação ou alteração de audiência nesta sessão |


## 20-10-2026 — primeira produção via Blender MCP

| Tema | Fundamento / ação | Estado |
|---|---|---|
| Escala CAD | 35 distâncias projetadas conferidas; DIMLFAC=1; cota 1.110010708 coerente com nominal 1.11 m | Adotar 1 unidade=1m na cópia de modelação; não certifica obra |
| Pisos | Rotação −22.8276632962846° e separação sem cruzamento de trajetórias; identificação por quartos/hall e sala/cozinha | P0=370, P1=251 trajetórias; deslocamentos só de apresentação |
| Contornos de paredes | Dez contornos fechados de `_PAREDES`; 54 ramos abertos conservados para revisão | Reconstrução parcial, sem fechar lacunas automaticamente |
| Alturas de estudo | Modificadores reversíveis P0=2.50m e P1=2.00m, provenientes de F05/F06 | Continuam hipóteses; não confirmam cobertura, altura entre pisos ou execução |
| Originais | Nova produção e cenas adicionais; pontos das 11 curvas originais verificados | Originais preservados; master e referência não sobrescritos |

## 21-10-2026 — Master v05 / retificação e acabamentos

| Tema | Decisão e evidência | Estado |
|---|---|---|
| P1_V08 | Pedido v05 revoga alinhamento exterior da v04; repor CAD Y −2.7285368927, largura 3.78 m | Executado; altura nominal 1.91 m; acesso completo não validado |
| Altura | Manter datum confirmado: 2.00 m acima da sala; não elevar cobertura para esconder conflito | Patamar +0.36 m provisório deixa 1.64 m |
| Fontes | Arquitetura/alterações formalmente aprovadas → mapa aplicável → piscina específica → layouts → moodboard → propostas | Hierarquia v05; marca tipo não equivale a modelo aprovado |
| Riga | Interior estratificado e deck exterior conforme mapa p.2 | Aplicado; tom/réguas hipóteses; zonas cozinha/WCs por delimitar |
| Piscina | Pedido específico 3 × 2 × .70–.75 m e porcelânico limestone prevalece sobre piscina genérica PDF p.7 | Estudo 3 × 2 × ~.72 m; estrutura/impermeabilização pendentes |
| Banco L | Teste deteta ~15 mm fora do envelope; deslocar provisoriamente X −.02 / Y +.03 m | Cabimento corrigido; circulação por validar |
| Área | Envelope CAD 27.412315 m² difere da referência 28.73 m² | Registar divergência; não redimensionar terraço |
| Visualização | Pilotos reais Cycles; luz de estúdio distinta de iluminação instalada | 1600 × 900, sem anúncio de final 4K |

## 21-10-2026 — produção visual v06

| Tema | Decisão / evidência | Estado |
|---|---|---|
| Abrangência | Pedido de duas vistas por espaço, mais seis 4K prioritárias | 24 previews e seis estudos 4K; aprovação final pendente |
| Mobiliário | Refinar peças autorais sem alterar CAD | Propostas decorativas, não produtos contratados |
| Infantil | Corrigir colisão cama/berço herdada; cama X −.55m, berço .70 × 1.36m | Proposta reversível; folga nominal .59m; não certificação |
| WCs | Bacias sobre referências CAD; pedra sinterizada/cromados/lacado | Produtos e extensão dos acabamentos por validar |
| Piscina | Manter 3 × 2 × ~.72m; aproximar linguagem da referência sem ampliar terraço | Comparação explícita; plataforma/vegetação não copiadas integralmente |
| Arquivo | JPGs 4K e fontes no Git; PNGs sem perda locais com hashes | Evitar duplicação pesada no histórico; reprodução por script |

## 24–25-10-2026 — correções v08 e confirmação de janelas

| Tema | Decisão / execução | Estado |
|---|---|---|
| Cobertura | Cliente exige 2m acima da sala nas duas laterais; corrigido referencial para faces interiores | Medido no modelo; cumeeira 3m permanece hipótese |
| Fachada | Alinhar caixilharias, pilares e fechos num plano contínuo | Correção solicitada, originais preservados |
| Janelas | Cliente confirmou: igualar altura/peitoril, manter larguras CAD | Aplicado: altura1,60m, peitoril0,35m, topo1,95m |
| Piscina | Nova frente transparente, banco submerso e lounge adaptado à referência; água3×2×~0,72m | Proposta visual; sem dimensionamento estrutural |
| Implantação exterior | Deslocamento piscina+0,70m em Y para faixa traseira; banco no retorno do L | Cabimento testado no envelope provisório; circulação e estrutura pendentes |
| v07 | Preservar master/26previews e completar galeria; melhorias e correções seguem na v08 | Não declarar projeto integral finalizado |
| Produção | Previews1080p e estudos4K Cycles/OptiX, originaisPNG locais | Zero finais aprovados; qualidade inferior aos benchmarks |

## 25-10-2026 — v09: piscina e janelas revistas pelo cliente

- Zonas transversais: 0,24 + 2,40 + 1,00 + 0,24 = 3,88m. A faixa lateral inclui os 0,60m originais mais 0,40m novos, à direita na vista frontal.
- Profundidade: 0,20m plantas + 0,40m faixa posterior + 2,00m piscina = 2,60m.
- Estas são zonas nominais. A condição exterior3×2m / água2,4×2m / faixa0,6m não comporta paredes de espessura positiva. Modelo usa paredes provisórias de8cm dentro das zonas: água livre2,24×1,84m. Não declarar2,4×2m líquidos validados; requer desenho de fabrico.
- Alturas dos bancos, espessuras, vidro, fixações e drenagem são propostas visuais reversíveis, sem dimensionamento estrutural. A faixa posterior de40cm não é uma espreguiçadeira de profundidade integral.
- Cinco janelas opostas ao terraço: topo1,95m mantido; altura0,60m; peitoril1,35m; largurasCAD mantidas. Substitui a altura1,60m da v08.
- Masterv08 preservado; novo Masterv09 e cena isolada de revisão. Fotografia real arquivada com SHA256. Previews Cycles efetivamente executadas; não são renders finais aprovados.

## 25-10-2026 — v10: banco único, espreguiçadeira e vegetação

- Cliente pede um só degrau/banco à direita e patamar restante à altura do topo da cuba. Modelado banco a45cm do pavimento, profundidade45cm (hipóteses de ergonomia), patamar contínuo a87cm do pavimento. Sem validação de acesso/segurança.
- Retiradas almofadas soltas; espreguiçadeira lateral modelada com estrutura, ripas, pernas, articulações e colchão. Modelo autoral, sem assets de terceiros.
- Vegetação lateral mais densa, alvo20cm acima da cuba. Parede traseira2,50m acima do pavimento do terraço e vegetação alta de ocultação, conforme pedido; espessura da parede, espécies, raízes e rega por validar.
- Segunda espreguiçadeira pendente: faixa posterior40cm versus largura de mobiliário70cm. Solicitada decisão entre balanço30cm sujeito a engenharia ou aumento da plataforma para70cm com redução da piscina. Não executada sem escolha.
- Masterv09 preservado. Dimensões nominais/livres da piscina e janelas permanecem como na v09. Previews são estudos, não aprovação final.

## 25-10-2026 — v11: almofadas posteriores, faixa40cm mantida

Cliente cancela a espreguiçadeira posterior e escolhe puffs/almofadas sem aumentar a faixa de40cm. Aplicadas três almofadas de assento autorais72×36×11cm, com costura e enchimento, cabimento verificado nas malhas. Mantidos banco único, espreguiçadeira lateral, piscina, janelas e vegetação. Resolvida a decisão de implantação pendente na v10; validação construtiva geral permanece pendente. Masterv10 preservado; Masterv11 e três previews Cycles1080p executados.

## 25-10-2026 — v12: canteiros integrados no topo do bloco

Cliente pede bloco contínuo encostado aos três limites, com canteiros laterais/traseiro apenas no topo. Executados volumes exteriores nas faixas24cm laterais e20cm traseira, até ao perímetro3,88×2,60m. Superfície da terra a3,98m, bordo a4,03m: desnível visível5cm verificado. Vegetação lateral remapeada para nascer neste nível e subir cerca20cm acima do bordo; vegetação traseira alta mantida junto à parede2,50m. Preservados piscina, almofadas na faixa40cm, banco único, espreguiçadeira lateral e janelas. Não inferidas alturas das paredes laterais: o bloco chega aos planos-limite do terraço. Volumes são envelope visual, não solução maciça estrutural; raiz, substrato, drenagem, impermeabilização e cargas pendentes. Masterv11 preservado; três previews Cycles1080p executados na v12.

## 25-10-2026 — v13: duplex integrado e janela da cozinha alinhada ao balcão

Confirmada presença dos338objetos da piscina v12 na cena principal CP_MASTER_V13_DUPLEX, através da coleção partilhada do Piso1. Produzidas vistas Cycles do terraço integrado, duplex global e cozinha. Não se trata apenas da cena isolada de inspeção. Janela P1_V06 junto ao balcão de madeira: base ajustada ao tampo existente, z3,87m/1,07m acima do piso; topo mantido1,95m; altura resultante0,88m. LarguraCAD mantida. Restantes janelas mantêm60cm: não foram abrangidas por este alinhamento específico à cozinha. Altura do balcão medida no modelo, não validada por levantamento. Masterv12 preservado; novo Masterv13. Integração visual confirmada, sem declarar validação estrutural ou arquitetónica final.

## 25-10-2026 — v14: cinco janelas com altura e peitoril da cozinha

Pedido aplicado à fachada oposta ao terraço: P1_V06/V12/V13/V07/V10 com altura0,88m, peitoril1,07m e topo1,95m sobre o piso. LargurasCAD preservadas conforme decisão anterior expressa. Verificados os vértices das cinco caixilharias, não apenas parâmetros. Piscina e restantes elementos do duplex mantidos. Masterv13 preservado, novo Masterv14; previews Cycles de fachada e cozinha executados. Cotas relativas ao modelo, sem validação de obra.

## 26-10-2026 — v15: mobiliário das referências e janela das escadas

- Janela junto à escada identificada comoP1_V10 pelo alinhamento ao eixo da escada x10,35m; base ao piso doP1, topo1,95m e larguraCAD mantidos. Restantes quatro janelas preservadas.
- Criados e integrados16conjuntos: secretária; sofá; mesa de centro; tapete com fibras geométricas; cadeirão de madeira; dois aparadores iguais; ilha; cama/cabeceira têxtil; duas mesas de cabeceira; cama Montessori; berço; três conjuntos móvel/espelhoWC.
- Mesas Kuben e aparadores Unda interpretados a partir das fotografias, sem afirmar réplicas dimensionais. Dois aparadores sob janelas centrais, com dimensões iguais verificadas. Berço fechado no modelo, sem copiar a frente aberta da fotografia; modelo visual, não produto certificado.
- Ilha mantém implantação compacta existente e pedra sinterizada/tipoNeolith; móveisWC mantêm MDF hidrófugo lacado e tampos existentes. Referência estética não substitui materiais do construtor.
- Correções deQA: almofada antiga suspensa retirada; cama Montessori com recortes geométricos; espelhos colocados à frente do suporte; monitor antigo que atravessava o pilar retirado; tapete adensado.
- Masterv14 preservado; Masterv15 e biblioteca de mobiliário em coleções separadas. Catálogo, fontes comSHA256 e previews por divisão. Fotografias não usadas como texturas nem redistribuídas.
- Limites: dimensões de mobiliário são propostas ajustadas ao modelo, não fichas de fabricante; qualidade visual e circulação completa ainda por validar; geometrias herdadas de arquitetura mantêm pendências anteriores. Sem novos renders4K finais.

## 26-10-2026 — v16: janelas do escritório

Corrigidos P1_V09 e P1_V11 para peitoril1,07m, altura88cm e topo1,95m, iguais às janelas sobre os aparadores. LargurasCAD mantidas1,115m e1,585m. Dimensões verificadas nos vértices. Mantida a exceção P1_V10 junto à escada, até ao chão. Piscina e mobiliário v15 preservados; Masterv15 preservado; novo Masterv16 e previews Cycles de escritório/sala.

## 26-10-2026 — Suíte v17 / referência do cliente

Cama com cabeceira bouclé, banco com pés de carvalho, cómoda de seis gavetas, cadeirão curvo, duas mesas de cabeceira, tapete com malha de fibras e quadro em relevo modelados e integrados no Masterv17. Roupa de cama, manta/franjas e candeeiros revistos. Preservados arquitetura, roupeiro, piscina e janelas v16.

Poliigon usado efetivamente: aquisição gratuita e download pelo addon dos assets7827 (bouclé),7760 (carvalho) e7442 (chenille), importados pelo operador `poliigon_material`, resolução4K. Custo0créditos. Biblioteca externa `C:/Users/DIOGO/Poliigon/Library`; texturas não incluídas no Git. Guardar essa biblioteca para reutilizar o projeto. Não foram usados pixels da fotografia como texturas.

As dimensões das peças são propostas de implantação. A referência tem arquitetura diferente; não foram inventados os dois vãos altos da imagem. Folga nominal banco/cómoda56cm: layout compacto ainda não aprovado em circulação. Modelos e renders são interpretações visuais; não declarar equivalência perfeita à fotografia, execução certificada ou renders finais aprovados. Fontes, envelopes e hashes em `model/visual-v17/`.

## 26-10-2026 — Quarto das crianças v18

Referência do cliente: `quarto das crianças.png`. Modelados cama em casinha, berço, dois puffs (bouclé e trama de cordão), prateleiras e livros com capas autorais, peluches/coelhos, cesto entrançado, blocos com tabuleiro, arco-íris, ovelha de baloiço, elefante de madeira, tapete com fibras, dois quadros, mesa/candeeiro em cogumelo e suspenso de papel. Mobiliário integrado no Masterv18; suítev17, piscina e arquitetura preservadas.

Addon Poliigon usado para reimportar/reutilizar os materiais4K7827 e7760; chenille7442 da biblioteca já licenciada, com derivação terracota. Custo adicional0créditos. Biblioteca local externa `C:/Users/DIOGO/Poliigon/Library`, sem texturas redistribuídas no Git. Livros/arte são geometrias autorais; a fotografia não foi aplicada como textura.

QA em previews: deslocadas prateleiras que cruzavam um vão; corrigida interseção manta/edredão; retirada arte antiga; berço afastado da parede e reposto no envelope anterior (aprox7,08–7,82mX;0,98–2,36mY). Separação lateral nominal cama/berço77cm, sem certificação integral de circulação. Colchão sem peluches no berço; brinquedos decorativos fora dele.

Limites: disposição adaptada ao CAD, não réplica da arquitetura da fotografia. Móveis/brinquedos são modelos visuais e dimensões propostas, não produtos certificados nem desenhos de fabrico. Qualidade visual ainda não equivale integralmente à fotografia; renders classificados como previews, sem aprovação final. Reproduzir a partir do Masterv17 com scripts `blender_children_v18.py`, `blender_children_qa_v18.py`, `blender_children_clearance_v18.py`, `blender_render_v18.py`.

## 26-10-2026 — Sala e cozinha v19

Master v19 derivado do v18, preservando quartos, piscina e arquitetura. Criados sofá modular com chaise, almofadas e manta, mesa oval e mesa lateral canelada, tapete com fios geométricos, dois aparadores, mesa e seis cadeiras de jantar, cadeira de apoio, candeeiros de mesa e suspensos, cortinados, vasos, ramagens, livros, taças, fruteira e quadro em relevo. Cinco armários superiores com painéis, portas e prateleiras, luz inferior e frentes lacadas compatíveis com a especificação existente.

Poliigon efetivamente utilizado/reutilizado pelo addon: bouclé7827, carvalho7760 e chenille7442, mapas4K locais externos. As fotografias não foram usadas como texturas. Nenhuma compra adicional ou redistribuição de biblioteca no Git.

Armários: envelope X1,73–2,104;Y0,20–2,795;Z4,35–5,07m. Folga62cm acima da bancada; vértices testados contra a cobertura modelada com margem mínima2,5cm. São dimensões propostas, não desenhos de fabrico. Ilha compacta mantida; não foi adotada a grande ilha com quatro bancos das fotografias. Mantidos os acabamentos lacados e pedra tipo Neolith do construtor, em vez de substituir a cozinha por carvalho.

QA: arquivadas peças herdadas que atravessavam o novo sofá; mesa de centro afastada da chaise; cadeira lateral deslocada; retirada peça antiga que atravessava a taça de jantar; manta suavizada; quadro removido do envidraçado e montado na parede CAD P1_W08, identificada por raycast. Cinco previews Cycles/OptiX1920×1080,64samples, revistas visualmente, com hashes no render-log.

Pendências: circulação jantar/ilha muito compacta (folga nominal aproximada13cm atrás da cadeira recolhida), não validada para uso; vegetação e tecidos ainda precisam refinamento para atingir a referência. Fotografias têm vãos altos e teto diferentes do CAD. Não declarar réplica perfeita, render final, execução aprovada ou fotorealismo equivalente. Armários e mobiliário são propostas visuais reversíveis.

Reprodução: abrir Masterv18, executar scripts/blender_living_v19.py, scripts/blender_living_qa_v19.py e scripts/blender_render_v19.py. Biblioteca Poliigon em C:/Users/DIOGO/Poliigon/Library deve acompanhar a instalação local. Originais anteriores preservados.

## 26-10-2026 — Escritório e correções P1 v20

Pedido do cliente: aparadores sob janelas com metade da largura, aproximadamente50% da profundidade embutida; pavimento de pedra a partir da ilha cobrindo cozinha; teto integralmente branco; escritório inspirado em escritorio.png.

Executado no Masterv20, preservando v19: dois aparadores reduzidos de1,50 para0,75m, deslocados27,5cm em direção à parede, com cerca25cm para dentro da face interior. Cavidades Boolean reversíveis e saliências exteriores modeladas. A parede existente tem15cm: o pormenor do nicho/saliência é uma proposta geométrica baseada na indicação do cliente, não levantamento CAD nem solução estrutural validada. Não declarar obra aprovada.

Pedra da cozinha: campo desdeX1,709 atéX4,10m (face da ilha voltada para sala),Y−0,498 até3,8156m. Material existente tipoNeolith, limite exato interpretado a partir da indicação; junta/construção a confirmar. Duas águas do teto com material branco dedicado; corrigida atribuição indevida de carvalho numa água da v19.

Escritório: secretária1,20×0,55m com pés em painel, cadeira giratória estofada com base de cinco braços e rodas, cadeirão bouclé, aparador estreito na parede nascente, duas prateleiras iluminadas, quadro em relevo, candeeiro de mesa e suspenso linear, tapete com trama geométrica, livros, vasos, taças, canetas e ramagens. Implantação adaptada aos vãos baixos CAD e ao espaço compacto; não reproduz os vãos altos da fotografia. Estudo visual, não produto ou medidas de fabrico aprovadas.

Addon Poliigon usado com seleção limpa: reutilizados materiais7827/7760 e chenille7442 da biblioteca local. Sem compra ou redistribuição de texturas. QA corrigiu rotação das folhas e escala UV da cadeira; guarda de regressão verifica branco nas duas águas da cenaP1. Cinco previews reais Cycles/OptiX1920×1080,64samples, com hashes verificados. Ainda não declarar equivalência perfeita à fotografia ou render final; circulação global P1 e detalhe dos nichos permanecem por validar.

Reprodução: Masterv19 → scripts/blender_office_v20.py → scripts/blender_office_qa_v20.py → scripts/blender_render_v20.py. Materiais externos: C:/Users/DIOGO/Poliigon/Library.

## 26-10-2026 — Terraço v21

Novo Masterv21 derivado do v20. Bancada exterior de2,34×0,64m na face exterior da parede do WC social: lavalouças escavado com cuba metálica e torneira, barbecue com tampa curva, pega, termómetro e quatro comandos, frigorífico com porta de vidro, interior e garrafas, frentes ripadas, prateleira e iluminação linear. Equipamentos genéricos modelados, não produtos comerciais homologados ou desenhos de instalação.

Banco em L no lado esquerdo ao sair para o terraço (sentido−Y, lado+X), com estofos, almofadas, iluminação inferior, mesa baixa, taça e velas. Vasos, ramagens e projetores junto às plantas. Materiais Poliigon7760 e7442 reutilizados pelo addon com seleção limpa; sem compras nem redistribuição dos mapas. Madeiras/tecidos representam aparência, não especificações de durabilidade exterior.

Mesa alta: não implantada. Distância bancada/piscina aproximadamente2,15381m; uma faixa de trabalho1,00m + mesa0,50m + bancos ocupados0,60m já ocupa2,10m, sem passagem independente. O banco e a mesa baixa são a proposta nesta versão. Circulação global ainda não certificada.

Preservação da piscina: hashes antes/depois de338objetos (nomes, matrizes, vértices de malhas e atribuições de materiais) idênticos em verification.json. Nenhum objeto da coleçãoV10_POOL_CLIENT_LAYOUT alterado. Móveis antigos sobrepostos à bancada e lounge arquivados numa coleção sem ligação à cena. Modelos anteriores preservados.

Seis previews Blender Cycles/OptiX1920×1080,64samples; quatro vistas diurnas e duas de iluminação de fim de tarde. Cena de iluminação independente com geometria ligada; fontes solares copiadas, sem alterar as fontes originais. Verificadas imagens e hashes. Não declarar equivalência perfeita às fotografias: vegetação, materiais e equipamento precisam refinamento. Instalações de água/esgoto/energia, ventilação, afastamentos térmicos e fixações por compatibilizar com equipamento selecionado e projeto técnico.

Scripts: blender_terrace_v21.py → blender_terrace_qa_v21.py → blender_terrace_evening_v21.py → blender_render_v21.py. BibliotecaPoliigon local externa preservada.

## 26-10-2026 — Terraço v22: continuidade, pedra e sombra

Masterv22 derivado do v21. Prolongado o bloco junto ao vidro, deY−5,33381 até−2,54m, X1,60319–1,84319m, com topo4,03m e terra3,982m, em continuidade com a piscina. Retirados os três vasos soltos dessa faixa e substituídos por canteiro contínuo e vegetação. A cuba original e338objetos da coleção da piscina não foram alterados; comparação por hash em verification.json. O canal superficial reproduz a intenção visual; não define profundidade radicular ou solução construtiva.

Pavimento integral do terraço em placas de aparência limestone bege-acinzentada, modulação proposta60cm e juntas3mm. Material mineral procedural autoral; fotografia não usada como textura. Produto exato e acabamento físico não identificáveis na imagem. Camada de estudo reversível sobre a laje, sem declarar cotas construtivas validadas.

Espreguiçadeira1,90×0,72m, estrutura em madeira, ripas, colchão, encosto a28graus e almofada. Implantada paralela à frente da piscina; cerca1,20m entre ela e a bancada. Chapéu de sol de2,50m de diâmetro no intervalo, com painéis de tela, varetas, escoras, haste e base. A base ocupa parte do intervalo; passagem pelo lado da entrada. Dimensionamento de base/fixação, vento e compatibilidade térmica com barbecue por validar, não prescritos para execução.

Prateleira reformulada com pedra, remate bronze, painel ripado, iluminação inferior e três pequenos vasos. Duas lanternas com estrutura metálica, quatro painéis de vidro, vela, chama e luz própria: uma no pavimento junto à espreguiçadeira e outra na bancada. QA corrigiu normais dos vidros e adensou/variou a vegetação.

Addon Poliigon utilizado para reutilizar7760(carvalho) e7442(chenille); materiais existentes para os restantes elementos. Sem aquisição paga e sem redistribuição de mapas. Modelação é geometria Blender/Python autoral, não geração automática de objetos pelo addon.

Seis previews Cycles/OptiX1920×1080,64samples, incluindo duas cenas de iluminação de fim de tarde. Qualidade ainda não equivale perfeitamente à fotografia; cores, vegetação e detalhes permanecem em desenvolvimento. Scripts: blender_terrace_v22.py → blender_terrace_qa_v22.py → blender_terrace_evening_v22.py → blender_render_v22.py. Originais e masters anteriores preservados.

## 26-10-2026 — Terraço v23: canteiro contínuo em redor do lounge

Pedido do cliente substitui a opção v22 com espreguiçadeira e chapéu de sol: ambos retirados da cena e preservados numa coleção de arquivo. Mantidos pavimento de pedra, bancada, prateleira e lanternas. Mantido o canteiro v22 junto ao vidro.

Novo canteiro com bloco em continuidade, largura nominal 24 cm, atrás do banco em L: faixa nascente X7,74319–7,98319 / Y−5,09–−2,539; retorno X5,48319–7,74319 / Y−5,09–−4,85; ligação à lateral da piscina X5,48319–5,72319 / Y−5,57–−5,09. Topo Z4,03 e terra Z3,982, como a intenção visual da piscina. Os segmentos tocam e ligam à lateral da piscina; não fecham a parede do barbecue nem o acesso envidraçado. A faixa segue as costas do banco, não todo o limite exterior da laje.

Banco e almofadas deslocados 20 cm para dentro (−X), mantendo dimensões. Retirados vasos antigos do lounge e substituídos por plantação no canteiro, com luzes de acento. Geometria original da piscina preservada por hash antes/depois. Canal de plantação superficial é representação visual; profundidade radicular, drenagem, estrutura e construção continuam pendentes, não aprovadas para obra.

Master v23 independente, originais preservados. Três previews Blender Cycles/OptiX 1920×1080, 64 samples, verificadas por dimensões e SHA256. Sem declaração de render final ou equivalência fotográfica. Scripts blender_terrace_v23.py e blender_render_v23.py.

## 27-10-2026 — v24: pavimento 120 cm, decoracao e auditoria dimensional da piscina

Pavimento alterado de modulo 60 para 120 cm; juntas 3 mm e recortes perimetrais, mantendo material mineral existente. Cada modulo substitui 2 x 2 anteriores. Modelo independente Master v24, originais preservados.

Muro junto ao vidro: prateleira estreita de carvalho (2,04 m de comprimento, 16 cm de projecao), suportes bronze, duas lanternas de vidro com velas e luz propria, vaso ceramico e taca. Geometria autoral Blender. Addon Poliigon reutilizou carvalho 7760 com resultado FINISHED, sem compras. Nao sao assets de lanternas comprados ao Poliigon.

Auditoria por bounding boxes mundiais dos objetos existentes, exportada para pool-measurements.json. Piscina inalterada, hash identico antes/depois. Cotas do MODELO, nao levantamento de obra ou desenho de fabrico aprovado:

| Elemento | Medida atual |
|---|---|
| Conjunto piscina, plataformas e canteiros | 3,88 x 2,60 m |
| Base da faixa piscina + lateral, sem canteiros/faixa posterior | 3,40 x 2,00 m |
| Faixa nominal de agua, incluindo paredes | 2,40 x 2,00 m |
| Agua livre modelada | 2,24 x 1,84 m |
| Profundidade do volume de agua | 0,719 m |
| Topo acima do pavimento-base | 0,87 m (0,866 m acima do novo revestimento) |
| Nivel de agua e terra | 0,82 m acima da base |
| Banco frontal lateral | 1,00 x 0,45 m; altura 0,45 m |
| Plataforma lateral nivelada | largura 1,00 m |
| Plataforma posterior | profundidade 0,40 m |
| Canteiros laterais | 0,24 m exteriores; terra livre 0,19 m |
| Canteiro posterior | 0,20 m exterior; terra livre 0,15 m |
| Parede posterior | altura 2,50 m; espessura 0,10 m |
| Painel de vidro | 2,24 x 0,59 m; espessura provisoria 0,032 m |

Discrepancia: os 3,00 m iniciais passaram a 3,40 m na faixa principal ao acrescentar 40 cm ao banco de 60 cm. O pedido de agua liquida 2,40 x 2,00 m nao e cumprido pelo modelo, que desconta duas paredes de 8 cm em cada direcao. Manter envelope 3,88 x 2,60, plataforma 1 m e canteiros indicados nao permite simultaneamente essa agua liquida com paredes positivas. Nao corrigir esta incompatibilidade escondendo espessuras. Cotas verticais e espessuras continuam propostas, nao validacao estrutural. Os 2,60 m excluem a parede traseira de 10 cm; incluindo-a o limite de profundidade e 2,70 m, sem remates salientes.

A vista frontal confirma banco a DIREITA, corrigindo leitura verbal anterior do agente. A chaise antiga integrada na piscina permanece, distinta da chaise nova v22 retirada na v23; nao foi modificada nesta auditoria.

Cinco previews Cycles/OptiX 1920x1080, 64 samples. Tres pranchas cotadas com projecao de coordenadas 3D sobre os renders: planta, frente, axonometria. Planta oculta vegetacao/mobiliario para leitura; restantes mostram conjunto. Nao declarar renders finais ou geometria aprovada. A profundidade radicular dos canteiros permanece indeterminada.

## 27-10-2026 — Piscina v25: profundidade 2,80 m e lounge baixo

Correção explícita do cliente: profundidade do bloco de 2,60 para 2,80 m. Acrescentados 20 cm apenas atrás da água, aumentando patamar posterior de 0,40 para 0,60 m. Canteiro posterior e parede deslocados 20 cm para trás; blocos laterais prolongados. Largura 3,88 m mantida. Água livre 2,24 x 1,84 m e respetiva geometria integral inalteradas por hash. A discrepância anterior relativamente a água pedida 2,40 x 2,00 m permanece.

Novo limite traseiro Y−8,13381; laje anterior termina em Y−7,93381. Correção do cliente registada, mas compatibilidade da laje e CAD pendente. Não foi ampliada silenciosamente a laje estrutural. Profundidade 2,80 m exclui parede posterior de 10 cm. Altura do topo mantém 0,87 m sobre pavimento-base.

Retirada a espreguiçadeira alta integrada na piscina, arquivada fora das cenas. Novo colchão 0,76 x 1,66 x 0,14 m diretamente no patamar, sem pernas nem estrutura de madeira; almofadão 0,70 x 0,42 x 0,23 m na cabeceira, costuras de contorno e pegas têxteis. Materiais chenille cream e taupe derivados do Poliigon 7442, reutilizado pelo addon com FINISHED; sem compra. UV com escala física de trabalho 0,25 m. Aparência proposta, não produto exterior certificado.

Lanterna de vidro com vela, pavio, chama, pega e luz própria colocada no extremo esquerdo do patamar posterior quando visto de frente, junto às almofadas. Base 18 x 18 cm; caixa com 29 cm de altura. Mantidas as lanternas do muro e restante terraço.

Master v25 independente e três previews Cycles/OptiX 1920 x 1080, 64 samples. Nenhum render declarado final. Scripts blender_pool_v25.py e blender_render_v25.py; verification.json com objetos alterados e verificação da água.

## 27-10-2026 — Piscina v26: chaise baseada na fotografia do cliente

Substituído colchão v25 por uma chaise individual com base baixa de três frisos arredondados em bronze/verde-azeitona, assento espesso bege, encosto inclinado a 60 graus e almofada verde-sálvia. Modelação autoral com malhas de cantos curvos e perfis de enchimento, vivos e costuras; materiais têxteis derivados do Poliigon 7442 reutilizado pelo addon (FINISHED), sem compras. Fotografia usada como referência, não como textura.

Peça adaptada ao patamar de 1 m: largura 0,84 m, comprimento aproximado 1,785 m, altura máxima cerca de 0,91 m sobre o patamar; assento a aproximadamente 40 cm sobre o patamar. Folga lateral nominal de 8 cm de cada lado. Não são dimensões medidas do produto fotografado. A fotografia não determina material comercial exato, verso ou construção interna. Resultado é uma interpretação visual adaptada; não declarar réplica perfeita nem aprovação de produto exterior.

QA reposicionou encosto e almofada para eliminar interpenetração visível, prolongou assento para ligar ao encosto e aqueceu tecido para bege. Três previews Cycles/OptiX 1920x1080 verificadas. Modelo anterior arquivado fora das cenas; piscina 3,88 x 2,80 m, patamar posterior 60 cm e lanterna preservados. Água inalterada por hash. Limitações dimensionais e compatibilização com laje registadas na v25 permanecem.

Master v26 independente; scripts blender_pool_v26.py, blender_pool_qa_v26.py e blender_render_v26.py. Referência externa: E:/OneDrive/GD1/Casa Alvalade/Fotos piscina/cadeirao sofa piscina.jpeg, SHA256 em verification.json. Não adicionada fotografia a assets.

## 27-10-2026 — WCs v27: primeira adaptação das referências wc1/wc2

Master v27 derivado de v26, com três WCs e duas câmaras por WC. Addon Poliigon reutilizou material 7442 (FINISHED), sem compras; têxteis com UV. Fotografias externas usadas apenas como referência, não como textura. 798 objetos iniciais de detalhe e 28 objetos na correção visual; número não equivale a completude arquitetónica.

Espelhos de plano único com aro metálico e luz quente, cubas rebaixadas modeladas em pedra sinterizada, acessórios de higiene, vasos e folhas curvas, cestos com entrelaçado geométrico, toalhas pregueadas/dobradas, tapetes, prateleiras e ferragens de duche, ralos lineares, iluminação e pequeno quadro infantil. Vidros parciais antigos retirados após preview; novos painéis walk-in com 8 mm provisórios. Não foram introduzidas banheiras. Sanitas remodeladas com corpos cerâmicos arredondados, tampas e dobradiças; torneiras e corpos dos móveis conservados, com recorte para as cubas. Banco infantil acrescentado. Não são modelos comerciais exatos.

Mantidas posições e dimensões do modelo, lacado hidrófugo e cromados do construtor. Não substituídos por carvalho e bronze das referências. Pedra sinterizada recebeu uma variante visual areia, explicitamente provisória, sem identificação de produto/amostra validada. Fotografias não determinam geometria CAD nem autorizam alterações das paredes. Os WCs reais são menores que as referências: não reproduzem a mesma disposição fotográfica, janelas ou móveis largos.

Seis previews Cycles/OptiX 1920x1080 com ficheiros, resolução e SHA256 verificados. Não são renders finais aprovados nem réplica perfeita. Permanecem: correspondência com amostras reais, modelos comerciais das louças, validação dos acessos aos duches/circulação, compatibilidade técnica de cubas integradas e revisão arquitetónica completa. WCs não declarados concluídos para execução.

## 27-10-2026 — Visita integral v28: 30 imagens Full HD

Renderização nova do Master v27, sem alteração da geometria, acabamentos ou implantação. 30 ficheiros JPEG 1920x1080, Cycles/OptiX, 64 samples com denoise; registo de execução e SHA256 em model/visual-v28/render-log.json. Seleção: hall/escadas 2; suíte 3; crianças 3; WCs 6; sala/cozinha/jantar 5; escritório 3; terraço/piscina 8. Câmaras existentes selecionadas das revisões anteriores, aplicadas ao Master atual; não foram reutilizadas fotografias antigas como renders atuais.

Galeria local com filtros Piso 0/Piso 1/Terraço, ampliação, navegação e acesso a originais Full HD. Três folhas de contacto para revisão global. É uma visita ao estado atual, não validação geométrica nem aprovação fotográfica final. Mantêm-se limitações anteriores: níveis provisórios, acesso ao terraço, dimensões livres da piscina, circulação junto ao mobiliário, acabamentos e produtos por confirmar. Sem novo Master redundante: origem continua Casa_Palma_Master_v27.blend.

## 28-10-2026 — v29: beliche, arrumação e inversão da suíte

Confirmação expressa do cliente: «Sim, cabeceira na parede da cómoda». Cama rodada 180° para a parede da antiga cómoda; parede oposta recebe composição de roupeiros e TV. Linguagem comum de carvalho claro, frentes claras e nichos iluminados. Tapete novo sob a cama. Mobiliário substituído preservado numa coleção arquivada não ligada às cenas; masters anteriores intactos.

Beliche encostado à parede esquerda do quarto das crianças, substituindo cama e berço: arco, painéis com perfurações reais, cortinas, prateleiras, iluminação e escada lateral com frentes de gavetas. Retirada a cadeira da sala junto às escadas. Acrescentados tapetes no hall de entrada e corredor. Armários superiores da cozinha prolongados na parede de fundo e no retorno esquerdo até à cobertura existente, com folga geométrica mínima medida de 0,025 m.

Blender MCP executado; addon Poliigon devolveu FINISHED para o carvalho 7760, com reutilização dos materiais existentes. Sem compras ou novas fotografias usadas como texturas. Master: model/blender/Casa_Palma_Master_v29.blend. Nove previews nativas 1920×1080, Cycles/OptiX, 64 samples com denoise, galeria model/visual-v29/index.html e registo SHA256.

Limites: adaptação visual às dimensões do modelo, não réplica dimensional dos produtos fotografados nem projeto de fabrico. Passagem nominal ao fundo da cama 0,66 m; roupeiros da parede TV com profundidade exterior 0,51 m, organização interior e abertura de portas por compatibilizar. Topo da carpintaria da suíte 2,47 m. Beliche com envelope 1,035×2,60×2,41 m, incluindo escada, e topo a 2,43 m: acesso, guardas, aberturas e construção carecem de validação especializada antes de execução. As novas frentes de cozinha são geometria visual; ferragens e compartimentação interior não detalhadas. Previews de estudo, não renders finais aprovados. Mantêm-se pendências arquitetónicas das versões anteriores.

## 28-10-2026 — v30: beliche e carpintarias corrigidos

Beliche v29 substituído e arquivado: escada à direita na vista frontal, junto à janela (Y positivo), cinco degraus com frentes, puxadores e caixas interiores de gaveta. Arco superior contínuo, painéis com perfurações reais em losango, veio horizontal, cortinas altas pregueadas, colchas e prateleiras. Acesso da escada ao nível superior aberto na lateral. Poliigon 7760 reutilizado pelo addon (FINISHED), tecidos derivados dos materiais existentes; sem compras ou fotografias usadas como texturas. A fotografia continua referência visual, não levantamento dimensional.

Novo roupeiro infantil no recuo à direita da entrada: envelope X7,995–8,60 / Y−0,90–1,162 / Z0,04–2,485m; seis portas, prateleiras, varões e gavetas interiores. A porta do quarto aberta cobre parte das frentes, como se vê na preview: requer fechar a porta para acesso a esses módulos; compatibilização de ferragens e movimentos pendente. Quadro antigo sobre as portas retirado. Candeeiro central reduzido e reposicionado sobre a zona livre; decoração antiga sem suporte arquivada.

Armários do hall reconstruídos segundo os degraus existentes, com 12mm de folga nominal inferior. Retorno alto até Z2,485m, deixando 15mm de remate ao teto de 2,50m. Escada arquitetónica não alterada; as suas pendências históricas continuam.

Aparadores da sala: largura efetiva medida 1,05m em ambos, antes 0,75m; deslocação de 15cm para dentro da sala, profundidade mantida, encastramento aproximado 9cm face à parede Y3,8156. Nichos Boolean e saliências da v20 alargados reversivelmente; solução da parede permanece proposta, não detalhe estrutural aprovado.

Master independente Casa_Palma_Master_v30.blend; galeria visual-v30 com cinco previews nativas Cycles/OptiX 1920×1080, 64 samples e denoise. Ficheiros e SHA256 verificados. Não declarados perfeitos ou finais aprovados. Dimensões do beliche, resistência, guardas, acessos, ferragens e circulação são estudo a validar antes de fabrico. Conservados todos os masters anteriores. Nenhum asset binário novo em assets/.


## 2026-10-28 — v31, correções solicitadas de carpintaria

Executado no Blender; master v30 preservado e novo Casa_Palma_Master_v31.blend guardado. Cinco previews nativas Cycles/OptiX, 1920×1080, 64 samples, inspecionadas visualmente.

- Cozinha: substituídos os módulos superiores anteriores por conjunto contínuo em L. Retorno alinhado com a frente das colunas (Y=0,1066), prolongado até X=3,9102 e assente a Z=4,70. Topos acompanham a cobertura existente; juntas funcionais de portas conservadas. Lacado do construtor preservado.
- Beliche: deslocação X−0,030 / Y−0,228 m. Encosta à parede X=5,175 e começa em Y=−0,158, face traseira do armário existente do corredor que delimita a parede livre. Não foi sobreposto a esse armário. Escada-gavetas permanece junto à janela.
- Roupeiro infantil: lacado branco existente da suíte, puxadores pretos. Porta arquitetónica preservada: aberta cobre parte das frentes, exigindo fecho para acesso a esses módulos.
- Hall: remates laterais até à parede X=8,75 e superiores até Z=2,50; folgas superiores sob os degraus fechadas na geometria. Escada não alterada.

Addon Poliigon executado com asset 7760 já disponível (FINISHED); sem compras. A modelação à medida foi efetuada em bpy, mantendo os materiais existentes adequados, incluindo o lacado. Nenhuma fotografia aplicada como textura.

Esta revisão valida os encaixes visuais no modelo, não medidas de fabrico, ferragens ou segurança do beliche. A chamada de render perdeu a resposta MCP, mas os cinco ficheiros e respetivos logs foram concluídos; ligação Blender novamente confirmada após o lote. Sem novos binários em assets/.


## 2026-10-28 — v32

Muro da TV arquivado a pedido do cliente e substituído por guarda de vidro em L a 1,10m (hipótese visual, não certificada), conservando postes CAD. TV sobre pedestal no móvel. Cadeiras aproximadas 18cm e apoios corrigidos. 38 renders Full HD concluídos; ver CHANGES_V32.md.


## 2026-10-28 — v33
Pedido explícito: portas P0 brancas com maçanetas; roupeiro com acesso pelo hall; alinhamento frontal dos superiores da suíte; duche identificado como WC principal; TV de poste a poste; bancos parcialmente sob balcão; cozinha sem lacuna junto ao WC; lanterna no fim do banco L. Executado em novo master. Ver CHANGES_V33.md para dimensões e limites. Acabamento branco e orientação do acesso são decisões do utilizador; geometria construtiva continua proposta a validar.


## 2026-10-28 — v34
Utilizador solicita varandas P0 segundo planta final e floreira exterior da cozinha; três contornos CAD reconstruídos, faixa estreita P0 tratada como floreira. Alturas e guardas propostas, não validadas. TV/quadro centrados, lanterna junto ao muro da piscina, patamar separado arquivado e terraço ligado à fachada em pedra sem mover piscina. Ver CHANGES_V34.md.


## 2026-11-06 — Visita integral v35
Pedido de 38 enquadramentos após correções: novo lote do Master v34, Full HD Cycles/OptiX, quatro por espaço e duas por WC. Geometria não alterada na passagem de renderização. Ver OVERVIEW_V35.md.


## 2026-11-06 — Cinco câmaras adicionais do terraço
Vistas terrace-5 a terrace-9, nativas Blender Cycles/OptiX, 1920 × 1080, 96 samples e denoise. Sofá com piscina ao fundo; piscina em direção à sala; piscina/patamar próximo; canto lounge; bancada e ligação à sala. Cinco imagens verificadas visualmente e por hash. Galeria agora com 43 imagens, nove do terraço. Geometria e materiais preservados. Câmaras exportadas em model/visual-v35/terrace-cameras.blend e reproduzíveis por scripts/blender_terrace_views_v35.py. Mantêm-se as limitações de estudo do Master v34.


## 2026-11-24 — Planta cotada do terraço
Extração efetiva do Blender Master v34, sem alterar geometria. Entrega em model/terrace-plan/: DXF R2013 em metros, 85 cotas DIMENSION, layers e XDATA com fontes Blender; planta PNG/SVG; mapa de 38 conjuntos e inventário de 6183 objetos. Leitura de retorno e auditoria ezdxf sem erros; abertura no AutoCAD não testada. Projeções de malhas e envelopes dimensionais, não medidas de fabrico. Divergências: água útil 2,240 × 1,840 m, bloco 3,880 × 2,800 m, avanço traseiro de 0,200 m além da laje. Ver model/terrace-plan/LEIA_ME.md. Não se validou execução nem se corrigiram estas divergências nesta tarefa.


## 2026-11-24 — Caderno para arquiteta / terraço
Ampliada entrega com PDF A3 de oito páginas, identificação C1-C7 dos canteiros (exterior, abertura de terra, cotas de topo), piscina e patamares, almofadas, banco L, bancada e equipamentos, folgas e mapa de conjuntos. DXF ampliado com 99 cotas; ZIP com PDF, DXF e inventários. PDF renderizado e revisto. Medidas provenientes da extração Blender v34; substrato, drenagem e execução pendentes. Lanternas: caderno complementa implantação anterior com alturas agregadas.


## 2026-11-24 — Prancha visual única
Criada planta_terraco_todas_medidas.png (6600 × 5500 px) e SVG, a partir da extração Blender v34. Planta geral com sete canteiros identificados, ampliações cotadas banco L/piscina/bancada e mapa de 38 conjuntos na mesma imagem. Verificação visual realizada. Sem alterações ao modelo; mantidas divergências e limitações documentadas.


## 2026-11-24 — Validação das cotas CAD e da geometria por piso

| Tema | Fundamento / ação | Estado |
|---|---|---|
| Escala CAD | Polígonos de varanda da layer `VIF` medem 1,810 e 1,798 u² contra o rótulo de área do próprio CAD de 1,81 m²; razão 0,9999 | **Medido**: 1 unidade = 1 metro. Substitui a inferência anterior pela cota 1.110010708. O `$INSUNITS=4` do cabeçalho está errado. Não certifica obra |
| Cotas localizadas | 35 entidades `DIMENSION` da Fração L extraídas com posição, eixo e piso: 12 em P0, 23 em P1 | `data/cad/2026-10-15-dimensions.json`; reproduzível por `scripts/cad/extract_dimensions.py` |
| Eixos e rotação | Todas as cotas em apenas dois eixos, 202,8277° e 292,8277°, perpendiculares; rotação do edifício 22,8277° | Confirma por via independente o valor já registado em 2026-10-21 |
| Registo CAD→master | Rotação −22,8276632962846° e translação (−29468.160, −17840.376) | **Ajuste único para os dois pisos**, encontrado por procura separada em cada um. Revê o registo anterior de «rotação/translação por piso e por conjunto» |
| Cotas projetadas | Cinco cotas cujo valor difere da distância entre os pontos de extensão: 4,270 (+32,9 mm), 0,855 (+26,0), 2,497 (+14,1), 3,880 (+5,4), 8,011 (+4,0) | Não usar como distância ponto a ponto ao reconstruir geometria |
| Paredes por piso | Sobreposição `_PAREDES` × `P*_architecture_wall`, amostra a 10 cm nos dois sentidos: desvio mediano 0,21 mm (P0) e 0,22 mm (P1); 83 % dentro de 50 mm | Modelo efetivamente construído sobre este CAD. Não valida espessuras, vãos nem pé-direito |
| Corredor piso 0 | CAD tem cota única de 1,11001 m entre Suíte e Hall; modelo deixa vão livre de 1,1100 m em x = 6,983, entre y −2,188 e −1,078 | **Pedido do cliente de 19-10-2026 verificado**; diferença 0,01 mm. Deixa de estar «por verificar na planta final» |
| Faixa sem correspondência | ~9 × 4,2 m no CAD do piso 0 (modelo x 1,36…10,30, y −6,79…−2,64), rotulada «Circulação 13.91 m²», sem qualquer arquitetura P0 no master | **Por esclarecer.** Leitura provável: circulação comum do edifício, fora da fração. Se pertencer à fração, falta no modelo. Confirmar antes de entregar |
| Ficheiros | Nenhum DXF, DWG ou master alterado; só novos scripts e JSON de análise | Ver `docs/CAD_VALIDATION_2026-11-24.md` |


## 2026-11-25 — Cruzamento do terraço e correção da validação de 24-11

| Tema | Fundamento / ação | Estado |
|---|---|---|
| **Correção** | A nota de 24-11 comparou `P*_architecture_wall`, que contém `V03_CAD_*`: pegadas CAD importadas na v03, com SOLIDIFY de altura zero. Não são a arquitetura construída. As cenas de render usam `V08_CAD_*` em `P*_V07_wall` | **Corrigido.** Ligação em falta feita e documentada |
| Piso 0 construído | `V08_CAD_P0_*` é idêntico em XY à pegada v03: desvio máximo 0,00 mm, 100 % dentro de 10 mm | Conclusões de 24-11 para o piso 0 **mantêm-se** |
| Corredor piso 0 | Remedido diretamente nas paredes construídas `V08_CAD_P0_*`: **1,1100 m** | **Confirmado no modelo construído**, não só na referência |
| Piso 1 construído | `V08_CAD_P1_*` é a pegada v03 transladada em (+11,907, +1,245) m, para assentar sobre o piso 0. Mediana 0,00 mm, 95,2 % dentro de 10 mm, **máximo 110,7 mm** | Os números de 24-11 para o piso 1 descrevem a referência, não a parede construída |
| Cotas do terraço | Quatro cotas CAD contra as 85 extraídas do modelo: 3,880→3,880 (0,00 mm), 2,800→2,800 (0,00), 2,795→2,796 (+1,00), 2,497→2,497 (+0,45) | **Concordam abaixo de 1 mm** |
| Contorno da laje | Cotas CAD abrangem x 1,604…7,980 e y −7,934…−2,339; laje do modelo x 1,603…7,980 e y −7,934…−2,338. Somas 3,880+2,497=6,3766 vs 6,3770 e 2,800+2,795=5,5950 vs 5,5955 | Cantos dentro de 0,51 mm. **O contorno do terraço está certo**; as divergências do LEIA_ME são da piscina e do bloco |
| Faixa «Circulação 13.91 m²» | O terraço do piso 1 assenta exatamente sobre ela. Varridas 12 679 instâncias: 5553 na faixa, **todas a z ≥ 3 m**, zero abaixo de z = 2,60 m | **Pendente reforçado.** O terraço está modelado sobre um espaço que o modelo não tem |
| Ficheiros | Nenhum DXF, DWG ou master alterado | Ver `docs/TERRACE_CROSSCHECK_2026-11-25.md` |


## 2026-11-25 — Landing page de scroll: direção e checkpoint 1

| Tema | Decisão / fundamento | Estado |
|---|---|---|
| Direção | **A — a folha do arquiteto**: os dois pisos lado a lado na folha, como no DXF; o piso 1 assenta sobre o piso 0 ao subir a escada, pela translação de registo do modelo (+11,907 / +1,245 / +2,80 m) | Escolha do utilizador. O registo P1/P0 continua hipótese de estudo |
| Ordem do piso 1 | Sala → cozinha → escritório → terraço | Escolha do utilizador; a alternativa em linha ficou registada em `docs/duplex-scroll/PROPOSTA.md` |
| Legenda da folha | Carimbo A2 · 1:50 com projeto, fração, desenho, plano de corte a 1,20 m, escala e «estudo, não para execução» | Escolha do agente, por delegação do utilizador |
| Fonte da geometria | Master v34, cena `CP_V08_P0` (coleções V08_P0, V08_P1, cobertura), exportado por `scripts/blender_export_duplex_scroll.py` sem gravar o master | 4893 malhas → 120 grupos; 1,17 M triângulos; GLB por piso, 2,3 + 4,8 MB |
| Simplificação | Mobiliário acima de 15 k triângulos reduzido para 26,7 %; arquitetura intacta; folhagem excluída (7786 objetos, 10,9 M triângulos) | Necessário para o browser; folhagem volta num checkpoint seguinte |
| Texturas | As Poliigon do master não são CC0: substituídas por scans CC0 do Poly Haven em projeção triplanar; tecidos com cor por material, tirada das renders v35 | Aparência próxima, não idêntica, à v35 |
| Cotas da folha | As 35 cotas DIMENSION reais do DXF, com a linha de cota onde o arquiteto a pôs | Sem áreas, para não mostrar valores derivados como certificados |
| Exterior da porta | A faixa «Circulação 13.91 m²» não existe no modelo e não foi inventada: a câmara pousa na soleira sobre o papel | Coerente com o pendente F17 |
| Checkpoint 1 | Folha → paredes a subir (corte 1,20 → 2,40 m) → descida em dolly-zoom até à porta (vão de 0,90 m) → hall, com varrimento de materiais a partir da soleira. Gravado: `docs/duplex-scroll/checkpoint-1/duplex-checkpoint-1.mp4`, 585 frames, 1920 × 1080, 30 fps, sha256 `3B1243B1…8ED1` | **Feito; aguarda revisão do utilizador antes de avançar** |
| Limites | Luz em tempo real (sem sombras de contacto nem luz de Cycles cozida); escada e lanço seguem as hipóteses do modelo | Decisão de realismo pendente, prevista para depois deste checkpoint |
| Privacidade | Página só no repositório privado e em servidor local; sem GitHub Pages | Mantém-se |


## 2026-11-25 — Landing page de scroll: percurso completo

| Tema | Decisão / fundamento | Estado |
|---|---|---|
| Âmbito | O utilizador aprovou o checkpoint 1 e pediu o projeto inteiro de uma vez, com ajustes após a revisão global | Checkpoints 2–4 feitos juntos |
| Percurso | Hall → quarto das crianças → WC → suite → WC da suite → escada → interlúdio da direção A → sala → cozinha → escritório → terraço; 25 segmentos em `apps/duplex-scroll/src/journey.js`, com passagem pelas portas medidas nas paredes V08 | Feito; aguarda revisão |
| Direção A | A câmara sobe pelo vazio da escada; vê o piso 0 aberto e com materiais; o piso 1 levanta-se da folha, desliza e assenta a +2,80 m, com as suas cotas a viajar com ele; a casa projeta sombra na folha | Feito |
| Escada | A laje do piso 1 só abre o vazio a partir de y = −0,30 m; antes disso a altura livre sobre os degraus é inferior a 1,55 m. A câmara sobe sob a laje e só se eleva dentro do vazio | **Reforça a pendência da escada** (altura livre, vazio da laje); o modelo não foi alterado |
| Teto do piso 1 | Inclinado, desce a 4,70 m absolutos (1,90 m acima do pavimento). Paredes do piso 1 crescem só até 1,85 m enquanto a câmara vem de cima; o teto fecha-se à chegada | Opção de visualização |
| Vegetação | Incluída: 40 % dos ramos (escolha determinística) simplificados até ~1 M triângulos; total exportado 2,17 M | Plantas mais ralas do que no master |
| Luz | Luzes de área do master recriadas; sol com sombras (manhã de nordeste no piso 0, pôr do sol de oés-sudoeste no piso 1); céu que só surge no piso 1 | Tempo real; luz de Cycles cozida fica como opção |
| Materiais novos | Água da piscina e painel de vidro da piscina com receitas próprias | Estudo visual |
| Desempenho | RTX 4090, 1920 × 1080: 0,8–8,2 ms por frame (122–1300 fps); pior caso na vista de cima com sombras | Portáteis serão bastante mais lentos; não medido |
| Gravação | `docs/duplex-scroll/percurso-completo/duplex-percurso-completo.mp4`: 2370 frames, 79 s, 1920 × 1080, 30 fps, sha256 `F4C09DDC…7D3D`; verificada por descodificação | **Feito; aguarda revisão do utilizador** |

