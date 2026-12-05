# Estado atual — Revisão 7 publicada / 5 dezembro 2026

A revisão 7 está publicada em https://casa-palma.duplex-scroll.workers.dev (acesso livre desde 05-12, com noindex) e a app local em `apps/duplex-scroll` serve exatamente a revisão 7 (`python apps/duplex-scroll/tools/serve.py 8731` → http://127.0.0.1:8731/). O GitHub (público desde 05-12) tem o código, os documentos e, via Git LFS, os fotogramas e o MP4 da revisão 7; num clone ou worktree novo corre `git lfs pull`. [Nota](../history/summaries/2026-12-05-revisao-7-publicada.md).

---
# Estado atual — Landing page de scroll · revisão 7 entregue / 27 novembro 2026

[Visita privada no Cloudroom](https://ecesndc6hp--8735.cloudroom.run/) · [Vídeo 1440p](duplex-scroll/revisao-7/duplex-revisao-7.mp4) · [Comparativo do piloto](duplex-scroll/revisao-7/comparativo-piloto.jpg) · [Nota de continuidade](../history/summaries/2026-11-26-duplex-scroll-revisao-7.md).

Em 5 de dezembro foi criada uma cópia local de trabalho em `D:/AI Projects/Duplex`, com o histórico Git, os ficheiros locais e a visita entregue da revisão 7. O GitHub confirmou a visibilidade privada do repositório `DQCPalma/casa-palma` e a ponta da `main` em `64e343c`. [Nota da cópia local](../history/summaries/2026-12-05-copia-local-duplex.md).

O utilizador avaliou a revisão 6 em 8/10, confirmou o percurso e a geometria e pediu mais detalhe, estabilidade entre fotogramas e materiais mais próximos do Vizmaker. A revisão 7 projeta amostras retificadas das imagens de referência sobre os materiais existentes. Foram afinados a pedra do pavimento e da piscina, os tecidos, a madeira e a folhagem. A água ganhou duas escalas de ondulação, absorção e um efeito de luz refratada na pedra submersa.

O Cycles concluiu os 3 118 fotogramas a 2560 × 1440 às 05:49. A produção usa fontes PNG, 96 amostras, Open Image Denoise com albedo e normais e obturador de 0,28 fotogramas. O MP4 tem 4 365 fotogramas a 30 fps e 145,5 s. Foram comparadas 22 amostras, incluindo as três transições, com os PNG da montagem.

A visita serve 3 118 WebP Full HD e 197 grupos de prévia. O Chrome confirmou o percurso nos dois sentidos, as transições, os fotogramas dos dois pisos e o avanço do vídeo para 140 s. O perfil leve foi verificado em emulação tátil do Fold. A visita e os ficheiros exigem sessão do Cloudroom. A revisão está em avaliação como estudo visual.

---
# Estado atual — Landing page de scroll · revisão 6 / 26 novembro 2026

[Visita privada no Cloudroom](https://ecesndc6hp--8734.cloudroom.run/) · [Vídeo Full HD](duplex-scroll/revisao-6/duplex-revisao-6.mp4) · [Comparativo com o Vizmaker](duplex-scroll/revisao-6/comparativo.jpg) · [Nota de continuidade](../history/summaries/2026-11-26-duplex-scroll-revisao-6.md).

A revisão 6 usa Blender Cycles no percurso pelos interiores e pelo terraço. Os 20 enquadramentos do Vizmaker orientaram os materiais, a luz de fim de tarde e a cor. As malhas do Master v34 e a câmara da visita serviram de base. O SHA-256 do ficheiro Blender coincide com o registado na produção v35. As folhas da entrada e do WC infantil assumem a posição aberta na cena de render. As pendências técnicas do Master v34 continuam em aberto.

O vídeo combina 3 118 fotogramas Cycles/OptiX com os troços Three.js da planta, da subida pelo vazio da laje e da montagem do piso 1. O MP4 tem 4 365 fotogramas em 1920 × 1080 a 30 fps (145,5 s). O Blender descodificou 22 amostras para comparação com a montagem. Na visita web, o scroll controla a mesma sequência e as transições entre os dois motores. A navegação foi testada no Chrome com rato e em emulação tátil do ecrã interior do Fold. A revisão 6 está em avaliação como estudo visual.

---
# Estado atual — Landing page de scroll · revisão 5 / 26 novembro 2026

[Prévia privada no Cloudroom](https://ecesndc6hp--8733.cloudroom.run/) · [Vídeo](duplex-scroll/revisao-5/duplex-revisao-5.mp4) · [Comparativo com o Vizmaker](duplex-scroll/revisao-5/comparativo.jpg) · [Decisões](DECISION_LOG.md).

O utilizador gerou 23 renders no Vizmaker sobre os enquadramentos da revisão 4 e pediu uma visita refeita com base nelas, sem mudar a geometria. A aparência foi calibrada material a material contra as renders: grade de cor quente e mais contrastada, estuque e tetos em tom de cal, lacados creme-greige, degraus em nogueira, travertino CC0 em bancadas, WC e terraço, cortinas de linho translúcidas, LED mais presentes (cozinha, cabeceira, TV, escada nova) e terraço ao entardecer com a casa acesa. Objetos inventados pelas renders (mar, guarda de vidro, roupa de cama, livros) foram ignorados. Distância média de cor aos 20 planos de referência: 12,5 na revisão 4 e 8,0 na revisão 5.

O vídeo tem 4 365 frames em 1920 × 1080 a 30 fps (145,5 s); o Blender releu o MP4 e 21 amostras foram comparadas com os frames de origem. A página abriu sem erros no perfil normal e no perfil leve. Continua a ser um estudo visual em tempo real: não tem a iluminação global de uma render fotográfica.

---
# Estado atual — Enquadramentos de base para o Vizmaker / 26 novembro 2026

O utilizador vai gerar renders fotorrealistas no Vizmaker (Nano Banana) e alguns vídeos curtos (Kling, Seedance) como referência de aparência para a revisão 5. Foram exportados da visita da revisão 4 todos os planos que o vídeo cobre, com a mesma câmara: as 14 paragens (início, meio e fim de cada panorâmica), as ligações entre divisões a cerca de um plano por segundo, a entrada, a escada e o interlúdio aéreo. Estão em 2560 × 1440, sem legendas e com todas as divisões já com materiais. [Pasta e instruções](duplex-scroll/vizmaker/LEIA-ME.md). As imagens geradas servirão só para materiais, luz e decoração; a geometria continua a ser a do CAD e do Master v34.

---
# Estado atual — Landing page de scroll · revisão 4 / 26 novembro 2026

[Prévia privada no Cloudroom](https://ecesndc6hp--8732.cloudroom.run/) · [Vídeo](duplex-scroll/revisao-4/duplex-revisao-4.mp4) · [Comparativo de iluminação](duplex-scroll/revisao-4/comparativo.jpg).

O utilizador confirmou que a visita publicada abre no Samsung Fold e avaliou a revisão 3 em 7,5/10. Na revisão 4, a oclusão ambiente pré-calculada passou a atuar só na luz indireta, com peso reduzido em tetos, estuques e lacados. O sol rasante, a luz difusa dos vãos e os emissores das luminárias existentes dão a sensação de fim de tarde. A câmara regressa pelo corredor e sobe a escada numa única curva contínua. A pausa programada durava cerca de 1,3 s no vídeo anterior.

O vídeo tem 4 365 frames em 1920 × 1080 a 30 fps (145,5 s). Foram descodificadas 21 amostras do MP4, incluindo a passagem da escada, visível a partir de 0:58. A visita passou no Chrome com a RTX 4090 e em emulação tátil do ecrã interior do Fold. A abertura da laje do Master v34 continua por validar para execução. A revisão 4 está em avaliação no Cloudroom. O endereço Cloudflare usado pela arquiteta serve a revisão 3.

---
# Estado atual — Landing page de scroll publicada com palavra-passe / 26 novembro 2026

Por decisão do utilizador, a visita está publicada em https://casa-palma.duplex-scroll.workers.dev para a mostrar à arquiteta de interiores. Sem nome e palavra-passe, nenhum ficheiro é servido, e o site não é indexado. Publicam-se só os ficheiros da página (76, ~50 MB), com `apps/duplex-scroll/tools/deploy.py`. As credenciais são segredos do Worker da Cloudflare e não estão no repositório. Verificado de fora: abre em 9,4 s num Chrome real. Em ecrãs táteis a página usa um perfil leve automático (menos luzes, sombra e texturas mais pequenas); `?diag` mostra GPU e fps no ecrã. Telemóvel por testar em aparelho real. Ver [Decisões](DECISION_LOG.md).

---
# Estado atual — Landing page de scroll, desempenho / 25 novembro 2026

O utilizador abriu a página e descreveu-a como muito lenta, sem scroll em tempo real. Medido na RTX 4090 em 3840 × 2160 (ecrã 4K a 150 %): **antes**, 37–53 s até abrir (44 s só a compilar shaders) e 31 ms por frame em média, com picos de 46 ms. **Depois**, ~7,5 s até abrir e, num scroll completo a 240 Hz, 99 % dos frames abaixo de 12,5 ms (13 frames acima de 16,7 ms em 13 157), sem compilações nem tarefas longas durante o percurso.

Causas e correções, sem alterar o master, o percurso ou a geometria:
- As 38 luzes de área e de ponto entravam em todos os píxeis e em todos os shaders (~25 ms de 31). Um conjunto fixo de 8 luzes de área + 3 de ponto recebe, a cada frame, as luzes do master mais importantes junto aos olhos, com transições contínuas e preferência pelo piso da câmara. Nas 15 paragens fica a 0,3–3,1 % da luminância da versão com as 38 luzes. A gravação (`?capture`) continua com as 38.
- A página desenhava sem parar mesmo parada, e a sombra do sol (4,2 M de triângulos) refazia-se a cada frame. Agora desenha só quando o scroll muda e refaz a sombra só quando mudam o sol, o piso 1 ou o teto.
- No piso 1, o piso 0 fica por baixo da laje e deixa de ser desenhado (2–8 ms por frame). Foi comparado píxel a píxel em todo o percurso do piso 1.
- Resolução calibrada no arranque para ~120 fps (na RTX 4090 escolhe 1,40–1,45× em 4K) e ajustada durante o scroll se a máquina não aguentar.
- Arestas do traço calculadas 2,7× mais depressa, com resultado idêntico ao do three.js.
- Erro anterior corrigido: em três posições do scroll o percurso devolvia NaN e o frame perdia-se.
- Causa encontrada no PC do utilizador: o Chrome tinha a aceleração gráfica desligada e desenhava o WebGL no processador (WARP), a ~1,3 s por frame. A página passou a detetá-lo e a mostrar como ligar a aceleração. Pendente: o utilizador ligar «Usar aceleração gráfica quando disponível» e reiniciar o Chrome.
- Correção posterior: a primeira calibração bloqueava a página quando outro programa ocupava a GPU ("page unresponsive"). Passou a medir um frame de cada vez, com limite de 4 s. Em janela real do Chrome abre em ~6,3 s, e não bloqueia mesmo com a GPU a 96 %. O servidor local passou a `tools/serve.py`, sem cache.

Ver [Decisões](DECISION_LOG.md) e `apps/duplex-scroll/README.md`.

---
# Estado atual — Landing page de scroll, revisão 3 / 25 novembro 2026

A revisão 3 parte da avaliação de 7,5/10 da revisão 2. O export web recupera mais detalhe do mobiliário do Master v34, exclui sete peças auxiliares ocultas no render e usa o albedo calculado pelo Cycles como cor de base. As texturas CC0 dão apenas veio, trama e relevo; os lacados, metais, pedra, vidro, água e ecrãs têm respostas próprias. O master e a geometria técnica não foram alterados.

Foi revisto o percurso completo. As linhas das plantas receberam cobertura subpixel estável e maior separação em profundidade; as paredes cortadas usam preenchimento contínuo e as máscaras das divisões foram dilatadas para evitar frestas. A exportação deixou de mostrar volumes auxiliares e as folhas das portas que a câmara atravessava são movidas pelo percurso. O canto do escritório e as plantas dos dois pisos foram verificados em movimento.

No terraço há três paragens: banco em L, bancada do grelhador e plano final. Depois da bancada, a câmara regressa pela esquerda; a piscina entra no campo durante a mesma rotação, que termina com o terraço e a sala do piso 1 visíveis.

A gravação tem 4 365 frames, 145,5 s, 1920 × 1080 e 30 fps. O MP4 foi relido no Blender: confirmou 4 365 frames a 30 fps e dez amostras distribuídas pelo ficheiro foram extraídas para a folha de contacto. Aguarda revisão do utilizador. [Vídeo](duplex-scroll/revisao-3/duplex-revisao-3.mp4) · [Folha de contacto](duplex-scroll/revisao-3/contact.png) · [Decisões](DECISION_LOG.md).

---
# Estado atual — Landing page de scroll, revisão 2 / 25 novembro 2026

A revisão 2 tem 35 segmentos e abranda o percurso, em especial no terraço. A visualização em tempo real recupera o detalhe do mobiliário do master v34, com oclusão ambiente pré-calculada no Cycles e relevo de tecidos, madeira, pedra e estuque. Os tecidos simulados em algodão e a vegetação foram simplificados para a web.

No piso 0, o WC das crianças começa pela janela e a suite pela parede em frente à cama. No piso 1, o percurso começa no último degrau à direita e revela sala e cozinha em conjunto. A câmara passa pela cozinha, pelo WC social e pelo escritório. No terraço, segue do banco em L para a bancada do grelhador e para a piscina. O último enquadramento inclui a piscina, o terraço e o interior do piso 1.

A gravação tem 145,5 s em 1920 × 1080 a 30 fps. A sequência foi verificada no MP4 e a navegação por scroll foi testada no Chrome. Aguarda revisão do utilizador. [Vídeo](duplex-scroll/revisao-2/duplex-revisao-2.mp4) · [Folha de contacto](duplex-scroll/revisao-2/contact.png) · [Decisões](DECISION_LOG.md).

---
# Estado atual — Landing page de scroll, percurso completo / 25 novembro 2026

[Gravação do percurso completo](duplex-scroll/percurso-completo/duplex-percurso-completo.mp4) · [proposta e ajustes](duplex-scroll/PROPOSTA.md) · código em `apps/duplex-scroll/`. Primeira versão integral, a pedido do utilizador depois de aprovar o checkpoint 1: hall, quarto das crianças, WC, suite, WC da suite, escada; a câmara sobe pelo vazio, o piso 1 levanta-se da folha e assenta sobre o piso 0 (direção A); sala, cozinha, escritório e terraço ao pôr do sol. Cada divisão é desenho até a câmara entrar. Sol com sombras, céu no piso 1, vegetação incluída (simplificada). Aguarda a revisão do utilizador. A subida mostrou que a altura livre da escada antes do vazio da laje é inferior a 1,55 m: reforça a pendência registada.

---
# Estado atual — Landing page de scroll, checkpoint 1 / 25 novembro 2026

[Proposta e decisões](duplex-scroll/PROPOSTA.md) · [Gravação do checkpoint 1](duplex-scroll/checkpoint-1/duplex-checkpoint-1.mp4) · código em `apps/duplex-scroll/`. Direção A escolhida pelo utilizador: os dois pisos na folha, lado a lado, como no DXF. A folha é o master v34 exportado do Blender (paredes V08, mobiliário, luzes), cortado a 1,20 m e visto de topo com lente de 1,6°, com as 35 cotas reais do DXF. Checkpoint 1 feito e gravado: folha, paredes a subir, descida até à porta de entrada (vão de 0,90 m) e hall, onde os materiais varrem o desenho a partir da soleira. Estudo de visualização, não aprovação técnica; texturas CC0 em vez das Poliigon; folhagem ainda excluída; luz em tempo real sem sombras de contacto.

---
# Estado atual — Cruzamento do terraço / 25 novembro 2026

[Cotas do terraço cruzadas nos dois sentidos](TERRACE_CROSSCHECK_2026-11-25.md). As quatro cotas CAD do terraço e as 85 cotas extraídas do modelo concordam abaixo de 1 mm; o contorno da laje bate nos quatro cantos dentro de 0,51 mm. O contorno do terraço está certo: as divergências de `model/terrace-plan/LEIA_ME.md` são da piscina e do bloco, não da laje.

Correção à nota de 24-11: as paredes comparadas eram a pegada CAD de referência `V03_CAD_*`, não a arquitetura construída. A ligação em falta foi feita — no piso 0 as paredes construídas `V08_CAD_*` são idênticas em XY à referência (0,00 mm) e o corredor de 1,1100 m foi remedido nelas; no piso 1 a geração construída é a referência transladada em (+11,907, +1,245) m, com diferenças até 110,7 mm. Ver [CAD_VALIDATION_2026-11-24.md](CAD_VALIDATION_2026-11-24.md).

O terraço assenta sobre a faixa «Circulação 13.91 m²» do piso 0, que o modelo não tem: 5553 instâncias nessa faixa, todas a z ≥ 3 m, nenhuma ao nível do piso 0. Pendente reforçado, não resolvido.

---
# Estado atual — Validação CAD / 24 novembro 2026

[Cotas e geometria por piso verificadas](CAD_VALIDATION_2026-11-24.md). Escala do DXF **medida** em 1 unidade = 1 metro contra os rótulos de área do próprio desenho; o `$INSUNITS=4` do cabeçalho está errado. As 35 cotas foram localizadas e classificadas: 12 no piso 0, 23 no piso 1. Registo CAD→master por um único ajuste comum aos dois pisos. Paredes do modelo e do CAD coincidem com desvio mediano de 0,2 mm. Corredor do piso 0 confirmado a 1,1100 m contra a cota CAD de 1,11001 m. Fica por esclarecer uma faixa de ~9 × 4,2 m rotulada «Circulação 13.91 m²» presente no CAD do piso 0 e ausente do modelo, provavelmente área comum do edifício. Nenhum ficheiro de desenho ou o master foram alterados.

---
# Estado atual — Visita v35 / 6 novembro 2026

[38 imagens Full HD](../model/visual-v35/index.html) do Master v34, Cycles/OptiX, quatro por espaço e duas por WC. [Evidência e limites](OVERVIEW_V35.md). Correções v34 preservadas e versionadas.

---
# Estado atual — Master v34 / 28 outubro 2026

[Galeria exterior e correções](../model/visual-v34/index.html) · [Medidas, fontes e limites](CHANGES_V34.md). Três varandas CAD, floreiras P0 e cozinha, TV/quadro centrados, lanterna junto à piscina e ligação do terraço em pedra. Alturas exteriores propostas; fachada integral ainda não validada.

---
# Estado atual — Master v33 / 28 outubro 2026

[Galeria das correções](../model/visual-v33/index.html) · [Alterações e limites](CHANGES_V33.md). Dez previews Full HD Cycles/OptiX. Portas brancas, roupeiro voltado ao hall, frentes da suíte alinhadas, duche principal invertido, móvel TV entre postes, bancos recuados sob o balcão, remate da cozinha e lanterna junto ao banco. Visita integral anterior preservada em v32.

---
# Estado atual — Master v32 / 28 outubro 2026

[Visita completa: 38 renders Full HD](../model/visual-v32/index.html) · [Alterações e limites](CHANGES_V32.md). Guarda de vidro em L proposta a 1,10m, TV apoiada no móvel e cadeiras aproximadas 18cm. Renders Cycles/OptiX concluídos e inspecionados; quatro vistas por espaço e duas por WC.

---
# Estado atual — Master v31 / 28 outubro 2026

[Galeria v31](../model/visual-v31/index.html) · [Correções verificadas e limitações](CHANGES_V31.md). Cinco previews Full HD. Cozinha contínua em L, beliche encostado, roupeiro infantil branco/preto e hall rematado. Secções seguintes históricas.

---
# Estado atual — Master v30 / 28 outubro 2026

[Galeria v30](../model/visual-v30/index.html) · [Alterações e limitações](CHANGES_V30.md). Cinco previews Full HD verificadas. As secções seguintes são históricas.

## 28-10-2026 — v30: beliche e carpintarias corrigidos

Beliche v29 substituído e arquivado: escada à direita na vista frontal, junto à janela (Y positivo), cinco degraus com frentes, puxadores e caixas interiores de gaveta. Arco superior contínuo, painéis com perfurações reais em losango, veio horizontal, cortinas altas pregueadas, colchas e prateleiras. Acesso da escada ao nível superior aberto na lateral. Poliigon 7760 reutilizado pelo addon (FINISHED), tecidos derivados dos materiais existentes; sem compras ou fotografias usadas como texturas. A fotografia continua referência visual, não levantamento dimensional.

Novo roupeiro infantil no recuo à direita da entrada: envelope X7,995–8,60 / Y−0,90–1,162 / Z0,04–2,485m; seis portas, prateleiras, varões e gavetas interiores. A porta do quarto aberta cobre parte das frentes, como se vê na preview: requer fechar a porta para acesso a esses módulos; compatibilização de ferragens e movimentos pendente. Quadro antigo sobre as portas retirado. Candeeiro central reduzido e reposicionado sobre a zona livre; decoração antiga sem suporte arquivada.

Armários do hall reconstruídos segundo os degraus existentes, com 12mm de folga nominal inferior. Retorno alto até Z2,485m, deixando 15mm de remate ao teto de 2,50m. Escada arquitetónica não alterada; as suas pendências históricas continuam.

Aparadores da sala: largura efetiva medida 1,05m em ambos, antes 0,75m; deslocação de 15cm para dentro da sala, profundidade mantida, encastramento aproximado 9cm face à parede Y3,8156. Nichos Boolean e saliências da v20 alargados reversivelmente; solução da parede permanece proposta, não detalhe estrutural aprovado.

Master independente Casa_Palma_Master_v30.blend; galeria visual-v30 com cinco previews nativas Cycles/OptiX 1920×1080, 64 samples e denoise. Ficheiros e SHA256 verificados. Não declarados perfeitos ou finais aprovados. Dimensões do beliche, resistência, guardas, acessos, ferragens e circulação são estudo a validar antes de fabrico. Conservados todos os masters anteriores. Nenhum asset binário novo em assets/.

---
# Estado atual — Master v29 / 28 outubro 2026

Master e galeria mais recentes: `model/blender/Casa_Palma_Master_v29.blend` e `model/visual-v29/index.html`. Nove previews Full HD verificadas. [Alterações e limitações](CHANGES_V29.md). As secções abaixo são históricas.

## 28-10-2026 — v29: beliche, arrumação e inversão da suíte

Confirmação expressa do cliente: «Sim, cabeceira na parede da cómoda». Cama rodada 180° para a parede da antiga cómoda; parede oposta recebe composição de roupeiros e TV. Linguagem comum de carvalho claro, frentes claras e nichos iluminados. Tapete novo sob a cama. Mobiliário substituído preservado numa coleção arquivada não ligada às cenas; masters anteriores intactos.

Beliche encostado à parede esquerda do quarto das crianças, substituindo cama e berço: arco, painéis com perfurações reais, cortinas, prateleiras, iluminação e escada lateral com frentes de gavetas. Retirada a cadeira da sala junto às escadas. Acrescentados tapetes no hall de entrada e corredor. Armários superiores da cozinha prolongados na parede de fundo e no retorno esquerdo até à cobertura existente, com folga geométrica mínima medida de 0,025 m.

Blender MCP executado; addon Poliigon devolveu FINISHED para o carvalho 7760, com reutilização dos materiais existentes. Sem compras ou novas fotografias usadas como texturas. Master: model/blender/Casa_Palma_Master_v29.blend. Nove previews nativas 1920×1080, Cycles/OptiX, 64 samples com denoise, galeria model/visual-v29/index.html e registo SHA256.

Limites: adaptação visual às dimensões do modelo, não réplica dimensional dos produtos fotografados nem projeto de fabrico. Passagem nominal ao fundo da cama 0,66 m; roupeiros da parede TV com profundidade exterior 0,51 m, organização interior e abertura de portas por compatibilizar. Topo da carpintaria da suíte 2,47 m. Beliche com envelope 1,035×2,60×2,41 m, incluindo escada, e topo a 2,43 m: acesso, guardas, aberturas e construção carecem de validação especializada antes de execução. As novas frentes de cozinha são geometria visual; ferragens e compartimentação interior não detalhadas. Previews de estudo, não renders finais aprovados. Mantêm-se pendências arquitetónicas das versões anteriores.

---
# Estado de retoma — 26 outubro 2026 (Master v16)

**Versão mais recente confirmada:** `model/blender/Casa_Palma_Master_v16.blend`; galeria `model/visual-v16/index.html`. O modelo incorpora o mobiliário conceptual da v15 e as sucessivas revisões da piscina e dos vãos. **Não está aprovado como projeto de execução, render fotográfico final ou walkthrough definitivo.**

- **Última alteração v16:** janelas do escritório `P1_V09` e `P1_V11` com peitoril 1,07 m, altura 0,88 m, topo 1,95 m, larguras CAD mantidas (1,115 m e 1,585 m); janela `P1_V10` junto à escada permanece até ao chão. Ver `history/summaries/2026-10-26-office-v16.md` e `model/visual-v16/geometry.json`.
- **Evidência visual v16:** apenas duas previews Cycles/OptiX, de sala e escritório, 1920 × 1080; `model/visual-v16/render-log.json`. Não existem novos 4K finais aprovados nesta revisão.
- **Mobiliário v15:** biblioteca autoral com 16 conjuntos, em `model/blender/Casa_Palma_Furniture_Library_v15.blend`; `docs/FURNITURE_V15.md`. Dimensões de produto e circulação ainda carecem de confirmação.
- **Piscina e terraço:** sequência v09–v13 integra banco único, lounge lateral, almofadas na faixa posterior de 40 cm, vegetação e canteiros no topo do bloco. Zonas de água **nominais** não equivalem a medidas livres: estrutura, impermeabilização, cargas, drenagem e segurança por validar.
- **Principais pendências:** compatibilização CAD/escada/altura no acesso ao terraço; revisão técnica das medidas e equipamentos; renders finais por divisão com aprovação; vídeo contínuo e visualizador 3D final autónomo; importação das mensagens literais do chat DUPLEX. Ver `docs/WORKPLAN.md` e `docs/CHAT_EXPORT.md`.
- **Atenção à nomenclatura:** `model/web-v16/` representa a **recuperação da visita web histórica v1.6**, não a entrega web final do atual Master v16.

A cronologia histórica encontra-se preservada abaixo. Priorizar esta secção ao iniciar novas sessões. Resumo de handoff: `docs/CONTINUITY_2026-10-26.md`.

---

# Revisão v08 — 25 outubro 2026

- v07 preservada como estudo; a entrega integral ainda não estava concluída. Galerias v07/v08 produzidas nesta sessão.
- v08 corrige cobertura a 2m nas duas fachadas, alinha a fachada oposta e iguala altura/peitoril das cinco janelas, mantendo larguras CAD conforme confirmação do cliente.
- Piscina substituída por conjunto com frente transparente, banco submerso, estofos e lounge adaptado ao L; implantação deslocada +0,70m em Y como proposta reversível.
- 28 previews e seis estudos 4K nativos produzidos na v08; asset Blender independente da piscina.
- Medições reais em `model/visual-v08/verification.json`; renders e hashes em `render-log.json`. Estudos 4K não são aprovação final.
- Galeria: `model/visual-v08/index.html`. Relatório e limitações: `VISUAL_V07_V08.md`. Escada, circulação, estrutura, alturas de obra e qualidade fotográfica global continuam pendentes.

# Edição visual v06 — 21 outubro 2026

- Master v06 independente, 24 enquadramentos cobrindo todos os espaços; seis estudos 4K nativos Cycles/OptiX.
- Galeria local `model/visual-v06/index.html` com pisos, ampliação, downloads e comparação v04/v05/v06.
- Mobiliário, têxteis, WCs, arte e vegetação refinados; nenhum render marcado como final aprovado.
- Permanecem escada, altura no acesso ao terraço, remates de vãos, produtos exatos e detalhes construtivos. Ver `VISUAL_V06.md`.

# Estado atual — 21 outubro 2026

## Master v05 — primeira produção e pilotos, validação incompleta

- Novo master v05 guardado via MCP, originais preservados. Matriz com 82 entradas e biblioteca A/B/C.
- P1_V08 regressa ao plano CAD recuado; largura 3.78 m e abertura útil nominal 1.91 m verificadas. Continua conflito de 1.64 m sobre patamar exterior.
- Riga interior/deck, Neolith tipo nas bancadas, piscina 3 × 2 × ~0.72 m, detalhes de cozinha, vegetação e estofos.
- Três pilotos Cycles OptiX 1600 × 900 inspecionados. Não são apresentação premium final.
- Relatório `INTERIORS_V05.md`, galeria `model/interiors-v05/index.html`. WCs, acabamentos exatos, móveis, equipamentos e compatibilização permanecem pendentes.

# Estado atual — 21 outubro 2026

## Master v04 — cobertura/vãos corrigidos, conflito vertical pendente

- Novo `Casa_Palma_Master_v04.blend` guardado via Blender MCP; v03 preservada.
- Cumeeira reconstruída paralela às fachadas, perfil 2/3/2 m, faixa técnica e fechos superiores; alturas de estudo.
- Treze vãos diferenciados, caixilharia antracite, vidro com espessura, 14 recortes booleanos reversíveis e testes de abertura.
- Grande vão levado à linha exterior, deslocamento 0,855 m, mantendo largura CAD 3,78 m. Divergência com símbolo CAD registada.
- **Não validado:** cliente confirmou 2 m acima da sala; com patamar hipotético +0,36 m ficam apenas 1,55 m úteis. Corte e teste assinalam a falha. Escada/patamar e guarda exterior também pendentes.
- 32 pegadas CAD preservadas (diferença de área zero), imagens inspecionadas e pilotos Cycles atualizados.
- Relatório `ARCHITECTURE_V04.md`; galeria local `model/architecture-v04/index.html`. Não declarar arquitetura v04 concluída.

## Master v03 — híbrido e pilotos executados

- Novo `model/blender/Casa_Palma_Master_v03.blend`, criado e guardado via Blender MCP; originais preservados.
- 446 malhas web copiadas, 32 componentes CAD preservados e 13 vãos representados; 13 malhas do roupeiro infantil ficam apenas na coleção de revisão.
- Pisos mobilados, duplex, cobertura hipotética, overlays CAD e comparação de quatro etapas em `model/hybrid-v03/index.html`.
- Verificação independente de matrizes, malhas e materiais concluída; 64 entradas dos manifestos anteriores preservadas.
- Sala/cozinha: cinco materiais PBR procedurais, 33 malhas refinadas e dois pilotos Cycles GPU 1280 × 900 executados. Não são renders finais.
- Pendentes: escada/patamares, níveis, fecho da cobertura, detalhes de vãos, guarda do terraço, quarto infantil e revisão dos nove pares candidatos a interferência.
- Relatório: `HYBRID_V03.md`. A arquitetura e a implantação continuam provisórias onde indicado.

## 21 outubro — migração do modelo web

- Importação v1.6 executada via Blender MCP: 647 malhas individuais, 47 materiais e cinco texturas.
- Ficheiro novo `Casa_Palma_Web_v16_Imported.blend`, JSON estruturado e GLB interoperável.
- Comparação de 132.240 vértices com exportador histórico sem diferenças; limites Blender conferidos.
- Ambos os pisos e interiores renderizados e comparados com o website original local.
- Integração CAD/híbrido e pilotos Cycles executados como estudo v03 (ver acima). Relatório da importação `WEB_V16_MIGRATION.md`.

## Reconstrução revista — v02

- Criado e verificado via Blender MCP `Casa_Palma_3D_Production_v02.blend`.
- Motor de paredes por faces paralelas, contornos e encontros revistos; três blocos de janelas recuperados.
- Cobertura das linhas `_PAREDES` no âmbito analisado: P0 99,95%, P1 99,46%; não representa conclusão do apartamento.
- 67 componentes verificados, 13 representações de vãos, cinco passagens testadas; alturas sempre provisórias.
- Produzidas comparações CAD, vistas superiores, axonometrias, duplex, cobertura hipotética e mapa de pendências.
- Escada contínua, alinhamento vertical, vergas/peitoris e compatibilização integral das revisões continuam pendentes.
- Relatório e reprodução: `RECONSTRUCTION_V02.md`. A primeira produção abaixo permanece como registo histórico.

## Produção ligada ao Blender MCP

- `Casa_Palma_3D_Production.blend` criado, preservando os originais.
- Duas plantas orientadas e separadas: 370 trajetórias P0, 251 P1; 35 cotas.
- Escala de modelação calibrada: 1 unidade CAD = 1 m; não é aprovação as-built.
- Primeiros dez volumes de contornos CAD fechados; alturas F05/F06 ainda hipotéticas.
- 54 ramos abertos por rever; alinhamento vertical, vãos e cobertura pendentes.
- Plantas e volumes parciais renderizados e inspecionados; relatório `PRODUCTION_2026-10-20.md`.

## Recuperação anterior

- Fonte original v1.6 e sete versões Git recuperadas: `apps/legacy-site/` e `history/source/site-history.bundle`.
- DXF integral arquivado; manifesto de 72 assets verificado.
- Master Blender preservado (98.297 objetos); referência 2D leve criada e reaberta (11 objetos).
- Dez JPGs 3840×2160, PDF 12 páginas e vídeo 40 s / 960×540 / 12 fps recuperados e inspecionados tecnicamente. Entregas de estudo.
- Testes lógicos da visita passaram; WebGL, mudança de piso e ponto do terraço testados localmente.
- Pendente: cotas associadas por piso, unidades, níveis/alturas, geometria final, FF&E, renders premium e vídeo contínuo.
- GitHub privado confirmado. Site histórico reportado como público; sem novas publicações ou alterações de acesso.
- Relatório e plano: `AUDIT_2026-10-20.md`; utilização: `BLENDER_QUICKSTART.md`.

---

## Registos anteriores (históricos, superados onde indicado acima)

# Estado do projeto — 19 outubro 2026

| Frente | Estado | Evidência / próxima ação |
| --- | --- | --- |
| Plantas, CAD e documentos base | **Arquivados parcialmente** | 37 anexos originais + 34 fotografias extraídas no `assets/`, com checksum. Há outras imagens/mensagens possíveis no chat a importar. |
| Moodboard Casa Palma | **Aprovado como direção estética** | Caderno Visual v1 e decisão do utilizador. |
| Visita web publicada | **Referência externa existente** | `https://casa-palma.diogocpalma.chatgpt.site`, revisão v1.5 descrita no chat anterior. Fonte não exportada. |
| Código-fonte exato da visita publicada | **Por recuperar** | Fornecer ficheiros do editor / export de código. O scaffold atual é novo e independente. |
| Cotas e geometria | **Por validar** | DWG de 15/10 recuperado, mas não reconciliado na sessão com o modelo 3D. |
| Renders conceptuais | **Arquivados em estudos e imagens** | Não são renders finais 4K à escala CAD. |
| Modelo 3D final e walkthrough em vídeo | **Por produzir/verificar** | Não confundir com protótipo web provisório. |
| Histórico literal do chat | **Por importar** | Há resumo contextual, mas faltam as mensagens originais exatas. |

## Bloqueios imediatos

1. Importar o **ChatGPT Data Export** do chat DUPLEX (ver `CHAT_EXPORT.md`).
2. Obter o **código-fonte da visita v1.5**, não apenas o URL publicado.
3. Converter/interpretar o DWG de 15/10, comparar cotas reais de ambos os pisos e rever correções pendentes.
4. Revalidar todas as alterações com a equipa de arquitetura / construtor; não tomar o modelo como projeto de execução.

## Dados de arquivo

- Data de captura: 19-10-2026.
- Ficheiros originais recuperados: **37 originais + 34 fotografias extraídas**; fotografia de obra incluída em ZIP com **34 entradas**.
- Integridade: `python scripts/verify_assets.py`.
- Inventário: `assets/MANIFEST.json`.

## Atualização — 20 outubro 2026: inspeção DXF

- DXF 2D de 15/10 fornecido no chat e inspecionado: **1.003 entidades, 101 layers, 35 cotas**. Relatório em `data/cad/2026-10-15-inspection.json` e script em `scripts/cad/inspect_dxf.py`.
- O DWG original da mesma revisão já estava arquivado em `assets/architecture/cad/`.
- **DXF integral: upload pendente** (não foi carregado no GitHub nesta atualização); ver `docs/CAD_PIPELINE.md`.
- Alerta de escala: cabeçalho em milímetros, medidas brutas com aspeto de metros. Separação por piso, validação arquitetónica, modelo Blender e renders continuam pendentes.

## 25-10-2026 — v09: piscina e janelas revistas pelo cliente

- Zonas transversais: 0,24 + 2,40 + 1,00 + 0,24 = 3,88m. A faixa lateral inclui os 0,60m originais mais 0,40m novos, à direita na vista frontal.
- Profundidade: 0,20m plantas + 0,40m faixa posterior + 2,00m piscina = 2,60m.
- Estas são zonas nominais. A condição exterior3×2m / água2,4×2m / faixa0,6m não comporta paredes de espessura positiva. Modelo usa paredes provisórias de8cm dentro das zonas: água livre2,24×1,84m. Não declarar2,4×2m líquidos validados; requer desenho de fabrico.
- Alturas dos bancos, espessuras, vidro, fixações e drenagem são propostas visuais reversíveis, sem dimensionamento estrutural. A faixa posterior de40cm não é uma espreguiçadeira de profundidade integral.
- Cinco janelas opostas ao terraço: topo1,95m mantido; altura0,60m; peitoril1,35m; largurasCAD mantidas. Substitui a altura1,60m da v08.
- Masterv08 preservado; novo Masterv09 e cena isolada de revisão. Fotografia real arquivada com SHA256. Previews Cycles efetivamente executadas; não são renders finais aprovados.

## 25-10-2026 — v10: banco único, espreguiçadeira e vegetação

- Cliente pede um só degrau/banco à direita e patamar restante à altura do topo da cuba. Modelado banco a45cm do pavimento, profundidade45cm (hipóteses de ergonomia), patamar contínuo a87cm do pavimento. Sem validação de acesso/segurança.
- Retiradas almofadas soltas; espreguiçadeira lateral modelada com estrutura, ripas, pernas, articulações e colchão. Modelo autoral, sem assets de terceiros.
- Vegetação lateral mais densa, alvo20cm acima da cuba. Parede traseira2,50m acima do pavimento do terraço e vegetação alta de ocultação, conforme pedido; espessura da parede, espécies, raízes e rega por validar.
- Segunda espreguiçadeira pendente: faixa posterior40cm versus largura de mobiliário70cm. Solicitada decisão entre balanço30cm sujeito a engenharia ou aumento da plataforma para70cm com redução da piscina. Não executada sem escolha.
- Masterv09 preservado. Dimensões nominais/livres da piscina e janelas permanecem como na v09. Previews são estudos, não aprovação final.

## 25-10-2026 — v11: almofadas posteriores, faixa40cm mantida

Cliente cancela a espreguiçadeira posterior e escolhe puffs/almofadas sem aumentar a faixa de40cm. Aplicadas três almofadas de assento autorais72×36×11cm, com costura e enchimento, cabimento verificado nas malhas. Mantidos banco único, espreguiçadeira lateral, piscina, janelas e vegetação. Resolvida a decisão de implantação pendente na v10; validação construtiva geral permanece pendente. Masterv10 preservado; Masterv11 e três previews Cycles1080p executados.

## 25-10-2026 — v12: canteiros integrados no topo do bloco

Cliente pede bloco contínuo encostado aos três limites, com canteiros laterais/traseiro apenas no topo. Executados volumes exteriores nas faixas24cm laterais e20cm traseira, até ao perímetro3,88×2,60m. Superfície da terra a3,98m, bordo a4,03m: desnível visível5cm verificado. Vegetação lateral remapeada para nascer neste nível e subir cerca20cm acima do bordo; vegetação traseira alta mantida junto à parede2,50m. Preservados piscina, almofadas na faixa40cm, banco único, espreguiçadeira lateral e janelas. Não inferidas alturas das paredes laterais: o bloco chega aos planos-limite do terraço. Volumes são envelope visual, não solução maciça estrutural; raiz, substrato, drenagem, impermeabilização e cargas pendentes. Masterv11 preservado; três previews Cycles1080p executados na v12.

## 25-10-2026 — v13: duplex integrado e janela da cozinha alinhada ao balcão

Confirmada presença dos338objetos da piscina v12 na cena principal CP_MASTER_V13_DUPLEX, através da coleção partilhada do Piso1. Produzidas vistas Cycles do terraço integrado, duplex global e cozinha. Não se trata apenas da cena isolada de inspeção. Janela P1_V06 junto ao balcão de madeira: base ajustada ao tampo existente, z3,87m/1,07m acima do piso; topo mantido1,95m; altura resultante0,88m. LarguraCAD mantida. Restantes janelas mantêm60cm: não foram abrangidas por este alinhamento específico à cozinha. Altura do balcão medida no modelo, não validada por levantamento. Masterv12 preservado; novo Masterv13. Integração visual confirmada, sem declarar validação estrutural ou arquitetónica final.

## 25-10-2026 — v14: cinco janelas com altura e peitoril da cozinha

Pedido aplicado à fachada oposta ao terraço: P1_V06/V12/V13/V07/V10 com altura0,88m, peitoril1,07m e topo1,95m sobre o piso. LargurasCAD preservadas conforme decisão anterior expressa. Verificados os vértices das cinco caixilharias, não apenas parâmetros. Piscina e restantes elementos do duplex mantidos. Masterv13 preservado, novo Masterv14; previews Cycles de fachada e cozinha executados. Cotas relativas ao modelo, sem validação de obra.

## 26-10-2026 — v15: mobiliário das referências e janela das escadas

- Janela junto à escada identificada comoP1_V10 pelo alinhamento ao eixo da escada x10,35m; base ao piso doP1, topo1,95m e larguraCAD mantidos. Restantes quatro janelas preservadas.
- Criados e integrados16conjuntos: secretária; sofá; mesa de centro; tapete com fibras geométricas; cadeirão de madeira; dois aparadores iguais; ilha; cama/cabeceira têxtil; duas mesas de cabeceira; cama Montessori; berço; três conjuntos móvel/espelhoWC.
- Mesas Kuben e aparadores Unda interpretados a partir das fotografias, sem afirmar réplicas dimensionais. Dois aparadores sob janelas centrais, com dimensões iguais verificadas. Berço fechado no modelo, sem copiar a frente aberta da fotografia; modelo visual, não produto certificado.
- Ilha mantém implantação compacta existente e pedra sinterizada/tipoNeolith; móveisWC mantêm MDF hidrófugo lacado e tampos existentes. Referência estética não substitui materiais do construtor.
- Correções deQA: almofada antiga suspensa retirada; cama Montessori com recortes geométricos; espelhos colocados à frente do suporte; monitor antigo que atravessava o pilar retirado; tapete adensado.
- Masterv14 preservado; Masterv15 e biblioteca de mobiliário em coleções separadas. Catálogo, fontes comSHA256 e previews por divisão. Fotografias não usadas como texturas nem redistribuídas.
- Limites: dimensões de mobiliário são propostas ajustadas ao modelo, não fichas de fabricante; qualidade visual e circulação completa ainda por validar; geometrias herdadas de arquitetura mantêm pendências anteriores. Sem novos renders4K finais.

## 26-10-2026 — v16: janelas do escritório

Corrigidos P1_V09 e P1_V11 para peitoril1,07m, altura88cm e topo1,95m, iguais às janelas sobre os aparadores. LargurasCAD mantidas1,115m e1,585m. Dimensões verificadas nos vértices. Mantida a exceção P1_V10 junto à escada, até ao chão. Piscina e mobiliário v15 preservados; Masterv15 preservado; novo Masterv16 e previews Cycles de escritório/sala.

## 26-10-2026 — Suíte v17 / referência do cliente

Cama com cabeceira bouclé, banco com pés de carvalho, cómoda de seis gavetas, cadeirão curvo, duas mesas de cabeceira, tapete com malha de fibras e quadro em relevo modelados e integrados no Masterv17. Roupa de cama, manta/franjas e candeeiros revistos. Preservados arquitetura, roupeiro, piscina e janelas v16.

Poliigon usado efetivamente: aquisição gratuita e download pelo addon dos assets7827 (bouclé),7760 (carvalho) e7442 (chenille), importados pelo operador `poliigon_material`, resolução4K. Custo0créditos. Biblioteca externa `C:/Users/DIOGO/Poliigon/Library`; texturas não incluídas no Git. Guardar essa biblioteca para reutilizar o projeto. Não foram usados pixels da fotografia como texturas.

As dimensões das peças são propostas de implantação. A referência tem arquitetura diferente; não foram inventados os dois vãos altos da imagem. Folga nominal banco/cómoda56cm: layout compacto ainda não aprovado em circulação. Modelos e renders são interpretações visuais; não declarar equivalência perfeita à fotografia, execução certificada ou renders finais aprovados. Fontes, envelopes e hashes em `model/visual-v17/`.

## 26-10-2026 — Quarto das crianças v18

Referência do cliente: `quarto das crianças.png`. Modelados cama em casinha, berço, dois puffs (bouclé e trama de cordão), prateleiras e livros com capas autorais, peluches/coelhos, cesto entrançado, blocos com tabuleiro, arco-íris, ovelha de baloiço, elefante de madeira, tapete com fibras, dois quadros, mesa/candeeiro em cogumelo e suspenso de papel. Mobiliário integrado no Masterv18; suítev17, piscina e arquitetura preservadas.

Addon Poliigon usado para reimportar/reutilizar os materiais4K7827 e7760; chenille7442 da biblioteca já licenciada, com derivação terracota. Custo adicional0créditos. Biblioteca local externa `C:/Users/DIOGO/Poliigon/Library`, sem texturas redistribuídas no Git. Livros/arte são geometrias autorais; a fotografia não foi aplicada como textura.

QA em previews: deslocadas prateleiras que cruzavam um vão; corrigida interseção manta/edredão; retirada arte antiga; berço afastado da parede e reposto no envelope anterior (aprox7,08–7,82mX;0,98–2,36mY). Separação lateral nominal cama/berço77cm, sem certificação integral de circulação. Colchão sem peluches no berço; brinquedos decorativos fora dele.

Limites: disposição adaptada ao CAD, não réplica da arquitetura da fotografia. Móveis/brinquedos são modelos visuais e dimensões propostas, não produtos certificados nem desenhos de fabrico. Qualidade visual ainda não equivale integralmente à fotografia; renders classificados como previews, sem aprovação final. Reproduzir a partir do Masterv17 com scripts `blender_children_v18.py`, `blender_children_qa_v18.py`, `blender_children_clearance_v18.py`, `blender_render_v18.py`.

## 26-10-2026 — Sala e cozinha v19

Master v19 derivado do v18, preservando quartos, piscina e arquitetura. Criados sofá modular com chaise, almofadas e manta, mesa oval e mesa lateral canelada, tapete com fios geométricos, dois aparadores, mesa e seis cadeiras de jantar, cadeira de apoio, candeeiros de mesa e suspensos, cortinados, vasos, ramagens, livros, taças, fruteira e quadro em relevo. Cinco armários superiores com painéis, portas e prateleiras, luz inferior e frentes lacadas compatíveis com a especificação existente.

Poliigon efetivamente utilizado/reutilizado pelo addon: bouclé7827, carvalho7760 e chenille7442, mapas4K locais externos. As fotografias não foram usadas como texturas. Nenhuma compra adicional ou redistribuição de biblioteca no Git.

Armários: envelope X1,73–2,104;Y0,20–2,795;Z4,35–5,07m. Folga62cm acima da bancada; vértices testados contra a cobertura modelada com margem mínima2,5cm. São dimensões propostas, não desenhos de fabrico. Ilha compacta mantida; não foi adotada a grande ilha com quatro bancos das fotografias. Mantidos os acabamentos lacados e pedra tipo Neolith do construtor, em vez de substituir a cozinha por carvalho.

QA: arquivadas peças herdadas que atravessavam o novo sofá; mesa de centro afastada da chaise; cadeira lateral deslocada; retirada peça antiga que atravessava a taça de jantar; manta suavizada; quadro removido do envidraçado e montado na parede CAD P1_W08, identificada por raycast. Cinco previews Cycles/OptiX1920×1080,64samples, revistas visualmente, com hashes no render-log.

Pendências: circulação jantar/ilha muito compacta (folga nominal aproximada13cm atrás da cadeira recolhida), não validada para uso; vegetação e tecidos ainda precisam refinamento para atingir a referência. Fotografias têm vãos altos e teto diferentes do CAD. Não declarar réplica perfeita, render final, execução aprovada ou fotorealismo equivalente. Armários e mobiliário são propostas visuais reversíveis.

Reprodução: abrir Masterv18, executar scripts/blender_living_v19.py, scripts/blender_living_qa_v19.py e scripts/blender_render_v19.py. Biblioteca Poliigon em C:/Users/DIOGO/Poliigon/Library deve acompanhar a instalação local. Originais anteriores preservados.

## 26-10-2026 — Escritório e correções P1 v20

Pedido do cliente: aparadores sob janelas com metade da largura, aproximadamente50% da profundidade embutida; pavimento de pedra a partir da ilha cobrindo cozinha; teto integralmente branco; escritório inspirado em escritorio.png.

Executado no Masterv20, preservando v19: dois aparadores reduzidos de1,50 para0,75m, deslocados27,5cm em direção à parede, com cerca25cm para dentro da face interior. Cavidades Boolean reversíveis e saliências exteriores modeladas. A parede existente tem15cm: o pormenor do nicho/saliência é uma proposta geométrica baseada na indicação do cliente, não levantamento CAD nem solução estrutural validada. Não declarar obra aprovada.

Pedra da cozinha: campo desdeX1,709 atéX4,10m (face da ilha voltada para sala),Y−0,498 até3,8156m. Material existente tipoNeolith, limite exato interpretado a partir da indicação; junta/construção a confirmar. Duas águas do teto com material branco dedicado; corrigida atribuição indevida de carvalho numa água da v19.

Escritório: secretária1,20×0,55m com pés em painel, cadeira giratória estofada com base de cinco braços e rodas, cadeirão bouclé, aparador estreito na parede nascente, duas prateleiras iluminadas, quadro em relevo, candeeiro de mesa e suspenso linear, tapete com trama geométrica, livros, vasos, taças, canetas e ramagens. Implantação adaptada aos vãos baixos CAD e ao espaço compacto; não reproduz os vãos altos da fotografia. Estudo visual, não produto ou medidas de fabrico aprovadas.

Addon Poliigon usado com seleção limpa: reutilizados materiais7827/7760 e chenille7442 da biblioteca local. Sem compra ou redistribuição de texturas. QA corrigiu rotação das folhas e escala UV da cadeira; guarda de regressão verifica branco nas duas águas da cenaP1. Cinco previews reais Cycles/OptiX1920×1080,64samples, com hashes verificados. Ainda não declarar equivalência perfeita à fotografia ou render final; circulação global P1 e detalhe dos nichos permanecem por validar.

Reprodução: Masterv19 → scripts/blender_office_v20.py → scripts/blender_office_qa_v20.py → scripts/blender_render_v20.py. Materiais externos: C:/Users/DIOGO/Poliigon/Library.

## 26-10-2026 — Terraço v21

Novo Masterv21 derivado do v20. Bancada exterior de2,34×0,64m na face exterior da parede do WC social: lavalouças escavado com cuba metálica e torneira, barbecue com tampa curva, pega, termómetro e quatro comandos, frigorífico com porta de vidro, interior e garrafas, frentes ripadas, prateleira e iluminação linear. Equipamentos genéricos modelados, não produtos comerciais homologados ou desenhos de instalação.

Banco em L no lado esquerdo ao sair para o terraço (sentido−Y, lado+X), com estofos, almofadas, iluminação inferior, mesa baixa, taça e velas. Vasos, ramagens e projetores junto às plantas. Materiais Poliigon7760 e7442 reutilizados pelo addon com seleção limpa; sem compras nem redistribuição dos mapas. Madeiras/tecidos representam aparência, não especificações de durabilidade exterior.

Mesa alta: não implantada. Distância bancada/piscina aproximadamente2,15381m; uma faixa de trabalho1,00m + mesa0,50m + bancos ocupados0,60m já ocupa2,10m, sem passagem independente. O banco e a mesa baixa são a proposta nesta versão. Circulação global ainda não certificada.

Preservação da piscina: hashes antes/depois de338objetos (nomes, matrizes, vértices de malhas e atribuições de materiais) idênticos em verification.json. Nenhum objeto da coleçãoV10_POOL_CLIENT_LAYOUT alterado. Móveis antigos sobrepostos à bancada e lounge arquivados numa coleção sem ligação à cena. Modelos anteriores preservados.

Seis previews Blender Cycles/OptiX1920×1080,64samples; quatro vistas diurnas e duas de iluminação de fim de tarde. Cena de iluminação independente com geometria ligada; fontes solares copiadas, sem alterar as fontes originais. Verificadas imagens e hashes. Não declarar equivalência perfeita às fotografias: vegetação, materiais e equipamento precisam refinamento. Instalações de água/esgoto/energia, ventilação, afastamentos térmicos e fixações por compatibilizar com equipamento selecionado e projeto técnico.

Scripts: blender_terrace_v21.py → blender_terrace_qa_v21.py → blender_terrace_evening_v21.py → blender_render_v21.py. BibliotecaPoliigon local externa preservada.

## 26-10-2026 — Terraço v22: continuidade, pedra e sombra

Masterv22 derivado do v21. Prolongado o bloco junto ao vidro, deY−5,33381 até−2,54m, X1,60319–1,84319m, com topo4,03m e terra3,982m, em continuidade com a piscina. Retirados os três vasos soltos dessa faixa e substituídos por canteiro contínuo e vegetação. A cuba original e338objetos da coleção da piscina não foram alterados; comparação por hash em verification.json. O canal superficial reproduz a intenção visual; não define profundidade radicular ou solução construtiva.

Pavimento integral do terraço em placas de aparência limestone bege-acinzentada, modulação proposta60cm e juntas3mm. Material mineral procedural autoral; fotografia não usada como textura. Produto exato e acabamento físico não identificáveis na imagem. Camada de estudo reversível sobre a laje, sem declarar cotas construtivas validadas.

Espreguiçadeira1,90×0,72m, estrutura em madeira, ripas, colchão, encosto a28graus e almofada. Implantada paralela à frente da piscina; cerca1,20m entre ela e a bancada. Chapéu de sol de2,50m de diâmetro no intervalo, com painéis de tela, varetas, escoras, haste e base. A base ocupa parte do intervalo; passagem pelo lado da entrada. Dimensionamento de base/fixação, vento e compatibilidade térmica com barbecue por validar, não prescritos para execução.

Prateleira reformulada com pedra, remate bronze, painel ripado, iluminação inferior e três pequenos vasos. Duas lanternas com estrutura metálica, quatro painéis de vidro, vela, chama e luz própria: uma no pavimento junto à espreguiçadeira e outra na bancada. QA corrigiu normais dos vidros e adensou/variou a vegetação.

Addon Poliigon utilizado para reutilizar7760(carvalho) e7442(chenille); materiais existentes para os restantes elementos. Sem aquisição paga e sem redistribuição de mapas. Modelação é geometria Blender/Python autoral, não geração automática de objetos pelo addon.

Seis previews Cycles/OptiX1920×1080,64samples, incluindo duas cenas de iluminação de fim de tarde. Qualidade ainda não equivale perfeitamente à fotografia; cores, vegetação e detalhes permanecem em desenvolvimento. Scripts: blender_terrace_v22.py → blender_terrace_qa_v22.py → blender_terrace_evening_v22.py → blender_render_v22.py. Originais e masters anteriores preservados.

## 26-10-2026 — Terraço v23: canteiro contínuo em redor do lounge

Pedido do cliente substitui a opção v22 com espreguiçadeira e chapéu de sol: ambos retirados da cena e preservados numa coleção de arquivo. Mantidos pavimento de pedra, bancada, prateleira e lanternas. Mantido o canteiro v22 junto ao vidro.

Novo canteiro com bloco em continuidade, largura nominal 24 cm, atrás do banco em L: faixa nascente X7,74319–7,98319 / Y−5,09–−2,539; retorno X5,48319–7,74319 / Y−5,09–−4,85; ligação à lateral da piscina X5,48319–5,72319 / Y−5,57–−5,09. Topo Z4,03 e terra Z3,982, como a intenção visual da piscina. Os segmentos tocam e ligam à lateral da piscina; não fecham a parede do barbecue nem o acesso envidraçado. A faixa segue as costas do banco, não todo o limite exterior da laje.

Banco e almofadas deslocados 20 cm para dentro (−X), mantendo dimensões. Retirados vasos antigos do lounge e substituídos por plantação no canteiro, com luzes de acento. Geometria original da piscina preservada por hash antes/depois. Canal de plantação superficial é representação visual; profundidade radicular, drenagem, estrutura e construção continuam pendentes, não aprovadas para obra.

Master v23 independente, originais preservados. Três previews Blender Cycles/OptiX 1920×1080, 64 samples, verificadas por dimensões e SHA256. Sem declaração de render final ou equivalência fotográfica. Scripts blender_terrace_v23.py e blender_render_v23.py.

## 27-10-2026 — v24: pavimento 120 cm, decoracao e auditoria dimensional da piscina

Pavimento alterado de modulo 60 para 120 cm; juntas 3 mm e recortes perimetrais, mantendo material mineral existente. Cada modulo substitui 2 x 2 anteriores. Modelo independente Master v24, originais preservados.

Muro junto ao vidro: prateleira estreita de carvalho (2,04 m de comprimento, 16 cm de projecao), suportes bronze, duas lanternas de vidro com velas e luz propria, vaso ceramico e taca. Geometria autoral Blender. Addon Poliigon reutilizou carvalho 7760 com resultado FINISHED, sem compras. Nao sao assets de lanternas comprados ao Poliigon.

Auditoria por bounding boxes mundiais dos objetos existentes, exportada para pool-measurements.json. Piscina inalterada, hash identico antes/depois. Cotas do MODELO, nao levantamento de obra ou desenho de fabrico aprovado:

| Elemento | Medida atual |
|---|---|
| Conjunto piscina, plataformas e canteiros | 3,88 x 2,60 m |
| Base da faixa piscina + lateral, sem canteiros/faixa posterior | 3,40 x 2,00 m |
| Faixa nominal de agua, incluindo paredes | 2,40 x 2,00 m |
| Agua livre modelada | 2,24 x 1,84 m |
| Profundidade do volume de agua | 0,719 m |
| Topo acima do pavimento-base | 0,87 m (0,866 m acima do novo revestimento) |
| Nivel de agua e terra | 0,82 m acima da base |
| Banco frontal lateral | 1,00 x 0,45 m; altura 0,45 m |
| Plataforma lateral nivelada | largura 1,00 m |
| Plataforma posterior | profundidade 0,40 m |
| Canteiros laterais | 0,24 m exteriores; terra livre 0,19 m |
| Canteiro posterior | 0,20 m exterior; terra livre 0,15 m |
| Parede posterior | altura 2,50 m; espessura 0,10 m |
| Painel de vidro | 2,24 x 0,59 m; espessura provisoria 0,032 m |

Discrepancia: os 3,00 m iniciais passaram a 3,40 m na faixa principal ao acrescentar 40 cm ao banco de 60 cm. O pedido de agua liquida 2,40 x 2,00 m nao e cumprido pelo modelo, que desconta duas paredes de 8 cm em cada direcao. Manter envelope 3,88 x 2,60, plataforma 1 m e canteiros indicados nao permite simultaneamente essa agua liquida com paredes positivas. Nao corrigir esta incompatibilidade escondendo espessuras. Cotas verticais e espessuras continuam propostas, nao validacao estrutural. Os 2,60 m excluem a parede traseira de 10 cm; incluindo-a o limite de profundidade e 2,70 m, sem remates salientes.

A vista frontal confirma banco a DIREITA, corrigindo leitura verbal anterior do agente. A chaise antiga integrada na piscina permanece, distinta da chaise nova v22 retirada na v23; nao foi modificada nesta auditoria.

Cinco previews Cycles/OptiX 1920x1080, 64 samples. Tres pranchas cotadas com projecao de coordenadas 3D sobre os renders: planta, frente, axonometria. Planta oculta vegetacao/mobiliario para leitura; restantes mostram conjunto. Nao declarar renders finais ou geometria aprovada. A profundidade radicular dos canteiros permanece indeterminada.

## 27-10-2026 — Piscina v25: profundidade 2,80 m e lounge baixo

Correção explícita do cliente: profundidade do bloco de 2,60 para 2,80 m. Acrescentados 20 cm apenas atrás da água, aumentando patamar posterior de 0,40 para 0,60 m. Canteiro posterior e parede deslocados 20 cm para trás; blocos laterais prolongados. Largura 3,88 m mantida. Água livre 2,24 x 1,84 m e respetiva geometria integral inalteradas por hash. A discrepância anterior relativamente a água pedida 2,40 x 2,00 m permanece.

Novo limite traseiro Y−8,13381; laje anterior termina em Y−7,93381. Correção do cliente registada, mas compatibilidade da laje e CAD pendente. Não foi ampliada silenciosamente a laje estrutural. Profundidade 2,80 m exclui parede posterior de 10 cm. Altura do topo mantém 0,87 m sobre pavimento-base.

Retirada a espreguiçadeira alta integrada na piscina, arquivada fora das cenas. Novo colchão 0,76 x 1,66 x 0,14 m diretamente no patamar, sem pernas nem estrutura de madeira; almofadão 0,70 x 0,42 x 0,23 m na cabeceira, costuras de contorno e pegas têxteis. Materiais chenille cream e taupe derivados do Poliigon 7442, reutilizado pelo addon com FINISHED; sem compra. UV com escala física de trabalho 0,25 m. Aparência proposta, não produto exterior certificado.

Lanterna de vidro com vela, pavio, chama, pega e luz própria colocada no extremo esquerdo do patamar posterior quando visto de frente, junto às almofadas. Base 18 x 18 cm; caixa com 29 cm de altura. Mantidas as lanternas do muro e restante terraço.

Master v25 independente e três previews Cycles/OptiX 1920 x 1080, 64 samples. Nenhum render declarado final. Scripts blender_pool_v25.py e blender_render_v25.py; verification.json com objetos alterados e verificação da água.

## 27-10-2026 — Piscina v26: chaise baseada na fotografia do cliente

Substituído colchão v25 por uma chaise individual com base baixa de três frisos arredondados em bronze/verde-azeitona, assento espesso bege, encosto inclinado a 60 graus e almofada verde-sálvia. Modelação autoral com malhas de cantos curvos e perfis de enchimento, vivos e costuras; materiais têxteis derivados do Poliigon 7442 reutilizado pelo addon (FINISHED), sem compras. Fotografia usada como referência, não como textura.

Peça adaptada ao patamar de 1 m: largura 0,84 m, comprimento aproximado 1,785 m, altura máxima cerca de 0,91 m sobre o patamar; assento a aproximadamente 40 cm sobre o patamar. Folga lateral nominal de 8 cm de cada lado. Não são dimensões medidas do produto fotografado. A fotografia não determina material comercial exato, verso ou construção interna. Resultado é uma interpretação visual adaptada; não declarar réplica perfeita nem aprovação de produto exterior.

QA reposicionou encosto e almofada para eliminar interpenetração visível, prolongou assento para ligar ao encosto e aqueceu tecido para bege. Três previews Cycles/OptiX 1920x1080 verificadas. Modelo anterior arquivado fora das cenas; piscina 3,88 x 2,80 m, patamar posterior 60 cm e lanterna preservados. Água inalterada por hash. Limitações dimensionais e compatibilização com laje registadas na v25 permanecem.

Master v26 independente; scripts blender_pool_v26.py, blender_pool_qa_v26.py e blender_render_v26.py. Referência externa: E:/OneDrive/GD1/Casa Alvalade/Fotos piscina/cadeirao sofa piscina.jpeg, SHA256 em verification.json. Não adicionada fotografia a assets.

## 27-10-2026 — WCs v27: primeira adaptação das referências wc1/wc2

Master v27 derivado de v26, com três WCs e duas câmaras por WC. Addon Poliigon reutilizou material 7442 (FINISHED), sem compras; têxteis com UV. Fotografias externas usadas apenas como referência, não como textura. 798 objetos iniciais de detalhe e 28 objetos na correção visual; número não equivale a completude arquitetónica.

Espelhos de plano único com aro metálico e luz quente, cubas rebaixadas modeladas em pedra sinterizada, acessórios de higiene, vasos e folhas curvas, cestos com entrelaçado geométrico, toalhas pregueadas/dobradas, tapetes, prateleiras e ferragens de duche, ralos lineares, iluminação e pequeno quadro infantil. Vidros parciais antigos retirados após preview; novos painéis walk-in com 8 mm provisórios. Não foram introduzidas banheiras. Sanitas remodeladas com corpos cerâmicos arredondados, tampas e dobradiças; torneiras e corpos dos móveis conservados, com recorte para as cubas. Banco infantil acrescentado. Não são modelos comerciais exatos.

Mantidas posições e dimensões do modelo, lacado hidrófugo e cromados do construtor. Não substituídos por carvalho e bronze das referências. Pedra sinterizada recebeu uma variante visual areia, explicitamente provisória, sem identificação de produto/amostra validada. Fotografias não determinam geometria CAD nem autorizam alterações das paredes. Os WCs reais são menores que as referências: não reproduzem a mesma disposição fotográfica, janelas ou móveis largos.

Seis previews Cycles/OptiX 1920x1080 com ficheiros, resolução e SHA256 verificados. Não são renders finais aprovados nem réplica perfeita. Permanecem: correspondência com amostras reais, modelos comerciais das louças, validação dos acessos aos duches/circulação, compatibilidade técnica de cubas integradas e revisão arquitetónica completa. WCs não declarados concluídos para execução.

## 27-10-2026 — Visita integral v28: 30 imagens Full HD

Renderização nova do Master v27, sem alteração da geometria, acabamentos ou implantação. 30 ficheiros JPEG 1920x1080, Cycles/OptiX, 64 samples com denoise; registo de execução e SHA256 em model/visual-v28/render-log.json. Seleção: hall/escadas 2; suíte 3; crianças 3; WCs 6; sala/cozinha/jantar 5; escritório 3; terraço/piscina 8. Câmaras existentes selecionadas das revisões anteriores, aplicadas ao Master atual; não foram reutilizadas fotografias antigas como renders atuais.

Galeria local com filtros Piso 0/Piso 1/Terraço, ampliação, navegação e acesso a originais Full HD. Três folhas de contacto para revisão global. É uma visita ao estado atual, não validação geométrica nem aprovação fotográfica final. Mantêm-se limitações anteriores: níveis provisórios, acesso ao terraço, dimensões livres da piscina, circulação junto ao mobiliário, acabamentos e produtos por confirmar. Sem novo Master redundante: origem continua Casa_Palma_Master_v27.blend.


## 2026-11-06 — Cinco câmaras adicionais do terraço
Vistas terrace-5 a terrace-9, nativas Blender Cycles/OptiX, 1920 × 1080, 96 samples e denoise. Sofá com piscina ao fundo; piscina em direção à sala; piscina/patamar próximo; canto lounge; bancada e ligação à sala. Cinco imagens verificadas visualmente e por hash. Galeria agora com 43 imagens, nove do terraço. Geometria e materiais preservados. Câmaras exportadas em model/visual-v35/terrace-cameras.blend e reproduzíveis por scripts/blender_terrace_views_v35.py. Mantêm-se as limitações de estudo do Master v34.


## 2026-11-24 — Planta cotada do terraço
Extração efetiva do Blender Master v34, sem alterar geometria. Entrega em model/terrace-plan/: DXF R2013 em metros, 85 cotas DIMENSION, layers e XDATA com fontes Blender; planta PNG/SVG; mapa de 38 conjuntos e inventário de 6183 objetos. Leitura de retorno e auditoria ezdxf sem erros; abertura no AutoCAD não testada. Projeções de malhas e envelopes dimensionais, não medidas de fabrico. Divergências: água útil 2,240 × 1,840 m, bloco 3,880 × 2,800 m, avanço traseiro de 0,200 m além da laje. Ver model/terrace-plan/LEIA_ME.md. Não se validou execução nem se corrigiram estas divergências nesta tarefa.


## 2026-11-24 — Caderno para arquiteta / terraço
Ampliada entrega com PDF A3 de oito páginas, identificação C1-C7 dos canteiros (exterior, abertura de terra, cotas de topo), piscina e patamares, almofadas, banco L, bancada e equipamentos, folgas e mapa de conjuntos. DXF ampliado com 99 cotas; ZIP com PDF, DXF e inventários. PDF renderizado e revisto. Medidas provenientes da extração Blender v34; substrato, drenagem e execução pendentes. Lanternas: caderno complementa implantação anterior com alturas agregadas.


## 2026-11-24 — Prancha visual única
Criada planta_terraco_todas_medidas.png (6600 × 5500 px) e SVG, a partir da extração Blender v34. Planta geral com sete canteiros identificados, ampliações cotadas banco L/piscina/bancada e mapa de 38 conjuntos na mesma imagem. Verificação visual realizada. Sem alterações ao modelo; mantidas divergências e limitações documentadas.
