# CASA PALMA · Enquadramentos de base para o Vizmaker · 26-11-2026

- O utilizador quer melhorar a visita a partir de renders fotorrealistas do Vizmaker (Nano Banana) e de vídeos curtos (Kling, Seedance). Ficou combinado que as imagens servem só para a aparência: materiais, luz, cor e decoração. A geometria vem do CAD e do Master v34.
- `apps/duplex-scroll/tools/record.mjs` tem o modo `angles`, e `main.js` expõe `__cp.revealAll`. Juntos exportam todos os planos do percurso em 2560 × 1440, sem legendas e com todas as divisões com materiais.
- Saída em `docs/duplex-scroll/vizmaker/enquadramentos/`, com `index.json`, folhas de contacto e `LEIA-ME.md` com instruções para o Vizmaker.
- Próximo passo: o utilizador gera os renders com o mesmo número de plano. Depois comparo cada render com o plano e listo o que aproveito e o que ignoro, para a revisão 5.
