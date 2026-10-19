# Publicar o projeto Casa Palma no GitHub (Windows)

O projeto deve ser publicado num **repositório privado**, dado que inclui plantas da casa, fotografias e documentos técnicos. **Não** extrair um ZIP completo de exportação da conta ChatGPT para esta pasta.

## Método recomendado — uma única publicação automática

1. Extrai `Casa_Palma_GitHub_Repository_2026-10-19.zip`, obtendo a pasta `casa-palma`.
2. Abre o PowerShell nessa pasta. O computador necessita de **Git**, **Python 3** e [GitHub CLI](https://cli.github.com/) (`gh`). Para instalar esta última no Windows, podes usar `winget install --id GitHub.cli`.
3. Faz login localmente no GitHub CLI (este passo não reutiliza automaticamente a ligação do ChatGPT):

   ```powershell
   gh auth login
   ```

4. Publica usando o script que verifica os SHA-256 dos ficheiros, cria o repositório privado se necessário e faz `push`:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\publish.ps1
   ```

5. Confirma o conteúdo em <https://github.com/DQCPalma/casa-palma>. O script não faz *force push* nem altera outros repositórios.

## Alternativa — se não quiseres instalar GitHub CLI

1. Cria no browser um repositório **Private**, vazio, com nome `casa-palma` em <https://github.com/new>. Não selecionar `Initialize with README`, `.gitignore` ou licença: o arquivo já os contém.
2. Na pasta extraída, executa:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\publish.ps1 -ManualRepo
   ```

3. Quando solicitado, confirma visualmente no GitHub que o repositório é privado, e escreve `PRIVATE` no terminal.

## Próximas sincronizações

```powershell
python scripts/verify_assets.py
git add -A
git commit -m "docs: update Casa Palma project state"
git push
```

Após importar novas imagens/documentos, **atualizar o inventário SHA-256**; nunca forçar a verificação ignorando divergências. Consulta `AGENTS.md` e `docs/SOURCE_OF_TRUTH.md` para a política de versões e a prioridade das fontes.

## O que continua pendente

- Conversa `DUPLEX` em texto integral: seguir `docs/CHAT_EXPORT.md` e importar **apenas** a conversa correta.
- Código original do visualizador publicado (referido como v1.5): não está incluído neste snapshot.
- Modelo completo com geometria validada, renders finais 4K e vídeo walkthrough: não podem ser assumidos como concluídos.
