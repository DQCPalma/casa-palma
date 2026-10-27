# Piscina e terraco v24

## 27-10-2026 — v24: pavimento 120 cm, decoracao e auditoria dimensional da piscina

Pavimento alterado de modulo 60 para 120 cm; juntas 3 mm e recortes perimetrais, mantendo material mineral existente. Cada modulo substitui 2 x 2 anteriores. Modelo independente Master v24, originais preservados.

Muro junto ao vidro: prateleira estreita de carvalho (2,04 m de comprimento, 16 cm de projecao), suportes bronze, duas lanternas de vidro com velas e luz propria, vaso ceramico e taca. Geometria autoral Blender. Addon Poliigon reutilizou carvalho 7760 com resultado FINISHED, sem compras. Nao sao assets de lanternas comprados ao Poliigon.

Auditoria por bounding boxes mundiais dos objetos existentes, exportada para pool-measurements.json. Piscina inalterada, hash identico antes/depois. Cotas do MODELO, nao levantamento de obra ou desenho de fabrico aprovado:

| Elemento | Medida atual |
|---|---|
| Conjunto piscina, plataformas e canteiros | 3,88 x 2,60 m |
| Base da faixa piscina + lateral, sem canteiros/faixa posterior | 3,40 x 2,00 m |
| Faixa nominal de agua, incluindo paredes | 2,40 x 2,00 m |
| Agua livre modelada | 2,24 x 1,84 m |
| Profundidade do volume de agua | 0,719 m |
| Topo acima do pavimento-base | 0,87 m (0,866 m acima do novo revestimento) |
| Nivel de agua e terra | 0,82 m acima da base |
| Banco frontal lateral | 1,00 x 0,45 m; altura 0,45 m |
| Plataforma lateral nivelada | largura 1,00 m |
| Plataforma posterior | profundidade 0,40 m |
| Canteiros laterais | 0,24 m exteriores; terra livre 0,19 m |
| Canteiro posterior | 0,20 m exterior; terra livre 0,15 m |
| Parede posterior | altura 2,50 m; espessura 0,10 m |
| Painel de vidro | 2,24 x 0,59 m; espessura provisoria 0,032 m |

Discrepancia: os 3,00 m iniciais passaram a 3,40 m na faixa principal ao acrescentar 40 cm ao banco de 60 cm. O pedido de agua liquida 2,40 x 2,00 m nao e cumprido pelo modelo, que desconta duas paredes de 8 cm em cada direcao. Manter envelope 3,88 x 2,60, plataforma 1 m e canteiros indicados nao permite simultaneamente essa agua liquida com paredes positivas. Nao corrigir esta incompatibilidade escondendo espessuras. Cotas verticais e espessuras continuam propostas, nao validacao estrutural. Os 2,60 m excluem a parede traseira de 10 cm; incluindo-a o limite de profundidade e 2,70 m, sem remates salientes.

A vista frontal confirma banco a DIREITA, corrigindo leitura verbal anterior do agente. A chaise antiga integrada na piscina permanece, distinta da chaise nova v22 retirada na v23; nao foi modificada nesta auditoria.

Cinco previews Cycles/OptiX 1920x1080, 64 samples. Tres pranchas cotadas com projecao de coordenadas 3D sobre os renders: planta, frente, axonometria. Planta oculta vegetacao/mobiliario para leitura; restantes mostram conjunto. Nao declarar renders finais ou geometria aprovada. A profundidade radicular dos canteiros permanece indeterminada.
