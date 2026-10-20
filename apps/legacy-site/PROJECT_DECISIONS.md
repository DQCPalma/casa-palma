# Casa Palma — 19 outubro 2026 / revisão 1.1

Fonte desta revisão: anotação do utilizador image(20261019-093810).png; plantas PDF piso0/piso1; fotos da obra. Não redesenhar peças sanitárias por conveniência de render.

CONFIRMADO (intenção pelo utilizador): escada principal reta desde entrada até patamar fachada; nova porta quarto crianças pelo corredor; roupeiro corredor a ocupar área do quarto. Manter layout sanitário da planta em todas as I.S.

EM ESTUDO: modelo v1.1 implementa topologia corrigida; coordenadas aproximadas. Mobiliário de baixa complexidade é proxy, não especificação final.

POR CONFIRMAR: cotas exatas do roupeiro/porta; número de degraus/espelhos; geometria dos degraus compensados do arranque visíveis nas fotos; alturas verticais assumidas 2.50m e 2–3m; altura livre sob patamar no duche; vãos; piscina e terraço.

Objetivo visual: renders nativos 4K por divisão e vídeo cinematográfico coerente de toda a casa, mobiliário detalhado, materiais, iluminação, cortinas, estores e blackouts. Fonte geométrica comum; modelo browser otimizado. Não confundir renders conceptuais de geração de imagem com capturas validadas do modelo.

ARQUIVO: galeria e caderno v1.0 mantidos para materiais/ambiente, layouts desatualizados. A revisão não os converte em renders finais.

Verificação: check.mjs — construção real da cena Three.js com renderer stub; testa percurso reto, patamar, nova passagem crianças, seis peças orientadas para paredes corretas. Sem WebGL/browser QA disponível.

## Revisão 1.2 — anotação piso 1 image(20261019-100234).png
CONFIRMADO pelo utilizador: escritório na esquina junto às janelas; móvel TV junto à escada; estar central com chaise (substitui decisão sem chaise); jantar entre estar e cozinha; bancada alta com bancos à janela; janelas da sala ao chão; três degraus de acesso ao terraço; banco exterior em L a ocupar ambas as paredes.
EM ESTUDO: dimensões móveis e lado chaise; posição dos montantes envidraçados; largura exata vãos/degraus. Medidas provisórias: sofá2.70, mesa1.80x.80, secretária1.35x.55, bancada2.35x.43. Ilha1.20x.60 permanece confirmada.
Modelo atualizado, 10 pontos de vista incluindo escritório. Galeria/caderno v1.0 arquivados; não são layout atual.

## Revisão 1.3 — arrumação piso 0 / image(20261019-101550).png
CONFIRMADO: manter roupeiro corredor separado; ampliar quarto crianças sobre hall para roupeiro próprio, frentes para quarto; novo roupeiro hall em L aproveita espaço sob escada, com alturas à medida.
EM ESTUDO: modelo aplica nova divisória e três conjuntos distintos. Módulos sob escada respeitam a face inferior dos degraus provisórios. Comprimentos/profundidades/interiores/ferragens por fechar.
POR CONFIRMAR: novas áreas de quarto e hall. 18.11m² original inclui I.S. e não representa limites modificados; contabilizar também área perdida para roupeiro corredor. Não inventar nova área certificada.

## Revisão 1.4 — alinhamento porta/quarto crianças
CONFIRMADO: porta no prolongamento da frente do roupeiro do corredor, sem reentrância. Roupeiro interior até à mesma linha. Área do antigo recuo incorporada no quarto; não aumentar hall/corredor à custa do quarto. Limite do quarto corrigido no modelo. Dimensões continuam provisórias.

## Revisão 1.5 — plantas finais + jantar/escritório/terraço
Fontes: 2026.10.15 - RCC - Medidas Duplex Alterado.dwg (formato identificado, conteúdo não decodificado); plantas finais.png (lida).
Aplicado: terraço 2.80*(2.50+3.88)+2.80*3.88 =28.728m²; largura crianças2.84/profundidadeprincipal4.27; largura casal3.42/frente roupeiro3.09; passagem ilha-bancada1.22. Restante envelope, vãos, espessuras, circulação8.01/2.77/1.74 e cotas integrais cozinha2.45/4.24/0.90 e I.S. pendentes conferência vetorial. NÃO declarar conformidade integral CAD.
CONFIRMADO pedido: duas cabeceiras ocupadas (6 lugares mesa); secretária/PC na parede janelas; arrumação parede lateral. Exterior junto parede WC: lounge/cobertura/mesa/grelhador. Banco L contínuo com mesaapoio.
PROPOSTA: cobertura aberta leve sobre lounge/refeições; grelhador fora cobertura; piscina reorientada no braço medido. Tipos, implantação definitiva e dimensões finais por validar.

## Revisão 1.6 — corredor, suíte e escada
CONFIRMADO NO MODELO: largura livre corredor piso 0 = 5.50 - (4.27 + 0.12) = 1.11 m. Isto não confirma integralmente o DWG.
CONFIRMADO pedido/aplicado: roupeiro embutido após WC, portas para quarto; guarda de vidro somente no lado do hall, sem guarda junto à parede.
EM ESTUDO: geometria uniforme da escada, mobiliário simplificado, cortinados, materiais e iluminação.
Entregáveis: dez vistas do modelo em 3840x2160; caderno de 12 páginas; vídeo 40s, 960x540 a 12fps, planos separados com pequenos movimentos. Não declarar renders fotorealistas finais nem percurso de vídeo contínuo.
Verificação: construção real da cena e asserções dimensionais em check.mjs; inspeção de imagens offline. Interação no browser não testada nesta revisão.
