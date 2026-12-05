# Enquadramentos de base para o Vizmaker · revisão 4

Planos tirados da própria visita 3D, com a mesma câmara do vídeo da revisão 4: mesma posição, direção e lente.
Têm 2560 × 1440 px e não incluem legendas, cabeçalho nem grão. Todas as divisões aparecem já com materiais.
São referências de aparência para a revisão 5. **Não são medições.**

## Nomes

`NNN_tipo_sítio_tempo.jpg`, por ordem do percurso. Por exemplo, `036_paragem_sala-cozinha-b_1m28.2s.jpg`.

- **paragem:** a câmara está parada a fazer uma panorâmica lenta. `-a`, `-b` e `-c` são o início, o meio e o fim.
- **ligacao:** a câmara está a andar entre divisões, como em `cozinha--wc-social`. Há cerca de um plano por segundo de vídeo.
- **aereo:** o interlúdio em que o piso 1 pousa sobre o piso 0. É uma maqueta vista de cima, e não interior.
- **tempo:** o momento em que o plano aparece no [vídeo da revisão 4](../revisao-4/duplex-revisao-4.mp4).

`index.json` tem a lista completa com o tempo de cada plano. `contacto-*.jpg` são folhas de contacto para veres tudo de uma vez.

## Como gerar no Vizmaker

1. **Um render por plano, a partir do plano.** Usa sempre a imagem como base (imagem para imagem), na mesma proporção 16:9.
2. **Mantém igual em todos:** o mesmo prompt de estilo e a mesma imagem de referência de estilo. A luz e os materiais têm de bater de divisão para divisão, porque o vídeo é contínuo.
3. **Pede para não mexer na arquitetura:** paredes, janelas, portas, escada, roupeiros, móveis fixos e teto ficam onde estão. Só mudam o acabamento, a luz e a decoração solta.
4. **Guarda o resultado com o mesmo número à frente**, por exemplo `036_vizmaker.jpg`. É assim que os comparo lado a lado.
5. **Prioridade:** começa pelas paragens `-b`, uma por divisão. Depois vêm as ligações, sobretudo a entrada, a escada e a passagem para o terraço.

## Por onde começar (20 planos)

- **Paragens, uma por divisão:** 009 quarto das crianças, 014 WC das crianças, 022 suite (TV), 026 suite (cama), 031 WC da suite,
  052 sala e cozinha, 057 cozinha, 062 WC social, 067 escritório, 074 banco em L, 081 grelhador, 092 piscina.
- **Ligações importantes:** 003 hall e escada, 007 entrada do quarto, 035 subida da escada, 050 chegada ao piso 1,
  055 sala com vista para o terraço, 070 passagem para o terraço, 087 e 089 piscina.

Os restantes planos completam o percurso. Nota:

- **037 a 040:** a câmara sobe pelo vazio da escada e vê o piso 0 de cima, como uma maqueta.
- **016, 019, 028, 029:** passagens junto a paredes e portas. Têm pouco interesse para o Vizmaker.

## Vídeos (opcional, no máximo 2 ou 3)

Faz imagem para vídeo a partir do render de que mais gostares, com 5 a 10 s e um movimento lento parecido com o da visita
naquele troço. Servem para mostrar o sol na parede, as cortinas, os reflexos e o ritmo. Não faças o percurso inteiro.

## O que acontece depois

Para cada render, faço uma lista do que aproveito (cor, materiais, luz, decoração) e do que ignoro por não bater com as plantas.
A geometria continua a vir do CAD e do Master v34.

Gerado com `node apps/duplex-scroll/tools/record.mjs angles http://127.0.0.1:8731/ <pasta> --size 2560x1440 --step 1`.
