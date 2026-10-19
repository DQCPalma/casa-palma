# Preservar o histórico integral do chat DUPLEX

**Limitação:** a presente migração recuperou contextos e anexos, mas **não lê automaticamente todas as mensagens exatas** da conversa antiga. Nunca se deve substituir o log original por um resumo e dizer que o histórico está completo.

## Exportação oficial

1. No ChatGPT, abrir **Settings → Data Controls → Export data** e solicitar a exportação. A nomenclatura pode variar conforme a interface.
2. Aguardar o email de exportação, descarregar o ZIP para o computador e guardar o original **fora do repositório**. O ZIP inclui potencialmente todas as conversas da conta, mesmo as não relacionadas.
3. Instalar Python 3.10+ (se necessário) e abrir PowerShell no diretório da cópia local `casa-palma`.
4. Inspecionar títulos (opcional):

```powershell
python scripts/import_chatgpt_export.py "C:\Users\UTILIZADOR\Downloads\chatgpt-export.zip" --list
```

5. Importar o(s) chat(s) do projeto:

```powershell
python scripts/import_chatgpt_export.py "C:\Users\UTILIZADOR\Downloads\chatgpt-export.zip" --match DUPLEX --match "Casa Palma"
```

6. Confirmar a importação em `history/transcripts/` (Markdown legível) e `history/raw/` (JSON original apenas das conversas selecionadas). Inspecionar informações privadas e fazer `git add`, `git commit` e `git push` se estiver adequado.

Se o título mudou, obter o ID via `--list` e usar `--id UUID`. O importador conserva **todos os ramos e mensagens presentes na exportação**, ordenados temporalmente; anexos binários podem aparecer apenas como referências e precisam de arquivo próprio. Não reconstitui ficheiros binários em falta.

## Atualização futura

Sempre que houver muito trabalho novo no ChatGPT, repetir a exportação e a importação antes de grandes marcos do projeto. Além disso, manter `docs/DECISION_LOG.md` e `docs/STATUS.md` ao longo de cada sessão para reduzir repetição de contexto/tokens.
