# Casa Palma — Duplex · landing page de scroll

Subprojeto de teste de design e visualização. A página abre numa folha de arquiteto e, com o
scroll, as paredes sobem do desenho e a câmara entra na casa divisão a divisão.

**Estado — revisão 5 em avaliação.** [Vídeo](../../docs/duplex-scroll/revisao-5/duplex-revisao-5.mp4) · [Comparativo com o Vizmaker](../../docs/duplex-scroll/revisao-5/comparativo.jpg).
As direções e paragens aprovadas estão em `docs/duplex-scroll/PROPOSTA.md`.

O percurso começa na folha, passa pelo hall e mostra o quarto das crianças, o WC pela
janela e a suite pela parede em frente à cama. Do WC da suite até ao vazio da laje,
a câmara segue uma só curva pelo corredor e pela escada. O piso 1 assenta sobre o piso 0
seguindo a direção A. Do último degrau,
a câmara revela sala e cozinha em conjunto e visita a cozinha, o WC social e o
escritório. No terraço há três paragens: entra e filma à esquerda o banco em L, roda pela
direita até à bancada do grelhador e volta pela esquerda; a rotação continua pela piscina até
ao último plano, com o terraço inteiro e a sala do piso 1 ao pôr do sol.
As paragens, varrimentos e legendas estão em `src/journey.js`.

## Princípio

A planta não é uma imagem. É o master v34 exportado do Blender, cortado a 1,20 m e visto de
muito alto com uma lente muito longa (≈ 1,6°). Subir o plano de corte é o que faz as paredes
crescerem. Cada divisão fica em traço até a câmara lá chegar; depois os materiais varrem-na a
partir da porta.

- Paredes e lajes cortadas: poché negro (faces de trás, em `src/ink.js`).
- Cotas: as 35 cotas DIMENSION reais do DXF, com a linha de cota onde o arquiteto a pôs.
- Direção A: os dois pisos começam lado a lado na folha, como no DXF. O piso 1 assenta sobre o
  piso 0 pela translação de registo do próprio modelo (+11,907 / +1,245 / +2,80 m — hipótese de
  estudo, `docs/RECONSTRUCTION_V02.md`), e as suas cotas viajam com ele.
- Luz de fim de tarde com sol rasante, sombras e preenchimento suave nos vãos. Os candeeiros e
  calhas já modelados iluminam a ilha, a mesa de jantar, a cozinha, o escritório e o quarto
  das crianças. A oclusão calculada no Cycles atua só na luz indireta, suavizada por material,
  com influência residual nos tetos.
- Revisão 5 (aparência calibrada pelas renders do Vizmaker, sem tocar na geometria): grade de
  cor depois do AgX (`GRADE` em `src/ink.js`), fatores de cor e texturas por material (`REV5` em
  `src/main.js`, com travertino CC0 do ambientCG), LED mais fortes, fita LED na escada, luz na
  piscina e entardecer no terraço (céu em degradê, sol e ambiente mais baixos, casa acesa).
  `window.__cp.revealAll = true` mostra todas as divisões com materiais (enquadramentos de base:
  `node tools/record.mjs angles URL pasta --size 2560x1440 [--only 3,7]`).
- Cor: a cor de base de cada material é o albedo que o Cycles calcula a partir dos nós do master
  (`scripts/blender_albedo_duplex_scroll.py`, chave `albedo` em `materials.json`). As texturas
  CC0 só dão veio, trama e relevo, normalizados à média.
- Portas: a porta de entrada abre até à parede do corredor e a de correr do WC das crianças
  recolhe 0,30 m na parede (`setDoorMoves`, no vertex shader). No master estão a meio e o
  percurso atravessava-as. O master não muda.

## Correr

Ficheiros simples, sem build. Servidor local sem cache (o Chrome revalida cada ficheiro e nunca
mistura módulos de versões diferentes):

```bash
git lfs pull   # num clone ou worktree novo: traz os fotogramas Cycles
python apps/duplex-scroll/tools/serve.py 8731
# http://127.0.0.1:8731/
```

`?capture=1` desliga o scroll suave, renderiza com supersampling 2× e usa todas as fontes de luz, e
expõe `window.__cp.render(p)` para gravação. `window.__cp.view(p, pos, dir, fov)` renderiza uma câmara
arbitrária com todas as divisões reveladas (calibração) e `window.__cp.tune({...})` muda a luz.

## Desempenho

Medido na RTX 4090 com ecrã 4K a 150 % e 240 Hz: abre em ~7,5 s e o scroll completo fica com 99 %
dos frames abaixo de 12,5 ms. Antes, abria em 37–53 s e cada frame demorava 31 ms.

- **Luzes:** cada luz custa em todos os píxeis e entra em todos os shaders. Ao vivo, um conjunto
  fixo de 8 luzes de área + 3 de ponto (`makeLightPool`) recebe a cada frame as luzes do master mais
  importantes junto aos olhos, com transições contínuas. O número de luzes nunca muda, por isso nada
  recompila durante o scroll. Nas paragens, a imagem fica a 0,3–3,1 % da versão com as 38 luzes.
- **Só desenha quando algo muda:** parada, a página não usa GPU. A sombra do sol só se refaz quando
  mudam o piso 1, o teto ou a visibilidade do piso 0.
- **Piso 0 escondido no piso 1** (`hideP0` em `journey.js`): fica por baixo da laje.
- **Resolução** (`calibrate`, `governor`): no arranque mede os planos mais pesados e escolhe a maior
  resolução que dá ~120 fps (60 fps num ecrã de 60 Hz). Mede uma vez por frame, para o browser
  nunca bloquear, e demora ~1,2 s; com a GPU ocupada por outro programa arranca a 1× ou menos.
  Durante o scroll desce se a máquina não aguentar e sobe se sobrar margem. `window.__cp.info()`
  mostra a calibração.
- **Perfil leve** em ecrãs táteis (telemóvel, tablet) ou com `?lite`: 4 + 2 luzes, sombra a 2048,
  texturas até 1024 px (as texturas passam de ~390 para ~215 MB na GPU), resolução mínima 0,5× e alvo
  de 60 fps. A gravação nunca o usa.
- **`?diag`** mostra no canto a GPU, o perfil, a resolução e os frames por segundo (para testar noutros
  aparelhos).
- **Sem aceleração gráfica** (WebGL por software: WARP, SwiftShader, llvmpipe): a página mostra um
  aviso com a solução e desenha a 0,5×. Não há afinação que torne o software fluido.
- **Arestas do traço:** `edgeLines` em `ink.js` dá o mesmo resultado que o `EdgesGeometry` do three.js,
  2,7× mais depressa.


## Gerar os assets

```bash
# geometria, materiais e luzes a partir do master (não o grava)
blender -b model/blender/Casa_Palma_Master_v34.blend -S CP_V08_P0 -noaudio \
  --python scripts/blender_export_duplex_scroll.py -- apps/duplex-scroll/assets/model /caminho/texturas

# albedo do Cycles por material (acrescenta "albedo" a materials.json; não grava o master)
blender -b model/blender/Casa_Palma_Master_v34.blend -noaudio   --python scripts/blender_albedo_duplex_scroll.py -- apps/duplex-scroll/assets/model

# cotas, rótulos, zonas das divisões e folha
python scripts/cad/duplex_scroll_plan.py \
  "assets/architecture/cad/2026.10.15 - RCC - Medidas Duplex Alterado.dxf" \
  apps/duplex-scroll/assets/plan.json
```

## Gravar

Captura determinística frame a frame (`window.__cp.render(p)`), depois MP4 pelo FFmpeg
embutido no Blender, sem instalar o ffmpeg. Gravação do checkpoint 1 (PC do projeto, RTX 4090):

```powershell
node tools/record.mjs video http://127.0.0.1:8731/ $env:TEMP\cp-rec\cp1 --frames 480 --hold-start 45 --hold-end 60 --size 1920x1080
& "E:\Apps\Blender-5.2.3\blender.exe" -b --factory-startup -noaudio --python tools/encode_video.py -- $env:TEMP\cp-rec\cp1\frames out.mp4 30
```

Precisa de `playwright-core` fora do projeto (por omissão em `%TEMP%\cp-tools`). No Windows usa o
Chrome em headless com ANGLE sobre D3D11. Num Linux sem GPU: `CHROMIUM=/usr/bin/chromium HEADED=1
ANGLE=gl DISPLAY=:99`.

`--format jpeg` permite uma captura mais rápida e leve para gravações longas. O omisso é PNG.

O MP4 da revisão 4 tem 145,5 s em 1920 × 1080 a 30 fps, incluindo 45 frames iniciais, 4 230 de
movimento e 90 finais. O Blender confirmou os 4 365 frames e descodificou 21 amostras.

O MP4 da revisão 3 tem 145,5 s em 1920 × 1080 a 30 fps. A captura usou 4 230 frames de
movimento, 45 frames de pausa inicial e 90 frames de pausa final. O próprio MP4 foi lido no
sequenciador do Blender e confirmou os 4 365 frames. [Vídeo da revisão 3](../../docs/duplex-scroll/revisao-3/duplex-revisao-3.mp4) · [folha de contacto](../../docs/duplex-scroll/revisao-3/contact.png).

## Bibliotecas e licenças

Em `vendor/`, copiadas dos pacotes npm, sem CDN: three.js 0.187.0 (MIT), GSAP 3.15.1 com
ScrollTrigger (licença GSAP standard, gratuita) e Lenis 1.3.28 (MIT).

Texturas e HDRI: scans **CC0** do Poly Haven, créditos em `assets/tex/CREDITS.json` e
`assets/hdri/CREDITS.json`. As texturas Poliigon do master **não são CC0** e não são
exportadas; usa-se o albedo calculado no Cycles como cor de base.

## Privacidade e publicação

A página mostra uma casa privada. Desde 05-12-2026 o repositório GitHub é público, por decisão do utilizador (sem GitHub Pages).

Por decisão do utilizador (26-11-2026), para a mostrar à arquiteta de interiores, está publicada em
https://casa-palma.duplex-scroll.workers.dev. Desde 05-12-2026, por decisão do utilizador, o acesso é livre (sem palavra-passe); o Worker (`deploy/worker.js`)
serve os ficheiros e marca tudo como `noindex`. Os segredos antigos `SITE_USER`/`SITE_PASSWORD` já não são usados.

```bash
python apps/duplex-scroll/tools/deploy.py                        # publicar a versão atual
python apps/duplex-scroll/tools/deploy.py secret SITE_PASSWORD   # mudar a palavra-passe (stdin)
```

O script copia só `index.html`, `styles.css`, `src/`, `vendor/` e `assets/` para uma pasta temporária
e corre o `wrangler` aí. Não corras o `wrangler` dentro desta pasta: deteta-a inteira como site.
