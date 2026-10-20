# Estado do projeto — 19 outubro 2026

| Frente | Estado | Evidência / próxima ação |
| --- | --- | --- |
| Plantas, CAD e documentos base | **Arquivados parcialmente** | 37 anexos originais + 34 fotografias extraídas no `assets/`, com checksum. Há outras imagens/mensagens possíveis no chat a importar. |
| Moodboard Casa Palma | **Aprovado como direção estética** | Caderno Visual v1 e decisão do utilizador. |
| Visita web publicada | **Referência externa existente** | `https://casa-palma.diogocpalma.chatgpt.site`, revisão v1.5 descrita no chat anterior. Fonte não exportada. |
| Código-fonte exato da visita publicada | **Por recuperar** | Fornecer ficheiros do editor / export de código. O scaffold atual é novo e independente. |
| Cotas e geometria | **Por validar** | DWG de 15/10 recuperado, mas não reconciliado na sessão com o modelo 3D. |
| Renders conceptuais | **Arquivados em estudos e imagens** | Não são renders finais 4K à escala CAD. |
| Modelo 3D final e walkthrough em vídeo | **Por produzir/verificar** | Não confundir com protótipo web provisório. |
| Histórico literal do chat | **Por importar** | Há resumo contextual, mas faltam as mensagens originais exatas. |

## Bloqueios imediatos

1. Importar o **ChatGPT Data Export** do chat DUPLEX (ver `CHAT_EXPORT.md`).
2. Obter o **código-fonte da visita v1.5**, não apenas o URL publicado.
3. Converter/interpretar o DWG de 15/10, comparar cotas reais de ambos os pisos e rever correções pendentes.
4. Revalidar todas as alterações com a equipa de arquitetura / construtor; não tomar o modelo como projeto de execução.

## Dados de arquivo

- Data de captura: 19-10-2026.
- Ficheiros originais recuperados: **37 originais + 34 fotografias extraídas**; fotografia de obra incluída em ZIP com **34 entradas**.
- Integridade: `python scripts/verify_assets.py`.
- Inventário: `assets/MANIFEST.json`.

## Atualização — 20 outubro 2026: inspeção DXF

- DXF 2D de 15/10 fornecido no chat e inspecionado: **1.003 entidades, 101 layers, 35 cotas**. Relatório em `data/cad/2026-10-15-inspection.json` e script em `scripts/cad/inspect_dxf.py`.
- O DWG original da mesma revisão já estava arquivado em `assets/architecture/cad/`.
- **DXF integral: upload pendente** (não foi carregado no GitHub nesta atualização); ver `docs/CAD_PIPELINE.md`.
- Alerta de escala: cabeçalho em milímetros, medidas brutas com aspeto de metros. Separação por piso, validação arquitetónica, modelo Blender e renders continuam pendentes.
