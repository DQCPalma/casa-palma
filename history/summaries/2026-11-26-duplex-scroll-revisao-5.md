# CASA PALMA · Visita de scroll, revisão 5 · 26-11-2026

- O utilizador gerou 23 renders no Vizmaker (Nano Banana 2.1) sobre os enquadramentos da revisão 4 e pediu para refazer a visita com base nelas, sem tocar na geometria.
- Cada render foi associada ao seu plano pela estrutura das arestas: 20 planos, com duplicados em 007, 035 e 087. Um passe de identificação de materiais permitiu medir a cor média Lab de cada material na visita e na render.
- Correções aplicadas: grade de cor (AgX + contraste, gama e tom quente), cores e texturas dos materiais (`REV5` em `main.js`, travertino CC0 do ambientCG), luz (menos preenchimento, LED mais fortes, fita LED na escada, luz na piscina) e entardecer no terraço (céu em degradê, sol e ambiente mais baixos, casa acesa).
- Ignorado das renders: mar, guarda de vidro, roupa de cama, livros e outros objetos inventados. A geometria e o percurso não mudam.
- Distância média de cor aos 20 planos: 12,5 na revisão 4 e 7,8 na revisão 5. Reflexos recalculados. Página verificada sem erros no perfil normal e no perfil leve.
- Ferramentas de comparação (passe de IDs, ajuste da grade) ficaram fora do repositório, em `%TEMP%\cp-dev`. Este resumo e o DECISION_LOG descrevem o método.
