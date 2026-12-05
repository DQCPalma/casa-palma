# Landing page de scroll — revisão 2

O utilizador deu 6/10 ao primeiro percurso integral e pediu mais detalhe visual, ritmo mais
lento e novos enquadramentos. A revisão tem 35 segmentos. O WC das crianças começa pela
janela. Na suite, a câmara mostra primeiro a parede em frente à cama e depois a cabeceira.
Ao regressar do WC da suite, contorna a porta aberta do hall com a escada à vista.

No piso 1, o percurso chega ao último degrau à direita e contorna o móvel da TV. Sala e
cozinha têm um único varrimento de materiais. Seguem-se a cozinha, o WC social e o escritório.
O terraço passa pelo banco em L, pela bancada do grelhador e pela piscina. O fecho reúne a
piscina, o terraço e a vista para o interior.

O export do master v34 tem 4,30 M de triângulos. Recupera a geometria do mobiliário, com
simplificação dos tecidos simulados em algodão e da vegetação. O Cycles calculou a oclusão
ambiente por vértice e a página combina-a com relevo de texturas CC0 e luz em tempo real.

A captura retomável produziu 4 365 frames em 1920 × 1080 a 30 fps. A descodificação no Blender
confirmou 145,5 s e verificou 22 frames distribuídos pelo MP4. Foi corrigido o cálculo da
extensão do ScrollTrigger após o carregamento do percurso. O teste no Chrome com a roda do
rato confirmou nove paragens da visita.

[Vídeo](../../docs/duplex-scroll/revisao-2/duplex-revisao-2.mp4) · [Folha de contacto](../../docs/duplex-scroll/revisao-2/contact.png).
