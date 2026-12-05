# Revisão 7 publicada e Git sincronizado · 5 dezembro 2026

- A app tinha os fotogramas da revisão 6; substituídos pelos da revisão 7 entregue (`.cache/visita-revisao-7`). Código já era igual.
- Publicada em https://casa-palma.duplex-scroll.workers.dev (versão Cloudflare `f6c071a5`), com nome e palavra-passe.
- Git LFS: `apps/duplex-scroll/assets/cycles/**` e `docs/duplex-scroll/revisao-7/*.mp4`. MP4 antigos e `.cloudroom/` ignorados.
- Para trabalhar noutro clone/worktree: `git lfs install` e `git lfs pull`; servir com `python apps/duplex-scroll/tools/serve.py 8731`.
- Acesso livre ao site (Worker `a8e4cd8a`, mantém noindex) e repositório GitHub tornado público por decisão do utilizador; AGENTS.md regra 6 atualizada.
