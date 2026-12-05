# Landing page de scroll — desempenho

O utilizador disse que a página estava muito lenta a abrir e sem scroll em tempo real, e pediu-a
o mais fluida possível. Medido na RTX 4090 com ecrã 4K a 150 % (3840 × 2160 de render), 240 Hz.

Antes: 37–53 s até abrir, 44 s dos quais a compilar shaders; 31 ms por frame em média, picos de
46 ms. A causa principal eram as 38 luzes de área e de ponto do master, presentes em todos os
píxeis e em todos os shaders (~25 ms dos 31). A página também desenhava sem parar, refazia a
sombra do sol (4,2 M de triângulos) a cada frame e desenhava o piso 0 escondido sob a laje.

Correções em `apps/duplex-scroll/src/` (master, percurso, geometria e gravação inalterados):
- Conjunto fixo de 8 luzes de área + 3 de ponto alimentado pelas luzes do master mais importantes
  junto aos olhos, com transições contínuas; a 0,3–3,1 % da versão completa nas 15 paragens.
- Desenho só quando o scroll muda; sombra só quando muda o que a projeta.
- Piso 0 não desenhado no piso 1 (verificado píxel a píxel).
- Resolução calibrada no arranque (1,40–1,45× nesta máquina) e ajustada durante o scroll.
- Arestas do traço 2,7× mais depressa, idênticas às do three.js.
- Corrigido um NaN do percurso que perdia frames em três posições do scroll.

Depois: ~7,5 s até abrir. Scroll completo a 240 Hz: 13 157 frames, p99 12,5 ms, 13 frames acima de
16,7 ms, sem compilações nem tarefas longas. A última medição em 4K, depois dos ajustes finos das
luzes, ficou por repetir porque outro programa estava a usar a GPU; os testes funcionais passaram.

Correção depois da primeira entrega: o utilizador ficou preso em "A afinar para este ecrã" com
"page unresponsive". A calibração fazia ~110 desenhos seguidos sem devolver o controlo ao browser;
com a GPU ocupada por outro programa isso bloqueava vários segundos. Passou a medir um frame de cada
vez, com limite de 4 s e desistência para 1× se a GPU estiver ocupada. Numa janela real do Chrome
abre em ~6,3 s; com outro processo a ocupar a GPU a 96 % abre em 6,6 s sem bloquear e a resolução
sobe sozinha durante o scroll. O servidor local passou a `tools/serve.py`, que pede ao Chrome para
revalidar cada ficheiro e assim não mistura módulos antigos e novos.

Causa de fundo no PC do utilizador: o Chrome tinha a aceleração gráfica desligada e corria o WebGL
no processador (WARP, «Microsoft Basic Render Driver»), a ~1,3 s por frame. Os testes anteriores
usavam um Chrome com a GPU ligada e não o apanharam. A página passou a detetar o renderizador por
software e a mostrar um aviso com a solução. Falta o utilizador ligar a aceleração e reiniciar o
Chrome.
