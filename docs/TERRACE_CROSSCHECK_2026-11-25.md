# Cruzamento das cotas do terraço — CAD contra modelo / 25 novembro 2026

Dois trabalhos independentes mediram o mesmo terraço em sentidos opostos, ambos a partir do
master `Casa_Palma_Master_v34.blend` (sha256 `68bdd9ef…`, idêntico nos dois):

- **Do modelo para o desenho**: `model/terrace-plan/Casa_Palma_Terraco_Cotado.dxf`, 85 cotas
  extraídas do Blender, 24-11-2026.
- **Do desenho para o modelo**: `data/cad/2026-10-15-dimensions.json`, as cotas do DXF de
  arquitetura registadas no master, 24-11-2026.

Nenhum dos dois tinha sido confrontado com o outro. É o que esta nota faz.

## O referencial, que não era o mesmo

As cotas CAD estão no referencial da pegada v03, onde os dois pisos ficam lado a lado em X,
como na folha de desenho. As cotas do modelo estão no referencial construído, onde o piso 1
assenta sobre o piso 0.

A translação de empilhamento é **(+11,907, +1,245) m**, medida por sobreposição das paredes
construídas `V08_CAD_P1_*` sobre a pegada `V03_CAD_P1_*`, e não arbitrada. É exatamente o mesmo
desvio em X que separa o DXF do terraço da posição da pegada v03 do terraço no master — o que
confirma, por uma segunda via, que o DXF do terraço está no referencial construído.

## Confronto valor a valor

O CAD tem quatro cotas na zona do terraço. Todas têm correspondência nas 85 cotas extraídas do
modelo:

| Cota CAD | Cota do modelo | Diferença |
|---|---|---|
| 3,8800 m | 3,8800 m | **0,00 mm** |
| 2,8000 m | 2,8000 m | **0,00 mm** |
| 2,7950 m | 2,7960 m | +1,00 mm |
| 2,4966 m | 2,4970 m | +0,45 mm |

## Confronto geométrico

As quatro cotas CAD, levadas ao referencial construído, abrangem **x 1,604…7,980** e
**y −7,934…−2,339**. O contorno da laje extraído do modelo é **x 1,603…7,980** e
**y −7,934…−2,338**.

Desvio nos quatro cantos: **+0,51 / +0,01 mm em X** e **+0,11 / −0,34 mm em Y**.

As cotas também fecham por soma, o que é uma verificação independente da anterior:

- 3,880 + 2,497 = **6,3766 m** contra a largura da laje no modelo, **6,3770 m** — −0,40 mm
- 2,800 + 2,795 = **5,5950 m** contra a profundidade da laje, **5,5955 m** — −0,46 mm

## Conclusão

Os dois caminhos independentes concordam **abaixo de 1 mm** em todas as medidas confrontadas.
A laje do terraço no modelo é, dimensionalmente, o terraço do CAD. As divergências registadas
em `model/terrace-plan/LEIA_ME.md` — água útil de 2,240 × 1,840 m contra os 2,40 × 2,00 m
pedidos, e o avanço de 0,200 m do bloco além da laje — **não vêm do contorno do terraço**, que
está certo. São do interior: piscina e bloco.

## Um achado que isto trouxe

O terraço do piso 1 assenta exatamente sobre a zona que a planta do piso 0 rotula
**«Circulação, 13.91 m²»** — a mesma faixa que a validação de 24-11 deu como presente no CAD e
ausente do modelo.

Varrendo as 12 679 instâncias avaliadas do master nessa faixa (x 1,3…10,4, y −8,3…−2,64):
**5553 instâncias, todas a z ≥ 3 m**, ou seja no terraço. **Zero abaixo de z = 2,60 m**, o nível
do piso 0. Não há laje, parede ou qualquer geometria de piso 0 sob o terraço.

Isto reforça o pendente, em vez de o resolver: o terraço está modelado sobre um espaço que o
CAD desenha e o modelo não tem. Continua por confirmar se essa circulação pertence à Fração L.

## Limites

Compara valores de cota e o contorno da laje em planta. Não valida alturas, estrutura, drenagem,
guardas nem profundidade de plantação. Não é levantamento da obra nem certificação de execução.
Mantêm-se as divergências e limitações de `model/terrace-plan/LEIA_ME.md`.

## Reproduzir

```bash
python scripts/cad/crosscheck_terrace.py \
  data/cad/2026-10-15-dimensions.json \
  data/cad/2026-10-15-model-validation.json \
  model/terrace-plan/Casa_Palma_Terraco_Cotado.dxf \
  data/cad/2026-11-25-terrace-crosscheck.json
```
