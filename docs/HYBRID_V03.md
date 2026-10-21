# Casa Palma — Master v03 e piloto Cycles

Executado em 21-10-2026 através da ligação Blender MCP. O ficheiro novo é `model/blender/Casa_Palma_Master_v03.blend`. A versão web exata permanece em `Casa_Palma_Web_v16_Imported.blend`; CAD v02 e todos os originais foram preservados.

## Resultado verificável

| Entrega | Evidência |
|---|---|
| Cena original web v1.6 | 647 malhas, 47 materiais, cinco texturas; 132.240 vértices comparados com o exportador histórico sem diferença |
| Híbrido | 446 malhas recuperadas em 65 conjuntos; 433 visíveis nas cenas principais e 13 do roupeiro infantil apenas na revisão |
| Arquitetura CAD | 32 cópias: 18 componentes de parede, cinco pilares/elementos de fachada, seis folhas de porta, duas lajes e terraço |
| Vãos | 13 símbolos CAD representados por vidro e quatro perfis cada; largura da planta, altura/tipologia provisórias |
| Organização | Cenas por piso, duplex, cobertura, revisão e piloto; coleções por piso/divisão/categoria; objetos editáveis |
| Verificação | Erro máximo de matriz 0,0000001193 m nos termos de translação; malhas locais e materiais das 446 cópias preservados; malhas e modificadores dos 32 componentes CAD preservados |
| Pilotos | Cycles GPU / RTX 4090, 48 amostras, denoise, 1280 × 900; sala e cozinha efetivamente renderizadas |
| Arquivo | 64 entradas dos três manifestos anteriores conferidas por SHA-256; manifesto de assets verificado separadamente |

A contagem de objetos **não é uma medida de completude arquitetónica**. A v03 reúne arquitetura e interiores recuperados, mas ainda exige compatibilização.

## Diferenças e decisões de implantação

Não foi aplicado ajuste global de escala. A conversão Three.js → Blender usa `(x,y,z) → (x,-z,y)`, seguida de rotação rígida de −90° no plano e translações documentadas em `placement.json`. A sobreposição dos pisos conserva a hipótese da v02: P1 deslocado `[11.907190828, 1.245186972, 2.8]` relativamente ao seu CAD local.

Cada conjunto tem IDs originais, linhas do `app.js`, matriz, deslocamento, estado e resultado de triagem em planta. As paredes e lajes mantêm a geometria CAD; os interiores web são reposicionados individualmente. A relação de 201 malhas excluídas do híbrido identifica paredes/pavimentos web substituídos, cobertura e contexto mantidos nas cenas de referência; não foram eliminadas do arquivo.

Exceções explícitas à preservação de dimensões dos objetos:

- Roupeiro embutido da suíte: escala XY individual para a pegada CAD identificada; altura web continua provisória.
- Banco exterior em L: redução individual de 8% na profundidade do conjunto para estudo de encaixe; não é aprovação de fabrico.
- Cama infantil: a fonte web colocava parte do conjunto fora do envelope da casa. A importação exata conserva esse resultado; o híbrido regista uma translação para o quarto. Berço, cama e roupeiro requerem revisão conjunta de folgas.
- Terraço: elevação de +0,36 m sobre o nível do piso, compatível com o estudo web, explicitamente hipotética. Piscina, três degraus, lounge e pérgola são estudos recuperados.

O algoritmo de colocação faz uma triagem conservadora contra paredes e limite exterior. Não valida circulação, acessibilidade, abertura das portas ou instalações. Peças semanticamente separadas, como torneira e bancada, requerem ajuste fino conjunto depois da implantação.

## Conflitos e elementos não resolvidos

1. **Roupeiro infantil:** interseção em planta de cerca de 0,046 m² com parede/limite. As suas 13 malhas ficam em `V03_CONFLICTS_REQUIRING_REVIEW`, visíveis na cena de revisão. O roupeiro recuperado do corredor permanece no estudo; não substitui silenciosamente a intenção do roupeiro infantil.
2. **Escada:** os 18 degraus do estudo web, guarda só do lado do hall e arrumação inferior foram preservados. O CAD v02 contém 14 segmentos parciais. Não foi demonstrada continuidade entre patamares, altura livre ou compatibilidade com o vazio da laje.
3. **Cobertura:** duas águas da hipótese v02 numa cena própria e no piloto. Os encontros superiores de paredes/caixilharias apresentam lacunas visíveis; faltam cortes/alturas para os fechar com rigor. Não se declara um invólucro estanque.
4. **Vãos:** 13 larguras referenciadas no CAD; altura de 2 m, peitoril ao nível do pavimento e perfis são hipóteses. Faltam vergas, peitoris, tipologias e detalhes de funcionamento.
5. **Terraço:** guarda periférica ainda não compatibilizada com o contorno CAD; a guarda web permanece na referência. Estrutura/implantação final da piscina e soleiras continuam pendentes.
6. **Interferências:** `review-report.json` regista nove pares candidatos por caixas envolventes: bancada/coluna, bancada/apoio alto, piscina/planta, cama infantil/conjunto berço, planta/cortinado, escada/arrumação, berço/tapete, escritório/objetos e lounge/pérgola. Alguns podem ser contacto intencional ou falso positivo; não são nove colisões sólidas demonstradas.
7. **Interiores:** WCs equipados, escritório, ilha, jantar, TV, hall e quartos são recuperações conceptuais. Ligações de água, extração da ilha, portas e folgas ainda não estão compatibilizadas.

## Comparação visual e cenas

Abrir `model/hybrid-v03/index.html`: contém website original, importação Blender, CAD v02, híbrido v03, dois overlays CAD, vistas dos pisos/duplex e pilotos. A captura web é do código original servido localmente, não de uma reconstrução. As câmaras web e CAD não são idênticas; CAD v02 e híbrido P1 usam enquadramento correspondente.

- `CP_V03_P0`, `CP_V03_P1`: pisos mobilados, cobertura retirada para inspeção.
- `CP_MASTER_V03`: duplex sobreposto com níveis provisórios.
- `CP_V03_REVIEW`: inclui o conjunto em conflito.
- `CP_V03_ROOF_HYPOTHESIS`: cobertura inclinada provisória.
- `CP_V03_CYCLES_PILOT`: cópias independentes do P1; cinco materiais PBR procedurais e 33 malhas com soldadura de vértices/arestas arredondadas por modificador reversível.

Os pilotos iniciam o detalhe de sala/cozinha. Não representam mobiliário de catálogo premium concluído, nem renders finais 4K. Vegetação, cadeiras, tecidos, equipamento, iluminação artificial e acabamentos ainda precisam de desenvolvimento. O céu procedural é estudo visual, não cálculo de luz natural.

## Reprodução e testes

1. Partir do ficheiro verificado `Casa_Palma_Web_v16_Imported.blend`.
2. Python com Shapely: `scripts/prepare_hybrid_v03.py` produz as implantações.
3. Executar no Blender `scripts/blender_build_hybrid_v03.py`; recusa sobrescrever uma v03 existente.
4. Executar `scripts/blender_pilot_v03.py`, depois `scripts/blender_verify_hybrid_v03.py`.
5. Executar `scripts/blender_render_hybrid_v03.py` para as imagens técnicas e os dois pilotos.
6. Python com Matplotlib/Shapely: `scripts/report_hybrid_v03.py`; verifica também os três manifestos anteriores e gera overlays/galeria.
7. `scripts/verify_assets.py` confirma o arquivo de assets.

O código histórico em `apps/legacy-site` não foi alterado. A referência v1.6 e o GLB permitem reutilização fora desta conversa; o Master v03 conserva cenas anteriores e materiais incorporados.

Próxima etapa técnica: resolver a ligação da escada e a cobertura a partir de cortes/cotas, rever o quarto infantil e a cozinha como conjuntos, detalhar guarda/soleiras e só então desenvolver mobiliário e iluminação final.
