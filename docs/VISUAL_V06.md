# Casa Palma — edição visual v06

## Resultado executado

Master independente `model/blender/Casa_Palma_Master_v06.blend`, 24 previews de 1280 × 720 e seis imagens de 3840 × 2160 calculadas em Cycles/OptiX. A galeria `model/visual-v06/index.html` cobre os 11 espaços pedidos, com duas vistas por espaço e duas vistas amplas adicionais de sala/cozinha.

As imagens 4K são **estudos de apresentação, não finais aprovados**. A resolução foi produzida diretamente pelo Blender; não houve upscale nem imagens conceptuais geradas. O objetivo fotográfico profissional ainda não está integralmente atingido: há carpintarias, remates e equipamentos a detalhar, além das pendências geométricas documentadas.

## Alterações visuais

- Camas e sofá substituídos por peças autorais em escala métrica: bases, colchões, almofadas, debruns, roupa e mantas com malhas próprias.
- Cadeiras substituídas por estrutura de madeira curva e assentos estofados. Não são réplicas de um modelo comercial ou de autor confirmado.
- Cortinados dobrados, materiais têxteis, arte geométrica original e vegetação com folhas e caules.
- Lavatórios centrados nas referências CAD, remoção de duplicações, espelhos refletivos, torneiras cromadas e novas formas de sanitários suspensos. Produtos exatos e detalhes de instalação permanecem provisórios.
- Revestimentos tipo Neolith em pisos sanitários e zonas de duche de estudo; frentes lacadas e bancadas conforme categorias do mapa. Limites exatos e categorias das IS por confirmar. A matriz v05 permanece a referência contratual.
- Luz interior e luz de fim de tarde do terraço calculadas na cena; correspondem a estudos de iluminação, não a um mapa de luminárias aprovado.
- Banco, guarda, volume de água e implantação da piscina preservados. Novos detalhes de remates, juntas e vegetação.

No quarto infantil, os envelopes herdados da cama e do berço sobrepunham-se. A cama foi deslocada −0.55 m em X e o berço substituído por uma proposta de 0.70 × 1.36 m, criando cerca de 0.59 m entre volumes. É uma proposta reversível de mobiliário, não aprovação de circulação ou certificação do produto infantil.

## Cobertura das imagens

| Piso | Espaços | Imagens |
|---|---|---|
| 0 | Hall/escadas, suíte, quarto infantil, WC principal, WC infantil | 10 previews |
| 1 | Sala, cozinha, jantar, escritório, WC social | 10 previews |
| 1 | Sala/cozinha em conjunto | 2 previews adicionais |
| Terraço | Piscina e lounge | 2 previews |
| 4K | Sala, sala/cozinha, cozinha, suíte, crianças, terraço | 6 estudos 3840 × 2160 |

Previews: 24 samples, denoising. 4K: 128 samples, denoising; resolução nativa. `render-log.json` regista cena, câmara, duração, resolução, dispositivo e SHA-256. Os valores de duração são observados, não estimativas.

## Piscina

A galeria apresenta lado a lado `assets/pool/reference/projecto piscina.png` e o novo render de fim de tarde. A referência foi reaberta e inspecionada nesta sessão.

| Aspeto | Correspondência / diferença |
|---|---|
| Dimensões | Interior nominal 3 × 2 m; água aproximadamente .72 m. Mantidas. |
| Revestimento | Porcelânico de aparência limestone claro, não pedra estrutural especificada. Tom e juntas são estudos. |
| Água | Refração, reflexão, absorção e ondulação Cycles. Caústicas focadas da referência ainda não reproduzidas com qualidade equivalente. |
| Transparência | Painel acima da parede opaca, com remates. Não se converteu o vidro em contenção estrutural de água. |
| Banco | Banco submerso e banco em L mantidos; composição difere da plataforma ampla da referência. |
| Lounge | Lounge/pérgola dentro do envelope CAD; não há espaço demonstrado para copiar o grande solário atrás da piscina. |
| Vegetação | Folhagem modelada acrescentada; densidade da referência ainda não atingida sem reduzir circulação ou requerer floreiras novas. |
| Contexto | Céu/horizonte neutro de estudo. Não representa a vista real de Lisboa e não deve ser interpretado como vista de mar. |
| Estrutura | Paredes, espessuras, cargas, impermeabilização, guardas e fixações continuam por projeto técnico. |

Não foi alterado o terraço para aproximar artificialmente as proporções da imagem. O envelope CAD mantém 27.412315 m² e a diferença face a 28.73 m² continua registada na v05.

## Verificação e limites

34 malhas CAD/cobertura comparadas vértice a vértice com v05, sem deslocamento. Master v05 preservado por SHA-256. Preflight dos seis enquadramentos em `preflight.json`; revisão dos 24 previews por contacto e inspeção de vistas individuais.

Corrigidos durante a revisão: sobreposição dos lavatórios, espelhos sem material refletivo, proxies de autoclismo, ausência do piso superior na cena P0, teto em falta sobre parte do WC infantil, interseções de tecidos, facetamento dos estofos, arte sem conteúdo e sobreposição cama/berço.

**Ainda pendentes:** encontro da escada/patamar; 1.64 m de altura no patamar exterior; remates e lacunas na interpretação de vãos/portas; altura e tipologia exata de cada janela; produtos sanitários e aparelhos; extensão dos revestimentos; estores/mosquiteiras e iluminação instalada; detalhes da piscina e guardas. Não se ocultaram paredes para obter as fotografias. Alguns enquadramentos mostram essas limitações e ficam como estudo.

## Organização e reprodução

- Previews e JPGs 4K: versionados em `previews/` e `4k/`.
- PNGs 4K sem perda: `originals/`, mantidos localmente e excluídos do Git para evitar duplicação de binários grandes. A galeria tem links locais; um clone Git não contém esses PNGs, mas contém os JPGs e scripts para os reproduzir.
- Hashes/tamanhos dos PNGs: `originals-manifest.json`.
- Abrir v05; executar `blender_build_v06.py`, `blender_refine_v06.py`, `blender_children_fit_v06.py`, `blender_verify_v06.py` e `blender_render_v06.py`. O builder recusa sobrescrever uma v06 existente.
- Para 4K, executar o render com `FINAL=True` e `VIEW_IDS=['living-a','wide-a','kitchen-a','suite-a','children-a','terrace-a']` no namespace do script. A ordem de execução segue `views.json`.
- Executar `gallery_v06.py` após os renders para disponibilizar os links 4K. Galeria autónoma, sem CDN, rede, tracking ou publicação.

## Verificação da galeria

Seis testes passaram: cobertura dos espaços, dimensões/hashes das 30 imagens, seis PNGs sem perda, preservação dos manifestos anteriores, ligações locais/estados da galeria e preflight geométrico. JavaScript validado sintaticamente. O teste interativo no navegador não foi executado: a política da ferramenta de automação bloqueou o protocolo `file://`. Esta limitação não impede abrir manualmente o HTML local.
