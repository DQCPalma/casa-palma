# Reconstrução CAD — revisão 02, 20 outubro 2026

Nova versão executada na sessão Blender MCP: `model/blender/Casa_Palma_3D_Production_v02.blend`.
Os ficheiros master, referência e primeira produção permanecem intactos. Não é um modelo de execução nem uma arquitetura integralmente validada.

## Resultado e cobertura

| Indicador | Piso 0 | Piso 1 |
|---|---:|---:|
| Comprimento único de linhas `_PAREDES` no âmbito analisado | 76,386 m | 44,839 m |
| Cobertura pelo método anterior | 64,46% | 41,53% |
| Cobertura pela revisão 02 | 99,95% | 99,46% |
| Área das pegadas de parede anterior | 3,591 m² | 1,369 m² |
| Área das pegadas de parede agora | 6,790 m² | 4,712 m² |
| Linha residual fora dos sólidos | 0,037 m | 0,242 m |

**Cobertura não significa percentagem de apartamento concluído.** Mede a extensão das linhas de `_PAREDES` contida no material reconstruído, com tolerância de 3 mm. Não mede alturas, vergas, áreas habitáveis, geometria contida noutras layers, mobiliário ou conformidade arquitetónica. No P0 foram excluídos 47,674 m de linhas de circulação comum abaixo da entrada privativa. Os 54 ramos anteriores não são diretamente comparáveis com as duas linhas residuais atuais: as métricas são diferentes.

As paredes foram unidas em 18 conjuntos contínuos, sustentados por 89 registos de pares/contornos/encontros. Há ainda cinco pilares de fachada, seis folhas de porta, seis volumes sanitários simplificados, dois roupeiros, 13 representações de vãos, duas lajes, um terraço e 14 troços de degraus. Total: 67 componentes verificados, além de duas águas de cobertura provisórias e referências CAD.

## Método e rastreabilidade

1. Mantém a escala já calibrada de 1 unidade CAD = 1 m, sem deformação.
2. Inspeciona as 101 layers, tipos de entidades, definições de blocos e 27 INSERTs do modelspace. O inventário está em `architecture.json/cad_audit`.
3. Decompõe recursivamente os INSERTs de janelas `8B4A41`, `8B4A4C`, `8B4A57`. As definições extensas de outros edifícios/pisos não são promovidas automaticamente a geometria desta fração.
4. Reconstrói material entre faces ortogonais paralelas, separadas entre 65 e 360 mm e sobrepostas pelo menos 45 mm. São limites de interpretação do algoritmo, não um catálogo aprovado de espessuras. Faces intermédias bloqueiam pares mais afastados. Não prolonga troços para atravessar lacunas longitudinais.
5. Conserva os contornos fechados anteriores e completa seis encontros L/T revistos contra os vértices CAD. Esses encontros têm coordenadas, handles e método próprios.
6. A união guarda `source_handles` e `evidence_pairs`, incluindo cada pegada candidata. Os componentes Blender guardam handles, piso, tipo e estado. Os vãos de blocos usam `INSERT:índice` e conservam o identificador do bloco pai.
7. Triangula com restrições. Na cópia de modelação usa uma grelha de 0,01 mm para eliminar microarestas coincidentes; não altera o DXF. Extrusões usam modificadores editáveis.

`build_floor_geometry.py` continua a produzir a base orientada e o diagnóstico histórico; o novo motor é `reconstruct_architecture.py`, que não depende exclusivamente da polygonização. A versão antiga foi preservada para comparação e reprodução.

## O que está efetivamente representado

- **P0:** paredes exteriores laterais e entrada, divisórias dos quartos, WCs e corredor, pilares da frente, vãos em planta, folhas de portas abertas nas posições CAD, dois roupeiros delimitados pelas diagonais MOB, bases de duche e envelopes de lavatórios.
- **P1:** paredes laterais, WC, pilares, vãos da fachada e acesso ao terraço; implantação de cozinha e restantes detalhes CAD continua visível em 2D. A área social mantém-se aberta conforme desenho.
- **Integração:** lajes e sobreposição experimental, terraço em L interpretado do contorno aberto e cobertura de duas águas em cena própria. Estes elementos são hipóteses separadas das paredes inferidas do CAD.
- **Escada:** 14 posições de degraus rastreadas a linhas CAD, com cotas verticais de estudo. Não constituem uma escada contínua nem validada; os degraus P1 aparecem abaixo do seu piso porque representam o lanço que o serve.

## Hipóteses verticais e conflitos

Todas as dimensões verticais permanecem hipóteses: paredes P0 2,50 m, P1 2,00 m; cobertura 2,00–3,00 m; portas e representações de vãos 2,00 m; roupeiros 2,30 m. Estes painéis azuis apenas localizam os vãos: não aprovam janelas ao chão, peitoris, folhas ou caixilharias finais.

Registo provisório do P1 relativamente ao P0: X +11,907190828 m, Y +1,245186972 m, Z +2,80 m. X relaciona a parede direita e a largura de 1 m da escada; Y aproxima as faces posteriores dos WCs; Z é 2,50 + 0,30 m de laje hipotética. **Não há evidência suficiente para validar esta transformação.** O alinhamento posterior deixa diferenças na fachada oposta e não resolve os patamares. Não foi feita uma união fictícia dos lanços.

Mapa `unresolved-map.png`, com questões:

| ID | Questão por resolver |
|---|---|
| Q01 | Escada P0: lanços, degraus compensados, continuidade e espelhos; conflito com interpretação literal de escada inteiramente reta |
| Q02 | Hall: roupeiro em L, arrumação sob escadas e porta do quarto das crianças ainda por compatibilizar |
| Q03 | Peitoris, vergas, lintéis, caixilhos e alturas específicas dos vãos; divisórias terminadas junto à fachada |
| Q04 | Alinhamento entre pisos, abertura de laje e patamares |
| Q05 | Direção da cumeeira, inclinações, projeções, remates e apoios da cobertura |
| Q06 | Limite aberto do terraço, soleiras, guardas e cotas exteriores; área não validada |
| Q07 | Volumes de cozinha, ilha 1,20 × 0,60, escritório, jantar e mobiliário dependem da compatibilização das revisões |
| Q08 | Acesso exterior: três degraus pretendidos, desníveis e vergas não medidos |

Não foram automaticamente preenchidos os restantes remates de 37 mm e 242 mm na extremidade superior das paredes esquerdas. Não foram inventados roupeiros adicionais, guardas, piscina nem detalhes estruturais. A documentação das intenções mantém o estado anterior; não se declara a planta CAD compatibilizada com todas as correções posteriores do cliente.

## Verificação e imagens

- `P0_comparison.png`, `P1_comparison.png`: CAD original orientado vs pegadas do modelo com IDs, vãos e resíduos.
- `P0_model_top.png`, `P1_model_top.png`: projeções superiores renderizadas do Blender.
- `P0_axonometry.png`, `P1_axonometry.png`: axonometrias individuais.
- `duplex.png`: sobreposição provisória sem cobertura, para inspeção.
- `roof-hypothesis.png`: hipótese da cobertura.
- `unresolved-map.png`: localização Q01–Q08.

Testes independentes: checksum DXF, validade das uniões, preservação das pegadas anteriores, 13 símbolos de vãos livres, cinco passagens de portas livres, proveniência de todos os componentes e área exata da triangulação. No Blender: 67 sólidos sem arestas não manifold; volume comparado com área × altura, erro máximo 0,0000055 m³. Relatórios JSON em `model/production/revision-02/`. Imagens técnicas inspecionadas; não são renders finais 4K.

## Reproduzir

Python externo: instalar `scripts/cad/requirements.txt`; executar por ordem:

```text
python scripts/cad/reconstruct_architecture.py
python scripts/cad/prepare_architectural_components.py
python scripts/cad/verify_architecture_v2.py
```

Abrir a produção anterior no Blender. Executar `scripts/blender_architecture_v2.py` via MCP; recusa sobrescrever uma revisão já existente. Executar depois `scripts/blender_verify_architecture_v2.py` para verificar e renderizar. Para outra iteração alterar explicitamente o nome da revisão e cenas antes de criar; não apagar os originais. O verificador atualiza apenas as malhas geradas da v02 e guarda essa revisão.

Próxima prioridade técnica: resolver a escada e o registo vertical com cortes/levantamento, compatibilizar revisões do cliente e completar vergas/peitoris. O avanço desta revisão é a cobertura substancial das paredes em planta; a arquitetura integral continua em desenvolvimento.
