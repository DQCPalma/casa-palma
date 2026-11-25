# Validação CAD — cotas e geometria por piso / 24 novembro 2026

Fecha o pendente «Verificar cotas CAD e hierarquia de revisões» de `data/project.json` na
parte das cotas. Toda a análise é reproduzível pelos scripts indicados; nenhum ficheiro de
desenho ou o master foram alterados.

Fonte: `assets/architecture/cad/2026.10.15 - RCC - Medidas Duplex Alterado.dxf`.
Modelo: `model/blender/Casa_Palma_Master_v34.blend` (sha256 `68bdd9ef…`, o mesmo que gerou a v35).

## Correção de 25-11-2026

A versão original desta nota dizia que as paredes comparadas eram as do modelo construído.
**Não eram.** `P0_architecture_wall` e `P1_architecture_wall` contêm os objetos `V03_CAD_*`:
as pegadas CAD importadas na reconstrução v03, com `SOLIDIFY` de altura zero. São referência,
não arquitetura construída. As paredes que as cenas de render `CP_V08_P0` e `CP_V08_P1` usam
são `V08_CAD_*`, em `P0_V07_wall` e `P1_V07_wall`, com altura e aberturas boolianas.

A ligação em falta foi feita e as conclusões aguentam, com uma ressalva:

- **Piso 0**: as paredes construídas `V08_CAD_P0_*` são **idênticas em XY** à pegada v03 —
  desvio máximo 0,00 mm, 100 % dentro de 10 mm. Tudo o que se concluiu para o piso 0,
  incluindo o corredor, vale para o modelo construído. O corredor foi medido de novo
  diretamente nas paredes construídas: **1,1100 m**.
- **Piso 1**: as paredes construídas são a pegada v03 **transladada em (+11,907, +1,245) m**
  para assentar sobre o piso 0, como num duplex real. A sobreposição é de 0,00 mm de mediana e
  95,2 % dentro de 10 mm, mas com **diferenças até 110,7 mm** em pontos isolados. Os números da
  secção 4 para o piso 1 descrevem a pegada de referência, não a parede construída.

As secções seguintes mantêm-se como foram escritas; leia-se «pegada de referência v03» onde
dizem «paredes do modelo», exceto onde a correção acima diz o contrário.

---

## 1. Escala: 1 unidade de desenho = 1 metro, medido

O cabeçalho do DXF declara `$INSUNITS=4`, ou seja milímetros. Está **errado**.

Prova independente, sem recorrer a valores nominais do cliente: o próprio CAD rotula as áreas
das varandas com `1.81 m²`. Medindo os polígonos correspondentes da layer `VIF`:

| Polígono | Área medida | Rótulo do CAD | Razão |
|---|---|---|---|
| Varanda B | 1.810 u² | 1.81 m² | 0.9999 |
| Varanda D | 1.810 u² | 1.81 m² | 0.9999 |
| Varanda A | 1.798 u² | 1.81 m² | 0.9932 |

Se as unidades fossem milímetros, a varanda teria 1,81 mm². As coordenadas do desenho ocupam
uma janela de cerca de 22 × 19 unidades, compatível com um apartamento em metros e absurda em
milímetros.

Isto substitui a inferência anterior, registada em `DECISION_LOG.md` a partir da coerência
entre a cota `1.110010708` e o valor nominal de 1,11 m indicado pelo cliente. A escala passa a
estar medida contra o próprio desenho, não deduzida de uma indicação externa.

## 2. As 35 cotas, localizadas e classificadas

`scripts/cad/extract_dimensions.py` → `data/cad/2026-10-15-dimensions.json`.

As 35 entidades `DIMENSION` da layer `_COTAS` pertencem todas à Fração L. Distribuição:
**12 no piso 0, 23 no piso 1**.

As duas plantas da fração estão lado a lado na folha, separadas em X ≈ 20239.87, num intervalo
vazio dos pontos de `_PAREDES`. A identificação dos pisos segue as etiquetas de compartimento e
a convenção de coleções do master:

- **P0** (planta à direita): Suíte ×2, Hall, I.S. ×2, Circulação, Varanda ×3, Floreira
- **P1** (planta à esquerda): Sala, Cozinha, Terraço, I.S., Circulação, Floreira ×2

Todas as cotas estão medidas em apenas dois eixos, a **202,8277°** e **292,8277°**, exatamente
perpendiculares entre si. Daí a rotação do edifício de **22,8277°**, coincidente com o valor
−22,8276632962846° já registado no `DECISION_LOG.md` por outra via.

### Cotas cujo valor não é a distância entre os pontos marcados

Numa cota linear rodada, o valor é a projeção sobre o eixo da cota. Em cinco casos a diferença
entre o valor cotado e a distância real entre os pontos de extensão é relevante para quem
reconstrua geometria a partir delas:

| Piso | Cota | Distância entre pontos | Diferença |
|---|---|---|---|
| P0 | 4,270 m | 4,303 m | +32,9 mm |
| P1 | 0,855 m | 0,881 m | +26,0 mm |
| P1 | 2,497 m | 2,511 m | +14,1 mm |
| P1 | 3,880 m | 3,885 m | +5,4 mm |
| P1 | 8,011 m | 8,015 m | +4,0 mm |

Nas restantes 30 a diferença é inferior a 1 mm. **Não usar estas cinco como distância ponto a
ponto.**

## 3. Registo do CAD no master: um único ajuste para os dois pisos

Rotação de −22,8276632962846° seguida da translação `(-29468.160, -17840.376)` leva coordenadas
do DXF a coordenadas do master. O mesmo ajuste serve P0 e P1, encontrado por procura
independente em cada piso e convergindo para o mesmo valor.

Isto melhora o registo anterior, que admitia «rotação/translação por piso e por conjunto».
O ficheiro de cotas inclui agora cada ponto de extensão também em coordenadas do modelo, por
isso qualquer cota pode ser verificada diretamente no Blender.

## 4. Geometria por piso: sobreposição medida

`scripts/blender_export_walls.py` + `scripts/cad/verify_model_against_cad.py`
→ `data/cad/2026-10-15-model-validation.json`.

Comparação entre `_PAREDES` do DXF e as coleções `P0_architecture_wall` / `P1_architecture_wall`,
amostrando a cada 10 cm nos dois sentidos.

| | P0 | P1 |
|---|---|---|
| Modelo → CAD, desvio mediano | 0,21 mm | 0,22 mm |
| Modelo → CAD, dentro de 50 mm | 83,3 % | 83,7 % |
| CAD → modelo, desvio mediano | 0,2 mm | 0,2 mm |
| Pontos CAD sem parede no modelo a menos de 300 mm | 425 | 46 |

Onde há parede nos dois lados, coincidem ao décimo de milímetro. O modelo está efetivamente
construído sobre este CAD.

### Zona do CAD sem correspondência no modelo — a confirmar

No piso 0 existe uma faixa de aproximadamente **9 × 4,2 m** com paredes no CAD e nada no modelo
(coordenadas do modelo x 1,36…10,30, y −6,79…−2,64). Corresponde à zona rotulada no CAD como
**«Circulação, 13.91 m²»**.

Procurando em todo o master, só existem ali objetos da piscina, a outra cota (z ≈ 3,4 m), e dois
objetos de sala/cozinha. Nenhuma arquitetura de piso 0.

A leitura mais provável é que se trate da **circulação comum do edifício**, fora da Fração L — o
desenho inclui áreas comuns, e a planta do piso 1 mostra «Elevador». Não está provado.
**Se alguma parte dessa área pertencer à fração, falta no modelo.** Confirmar antes de qualquer
entrega.

No piso 1 os 46 pontos sem correspondência concentram-se numa faixa estreita (x 1,36…1,63),
compatível com um remate de parede, não com um espaço em falta.

## 5. Corredor do piso 0: 1,11 m confirmado

O pedido do cliente de 19-10-2026 fixava **1,11 m de largura livre** no corredor do piso 0, com
estado «cota indicada pelo cliente; verificar na planta final». Fica verificado nas duas pontas:

- **No CAD**: existe uma cota de **1,11001 m**, a única com esse valor no desenho, no eixo
  transversal, na zona de circulação do piso 0 entre a Suíte e o Hall.
- **No modelo**: em x = 6,983 m, as paredes de `P0_architecture_wall` deixam um vão livre de
  **1,1100 m**, entre y = −2,188 e y = −1,078, exatamente onde a cota CAD se situa
  (y −1,079 a −2,188).

Diferença entre CAD e modelo: **0,01 mm**.

## Limites

- Compara traçados de parede em planta. Não valida espessuras, vãos, soleiras, pé-direito,
  cotas de nível nem compatibilização com arquitetura.
- As cotas são as do desenho recebido. Não são levantamento da obra nem certificação de execução.
- A classificação por piso deriva das etiquetas de compartimento, não de cotas de nível.
- A faixa «Circulação 13.91 m²» continua por esclarecer, como descrito acima.
- Continua por validar tudo o que o `DECISION_LOG.md` já marcava: alturas, escada, acesso ao
  terraço, guarda, fachada e circulação em uso.

## Reproduzir

```bash
python -m pip install -r scripts/cad/requirements.txt

python scripts/cad/extract_dimensions.py \
  "assets/architecture/cad/2026.10.15 - RCC - Medidas Duplex Alterado.dxf" \
  data/cad/2026-10-15-dimensions.json

blender -b model/blender/Casa_Palma_Master_v34.blend -noaudio \
  --python scripts/blender_export_walls.py -- data/cad/model-walls-v34.json

python scripts/cad/verify_model_against_cad.py \
  "assets/architecture/cad/2026.10.15 - RCC - Medidas Duplex Alterado.dxf" \
  data/cad/model-walls-v34.json \
  data/cad/2026-10-15-model-validation.json
```
