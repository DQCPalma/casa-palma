# CASA PALMA

> **Visita atual v35:** [38 imagens Full HD Cycles/OptiX](model/visual-v35/index.html) · [Notas](docs/OVERVIEW_V35.md). Renderizadas em 6 novembro 2026 do Master v34.

> **Atual v34:** [Exterior e correções](model/visual-v34/index.html) · [Master Blender](model/blender/Casa_Palma_Master_v34.blend) · [Medidas e limites](docs/CHANGES_V34.md).

> **Atual v32:** [Visita completa — 38 renders Full HD](model/visual-v32/index.html) · [Master Blender](model/blender/Casa_Palma_Master_v32.blend) · [Notas](docs/CHANGES_V32.md).

> **Revisão atual v31:** [Cinco previews das correções](model/visual-v31/index.html) · [Master Blender](model/blender/Casa_Palma_Master_v31.blend) · [Notas](docs/CHANGES_V31.md).

> **Revisão atual v30:** [Beliche e carpintarias — 5 previews](model/visual-v30/index.html) · [Master Blender](model/blender/Casa_Palma_Master_v30.blend) · [Notas](docs/CHANGES_V30.md).

> **Revisão atual v29:** [9 previews Full HD](model/visual-v29/index.html) · [Master Blender v29](model/blender/Casa_Palma_Master_v29.blend) · [Alterações e limitações](docs/CHANGES_V29.md).

> **Visita integral atual — v28:** [30 imagens Full HD Cycles/OptiX](model/visual-v28/index.html), renderizadas do [Master v27](model/blender/Casa_Palma_Master_v27.blend). [Notas e limitações](docs/OVERVIEW_V28.md). Estado atual de estudo, não aprovação final.

> **Estado atual — 26-10-2026 (Master Blender v16):** [resumo de continuidade](docs/CONTINUITY_2026-10-26.md) · [master v16](model/blender/Casa_Palma_Master_v16.blend) · [galeria de revisão v16](model/visual-v16/index.html) · [estado detalhado](docs/STATUS.md). Duas previews v16 a 1920×1080; **não** são renders finais nem modelo de execução validado. A pasta `model/web-v16/` é a importação da antiga visita web v1.6, não um novo website final.

> **Mobiliário v15:** [galeria](model/visual-v15/index.html) · [Master Duplex](model/blender/Casa_Palma_Master_v15.blend) · [biblioteca Blender](model/blender/Casa_Palma_Furniture_Library_v15.blend). 16 conjuntos interpretados das fotografias; previews e dimensões propostas.


> **Revisão v09:** [piscina e janelas corrigidas](model/visual-v09/index.html) · [relatório dimensional](docs/POOL_V09.md). Quatro previews Cycles; banco lateral de 1 m; janelas de 60 cm. Água nominal e água livre diferenciadas; validação construtiva pendente.

> **Visita visual v06:** [galeria de todos os espaços](model/visual-v06/index.html) · [relatório](docs/VISUAL_V06.md). 24 previews e seis estudos 4K nativos; validação arquitetónica e aprovação final pendentes.

> **Master v05:** [relatório](docs/INTERIORS_V05.md) · [galeria local](model/interiors-v05/index.html). Materiais do construtor, vidro recuado e piscina específica; três pilotos Cycles. Produção e validação ainda incompletas.


**Arquivo de arquitetura, interiores e base de desenvolvimento 3D do DUPLEX.**

> **Master v04:** [relatório da cobertura e vãos](docs/ARCHITECTURE_V04.md) · [galeria comparativa](model/architecture-v04/index.html). Cobertura orientada corretamente e caixilharias reconstruídas; conflito de altura no acesso ao terraço e compatibilização da escada ainda pendentes. A v04 não é arquitetura final validada.

> **Atualização — 21-10-2026:** [Master v03 e relatório](docs/HYBRID_V03.md) integram o CAD com os interiores recuperados da v1.6. [Galeria comparativa e pilotos Cycles](model/hybrid-v03/index.html). Ficheiro: `model/blender/Casa_Palma_Master_v03.blend`. Geometria vertical e compatibilização continuam provisórias; não é projeto de execução nem apresentação final 4K.

> **Estado — 20-10-2026:** código original da visita até v1.6 recuperado em `apps/legacy-site/`, com histórico Git em `history/source/`. DXF e master Blender preservados; referência CAD 2D preparada. Modelo arquitetónico validado e chat literal continuam pendentes. Ver `docs/AUDIT_2026-10-20.md` e `docs/BLENDER_QUICKSTART.md`.

Site anteriormente publicado: https://casa-palma.diogocpalma.chatgpt.site (referência externa, versão mencionada v1.5; disponibilidade não verificada nesta migração).

## Abrir o projeto

1. **Decisões e cotas:** `docs/DECISION_LOG.md` e `data/project.json`.
2. **Plantas e DWG:** `assets/architecture/`, distinguindo originais do construtor e estudos.
3. **Documentação e moodboards:** `assets/design/`, fotos da obra em `assets/site-photos/`.
4. **Histórico do projeto:** `history/`. O resumo reconstruído já está incluído; para obter as **mensagens exatas**, importar a exportação do ChatGPT (ver `docs/CHAT_EXPORT.md`).
5. **Código:** `apps/viewer/` inclui um *starter* Three.js novo, não o código-fonte da v1.5. A reconstrução geométrica aguarda CAD validado.

## Estrutura

```text
casa-palma/
├── README.md                         ponto de entrada
├── AGENTS.md                         instruções para agentes / Codex
├── docs/                             decisões, estado, fontes e próximos passos
├── data/project.json                 fatos, cotas e níveis de confiança
├── assets/
│   ├── MANIFEST.json                 inventário com SHA-256
│   ├── architecture/                  DWG, plantas, layouts
│   ├── design/                        acabamentos, moodboards, estudos
│   ├── site-photos/                   fotografias originais em ZIP
│   ├── pool/                          referências e imagens conceptuais
│   └── references/screenshots/       capturas anexadas
├── history/
│   ├── summaries/                     cronologia recuperada, NÃO verbatim
│   ├── transcripts/                   destino para chats exportados
│   └── raw/                           JSON apenas dos chats do DUPLEX
├── apps/viewer/                      scaffold Three.js / Vite (novo)
├── model/                            nota da geometria validada pendente
├── scripts/                          validar ativos, importar ChatGPT, publicar
└── .github/workflows/                 validações automatizadas
```

## Princípios

- **As plantas CAD validadas prevalecem sobre renders e representações aproximadas.** Nunca extrapolar medidas a partir de uma imagem ilustrativa.
- Preservar o original; novas revisões devem ser adicionadas e versionadas, nunca substituir silenciosamente o original.
- Separar **confirmado**, **hipótese autorizada**, **em estudo** e **por confirmar**.
- Registar as mudanças em `docs/DECISION_LOG.md` e rever `data/project.json`.
- Repositório **privado**: há informação de habitação, imagens interiores e ficheiros do promotor.

## Publicar no GitHub

Consultar [`docs/GITHUB_SETUP.md`](docs/GITHUB_SETUP.md) para criar o repositório **privado** `DQCPalma/casa-palma` e publicar todo o arquivo num único passo em Windows/PowerShell.

## Validar arquivos

Em Windows / PowerShell, com Python 3.10+:

```powershell
python scripts/verify_assets.py
```

Para iniciar a nova base 3D (não a v1.5 histórica):

```powershell
cd apps/viewer
npm install
npm run dev
```

O visualizador mostra grelha técnica enquanto não existir geometria verificada. Não interpreta PDFs/DWG automaticamente.

## O que falta recuperar

- **Exportação integral do chat `DUPLEX`:** não existe acesso direto, por esta ferramenta, a todas as mensagens exatas. `docs/CHAT_EXPORT.md` explica a importação local em Markdown + JSON.
- **Código original recuperado:** `apps/legacy-site/` e bundle completo; separado do scaffold `apps/viewer/`.
- **Modelo validado e visualização final:** pendentes. A v1.6 recuperada contém dez imagens 3840×2160 e vídeo de estudo de 40 s; não são renders fotorealistas finais nem percurso contínuo.

Estado e inventário completo: `docs/STATUS.md` e `assets/MANIFEST.json`.
