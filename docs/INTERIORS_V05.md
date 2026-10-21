# Master v05 — produção de interiores em desenvolvimento

21 outubro 2026. Operações executadas no Blender 5.2.3 via MCP; Cycles OptiX. Não é aprovação arquitetónica nem entrega fotorealista final.

## Entregas verificadas

- `model/blender/Casa_Palma_Master_v05.blend`: cena independente `CP_MASTER_V05`, coleções P0/P1/cobertura e piloto `CP_V05_CYCLES_PILOT`; originais e histórico incluídos/preservados. Snapshot do estado não guardado anterior em `.cache/v05/pre-v05-live-snapshot.blend` (local, não versionado).
- Três pilotos reais 1600 × 900, 64 samples, denoising, OptiX; sala, cozinha e terraço. Iterações inspecionadas e corrigidas. Sem IA generativa nem upscale. Luz complementar de estúdio explicitamente identificada, não equipamento contratado.
- `model/interiors-v05/index.html`: comparação local v04/v05, piscina, implantação CAD, corte e matriz pesquisável. Não publicado.
- Matriz JSON/CSV: 82 entradas por divisão/aplicação com página física do PDF e página impressa. As sete páginas do mapa foram lidas integralmente e inspecionadas.
- Biblioteca `.blend` com materiais A/B/C, shaders procedurais e metadados PBR. Texturas autorais; nenhum modelo comprado nem biblioteca externa descarregada.

## Materiais e limites da aplicação

Riga estratificada substitui o carvalho nas lajes interiores; deck riga substitui o acabamento mineral do terraço. Réguas, tonalidade e direção são hipóteses visuais, não referências contratadas. O mapa lista Riga e pedra sinterizada para a cozinha sem delimitar zonas: o piso Riga atual é provisório. As lajes ainda não recortam os acabamentos próprios dos WCs; essa limitação está registada e não deve ser confundida com aprovação de Riga nos WCs.

Cozinha: frentes lacadas, bancadas e backsplash tipo Neolith; cuba preta com cavidade booleana reversível; torneira com forma compatível com duche extraível; segmentos das portas, placa e grelha descendente. Forno/micro-ondas representativos no volume existente: posição exata/modelo não aprovados. Frigorífico, máquinas, ferragens, interiores melamínicos e rodapés continuam por detalhar. Os móveis herdados mantêm rastreabilidade; a substituição integral por mobiliário premium ainda não terminou.

Caixilharia antracite e vidro duplo com espessura preservados; o shader não certifica baixa emissividade/argon. Estores de lâminas, mosquiteiras e acessórios completos ainda em falta. WCs: a matriz distingue categorias e marcas do tipo indicado, sem inventar produtos. Implantação detalhada conforme CAD continua prioritária antes dos seus renders.

## Retificação definitiva da interpretação do vidro

A instrução v04 de alinhar P1_V08 com a fachada exterior foi revogada pelo pedido v05. Plano CAD local **Y = −2.7285368927 m**, largura **3.78 m**; deslocamento **+0.8550057604 m** relativamente à v04. Foram movidas caixilharia, folhas e soleira, baixada a base ao piso da sala e introduzido fecho superior até à cobertura existente. Vértices da arquitetura e cobertura preservados.

Teste sobre malhas avaliadas: centro dos vidros a ±9 mm do plano nominal; vão central sem bloqueio horizontal no teste; altura útil entre travessas **1.91 m**. Essa altura decorre de um cabeçalho provisório a 2.00 m e perfis de 45 mm, não de uma nova medição de obra. A cobertura no plano recuado está a cerca de 2.239 m no estudo.

**O percurso continua sem validação funcional:** com o patamar hipotético +0.36 m e a cobertura a 2.00 m acima da sala na linha exterior, restam **1.64 m**. Recuar o vidro não resolve esse conflito. Degraus, remates, juntas, drenagem, níveis e perfis finais exigem corte cotado. As fotos `sala e cozinha c vista terraço.jpeg` e `sala3 com vista terraço.jpeg` confirmam visualmente cobertura inclinada e três degraus; não fornecem uma medição certificada.

## Piscina e terraço

Piscina independente com interior 3.00 × 2.00 m, exterior 3.20 × 2.20 m, lâmina de água geométrica cerca de 0.719 m (alvo 0.72 m), banco submerso e três degraus provisórios. Revestimento porcelânico limestone areia, água com transmissão/refração IOR 1.333, absorção volumétrica e ondulação procedural. Caústicas focadas não foram demonstradas; não anunciar simulação hidráulica ou caústicas certificadas.

Painel transparente colocado acima da parede opaca, sem assumir que retém água. Espessura da parede 0.10 m é exclusivamente placeholder geométrico. Guarda perimetral de vidro é estudo reversível; alturas/espessuras/fixações não constituem projeto de segurança. Faltam impermeabilização, armaduras, equipamentos hidráulicos, cargas e detalhes aprovados.

Envelope CAD em L: **27.412315 m²**, diferença **−1.317685 m²** face a 28.73 m² de referência. Não se alterou a arquitetura para ocultar a diferença. A piscina fica dentro, distância mínima ao perímetro **0.153813 m**. Isto não representa largura de circulação utilizável. O banco foi deslocado −0.02 m em X e +0.03 m em Y para corrigir uma ultrapassagem de cerca de 15 mm. Pool/lounge/pérgola/mesa/churrasqueira/banco têm envelopes conservadores testados; circulação e sobreposição funcional ainda não certificadas.

A referência da piscina orienta materiais e linguagem. Não foi copiada a paisagem urbana, nem se interpretaram proporções da imagem como cotas. Vegetação autoral, almofadas e detalhes acrescentados; mobiliário exterior restante ainda mistura objetos herdados e refinamentos.

## Reprodução e verificação

Abrir v04 e executar, por ordem: `blender_build_v05.py`, `blender_detail_v05.py`, `blender_finish_v05.py`, `blender_fit_v05.py`, `blender_verify_v05.py`, `blender_render_v05.py`. O construtor recusa sobrescrever uma v05 existente; usar cópia/novo destino para reconstrução. Depois, Python normal: `prepare_finishes_v05.py`, `report_interiors_v05.py`, `tests/test_v05_deliverables.py`.

34 malhas arquitetónicas conferidas contra v04: erro máximo de vértices zero. 107 entradas dos cinco manifestos anteriores conferidas por SHA-256; originais não sobrescritos. `geometry-audit.json` guarda bounds e materiais efetivamente avaliados. `pool-compatibility.json` separa cabimento de validação estrutural e funcional.

## Critério de conclusão

Esta iteração entrega o master editável, biblioteca, matriz, correção CAD, piscina e três pilotos verificáveis. **A missão premium integral permanece em curso:** WCs e demais divisões, móveis detalhados, equipamentos contratados, dispositivos de sombreamento, iluminação instalada, circulação, encontro dos degraus e acabamento fotográfico final ainda precisam de trabalho. Não preparar finais 4K como se estes pontos estivessem validados.
