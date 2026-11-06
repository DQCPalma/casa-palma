# v34 — Exterior, alinhamentos e ligação ao terraço

Novo Master v34 sobre v33 preservado, executado em Blender MCP. Sem fotografias usadas como substituto de renders ou texturas. Addon Poliigon reutilizado (7760, FINISHED); modelação específica em bpy. Materiais de pedra, cerâmica e vegetação existentes, sem compras.

## Medidas e fontes
CAD original 2026.10.15 - RCC - Medidas Duplex Alterado.dxf, através de model/production/floor_geometry.json, escala previamente calibrada. Na imagem final do cliente distinguem-se três varandas e uma floreira no Piso 0.

|Elemento|Handle CAD|Largura|Projeção|
|---|---|---:|---:|
|Varanda 1|8CD132|1,650 m|1,097 m|
|Varanda 2|8CD134|1,639 m|1,097 m|
|Varanda 3|8CD136|1,650 m|1,097 m|
|Faixa floreira P0|8CD138|0,900 m|1,097 m|

Contornos guardados em cad-exterior-P0.json e respetivo diagrama. A planta não define as alturas: lajes propostas de Z=-0,20 a -0,04 m, guarda metálica até Z=0,99 m. Espessuras, desenho da guarda, fixações e capacidades de carga não são validados para execução. Vasos e vegetação são decoração proposta. Não foi criada varanda adicional perante o grande vão da suíte onde o CAD não fornece esse contorno.

Floreira da cozinha: largura 2,166 m do vão P1_V06 (9FB3555C). Projeção 0,650 m baseada na faixa exterior VIF 9FB35681/9FB35688; adaptada à fachada alinhada na v08, que se encontra em Y=3,966 m. Alturas Z=3,45–3,84 m são hipótese visual. A banda exterior do Piso 1 não foi tratada como varanda utilizável. A planta também assinala outra floreira, cujo desenvolvimento permanece fora desta correção específica da janela da cozinha. Não se declara a fachada integralmente validada: alinhamento entre pisos e projeção da cobertura continuam com pendências anteriores.

## Correções de interiores e terraço
TV, pedestal e base centrados em Y=1,2965 m, centro do móvel de 2,689 m. Quadro e relevos na parede posterior alinhados ao mesmo eixo.

Lanterna reposicionada junto à frente do muro/bloco da piscina, no intervalo que antecede o banco em L, centro X=5,36 / Y=-5,20 m. A base fica 3,4 cm afastada da face da piscina, preservando objetos existentes.

Patamar separado V08_THRESHOLD_LANDING arquivado. Laje do terraço prolongada cerca de 20 cm até Y=-2,33835578, face exterior da fachada. Faixa de pedra contínua de ligação e degraus com acabamento de pedra do terraço. Não se deslocou a piscina nem o banco; níveis e alturas da escada mantidos. A peça tinha material V08_V04_sill_stone apesar da aparência de madeira no viewport; foi substituída pela integração geométrica e acabamento solicitado. Encontro construtivo, drenagem e impermeabilização não dimensionados nesta revisão.

## Entrega
Seis previews 1920×1080 Cycles/OptiX, 64 samples e denoise, registo SHA256 em render-log.json. Master independente Casa_Palma_Master_v34.blend e script scripts/blender_exterior_v34.py. Previews de verificação, não aprovação fotográfica final ou projeto de execução.
