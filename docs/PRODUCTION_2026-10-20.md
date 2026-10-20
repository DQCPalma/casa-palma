# Produção CAD / Blender — primeira base por piso

Ficheiro: `model/blender/Casa_Palma_3D_Production.blend`.
Criado e inspecionado através da ligação **Blender MCP ao Blender aberto pelo utilizador**. A ligação permanece ativa. Originais não sobrescritos.

## Cenas e inventário

| Cena | Conteúdo | Estado |
|---|---|---|
| `Scene` | Referência original: 11 curvas, 621 splines, 11 layers | Coordenadas verificadas contra o JSON de origem; intactas |
| `CP_PLANTAS_2D` | 94 objetos; Piso 0 e Piso 1 separados, 35 referências de cotagem e câmara | Legibilidade verificada no Blender e em `model/production/floor-plans.png` |
| `CP_VOLUME_ESTUDO` | 33 objetos; referências por piso, 10 malhas de paredes/pilares, contornos abertos e câmara | Reconstrução parcial; alturas hipotéticas e reversíveis |

Layers mantidos: `_PAREDES`, `VIS`, `VIF`, `INVISÍVEIS`, `VÃOS`, `MOB`, `VAO`, `_EIXOS`, `_MOBILIÁRIO`, `_ACESS`, `0`. As trajetórias ficaram distribuídas em 370 no Piso 0 e 251 no Piso 1. Cada objeto derivado conserva os handles e layer da fonte.

O resumo `get_scene_info` do conector apresentou dimensões com margens (incluindo Z=2); a leitura direta de `bpy` confirmou curvas planas com Z=0 e `_PAREDES` com extensão original 22.312805 × 14.751352 unidades. As margens do conector não foram usadas como medições.

## Escala e orientação

O DXF declara `$INSUNITS=4`, mas o estilo `UP_1-50` e as 35 cotas não aplicam fator de conversão: `DIMLFAC=1`. Foram recalculadas as distâncias projetadas nos eixos de cada cota e comparadas com `get_measurement()`, com diferença inferior a 1e-7.

- `9FA4448F`: valor geométrico 1.110010708; texto CAD 1.11; corresponde ao intervalo de circulação representado no Piso 0 e ao nominal 1.11 m de F07. Fator nominal/geometria: 0.999990353.
- `9FA444D1`: 2.810000000; texto 2.81.
- `9FB35B47`: 1.770000000; texto 1.77.

Os dois últimos valores são verificações de coerência numérica com cotas presentes nos documentos, não certificação independente da correspondência de todas as divisões. **Adotado 1 unidade de desenho = 1 m**, sem redimensionamento para forçar cotas arredondadas. A calibração do desenho não é um levantamento as-built nem aprovação para execução.

Rotação derivada dos eixos de cotagem: −22.8276632962846°. Aplicada às cópias. Após rotação, os grupos separam-se por X=0 sem nenhuma trajetória atravessar essa linha: grupo de quartos/hall à direita na fonte = P0; grupo sala/cozinha à esquerda = P1. Apresentação reorganizada para P0 à esquerda e P1 à direita.

Origem, rotação, escala, coordenadas e cotas guardadas em `model/production/floor_geometry.json`. O deslocamento de apresentação é calculado pelos limites de cada piso, não é implantação física. **Os pisos não foram sobrepostos verticalmente:** falta a altura entre pisos e o registo geométrico preciso.

## Reconstrução iniciada e limites

Extraídos contornos fechados exclusivamente do layer `_PAREDES`, com arredondamento topológico de 0.00001 m. Foram excluídos um contorno da circulação comum e um fragmento residual de área inferior a 0.001 m². Não foram inventadas linhas para fechar regiões abertas.

Obtidas seis malhas no Piso 0 e quatro no Piso 1. Áreas extraídas do CAD; volumes gerados por modificadores `SOLIDIFY`, sem aplicar/destruir a malha de base.

As alturas de visualização são **hipóteses existentes F05/F06**:

- Piso 0: 2.50 m.
- Piso 1: 2.00 m, apenas altura lateral de estudo; **não representa a cobertura inclinada nem os 3 m centrais**.

Os nomes das coleções e propriedades dos objetos identificam `ALTURA_HIPOTESE` e `NOT_EXECUTION_APPROVED`. Nenhuma dimensão hipotética foi promovida a medida confirmada. A primeira imagem 3D é uma verificação de volumes parciais, não o duplex completo.

Há **54 ramos abertos** (43 P0, 11 P1), destacados em laranja em `CONTORNOS_ABERTOS_POR_REVER`. “Ramo” é um resultado topológico, não equivale a uma parede ou entidade CAD. Precisam de confronto com vãos, encontros e restantes layers antes de gerar sólidos adicionais.

Não foram reconstruídos automaticamente lajes, vergas, peitoris, cobertura, escada 3D, piscina, guardas ou carpintarias. Faltam cotas verticais e compatibilização; algumas decisões posteriores do cliente podem divergir do DXF.

## Verificações executadas

- 621 trajetórias atribuídas sem cruzamento entre grupos; 35 cotas verificadas numericamente.
- As 11 curvas da cena original continuam com os mesmos pontos, dentro da precisão float do Blender (<1e-5).
- Dez malhas avaliadas são fechadas/manifold; volumes coincidem com área CAD × altura hipotética, erro <1e-4 m³.
- Plantas e axonometria renderizadas em Workbench e inspecionadas visualmente. Não são renders Cycles finais.
- Relatório: `data/audit/production-verification.json`.
- Checksums dos novos entregáveis: `data/audit/production-manifest.json`.

## Reproduzir

Python: `ezdxf==1.4.5`, `shapely==2.2.0`. Blender utilizado: 5.2.3 LTS Release Candidate.

1. `python scripts/cad/build_floor_geometry.py`
2. Abrir uma cópia da referência CAD no Blender e executar `scripts/blender_production.py`. O script recusa substituir uma produção existente ou duplicar cenas.
3. Executar `scripts/blender_verify_production.py` e `scripts/blender_render_production.py` através de `bpy`/MCP ou Blender background.

Para regenerar, usar checkout/pasta de saída separado; não apagar a produção existente apenas para contornar a proteção. A imagem 3D pode ser inspecionada selecionando `CP_VOLUME_ESTUDO` no seletor de cenas. `CP_PLANTAS_2D` é a cena deixada aberta no final.

Próximo trabalho: resolver os ramos abertos com revisão explícita por segmento, completar a tabela de vãos e recolher níveis/alturas. Só depois fechar volumes finais e alinhar pisos em Z.
