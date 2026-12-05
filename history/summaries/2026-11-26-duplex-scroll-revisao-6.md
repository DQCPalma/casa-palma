# CASA PALMA · Visita de scroll, revisão 6 (Cycles) · 26-11-2026

- O utilizador achou que a revisão 5 trazia 95 % do que já existia e só 5 % do fotorrealismo do Vizmaker. Pediu a transposição da visita para o aspeto das renders, com a geometria intacta.
- Decisão: renderizar o mesmo percurso no Cycles a partir do master v34, sem gravar o master, com a câmara exportada da página (`window.__cp.cameraAt(p)`).
- O que faz `scripts/blender_cycles_duplex_scroll.py`:
  - abre as portas como na página;
  - aplica materiais calibrados (travertino, nogueira nos degraus, linho, água turquesa);
  - põe um vidro claro na guarda da escada e estuque na face de baixo da laje sobre a escada;
  - monta o fim de tarde: sol a 6° no azimute da página, céu quente e neblina abaixo do horizonte em vez do falso «mar» do céu do Cycles;
  - torna os LED mais fortes, acrescenta a fita LED da escada e a luz da piscina;
  - usa exposição por zona (piso 0, piso 1 e terraço) e acende o interior quando a câmara está fora.
- A grade é aplicada depois do render, em `apps/duplex-scroll/tools/grade_frames.py`, com um conjunto para o interior e outro para o terraço. Foi ajustada contra as renders do Vizmaker com o passe de IDs de material.
- O Cycles cobre os índices de movimento 486–1794 (hall → escada, até entrar no vazio da laje) e 2421–4229 (topo da escada → fim). A folha inicial, a subida pelo vazio e o interlúdio do piso 1 ficam com os frames three.js da revisão 5. Há transições cruzadas de 18 e 30 frames.
- Pastas, fora do OneDrive (o disco C: tinha 6,6 GB livres):
  - `E:\cp-render\r6\cycles`: frames 1920 × 1080, 64 amostras, cerca de 3,2 s por frame;
  - `E:\cp-render\r6\overlay`: legendas e cabeçalho da página em PNG transparente;
  - `E:\cp-render\r6\web`: WebP 1600 × 900 para a página, ligados por junção a `apps/duplex-scroll/assets/cycles`, que está no `.gitignore`.
- Página: `src/photo.js` sobrepõe os fotogramas Cycles ao 3D nos mesmos troços. Dá prioridade aos fotogramas próximos da posição atual e conserva o resto do percurso em miniaturas. O perfil tátil usa uma imagem a cada dois fotogramas.

## Montagem e entrega

- `E:\cp-render\r6\render.log` termina com `FIM`. Confirmados os nomes dos 3 118 fotogramas Cycles e das respetivas sobreposições. A exportação da câmara ficou em `E:\cp-render\r6\cams.json`.
- `tools/compose_cycles.py` montou 4 365 fotogramas em `E:\cp-render\r6\final`, a partir do Cycles, das sobreposições e da captura Three.js da revisão 5 em `%TEMP%\cp-rec\r5\frames`.
- `tools/encode_video.py` codificou [o MP4 em H.264](../../docs/duplex-scroll/revisao-6/duplex-revisao-6.mp4), com 1920 × 1080, 30 fps e 145,5 s. O Blender releu 22 amostras à resolução nativa. O erro médio RGB por amostra ficou abaixo de 1,57/255. SHA-256 `1666c69840336d340f783fd451f373dce1b0a866732627420bfafd007f5f1bee`.
- `tools/web_frames.py` gerou 3 118 WebP a 1600 × 900 (162 MB) e o manifesto. A [prévia privada](https://ecesndc6hp--8734.cloudroom.run/) usa a cópia em `E:\cp-render\r6\preview\site`, servida na porta 8734 e partilhada pelo Cloudroom Connect. A verificação sem sessão devolveu 401 para a página e para os ficheiros.
- Chrome testado com a roda do rato e em emulação tátil Fold. Foram verificadas 14 posições da câmara contra a exportação, os fotogramas Cycles mostrados nas duas zonas, o regresso à planta e o avanço do MP4 para 140 s. `scripts/verify_assets.py` confirmou os 73 originais inventariados.
