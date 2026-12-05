# Landing page de scroll — revisão 3

O utilizador avaliou a revisão 2 em 7,5/10 e pediu mobiliário e texturas mais premium, correção
dos elementos que piscavam nas plantas e paredes e um terraço reduzido a três paragens.

O export do Master v34 passou a preservar todo o detalhe dos grandes grupos de mobiliário e a
respeitar as peças ocultas no render. Sete volumes auxiliares foram excluídos. A cor de base dos
materiais vem do albedo calculado pelo Cycles; os scans CC0 dão apenas detalhe de veio, trama e
relevo. O master, o CAD e a geometria técnica não foram alterados.

As linhas das plantas receberam cobertura subpixel estável e maior separação em profundidade.
As paredes cortadas usam preenchimento contínuo e as máscaras das divisões foram dilatadas para
evitar frestas. Foram também corrigidos os movimentos das portas, o ecrã da TV e a associação de
materiais da cozinha. O percurso completo foi revisto em frames Full HD.

O terraço tem três paragens: banco em L, bancada do grelhador e plano final. Depois da bancada,
a câmara regressa pela esquerda e a piscina aparece durante a rotação contínua até ao fecho com
o terraço e a sala do piso 1.

A captura produziu 4 365 frames em 1920 × 1080 a 30 fps. O MP4 tem 145,5 s e sha256
`2F4E39637B050DD0F30AF57FB39B1C4D80A6334CBE833E3373F6B499A445C6DA`. Foi relido no
sequenciador do Blender, que confirmou os 4 365 frames e extraiu dez amostras distribuídas pelo
ficheiro.

[Vídeo](../../docs/duplex-scroll/revisao-3/duplex-revisao-3.mp4) · [Folha de contacto](../../docs/duplex-scroll/revisao-3/contact.png).
