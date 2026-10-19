# CASA PALMA

**Arquivo de arquitetura, interiores e base de desenvolvimento 3D do DUPLEX.**

> **Estado:** arquivo inicial organizado em 19-10-2026. O conjunto é útil para continuidade do projeto, mas **não é** o código original da visita 3D publicada nem uma transcrição integral do chat antigo. Esses dois elementos têm importação pendente.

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
- **Código exato da versão publicada do site:** a existência do site não equivale a disponibilizar seu código-fonte; fornecer o projeto de origem ou exportar o código do criador.
- **Modelo 3D geométrico validado, renders 4K finais, vídeo walkthrough final:** não estão demonstravelmente disponíveis nos materiais recuperados; não são simulados neste arquivo.

Estado e inventário completo: `docs/STATUS.md` e `assets/MANIFEST.json`.
