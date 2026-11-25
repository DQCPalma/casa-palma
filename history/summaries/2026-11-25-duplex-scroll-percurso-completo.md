# Landing page de scroll — percurso completo, 25 novembro 2026

Continuação de `2026-11-25-duplex-scroll-checkpoint-1.md`. O utilizador aprovou o checkpoint 1
(commit `63da3ec`) e pediu o projeto inteiro de uma vez, ficando os ajustes para depois da
revisão global. Sessão no PC do utilizador (RTX 4090), por falta de créditos na cloud.

## O percurso

Folha A2 a 1:50 → paredes a subir → descida até à porta de entrada → hall → quarto das crianças
→ WC das crianças → suite principal → WC da suite → regresso pelo corredor → escada. Na escada,
a direção A: a câmara sobe pelo vazio da laje e vê o piso 0 aberto e já com materiais; o piso 1
levanta-se da folha, onde estava ao lado como no DXF, desliza e assenta a +2,80 m, com as suas
cotas a viajar com ele e a casa a projetar sombra na folha. A câmara desce pelo vazio até ao
topo da escada → sala → cozinha → escritório → terraço, ao pôr do sol, de frente para a piscina.

Cada divisão é desenho até a câmara entrar, e o varrimento de materiais parte da porta por onde
entra. 25 segmentos, todos em `apps/duplex-scroll/src/journey.js`; as passagens seguem as portas
medidas nas paredes construídas V08.

## O que mudou no export e na página

- Vegetação incluída: 40 % dos ramos (escolha determinística por nome), simplificados até ~1 M
  triângulos. Total exportado: 2,17 M triângulos (P0 2,2 MB, P1 7,2 MB).
- Degraus de topo da escada do piso 0 classificados pelo nome, não pela altura.
- Zonas de varrimento do piso 1 (sala, cozinha, escritório, WC social, terraço) em
  `scripts/cad/duplex_scroll_plan.py`; zonas com vários retângulos (terraço em L, escada no hall).
- Sol com sombras: manhã de nordeste no piso 0 (o sol do master), pôr do sol de oés-sudoeste no
  piso 1. Céu em gradiente só no piso 1; nevoeiro da cor do horizonte.
- Materiais da piscina (água, painel de vidro) com receitas próprias.

## Achados do modelo

- **Escada.** O vazio da laje do piso 1 só começa em y = −0,30 m. Antes disso a altura livre sobre
  os degraus é inferior a 1,55 m: a câmara teria atravessado o bordo da laje. Ficou sob a laje
  até ao vazio. Reforça a pendência da escada; o modelo não foi alterado.
- **Teto do piso 1** inclinado até 4,70 m absolutos (1,90 m acima do pavimento).
- **Terraço.** Piscina elevada com água a 3,98 m, frente de vidro a norte, espreguiçadeira a poente,
  sofá em L a nascente, cozinha exterior a norte; pátio livre ao centro, onde a câmara termina.

## Gravação

`docs/duplex-scroll/percurso-completo/duplex-percurso-completo.mp4`: 2370 frames, 79 s,
1920 × 1080, 30 fps, sha256 `F4C09DDCA6A6C6DA7A6E43AFE2A22F8A50C5204FCBAAC5C01710E75871307D3D`.
Captura determinística em 10,3 min, codificação pelo FFmpeg do Blender, verificada por
descodificação. Folhas de contacto: `contact.png` (do vídeo) e `contact-transicoes.png` (meio de
cada segmento).

## Desempenho

RTX 4090 a 1920 × 1080: 0,8 a 8,2 ms por frame. O pior caso é a vista de cima do interlúdio,
com cerca de 4,3 M triângulos contando a passagem de sombras.

## Limites

Estudo de visualização. Luz em tempo real, não Cycles. Texturas CC0 em vez das Poliigon.
Mobiliário simplificado e plantas mais ralas do que no master. Escada, terraço e registo do piso
1 sobre o piso 0 seguem as hipóteses do modelo. Não medido em portáteis.
