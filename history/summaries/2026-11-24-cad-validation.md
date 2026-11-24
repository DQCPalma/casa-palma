# Validação CAD — cotas e geometria por piso, 24 novembro 2026

Sessão de análise. Nenhum DXF, DWG ou master foi alterado; só se acrescentaram scripts, JSON de
análise e documentação.

## O que ficou verificado

**Escala.** O cabeçalho do DXF declara `$INSUNITS=4` (milímetros) e está errado. Medindo os
polígonos de varanda da layer `VIF` contra o rótulo de área do próprio CAD, `1.81 m²`, obtém-se
1,810 e 1,798 u², razão 0,9999. Logo 1 unidade de desenho = 1 metro, agora medido em vez de
inferido a partir da coerência entre a cota 1.110010708 e o valor nominal indicado pelo cliente.

**As 35 cotas.** Extraídas com posição, eixo e piso: 12 em P0, 23 em P1. As duas plantas da
fração estão lado a lado, separadas em X ≈ 20239.87. Todas as cotas estão em apenas dois eixos,
202,8277° e 292,8277°, de onde sai a rotação do edifício de 22,8277°, coincidente com o valor já
registado a 21-10-2026 por outra via. Cinco cotas são projeções cujo valor difere da distância
entre os pontos marcados, até +32,9 mm; não servem como distância ponto a ponto.

**Registo no master.** Rotação −22,8276632962846° e translação (−29468.160, −17840.376) levam
coordenadas do DXF ao master. O mesmo ajuste serve os dois pisos, procurado separadamente em
cada um e convergindo para o mesmo valor — melhora o registo anterior, que admitia ajuste por
piso e por conjunto.

**Paredes por piso.** Sobreposição amostrada a 10 cm nos dois sentidos entre `_PAREDES` e as
coleções `P0_architecture_wall` / `P1_architecture_wall`: desvio mediano de 0,21 mm em P0 e
0,22 mm em P1, com 83 % dos pontos dentro de 50 mm. O modelo está construído sobre este CAD.

**Corredor do piso 0.** O pedido do cliente de 19-10-2026 fixava 1,11 m de largura livre, com
estado «verificar na planta final». O CAD tem uma cota única de 1,11001 m entre a Suíte e o Hall;
o modelo deixa um vão livre de 1,1100 m em x = 6,983, entre y = −2,188 e y = −1,078, exatamente
no mesmo sítio. Diferença de 0,01 mm.

## O que ficou por esclarecer

No piso 0 há uma faixa de cerca de 9 × 4,2 m (modelo x 1,36…10,30, y −6,79…−2,64) com paredes no
CAD e sem qualquer arquitetura P0 no master. Corresponde ao rótulo «Circulação 13.91 m²». A
leitura provável é circulação comum do edifício, fora da Fração L — o desenho inclui áreas
comuns e a planta do piso 1 mostra «Elevador» —, mas não está provado. Se alguma parte pertencer
à fração, falta no modelo.

## Evidência e reprodução

`docs/CAD_VALIDATION_2026-11-24.md` com os números e os limites.
`data/cad/2026-10-15-dimensions.json` com as 35 cotas, cada uma também em coordenadas do modelo.
`data/cad/2026-10-15-model-validation.json` com os desvios por piso e a medição do corredor.
Scripts: `scripts/cad/extract_dimensions.py`, `scripts/blender_export_walls.py` e
`scripts/cad/verify_model_against_cad.py`. O exportador foi corrido contra o master e reproduz
exatamente os dados usados na análise.

## Limites

Compara traçados de parede em planta. Não valida espessuras, vãos, soleiras, pé-direito, cotas de
nível nem compatibilização com arquitetura. Não é levantamento da obra nem certificação de
execução. Mantêm-se todas as pendências anteriores: alturas, escada, acesso ao terraço, guarda,
fachada e circulação em uso.

## Nota de ambiente

A sessão correu em sandbox Cloudroom ARM64. Não existe build de Blender para Linux ARM64, pelo
que a Blender 5.2.3 corre sob emulação x86 — suficiente para análise e scripts, inviável para
render. O circuito de render remoto foi validado à parte: a vista `hall-1` foi re-renderizada no
computador do utilizador, em Cycles OptiX, e comparada com o ficheiro da v35 com PSNR de
78,65 dB e diferença máxima de 3/255.
