# Master v04 — cobertura e envidraçados

21-10-2026. Criado `model/blender/Casa_Palma_Master_v04.blend` através do Blender MCP, preservando a v03. **Revisão de geometria executada; validação arquitetónica global não concluída.** O conflito vertical no acesso ao terraço permanece explícito.

## Fontes e auditoria inicial

Consultados HYBRID_V03, DECISION_LOG, project.json, os scripts de arquitetura v02/construção v03/piloto, cenas v03 e fonte web original. Git estava limpo em `c39c1f6`, sem alterações locais por publicar. A sessão Blender estava marcada como alterada; guardou-se primeiro uma cópia local em `.cache/v04/pre-v04-live-snapshot.blend`, sem sobrescrever a v03.

O DXF original foi lido diretamente: 1.003 entidades de modelspace, 101 layers e 170 blocos. Confirmados os tipos/layers dos handles do acesso. Inspecionadas a planta final PNG e fotografias de sala, cozinha, quartos e terraço. As fotografias ajudam a interpretar tipos e orientação; não foram usadas como escala métrica.

## Cobertura reconstruída

- As linhas CAD dos vãos `9FB35ADE`, `9FB35AE3` e do limite exterior `9FB35C1E` são paralelas a X no sistema já orientado. A cumeeira anterior seguia Y. A v04 foi reconstruída com cumeeira X, sem rodar o retângulo antigo.
- Envelope local CAD: X entre −10,498000381 e −0,787000009; Y entre −3,583542653 e 3,571644560. Cumeeira no Y médio, cerca de −0,005949.
- Duas águas: 2,00 m nas extremidades laterais, 3,00 m na cumeeira, acima do piso da sala. O cliente confirmou neste chat o **referencial** dos 2,00 m; as alturas continuam aproximadas, não medidas de obra.
- Espessura de estudo 0,12 m por modificador reversível; faixa técnica central de 1,40 m, herdada do estudo web, com face inferior a 2,76 m. Não constitui dimensionamento de estrutura metálica ou projeto de iluminação.
- Paredes/pilares do P1 prolongados verticalmente até ao perfil da cobertura. As pegadas CAD foram conservadas: diferença simétrica de área igual a zero nos 32 componentes comparados.

## Vãos e planos de fachada

As 13 representações genéricas foram substituídas nas novas cenas. As referências originais permanecem nas cenas históricas. Cada conjunto novo identifica o vão e os handles CAD.

| Grupo | Representação v04 | Estado vertical/tipológico |
|---|---|---|
| P0 V01–V05 | Janela com peitoril, dois panos | Peitoril 0,65 m / verga 2,20 m de estudo; correspondência exata janela/porta de varanda ainda pendente |
| P1 V12–V13 | Janelas horizontais | Peitoril 1,05 m / verga 1,65 m, coerentes com estudo web e leitura qualitativa da foto sala1 |
| P1 V06–V07/V11 | Janelas de peitoril baixo | 0,35–1,95 m, hipótese |
| P1 V09–V10 | Envidraçado fixo de estudo | 0,35–1,95 m; tipologia a confirmar |
| P1 V08 | Sistema de correr, folhas estacionadas lateralmente e abertura central | Plano exterior corrigido; altura útil insuficiente com níveis atuais |

Perfis antracite com largura de estudo 45 mm, vidro de 6 mm por folha, duas folhas separadas, IOR 1,5, transmissão 1 e rugosidade 0,018. Remates, peitoris, vergas e caixas indicativas de blackout recolhido foram acrescentados. Não são detalhes de um fabricante nem especificação executiva de vidro duplo ou estores.

Foram introduzidos **14 modificadores booleanos reversíveis** nas cópias CAD que intersectam volumes de vãos. O teste inicialmente encontrou uma parede atrás de P0_V05; o recorte corrigiu-a. A ausência de parede no centro dos 13 vãos foi depois verificada com ray casting sobre a geometria avaliada. Este teste não certifica todos os detalhes das ombreiras ou todos os estados de abertura.

## Grande envidraçado e conflito de níveis

Largura CAD de V08: **3,78 m**, entre X −7,757 e −3,977. O símbolo `VÃOS` está em Y ≈ −2,72854, junto ao início dos degraus. A linha exterior `9FB35C1E` está em Y ≈ −3,58354. Em resposta à correção do cliente e à leitura qualitativa das fotografias, a v04 coloca o vidro nesta linha exterior: deslocamento **−0,85501 m**. Mantém largura e paredes; regista a divergência com o símbolo CAD original, em vez de o declarar equivalente.

Três pisos de degrau de 0,26 m seguem as estações CAD `9FB355ED/EC/EB`. Os espelhos de 0,12 m e o desnível total +0,36 m continuam hipóteses herdadas. O patamar de ligação cobre apenas a faixa de cerca de 0,20 m até ao envelope do terraço.

**Conflito não resolvido:** o cliente confirmou 2,00 m acima da sala. Com patamar a +0,36 m restam 1,64 m brutos; descontando os perfis do estudo, **1,55 m úteis**. A abertura central de cerca de 1,89 m está livre de barreira horizontal no raio testado, mas **não é uma passagem funcional validada**. Não se elevou a cobertura, baixou o terraço ou deslocou paredes para ocultar esta incompatibilidade.

Para resolver o encontro são necessárias a diferença de níveis sala/patamar acabado e a altura da verga real acima de ambos, idealmente num corte cotado. A fotografia mostra os três degraus e o vão, mas não permite fixar essas medidas. Os ficheiros de teste incluem `terrace_adequate_headroom: false` e `architectural_validation_complete: false`.

## Auditoria dos restantes elementos

| Elemento | Resultado / pendência |
|---|---|
| Escada P0 | 18 degraus web e guarda do lado hall conservados; patamar e vazio P1 não estão compatibilizados. Não declarar ligação contínua aprovada |
| Corredor | Geometria CAD e cota nominal 1,11 m preservadas; não foi feito levantamento completo de folgas móveis/portas |
| Quarto infantil | Cama/berço mantidos; roupeiro conflitante recuperado numa coleção explícita de revisão |
| Roupeiro suíte | Pegada ajustada ao CAD na v03 conservada; altura/portas continuam estudo |
| WCs | Equipamento recuperado preservado; instalações e folgas de uso não validadas |
| Ilha | Corpo 1,20 × 0,60 m do estudo web, tampo com pequeno balanço; extração/instalações pendentes |
| Escritório | Implantação recuperada junto à fachada mantida; circulação a verificar |
| Piscina | Envelope exterior recuperado ≈3,20 × 2,10 m; não confundir com alvo de água ≈3 × 2 m; estrutura e implantação final pendentes |
| Banco L/lounge/pérgola/churrasqueira | Conservados do híbrido, com anteriores hipóteses; sem revisão estrutural |
| Guarda exterior | Ainda pendente de definição/compatibilização; não acrescentada arbitrariamente como solução final |

`program-audit.json` contém contagens, limites e dimensões reais dos conjuntos recuperados. Não é uma certificação de arquitetura completa.

## Imagens e verificação

Galeria: `model/architecture-v04/index.html`. Inclui comparação de cobertura v03/v04 com câmara correspondente, pilotos de sala/cozinha com as mesmas câmaras, interior/exterior do grande vão, soleira, plantas e axonometrias dos dois pisos, duplex com cobertura e dois cortes técnicos.

As imagens foram abertas e inspecionadas. Corrigiram-se uma câmara P0 inicialmente sem transformação avaliada e o enquadramento da planta P1 que cortava o terraço. Ajustou-se exposição dos pilotos em +0,6 EV. A transparência agora permite ver através dos panos laterais; o centro do vão está aberto. A cobertura já apresenta a orientação pedida e os fechos superiores acompanham o perfil.

Testes realizados:

- Direção da cumeeira paralela às fachadas, perfil 2/3/2 m e vértices da cobertura.
- 32 pegadas CAD completas comparadas por união de polígonos: erro de área 0 m².
- Vidros a no máximo 0,011 m do plano parametrizado (folhas de vidro duplo); folhas estacionadas em segunda calha separada.
- Ray casting nas 13 aberturas; nenhum bloqueio de parede nos centros testados após os recortes.
- Raio central do acesso sem barreira; altura livre insuficiente registada como falha conhecida.
- Volumes positivos e malhas fechadas dos novos vidros, peitoris murados e vergas; cobertura por superfícies com espessura modificável.
- SHA-256 da v03 preservado; assets originais verificados separadamente.

Pilotos Cycles GPU, 48 amostras e 1280 × 900. A arquitetura mantém conflitos; não são renders finais 4K nem conclusão da substituição de mobiliário premium.

## Reprodução

1. `prepare_architecture_v04.py` em Python com os dados CAD existentes.
2. Abrir v03 e executar no Blender `blender_build_v04.py` (recusa sobrescrever v04 existente).
3. `blender_cut_openings_v04.py`, `blender_verify_v04.py`, `blender_audit_v04.py`.
4. `blender_render_v04.py` para imagens; `report_architecture_v04.py` em Python com Shapely/Matplotlib para testes de pegadas, cortes e galeria.

As cenas v04 são autónomas em relação à geometria renderizada nas cenas históricas; estas permanecem no ficheiro como referência. Coleções de cortadores e revisão são separadas. Nenhum site público ou permissões do GitHub foi alterado.

## Próximo marco preparado

Antes de fechar a arquitetura: medir/verificar o encontro do terraço e patamares da escada, completar mapa de vãos com alturas reais e decidir guarda exterior. Depois, substituir sofá/cadeiras/vegetação e equipamentos por modelos de detalhe, mantendo IDs/proveniência e dimensões; refinar UVs e materiais de madeira, pedra e tecido; testar luz natural e iluminação da faixa técnica. Conservar cenas de comparação antes de aumentar a resolução. Não houve aquisição de modelos nem publicação de assets.
