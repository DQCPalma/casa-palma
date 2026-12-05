# Agent handoff — CASA PALMA

Leia, por esta ordem: `README.md`, `docs/STATUS.md`, `docs/DECISION_LOG.md`, `docs/SOURCE_OF_TRUTH.md`, `data/project.json`, `assets/MANIFEST.json`.

Objetivo: projeto integral de interiores do T2 duplex (Fração L), navegação 3D web, renders por divisão e walkthrough. Repositório público (desde 05-12-2026).

**Restrições mandatórias**
1. Plantas e cotas técnicas validadas são a fonte de verdade geométrica. Estudos visuais e imagens geradas não são medições.
2. Não inferir que os itens de `data/project.json` classificados como `working_assumption` ou `pending_validation` foram aprovados para execução.
3. Antes de alterar escada, guarda, roupeiros, paredes, corredores, WCs, ilha ou piscina, verificar `docs/DECISION_LOG.md`.
4. Não chamar ao conteúdo em `apps/viewer` o código recuperado da antiga versão publicada; é um novo scaffold.
5. Não anunciar 4K, vídeo ou modelo 3D final sem evidência de ficheiros e execução verificável.
6. O repositório GitHub `DQCPalma/casa-palma` é público desde 05-12-2026 por decisão do utilizador. Não acrescentar segredos, credenciais nem dados pessoais; confirmar com o utilizador antes de publicar novos assets sensíveis.
7. Após cada sessão, atualizar `docs/STATUS.md`, `docs/DECISION_LOG.md` e, se aplicável, `data/project.json`. Guardar notas sucintas em `history/summaries/`.
8. Novos ficheiros binários em `assets/` requerem regenerar ou atualizar `assets/MANIFEST.json` e passar `scripts/verify_assets.py`.

**Sequência de trabalho**: recuperar o código da visita v1.5 → reconstruir CAD com cotas → validar geometria por piso → mobilário/FF&E → renders por divisão → vídeo e export web autónomo.
