# Duplex — landing page de scroll · proposta e decisões

25 novembro 2026. Subprojeto de teste de design e visualização, em `apps/duplex-scroll/`.
Inspirado no método de Casa Serra (Sam1983Aing): planta impressa que se torna a casa com o
scroll. A técnica foi estudada; o código não foi copiado (o repositório de referência não
tem licença).

## Decisões do utilizador (25-11-2026)

- **Direção A — a folha do arquiteto.** Os dois pisos começam lado a lado na folha, como no
  DXF. Ao subir a escada, o piso 1 levanta-se da folha e assenta sobre o piso 0.
- **Ordem do piso 1:** sala → cozinha → escritório → terraço (a do utilizador; a alternativa
  escritório → sala → cozinha → terraço ficou registada mas não foi escolhida).
- **Legenda da folha:** escolha livre do agente.

## Princípios mantidos

- A planta é o master v34 (cenas `CP_V08_P0`/`CP_V08_P1`) cortado a 1,20 m, visto de topo
  com lente de ≈ 1,6°. Não há geometria inventada.
- As cotas da folha são as 35 cotas reais do DXF. As áreas não são mostradas, para não
  apresentar valores derivados do modelo como medidas certificadas.
- O exterior da porta de entrada (faixa «Circulação 13.91 m²») não existe no modelo e não é
  inventado: a câmara pousa na soleira, sobre o papel.
- Texturas CC0 (Poly Haven). As Poliigon do master não são CC0 e não são exportadas.
- O lanço da escada, o terraço e o registo vertical P1/P0 seguem as hipóteses do modelo,
  que continuam por validar (`DECISION_LOG.md`).
- Página privada; não publicar sem decisão expressa.

## Planta e percurso

![Planta com percurso](planta-percurso.png)

![Direções A e B](direcoes-folha.png)

Piso 0: 9,77 × 5,91 m, pé-direito 2,50 m. Piso 1: 9,71 × 7,16 m, open space com teto
inclinado. Terraço 6,38 × 5,60 m em L, +0,36 m. Porta de entrada: vão de 0,90 m na parede sul
do hall, x 8,76…9,66 (medido nas paredes V08). Olhos da câmara a 1,55 m.

| # | Paragem | Notas |
|---|---|---|
| — | Folha | Lente ≈ 1,6°, folha A2 a 1:50 com legenda, cotas e escala gráfica |
| — | Paredes sobem | Corte do piso 0 de 1,20 para 2,40 m; piso 1 fica em desenho |
| 0 | Porta de entrada | Descida em dolly-zoom até à soleira |
| 1 | Hall | Primeiro varrimento de materiais, a partir da soleira |
| 2 | Quarto crianças | Porta de 0,80 m no corredor de 1,11 m |
| 3 | WC crianças | Porta de 0,86 m a partir do quarto |
| 4 | Suite | Abertura de 1,00 m no corredor |
| 5 | WC suite | Fundo do corredor |
| 6 | Escada | 14 degraus, 2,80 m; o piso 1 assenta sobre o piso 0 |
| 7 | Sala | Vista de todo o piso 1 |
| 8 | Cozinha | Ilha e coluna |
| 9 | Escritório | Junto à escada |
| 10 | Terraço | Três degraus, vão de 3,78 m; fim junto à piscina |

## Checkpoints

1. **Folha, paredes a subir, entrada no hall.** Gravar e mostrar antes de avançar.
   *Feito a 25-11-2026:* [gravação](checkpoint-1/duplex-checkpoint-1.mp4),
   [folha de contacto](checkpoint-1/contact.png). Aguarda revisão.
2. Piso 0 completo (quarto, WC, suite, WC, regresso, escada).
3. Piso 1 assenta; sala, cozinha, escritório.
4. Terraço e fecho; decisão de realismo (tempo real ou luz de Cycles cozida na RTX 4090).

*25-11-2026:* o utilizador aprovou o checkpoint 1 e pediu o projeto inteiro de uma vez, com
ajustes depois da revisão global. Os checkpoints 2–4 foram feitos juntos:
[gravação do percurso completo](percurso-completo/duplex-percurso-completo.mp4),
[folha de contacto](percurso-completo/contact.png).

Ajustes ao plano feitos durante a construção, por razões do modelo:

- **Escada.** A laje do piso 1 só abre o vazio a partir de y = −0,30 m; antes disso a altura
  livre sobre os degraus é inferior a 1,55 m. A câmara sobe sob a laje e só se eleva dentro do
  vazio. Fica registado como reforço da pendência da escada no `DECISION_LOG.md`.
- **Teto inclinado do piso 1.** Desce a 1,90 m nas fachadas (4,70 m absolutos). Enquanto a câmara
  vem de cima, as paredes do piso 1 crescem só até 1,85 m; o teto fecha-se por cima à chegada.
- **Realismo.** Ficou em tempo real melhorado (sol com sombras, céu, luzes de área do master);
  a luz de Cycles cozida fica como opção para a revisão.

Método do vídeo de referência a adotar a partir do checkpoint 2: opções de efeito gravadas em
vídeo em vez de descritas, e nota 0–10 por divisão dada por um avaliador independente (thread
filha noutro modelo), iterando até ≥ 8.
