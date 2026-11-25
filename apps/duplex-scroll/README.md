# Casa Palma — Duplex · landing page de scroll

Subprojeto de teste de design e visualização. A página abre numa folha de arquiteto e, com o
scroll, as paredes sobem do desenho e a câmara entra na casa divisão a divisão.

**Estado: percurso completo (primeira versão integral)**, à espera da revisão do utilizador.
Ver `docs/duplex-scroll/PROPOSTA.md` para as direções, as paragens e as decisões.

Percurso: folha → paredes a subir → porta de entrada → hall → quarto das crianças → WC →
suite → WC da suite → escada → (direção A) a câmara sobe pelo vazio, o piso 1 levanta-se da
folha e assenta sobre o piso 0 → topo da escada → sala → cozinha → escritório → terraço ao pôr
do sol. O percurso está em `src/journey.js` (paragens, portas, varrimentos, legendas).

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
- Luz: luzes de área do master recriadas em three.js, sol com sombras (manhã de nordeste nos
  quartos, pôr do sol de oés-sudoeste no piso 1) e céu que só aparece no piso 1.

## Correr

Ficheiros simples, sem build. Qualquer servidor estático:

```bash
cd apps/duplex-scroll
python3 -m http.server 8731
# http://127.0.0.1:8731/
```

`?capture=1` desliga o scroll suave e expõe `window.__cp.render(p)` para gravação.

## Gerar os assets

```bash
# geometria, materiais e luzes a partir do master (não o grava)
blender -b model/blender/Casa_Palma_Master_v34.blend -S CP_V08_P0 -noaudio \
  --python scripts/blender_export_duplex_scroll.py -- apps/duplex-scroll/assets/model /caminho/texturas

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

Resultado do checkpoint 1: `docs/duplex-scroll/checkpoint-1/`.

## Bibliotecas e licenças

Em `vendor/`, copiadas dos pacotes npm, sem CDN: three.js 0.187.0 (MIT), GSAP 3.15.1 com
ScrollTrigger (licença GSAP standard, gratuita) e Lenis 1.3.28 (MIT).

Texturas e HDRI: scans **CC0** do Poly Haven, créditos em `assets/tex/CREDITS.json` e
`assets/hdri/CREDITS.json`. As texturas Poliigon do master **não são CC0** e não são
exportadas; usa-se a cor média como referência.

## Privacidade

A página mostra uma casa privada. Fica no repositório privado e não é publicada (sem GitHub
Pages) sem decisão expressa.
