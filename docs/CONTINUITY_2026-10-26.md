# Casa Palma — continuidade e handoff (26-10-2026)

## Objetivo

Conservar um arquivo GitHub privado, reproduzível e auditável de todo o projeto CASA PALMA / DUPLEX e continuar, com base no CAD e nas decisões rastreáveis, até renders 4K reais por divisão, vídeo de apresentação e visualizador 3D autónomo em browser. Não interpretar previews como aprovações.

## Repositório e versão

- Repositório: `DQCPalma/casa-palma` (privado), branch `main`.
- Master Blender mais recente verificado: `model/blender/Casa_Palma_Master_v16.blend`.
- Último trabalho geométrico registado: `history/summaries/2026-10-26-office-v16.md` (peitoris das duas janelas do escritório); os outros vãos da fachada foram revistos nas v13–v15.
- Visuais v16: `model/visual-v16/index.html`, duas previews de 1920×1080, com hash e render log. Galeria de mobiliário e catálogo: `model/visual-v15/`, `docs/FURNITURE_V15.md`.
- A pasta `model/web-v16/` descreve a importação da versão **histórica web v1.6**, não uma publicação web do Master Blender v16.

## Fonte de verdade e restrições

Ler antes de alterar: `AGENTS.md`, `docs/STATUS.md`, `docs/DECISION_LOG.md`, `docs/SOURCE_OF_TRUTH.md`, `data/project.json`, `assets/MANIFEST.json`. Valem plantas finais cotadas e decisões formalizadas; propostas visuais não substituem medição técnica. Guardar masters anteriores e evitar substituição destrutiva. Repositório deve continuar privado.

## Prioridades de continuidade

1. Validar geometria do duplex e compatibilização da escada, cobertura e acesso ao terraço, sem transformar hipóteses em medidas aprovadas.
2. Cruzar os 16 conjuntos v15 com referências e dimensões; verificar espaço de circulação, vãos, carpintarias, WCs e equipamento de cozinha.
3. Compatibilizar a piscina e terraço com desenho de execução (níveis, espessuras, medidas úteis, cargas, impermeabilização e drenagem).
4. Concluir renders fotorealistas 4K, por divisão, com câmaras, materiais, iluminação e critérios de revisão, acompanhados de fontes e verificações.
5. Produzir vídeo walkthrough contínuo e viewer 3D web independente, com modelo atualizado, navegação e publicação verificável.
6. Importar a exportação oficial do chat DUPLEX: `history/transcripts/` e `history/raw/` estão vazios de mensagens literais. Ver `docs/CHAT_EXPORT.md`; nunca chamar aos resumos 'transcrição integral'.

## Estado de manutenção

Esta nota documenta a retoma entre chats; **não** altera geometria, renders ou decisões do cliente. Para detalhes de cada revisão, ver o fim de `docs/STATUS.md` e `history/summaries/`. Atualizar o topo de `docs/STATUS.md` e o ponto de entrada do `README.md` sempre que uma nova versão se tornar a referência principal.
