# Cruzamento do terraço e correção da validação CAD — 25 novembro 2026

Sessão de análise. Nenhum DXF, DWG ou master foi alterado.

## Correção à nota de 24-11-2026

A validação de ontem dizia ter comparado o CAD com as paredes do modelo construído. Não
comparou. As coleções `P0_architecture_wall` e `P1_architecture_wall` contêm os objetos
`V03_CAD_*`: as pegadas CAD importadas na reconstrução v03, com `SOLIDIFY` de altura zero. São
referência. As paredes que as cenas de render `CP_V08_P0` e `CP_V08_P1` usam são `V08_CAD_*`,
em `P0_V07_wall` e `P1_V07_wall`, com altura e aberturas boolianas.

A ligação em falta foi feita:

- **Piso 0**: as paredes construídas são idênticas em XY à pegada v03 — desvio máximo 0,00 mm,
  100 % dentro de 10 mm. O corredor foi remedido diretamente nelas: **1,1100 m**. As conclusões
  de ontem para o piso 0 aguentam.
- **Piso 1**: a geração construída é a pegada v03 transladada em **(+11,907, +1,245) m** para
  assentar sobre o piso 0, como num duplex real. Mediana 0,00 mm e 95,2 % dentro de 10 mm, mas
  com diferenças até **110,7 mm**. Os números de ontem para o piso 1 descrevem a referência,
  não a parede construída.

## Cruzamento do terraço

Dois trabalhos independentes mediram o mesmo terraço do mesmo master, em sentidos opostos: a
planta cotada extraída do Blender para DXF (85 cotas) e as cotas do DXF de arquitetura
registadas no master. Nunca tinham sido confrontados.

As quatro cotas CAD do terraço batem com as do modelo: 3,880→3,880 (0,00 mm),
2,800→2,800 (0,00 mm), 2,795→2,796 (+1,00 mm), 2,497→2,497 (+0,45 mm).

Geometricamente, as cotas CAD levadas ao referencial construído abrangem x 1,604…7,980 e
y −7,934…−2,339; o contorno da laje no modelo é x 1,603…7,980 e y −7,934…−2,338. Cantos dentro
de 0,51 mm. As cotas fecham também por soma: 3,880 + 2,497 = 6,3766 contra 6,3770 de largura, e
2,800 + 2,795 = 5,5950 contra 5,5955 de profundidade.

Conclusão: o contorno do terraço no modelo é o do CAD, abaixo de 1 mm. As divergências
registadas em `model/terrace-plan/LEIA_ME.md` — água útil de 2,240 × 1,840 m contra 2,40 × 2,00
pedidos, avanço de 0,200 m do bloco além da laje — são do interior, piscina e bloco, não do
contorno.

## O pendente da «Circulação 13.91 m²» saiu reforçado

O terraço do piso 1 assenta exatamente sobre a faixa que a planta do piso 0 rotula «Circulação,
13.91 m²». Varrendo as 12 679 instâncias avaliadas do master nessa faixa: 5553 instâncias,
todas a z ≥ 3 m, nenhuma abaixo de z = 2,60 m. Não há laje nem parede de piso 0 sob o terraço.

O terraço está modelado sobre um espaço que o CAD desenha e o modelo não tem. Continua por
confirmar se pertence à Fração L.

## Evidência e reprodução

`docs/TERRACE_CROSSCHECK_2026-11-25.md`, `data/cad/2026-11-25-terrace-crosscheck.json` e
`scripts/cad/crosscheck_terrace.py`. O exportador `scripts/blender_export_walls.py` passa agora
a extrair as duas gerações de paredes, e `scripts/cad/verify_model_against_cad.py` compara a
construída com a referência e mede o corredor nas duas.

## Limites

Compara valores de cota, traçados de parede e o contorno da laje em planta. Não valida alturas,
espessuras, vãos, estrutura, drenagem, guardas nem profundidade de plantação. Não é levantamento
da obra nem certificação de execução.
