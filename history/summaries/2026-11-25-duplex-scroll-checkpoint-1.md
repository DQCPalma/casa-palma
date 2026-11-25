# Landing page de scroll — checkpoint 1, 25 novembro 2026

Subprojeto de teste de design e visualização em `apps/duplex-scroll/`. A ideia, inspirada em
Casa Serra: a página abre numa folha de arquiteto e, com o scroll, as paredes sobem do desenho e
a câmara entra na casa. A técnica foi estudada a partir do vídeo e do README do autor; o código
não foi copiado.

## Decisões

O utilizador escolheu a direção A (os dois pisos lado a lado na folha, como no DXF) e a sua
ordem para o piso 1 (sala, cozinha, escritório, terraço), e deixou a legenda à escolha do
agente. Ver `docs/duplex-scroll/PROPOSTA.md` e `docs/DECISION_LOG.md`.

## O que foi feito

A folha não é uma imagem: é o master v34 exportado do Blender, cortado a 1,20 m e visto de muito
alto com uma lente de 1,6°. Paredes cortadas em poché negro; arestas vivas a tinta; estofados com
preenchimento cinza-quente; as 35 cotas reais do DXF, rótulos, escala gráfica e carimbo A2 · 1:50.

O percurso do checkpoint 1: a folha aproxima-se do piso 0 enquanto o plano de corte sobe de
1,20 para 2,40 m; a câmara desce em dolly-zoom até à porta de entrada, no vão de 0,90 m medido
nas paredes; atravessa a soleira e pára no hall, a olhar a escada e o roupeiro. Só então os
materiais varrem o hall a partir da porta: lacado branco, puxadores em latão, degraus em carvalho.

Gravado em `docs/duplex-scroll/checkpoint-1/duplex-checkpoint-1.mp4`: 585 frames, 1920 × 1080,
30 fps, captura determinística frame a frame no Chrome com a RTX 4090 e codificação pelo FFmpeg
do Blender. O scroll real com Lenis e ScrollTrigger foi testado com a roda do rato, sem erros.

## Ambiente

A sessão passou da cloud do Cloudroom para o PC do utilizador, por falta de créditos. No PC o
export do master demora 3 minutos (na cloud, sob emulação x86, mais de uma hora). O `main` local
foi alinhado com o `origin/main` sem tocar em ficheiros.

## Limites

Estudo de visualização, não aprovação técnica nem execução. Texturas CC0 em vez das Poliigon;
mobiliário simplificado para 26,7 %; folhagem ainda excluída; luz em tempo real sem sombras de
contacto. Escada, terraço e registo vertical P1/P0 seguem as hipóteses do modelo.

## Próximo passo

Revisão do utilizador. Depois, checkpoint 2 (resto do piso 0) e a decisão de realismo: luz em
tempo real melhorada ou luz de Cycles cozida na RTX 4090.
